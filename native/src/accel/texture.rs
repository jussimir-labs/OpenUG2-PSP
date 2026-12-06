//! Native DXT1/3/5 decoding matching beta/tools/n2formats.py.

#[inline(always)]
fn rgb565(v: u16) -> [u8; 3] {
    [
        (((v >> 11) as u32) * 255 / 31) as u8,
        ((((v >> 5) & 63) as u32) * 255 / 63) as u8,
        (((v & 31) as u32) * 255 / 31) as u8,
    ]
}

pub fn dxt_decode(raw: &[u8], w: usize, h: usize, fmt: u32) -> Result<Vec<u8>, &'static str> {
    let bpb: usize = match fmt {
        0x22 => 8,
        0x24 | 0x26 => 16,
        _ => return Err("unsupported Xbox texture format"),
    };
    let blocks_x = (w + 3) / 4;
    let blocks_y = (h + 3) / 4;
    if raw.len() < blocks_x * blocks_y * bpb {
        return Err("truncated Xbox texture");
    }
    let mut rgba = vec![0u8; w * h * 4];
    let mut at = 0usize;
    for by in 0..blocks_y {
        let y = by * 4;
        for bx in 0..blocks_x {
            let x = bx * 4;
            let b = &raw[at..at + bpb];
            at += bpb;
            let color = &b[bpb - 8..];
            let c0 = u16::from_le_bytes([color[0], color[1]]);
            let c1 = u16::from_le_bytes([color[2], color[3]]);
            let inds = u32::from_le_bytes([color[4], color[5], color[6], color[7]]);
            let p0 = rgb565(c0);
            let p1 = rgb565(c1);
            let mut p = [[0u8; 4]; 4];
            p[0] = [p0[0], p0[1], p0[2], 255];
            p[1] = [p1[0], p1[1], p1[2], 255];
            if c0 > c1 || fmt != 0x22 {
                p[2] = [
                    ((2 * p0[0] as u32 + p1[0] as u32) / 3) as u8,
                    ((2 * p0[1] as u32 + p1[1] as u32) / 3) as u8,
                    ((2 * p0[2] as u32 + p1[2] as u32) / 3) as u8,
                    255,
                ];
                p[3] = [
                    ((p0[0] as u32 + 2 * p1[0] as u32) / 3) as u8,
                    ((p0[1] as u32 + 2 * p1[1] as u32) / 3) as u8,
                    ((p0[2] as u32 + 2 * p1[2] as u32) / 3) as u8,
                    255,
                ];
            } else {
                p[2] = [
                    ((p0[0] as u32 + p1[0] as u32) / 2) as u8,
                    ((p0[1] as u32 + p1[1] as u32) / 2) as u8,
                    ((p0[2] as u32 + p1[2] as u32) / 2) as u8,
                    255,
                ];
                p[3] = [0, 0, 0, 0];
            }

            let mut alphas = [255u8; 16];
            if fmt == 0x24 {
                let bits = u64::from_le_bytes([
                    b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7],
                ]);
                for i in 0..16 {
                    alphas[i] = (((bits >> (4 * i)) & 15) as u8) * 17;
                }
            } else if fmt == 0x26 {
                let a0 = b[0] as u32;
                let a1 = b[1] as u32;
                let mut ap = [0u8; 8];
                ap[0] = b[0];
                ap[1] = b[1];
                if a0 > a1 {
                    for i in 1..7 {
                        ap[i + 1] = (((7 - i as u32) * a0 + (i as u32) * a1) / 7) as u8;
                    }
                } else {
                    for i in 1..5 {
                        ap[i + 1] = (((5 - i as u32) * a0 + (i as u32) * a1) / 5) as u8;
                    }
                    ap[6] = 0;
                    ap[7] = 255;
                }
                let bits = u64::from_le_bytes([b[2], b[3], b[4], b[5], b[6], b[7], 0, 0]);
                for i in 0..16 {
                    alphas[i] = ap[((bits >> (3 * i)) & 7) as usize];
                }
            }

            for i in 0..16 {
                let xx = x + (i & 3);
                let yy = y + (i >> 2);
                if xx < w && yy < h {
                    let mut col = p[((inds >> (2 * i)) & 3) as usize];
                    if fmt != 0x22 {
                        col[3] = alphas[i];
                    }
                    let dst = (yy * w + xx) * 4;
                    rgba[dst..dst + 4].copy_from_slice(&col);
                }
            }
        }
    }
    Ok(rgba)
}

