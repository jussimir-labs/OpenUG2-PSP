//! Native upright sheet classifier matching beta/tools/convert_city.py:mark_sheets().

use std::f64::consts::PI;

const SHEET_GAP: f64 = 1.0;
const SHEET_EDGE: f64 = 0.05;
const SHEET_MIN: f64 = 0.01;
const SHEET_LAYER: f64 = 0.1;
const SHEET_PARALLEL: f64 = 0.98;

/// Output status per upright triangle:
///   0 = not moved
///   1 = decal (turned=false, how='decal')
///   2 = cull (turned=false, how='cull')
///   3 = cull (turned=true,  how='cull')
///   4 = cull+decal (turned=false, how='cull+decal')
///   5 = cull+decal (turned=true,  how='cull+decal')
pub fn mark_sheets(
    p_flat: &[f64],     // n * 9 (v0.xyz, v1.xyz, v2.xyz)
    n_flat: &[f64],     // n * 3 (unit normals)
    cut: &[u8],         // n
    samples: &[f64],    // n_samples * 3 (barycentric weights)
    out: &mut [u8],     // n
) -> Result<(), &'static str> {
    let n = cut.len();
    if p_flat.len() != n * 9 || n_flat.len() != n * 3 || out.len() != n || samples.len() % 3 != 0 {
        return Err("invalid mark_sheets buffer lengths");
    }
    let ns = samples.len() / 3;
    if n < 2 || ns == 0 {
        out.fill(0);
        return Ok(());
    }

    // Precompute per-triangle geometry once.
    let mut e0 = vec![[0.0f64; 3]; n];
    let mut e1 = vec![[0.0f64; 3]; n];
    let mut d00 = vec![0.0f64; n];
    let mut d01 = vec![0.0f64; n];
    let mut d11 = vec![0.0f64; n];
    let mut den = vec![0.0f64; n];
    let mut good = vec![false; n];
    let mut t0 = vec![0.0f64; n];
    let mut t1 = vec![0.0f64; n];
    let mut t2 = vec![0.0f64; n];
    let mut u0 = vec![[0.0f64; 3]; n];
    let mut bmin = vec![[0.0f64; 3]; n];
    let mut bmax = vec![[0.0f64; 3]; n];
    let mut ebmin = vec![[0.0f64; 3]; n];
    let mut ebmax = vec![[0.0f64; 3]; n];
    let mut xy = vec![[0.0f64; 2]; n];

    const NB: usize = 32;
    let mut groups: [Vec<usize>; NB] = std::array::from_fn(|_| Vec::new());

    for i in 0..n {
        let p = &p_flat[i * 9..i * 9 + 9];
        let v0 = [p[0], p[1], p[2]];
        let v1 = [p[3], p[4], p[5]];
        let v2 = [p[6], p[7], p[8]];
        u0[i] = v0;
        let a0 = [v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]];
        let a1 = [v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]];
        e0[i] = a0;
        e1[i] = a1;
        let c00 = a0[0] * a0[0] + a0[1] * a0[1] + a0[2] * a0[2];
        let c01 = a0[0] * a1[0] + a0[1] * a1[1] + a0[2] * a1[2];
        let c11 = a1[0] * a1[0] + a1[1] * a1[1] + a1[2] * a1[2];
        let dn = c00 * c11 - c01 * c01;
        d00[i] = c00;
        d01[i] = c01;
        d11[i] = c11;
        den[i] = dn;
        let gd = dn > 1e-12;
        good[i] = gd;
        let area2 = dn.max(1e-12).sqrt();
        let e10 = [a1[0] - a0[0], a1[1] - a0[1], a1[2] - a0[2]];
        let e10_len = (e10[0] * e10[0] + e10[1] * e10[1] + e10[2] * e10[2]).sqrt();
        let tv1 = SHEET_EDGE * c11.sqrt() / area2;
        let tv2 = SHEET_EDGE * c00.sqrt() / area2;
        let tv0 = SHEET_EDGE * e10_len / area2;
        t0[i] = tv0;
        t1[i] = tv1;
        t2[i] = tv2;

        for k in 0..3 {
            bmin[i][k] = v0[k].min(v1[k]).min(v2[k]);
            bmax[i][k] = v0[k].max(v1[k]).max(v2[k]);
        }
        let (tc0, tc1, tc2) = if gd { (tv0, tv1, tv2) } else { (0.0, 0.0, 0.0) };
        for k in 0..3 {
            let iv0 = v0[k] - tc1 * a0[k] - tc2 * a1[k];
            let iv1 = v0[k] + (1.0 + tc0 + tc2) * a0[k] - tc2 * a1[k];
            let iv2 = v0[k] - tc1 * a0[k] + (1.0 + tc0 + tc1) * a1[k];
            ebmin[i][k] = iv0.min(iv1).min(iv2);
            ebmax[i][k] = iv0.max(iv1).max(iv2);
        }

        xy[i] = [(v0[0] + v1[0] + v2[0]) / 3.0, (v0[1] + v1[1] + v2[1]) / 3.0];

        let nx = n_flat[i * 3];
        let ny = n_flat[i * 3 + 1];
        let mut theta = ny.atan2(nx) % PI;
        if theta < 0.0 {
            theta += PI;
        }
        let bin = ((theta / (PI / (NB as f64))) as usize).min(NB - 1);
        groups[bin].push(i);
    }

    out.fill(0);
    let pad = SHEET_GAP + 1e-3;
    let slack = SHEET_GAP + 6.0;
    let mut samp_pts = vec![[0.0f64; 3]; ns];
    let mut cand_us: Vec<(usize, f64)> = Vec::with_capacity(128);

    for b in 0..NB {
        if groups[b].is_empty() {
            continue;
        }
        let c = (b as f64 + 0.5) * PI / (NB as f64);
        let ax = c.cos();
        let ay = c.sin();

        let b_prev = (b + NB - 1) % NB;
        let b_next = (b + 1) % NB;
        let mut near_b: Vec<(f64, usize)> = Vec::with_capacity(
            groups[b_prev].len() + groups[b].len() + groups[b_next].len(),
        );
        for &gb in &[b_prev, b, b_next] {
            for &idx in &groups[gb] {
                near_b.push((xy[idx][0] * ax + xy[idx][1] * ay, idx));
            }
        }
        near_b.sort_by(|x, y| x.0.total_cmp(&y.0));

        for &m in &groups[b] {
            if cut[m] != 0 {
                continue;
            }
            let at = xy[m][0] * ax + xy[m][1] * ay;
            let lo = near_b.partition_point(|&(v, _)| v < at - slack);
            let hi = near_b.partition_point(|&(v, _)| v <= at + slack);
            if hi.saturating_sub(lo) < 2 {
                continue;
            }

            let bm0 = [bmin[m][0] - pad, bmin[m][1] - pad, bmin[m][2] - pad];
            let bm1 = [bmax[m][0] + pad, bmax[m][1] + pad, bmax[m][2] + pad];
            let nm = [n_flat[m * 3], n_flat[m * 3 + 1], n_flat[m * 3 + 2]];

            cand_us.clear();
            for &(_, u) in &near_b[lo..hi] {
                if u == m || !good[u] {
                    continue;
                }
                if ebmax[u][0] < bm0[0]
                    || ebmin[u][0] > bm1[0]
                    || ebmax[u][1] < bm0[1]
                    || ebmin[u][1] > bm1[1]
                    || ebmax[u][2] < bm0[2]
                    || ebmin[u][2] > bm1[2]
                {
                    continue;
                }
                let dot = n_flat[u * 3] * nm[0]
                    + n_flat[u * 3 + 1] * nm[1]
                    + n_flat[u * 3 + 2] * nm[2];
                if dot.abs() > SHEET_PARALLEL {
                    cand_us.push((u, dot));
                }
            }
            if cand_us.is_empty() {
                continue;
            }

            // Compute sample points for sheet m.
            let pm = &p_flat[m * 9..m * 9 + 9];
            for s in 0..ns {
                let w0 = samples[s * 3];
                let w1 = samples[s * 3 + 1];
                let w2 = samples[s * 3 + 2];
                samp_pts[s] = [
                    w0 * pm[0] + w1 * pm[3] + w2 * pm[6],
                    w0 * pm[1] + w1 * pm[4] + w2 * pm[7],
                    w0 * pm[2] + w1 * pm[5] + w2 * pm[8],
                ];
            }

            let mut side: i32 = 0;
            let mut layer = false;
            let mut fence = true;

            for v in &samp_pts {
                let mut pos_solid = false;
                let mut neg_solid = false;
                let mut near_holed = false;
                let mut near_solid = false;

                for &(u, dot) in &cand_us {
                    let uu0 = u0[u];
                    let dx = uu0[0] - v[0];
                    let dy = uu0[1] - v[1];
                    let dz = uu0[2] - v[2];
                    let dist = (dx * n_flat[u * 3]
                        + dy * n_flat[u * 3 + 1]
                        + dz * n_flat[u * 3 + 2])
                        / dot;
                    let adist = dist.abs();
                    if adist <= SHEET_MIN || adist > SHEET_GAP {
                        continue;
                    }
                    let qx = dist * nm[0] - dx;
                    let qy = dist * nm[1] - dy;
                    let qz = dist * nm[2] - dz;
                    let ae0 = e0[u];
                    let ae1 = e1[u];
                    let d20 = qx * ae0[0] + qy * ae0[1] + qz * ae0[2];
                    let d21 = qx * ae1[0] + qy * ae1[1] + qz * ae1[2];
                    let dn = den[u];
                    let b1 = (d11[u] * d20 - d01[u] * d21) / dn;
                    let b2 = (d00[u] * d21 - d01[u] * d20) / dn;
                    if b1 < -t1[u] || b2 < -t2[u] || b1 + b2 > 1.0 + t0[u] {
                        continue;
                    }
                    let holed = cut[u] != 0;
                    let is_near = dot > 0.0 && adist <= SHEET_LAYER;
                    if holed {
                        if is_near {
                            near_holed = true;
                        }
                    } else {
                        if dist > 0.0 {
                            pos_solid = true;
                        } else if dist < 0.0 {
                            neg_solid = true;
                        }
                        if is_near {
                            near_solid = true;
                        }
                    }
                }

                fence &= near_holed;
                let s = (if pos_solid { 2 } else { 0 }) | (if neg_solid { 1 } else { 0 });
                if side != -1 {
                    side = if (s == 1 || s == 2) && (side == 0 || side == s) {
                        s
                    } else {
                        -1
                    };
                }
                layer |= near_solid;
                if side == -1 && !fence {
                    break;
                }
            }

            if side != 1 && side != 2 && fence {
                out[m] = 1; // decal
            } else if side == 1 || side == 2 {
                let turned = side == 1;
                out[m] = match (layer, turned) {
                    (false, false) => 2,
                    (false, true) => 3,
                    (true, false) => 4,
                    (true, true) => 5,
                };
            }
        }
    }

    Ok(())
}