/// Prepare a 256x256 RGBA vinyl buffer from 512x512 design & mask textures
/// (either P8+palette or RGBA) matching beta/tools/convert_vinyls.py:vinyl().
pub fn vinyl_prepare(
    design_px: &[u8],
    design_pal: Option<&[u8]>,
    mask_px: &[u8],
    mask_pal: Option<&[u8]>,
    w: usize,
    h: usize,
    colours: u32,
    out: &mut [u8],
) -> Result<(), &'static str> {
    let nw = w / 2;
    let nh = h / 2;
    if w != 512 || h != 512 || out.len() < nw * nh * 4 {
        return Err("invalid vinyl dimensions");
    }
    let get_rgb = |px: &[u8], pal: Option<&[u8]>, idx: usize| -> (f32, f32, f32) {
        if let Some(p) = pal {
            let c = (px[idx] as usize) * 4;
            (p[c] as f32, p[c + 1] as f32, p[c + 2] as f32)
        } else {
            let c = idx * 4;
            (px[c] as f32, px[c + 1] as f32, px[c + 2] as f32)
        }
    };
    let get_r = |px: &[u8], pal: Option<&[u8]>, idx: usize| -> f32 {
        if let Some(p) = pal {
            p[(px[idx] as usize) * 4] as f32
        } else {
            px[idx * 4] as f32
        }
    };

    for y in 0..nh {
        let r0 = (y * 2) * w;
        let r1 = r0 + w;
        for x in 0..nw {
            let x0 = x * 2;
            let idxs = [r0 + x0, r0 + x0 + 1, r1 + x0, r1 + x0 + 1];
            let mut s0 = 0.0f32;
            let mut s1 = 0.0f32;
            let mut s2 = 0.0f32;
            let mut s3 = 0.0f32;
            if colours != 0 {
                for &idx in &idxs {
                    let (r, g, b) = get_rgb(design_px, design_pal, idx);
                    let a = get_r(mask_px, mask_pal, idx);
                    let sum = r + g + b;
                    if sum > 0.0 && a > 0.0 {
                        let w0 = r / sum;
                        let w1 = g / sum;
                        let w2 = 1.0 - w0 - w1;
                        s0 += w0 * 255.0;
                        s1 += w1 * 255.0;
                        s2 += w2 * 255.0;
                        s3 += a;
                    }
                }
            } else {
                for &idx in &idxs {
                    let (r, g, b) = get_rgb(design_px, design_pal, idx);
                    let a = get_r(mask_px, mask_pal, idx);
                    s0 += r;
                    s1 += g;
                    s2 += b;
                    s3 += a;
                }
            }
            let o0 = (s0 * 0.25).round_ties_even();
            let o1 = (s1 * 0.25).round_ties_even();
            let o2 = if colours != 0 {
                (255.0 - o0 - o1).clamp(0.0, 255.0)
            } else {
                (s2 * 0.25).round_ties_even()
            };
            let o3 = (s3 * 0.25).round_ties_even();
            let dst = (y * nw + x) * 4;
            out[dst] = o0 as u8;
            out[dst + 1] = o1 as u8;
            out[dst + 2] = o2 as u8;
            out[dst + 3] = o3 as u8;
        }
    }
    Ok(())
}

/// Exact median-cut quantization to <=256 RGBA colours matching
/// beta/tools/convert_car.py:quantize() bit-for-bit.
pub fn quantize(rgba: &[u8], out_pal: &mut [u8], out_idx: &mut [u8]) -> Result<(), &'static str> {
    if rgba.len() % 4 != 0 || out_pal.len() < 1024 {
        return Err("invalid quantize buffer");
    }
    let npix = rgba.len() / 4;
    if out_idx.len() < npix {
        return Err("quantize index buffer too small");
    }

    // Collect unique RGBA colours in first-appearance order (matching Python Counter).
    let mut map: std::collections::HashMap<u32, usize> = std::collections::HashMap::with_capacity(npix.min(4096));
    let mut colours: Vec<[u8; 4]> = Vec::new();
    let mut counts: Vec<u64> = Vec::new();
    let mut pix_to_uniq: Vec<usize> = Vec::with_capacity(npix);

    for chunk in rgba.chunks_exact(4) {
        let key = u32::from_le_bytes([chunk[0], chunk[1], chunk[2], chunk[3]]);
        let ui = if let Some(&id) = map.get(&key) {
            counts[id] += 1;
            id
        } else {
            let id = colours.len();
            map.insert(key, id);
            colours.push([chunk[0], chunk[1], chunk[2], chunk[3]]);
            counts.push(1);
            id
        };
        pix_to_uniq.push(ui);
    }

    let n_uniq = colours.len();
    out_pal[..1024].fill(0);
    if n_uniq <= 256 {
        for (i, c) in colours.iter().enumerate() {
            out_pal[i * 4..i * 4 + 4].copy_from_slice(c);
        }
        for (p, &ui) in pix_to_uniq.iter().enumerate() {
            out_idx[p] = ui as u8;
        }
        return Ok(());
    }

    struct BoxInfo {
        idxs: Vec<usize>,
        score: i64,
        channel: usize,
        total: u64,
    }

    let make_box = |idxs: Vec<usize>| -> BoxInfo {
        let mut tot: u64 = 0;
        for &u in &idxs {
            tot += counts[u];
        }
        if idxs.len() < 2 {
            return BoxInfo {
                idxs,
                score: -1,
                channel: 0,
                total: tot,
            };
        }
        let mut lo = [255u8; 4];
        let mut hi = [0u8; 4];
        for &u in &idxs {
            let c = colours[u];
            for k in 0..4 {
                if c[k] < lo[k] {
                    lo[k] = c[k];
                }
                if c[k] > hi[k] {
                    hi[k] = c[k];
                }
            }
        }
        let mut best_k = 0usize;
        let mut best_span: i64 = (hi[0] - lo[0]) as i64;
        for k in 1..4 {
            let sp = (hi[k] - lo[k]) as i64;
            if sp > best_span {
                best_span = sp;
                best_k = k;
            }
        }
        BoxInfo {
            idxs,
            score: best_span * (tot as i64),
            channel: best_k,
            total: tot,
        }
    };

    let mut boxes: Vec<BoxInfo> = Vec::with_capacity(256);
    boxes.push(make_box((0..n_uniq).collect()));

    while boxes.len() < 256 {
        let mut best_i = 0usize;
        let mut best_s = boxes[0].score;
        for j in 1..boxes.len() {
            if boxes[j].score > best_s {
                best_s = boxes[j].score;
                best_i = j;
            }
        }
        if best_s <= 0 {
            break;
        }
        let mut b = boxes.remove(best_i);
        let k = b.channel;
        // Rust slice::sort_by_key is stable (matching Python Timsort).
        b.idxs.sort_by_key(|&u| colours[u][k]);
        let half = (b.total as f64) * 0.5;
        let mut acc: u64 = 0;
        let mut cut: usize = 1;
        for (j, &u) in b.idxs.iter().enumerate() {
            acc += counts[u];
            if (acc as f64) >= half {
                cut = j.clamp(1, b.idxs.len() - 1);
                break;
            }
        }
        let right = b.idxs.split_off(cut);
        boxes.insert(best_i, make_box(right));
        boxes.insert(best_i, make_box(b.idxs));
    }

    let mut uniq_to_pal = vec![0u8; n_uniq];
    for (i, b) in boxes.iter().enumerate() {
        let mut sums = [0u64; 4];
        for &u in &b.idxs {
            let w = counts[u];
            let c = colours[u];
            for k in 0..4 {
                sums[k] += (c[k] as u64) * w;
            }
            uniq_to_pal[u] = i as u8;
        }
        let denom = b.total as f64;
        for k in 0..4 {
            out_pal[i * 4 + k] = ((sums[k] as f64) / denom).round_ties_even() as u8;
        }
    }
    for (p, &ui) in pix_to_uniq.iter().enumerate() {
        out_idx[p] = uniq_to_pal[ui];
    }
    Ok(())
}
