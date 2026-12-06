//! Pure-Rust banded Mehrotra predictor-corrector primal-dual IPM solver
//! for minimum-curvature racing lines (beta/tools/min_curv.py).
//!
//! Uses the exact tridiagonal reduction of the cubic spline system:
//!   L u = R x + b_x,  L v = R y + b_y
//! where u_i = x''(t_i), v_i = y''(t_i), and solves the resulting 5N x 5N
//! interleaved KKT system in O(N) time and O(N) memory via banded LU with
//! partial pivoting (and a 5x5 Schur complement for closed tracks).

use std::f64::consts::FRAC_PI_2;

/// Banded LU factorization with partial pivoting (Numerical Recipes `bandec` layout).
struct BandLU {
    m: usize,
    kl: usize,
    ku: usize,
    row_w: usize,
    data: Vec<f64>,
    piv: Vec<usize>,
    l_mult: Vec<f64>,
}

impl BandLU {
    fn new(m: usize, kl: usize, ku: usize) -> Self {
        let row_w = 2 * kl + ku + 1;
        Self {
            m,
            kl,
            ku,
            row_w,
            data: vec![0.0; m * row_w],
            piv: vec![0; m],
            l_mult: vec![0.0; m * kl],
        }
    }

    #[inline(always)]
    fn add(&mut self, i: usize, j: usize, val: f64) {
        let col = j + self.kl - i;
        debug_assert!(col < self.row_w);
        self.data[i * self.row_w + col] += val;
    }

    fn factor(&mut self) -> bool {
        let m = self.m;
        let kl = self.kl;
        let row_w = self.row_w;
        let init_w = kl + self.ku + 1;
        for i in 0..kl.min(m) {
            let shift = kl - i;
            let base = i * row_w;
            for c in 0..(init_w - shift) {
                self.data[base + c] = self.data[base + c + shift];
            }
            for c in (init_w - shift)..row_w {
                self.data[base + c] = 0.0;
            }
        }

        for k in 0..m {
            let end = (k + kl + 1).min(m);
            let mut p = k;
            let mut max_v = self.data[k * row_w].abs();
            for i in (k + 1)..end {
                let v = self.data[i * row_w].abs();
                if v > max_v {
                    max_v = v;
                    p = i;
                }
            }
            if max_v < 1e-18 || !max_v.is_finite() {
                return false;
            }
            self.piv[k] = p;
            if p != k {
                let bk = k * row_w;
                let bp = p * row_w;
                for c in 0..row_w {
                    self.data.swap(bk + c, bp + c);
                }
            }
            let diag = self.data[k * row_w];
            let bk = k * row_w;
            let elim_w = row_w.min(m - k);
            for i in (k + 1)..end {
                let bi = i * row_w;
                let factor = self.data[bi] / diag;
                self.l_mult[k * kl + (i - k - 1)] = factor;
                for c in 1..elim_w {
                    self.data[bi + c - 1] = self.data[bi + c] - factor * self.data[bk + c];
                }
                if elim_w > 0 {
                    self.data[bi + elim_w - 1] = 0.0;
                }
            }
        }
        true
    }

    fn solve_in_place(&self, b: &mut [f64]) {
        let m = self.m;
        let kl = self.kl;
        let row_w = self.row_w;
        for k in 0..m {
            let p = self.piv[k];
            if p != k {
                b.swap(k, p);
            }
            let bk = b[k];
            let end = (k + kl + 1).min(m);
            let mult_base = k * kl;
            for i in (k + 1)..end {
                b[i] -= self.l_mult[mult_base + (i - k - 1)] * bk;
            }
        }
        for k in (0..m).rev() {
            let bk = k * row_w;
            let mut sum = b[k];
            let lim = row_w.min(m - k);
            for c in 1..lim {
                sum -= self.data[bk + c] * b[k + c];
            }
            b[k] = sum / self.data[bk];
        }
    }
}

/// Small dense LU with partial pivoting (for 5x5 Schur complement or tiny tracks).
struct DenseLU {
    n: usize,
    a: Vec<f64>,
    piv: Vec<usize>,
}

impl DenseLU {
    fn factor(n: usize, mut a: Vec<f64>) -> Option<Self> {
        let mut piv: Vec<usize> = (0..n).collect();
        for k in 0..n {
            let mut p = k;
            let mut max_v = a[k * n + k].abs();
            for i in (k + 1)..n {
                let v = a[i * n + k].abs();
                if v > max_v {
                    max_v = v;
                    p = i;
                }
            }
            if max_v < 1e-18 || !max_v.is_finite() {
                return None;
            }
            piv[k] = p;
            if p != k {
                for j in 0..n {
                    a.swap(k * n + j, p * n + j);
                }
            }
            let diag = a[k * n + k];
            for i in (k + 1)..n {
                let f = a[i * n + k] / diag;
                a[i * n + k] = f;
                for j in (k + 1)..n {
                    a[i * n + j] -= f * a[k * n + j];
                }
            }
        }
        Some(Self { n, a, piv })
    }

    fn solve_in_place(&self, b: &mut [f64]) {
        let n = self.n;
        for k in 0..n {
            if self.piv[k] != k {
                b.swap(k, self.piv[k]);
            }
            let bk = b[k];
            for i in (k + 1)..n {
                b[i] -= self.a[i * n + k] * bk;
            }
        }
        for k in (0..n).rev() {
            let mut s = b[k];
            for j in (k + 1)..n {
                s -= self.a[k * n + j] * b[j];
            }
            b[k] = s / self.a[k * n + k];
        }
    }
}

/// Solve an n x n diagonally-dominant tridiagonal (or cyclic-tridiagonal) system L u = rhs.
fn solve_tridiag_system(
    n: usize,
    closed: bool,
    l_entries: &[(usize, usize, f64)],
    rhs: &[f64],
) -> Option<Vec<f64>> {
    if !closed || n <= 6 {
        if n <= 12 {
            let mut a = vec![0.0; n * n];
            for &(r, c, v) in l_entries {
                a[r * n + c] += v;
            }
            let lu = DenseLU::factor(n, a)?;
            let mut x = rhs.to_vec();
            lu.solve_in_place(&mut x);
            return Some(x);
        }
        let mut blu = BandLU::new(n, 1, 1);
        for &(r, c, v) in l_entries {
            blu.add(r, c, v);
        }
        if !blu.factor() {
            return None;
        }
        let mut x = rhs.to_vec();
        blu.solve_in_place(&mut x);
        return Some(x);
    }

    // Closed track: interior m = n - 1 (strictly tridiagonal kl=1, ku=1), border b = 1.
    let m = n - 1;
    let bsz = 1usize;
    let mut blu = BandLU::new(m, 1, 1);
    let mut b_cols = vec![vec![0.0; m]; bsz];
    let mut c_rows = vec![vec![0.0; m]; bsz];
    let mut d_mat = vec![0.0; bsz * bsz];

    for &(r, c, v) in l_entries {
        if r < m && c < m {
            blu.add(r, c, v);
        } else if r < m && c >= m {
            b_cols[c - m][r] += v;
        } else if r >= m && c < m {
            c_rows[r - m][c] += v;
        } else {
            d_mat[(r - m) * bsz + (c - m)] += v;
        }
    }
    if !blu.factor() {
        return None;
    }
    let mut y_cols = b_cols;
    for col in &mut y_cols {
        blu.solve_in_place(col);
    }
    let mut s_mat = d_mat;
    for ri in 0..bsz {
        for ci in 0..bsz {
            let mut dot = 0.0;
            for k in 0..m {
                dot += c_rows[ri][k] * y_cols[ci][k];
            }
            s_mat[ri * bsz + ci] -= dot;
        }
    }
    let slu = DenseLU::factor(bsz, s_mat)?;

    let mut x1 = rhs[..m].to_vec();
    blu.solve_in_place(&mut x1);
    let mut x2 = rhs[m..].to_vec();
    for ri in 0..bsz {
        let mut dot = 0.0;
        for k in 0..m {
            dot += c_rows[ri][k] * x1[k];
        }
        x2[ri] -= dot;
    }
    slu.solve_in_place(&mut x2);
    for k in 0..m {
        for ci in 0..bsz {
            x1[k] -= y_cols[ci][k] * x2[ci];
        }
    }
    x1.extend_from_slice(&x2);
    Some(x1)
}

/// Bordered banded KKT solver for the 5n x 5n interleaved IPM KKT matrix.
enum KktSolver {
    Dense(DenseLU),
    Banded(BandLU),
    Bordered {
        m: usize,
        bsz: usize,
        blu: BandLU,
        y_cols: Vec<Vec<f64>>,
        c_entries: Vec<(usize, usize, f64)>,
        slu: DenseLU,
    },
}

impl KktSolver {
    fn factor(
        n: usize,
        closed: bool,
        diag_al: &[f64],
        diag_uu: &[f64],
        diag_vv: &[f64],
        diag_uv: &[f64],
        reg: f64,
        l_entries: &[(usize, usize, f64)],
        r_entries: &[(usize, usize, f64)],
        nx: &[f64],
        ny: &[f64],
    ) -> Option<Self> {
        let total = 5 * n;
        if n <= 6 {
            let mut a = vec![0.0; total * total];
            let mut put = |r: usize, c: usize, v: f64| {
                a[r * total + c] += v;
            };
            for i in 0..n {
                let b = 5 * i;
                put(b, b, diag_al[i]);
                put(b + 1, b + 1, diag_uu[i]);
                put(b + 2, b + 2, diag_vv[i]);
                put(b + 1, b + 2, diag_uv[i]);
                put(b + 2, b + 1, diag_uv[i]);
                put(b + 3, b + 3, -reg);
                put(b + 4, b + 4, -reg);
            }
            for &(i, j, v) in l_entries {
                put(5 * i + 3, 5 * j + 1, v);
                put(5 * j + 1, 5 * i + 3, v);
                put(5 * i + 4, 5 * j + 2, v);
                put(5 * j + 2, 5 * i + 4, v);
            }
            for &(i, j, v) in r_entries {
                let vx = -v * nx[j];
                let vy = -v * ny[j];
                put(5 * i + 3, 5 * j, vx);
                put(5 * j, 5 * i + 3, vx);
                put(5 * i + 4, 5 * j, vy);
                put(5 * j, 5 * i + 4, vy);
            }
            return DenseLU::factor(total, a).map(KktSolver::Dense);
        }

        if !closed {
            // Half-bandwidth: |i - j| <= 1 in node index => max offset 5*1 + 4 = 9.
            let mut blu = BandLU::new(total, 9, 9);
            for i in 0..n {
                let b = 5 * i;
                blu.add(b, b, diag_al[i]);
                blu.add(b + 1, b + 1, diag_uu[i]);
                blu.add(b + 2, b + 2, diag_vv[i]);
                blu.add(b + 1, b + 2, diag_uv[i]);
                blu.add(b + 2, b + 1, diag_uv[i]);
                blu.add(b + 3, b + 3, -reg);
                blu.add(b + 4, b + 4, -reg);
            }
            for &(i, j, v) in l_entries {
                blu.add(5 * i + 3, 5 * j + 1, v);
                blu.add(5 * j + 1, 5 * i + 3, v);
                blu.add(5 * i + 4, 5 * j + 2, v);
                blu.add(5 * j + 2, 5 * i + 4, v);
            }
            for &(i, j, v) in r_entries {
                let vx = -v * nx[j];
                let vy = -v * ny[j];
                blu.add(5 * i + 3, 5 * j, vx);
                blu.add(5 * j, 5 * i + 3, vx);
                blu.add(5 * i + 4, 5 * j, vy);
                blu.add(5 * j, 5 * i + 4, vy);
            }
            if !blu.factor() {
                return None;
            }
            return Some(KktSolver::Banded(blu));
        }

        // Closed track: interior m = 5*(n - 1), border bsz = 5 (last node).
        let m = 5 * (n - 1);
        let bsz = 5usize;
        let mut blu = BandLU::new(m, 9, 9);
        let mut b_cols = vec![vec![0.0; m]; bsz];
        let mut c_entries: Vec<(usize, usize, f64)> = Vec::with_capacity(64);
        let mut d_mat = vec![0.0; bsz * bsz];

        let mut put = |r: usize, c: usize, v: f64| {
            if r < m && c < m {
                blu.add(r, c, v);
            } else if r < m && c >= m {
                b_cols[c - m][r] += v;
            } else if r >= m && c < m {
                c_entries.push((r - m, c, v));
            } else {
                d_mat[(r - m) * bsz + (c - m)] += v;
            }
        };

        for i in 0..n {
            let b = 5 * i;
            put(b, b, diag_al[i]);
            put(b + 1, b + 1, diag_uu[i]);
            put(b + 2, b + 2, diag_vv[i]);
            put(b + 1, b + 2, diag_uv[i]);
            put(b + 2, b + 1, diag_uv[i]);
            put(b + 3, b + 3, -reg);
            put(b + 4, b + 4, -reg);
        }
        for &(i, j, v) in l_entries {
            put(5 * i + 3, 5 * j + 1, v);
            put(5 * j + 1, 5 * i + 3, v);
            put(5 * i + 4, 5 * j + 2, v);
            put(5 * j + 2, 5 * i + 4, v);
        }
        for &(i, j, v) in r_entries {
            let vx = -v * nx[j];
            let vy = -v * ny[j];
            put(5 * i + 3, 5 * j, vx);
            put(5 * j, 5 * i + 3, vx);
            put(5 * i + 4, 5 * j, vy);
            put(5 * j, 5 * i + 4, vy);
        }

        if !blu.factor() {
            return None;
        }
        let mut y_cols = b_cols;
        for col in &mut y_cols {
            blu.solve_in_place(col);
        }
        let mut s_mat = d_mat;
        for &(ri, col_idx, v) in &c_entries {
            for ci in 0..bsz {
                s_mat[ri * bsz + ci] -= v * y_cols[ci][col_idx];
            }
        }
        let slu = DenseLU::factor(bsz, s_mat)?;
        Some(KktSolver::Bordered {
            m,
            bsz,
            blu,
            y_cols,
            c_entries,
            slu,
        })
    }

    fn solve_in_place(&self, rhs: &mut [f64]) {
        match self {
            KktSolver::Dense(lu) => lu.solve_in_place(rhs),
            KktSolver::Banded(blu) => blu.solve_in_place(rhs),
            KktSolver::Bordered {
                m,
                bsz,
                blu,
                y_cols,
                c_entries,
                slu,
            } => {
                let (x1, x2) = rhs.split_at_mut(*m);
                blu.solve_in_place(x1);
                for &(ri, col_idx, v) in c_entries {
                    x2[ri] -= v * x1[col_idx];
                }
                slu.solve_in_place(x2);
                for ci in 0..*bsz {
                    let s = x2[ci];
                    if s != 0.0 {
                        let yc = &y_cols[ci];
                        for k in 0..*m {
                            x1[k] -= yc[k] * s;
                        }
                    }
                }
            }
        }
    }
}

/// Solve minimum-curvature QP in pure Rust.
/// Returns Ok(alpha) or Err("infeasible") / Err("failed").
pub fn opt_min_curv_ipm(
    px: &[f64],
    py: &[f64],
    wr: &[f64],
    wl: &[f64],
    nx: &[f64],
    ny: &[f64],
    closed: bool,
    kappa_bound: f64,
    psi_s: f64,
    psi_e: f64,
) -> Result<Vec<f64>, &'static str> {
    let n = px.len();
    if n < 3
        || py.len() != n
        || wr.len() != n
        || wl.len() != n
        || nx.len() != n
        || ny.len() != n
    {
        return Err("invalid dimensions");
    }
    for i in 0..n {
        if -wr[i] > wl[i] || -wl[i] > wr[i] {
            return Err("infeasible");
        }
    }

    let mut l_entries: Vec<(usize, usize, f64)> = Vec::with_capacity(3 * n);
    let mut r_entries: Vec<(usize, usize, f64)> = Vec::with_capacity(3 * n);
    let mut bx = vec![0.0; n];
    let mut by = vec![0.0; n];
    let mut s_ext: Vec<f64> = Vec::with_capacity(n);

    if closed {
        let mut el = vec![0.0; n + 1];
        for i in 0..n {
            let j = (i + 1) % n;
            el[i] = (px[j] - px[i]).hypot(py[j] - py[i]);
        }
        el[n] = el[0];
        for i in 0..n {
            s_ext.push(el[i] / el[i + 1]);
        }
        for i in 0..n {
            let i1 = (i + 1) % n;
            let i2 = (i + 2) % n;
            let si = s_ext[i];
            let si1 = s_ext[i1];
            // Center equation on row i1 so L is strictly diagonally dominant (tridiagonal).
            l_entries.push((i1, i, 1.0 / 6.0));
            l_entries.push((i1, i1, (si * si + si) / 3.0));
            l_entries.push((i1, i2, si * si1 * si1 / 6.0));
            r_entries.push((i1, i, 1.0));
            r_entries.push((i1, i1, -(1.0 + si)));
            r_entries.push((i1, i2, si));
        }
    } else {
        let mut el = vec![0.0; n - 1];
        for i in 0..(n - 1) {
            el[i] = (px[i + 1] - px[i]).hypot(py[i + 1] - py[i]);
        }
        for i in 0..(n - 2) {
            s_ext.push(el[i] / el[i + 1]);
        }
        s_ext.push(1.0);

        l_entries.push((0, 0, 1.0 / 3.0));
        l_entries.push((0, 1, s_ext[0] * s_ext[0] / 6.0));
        r_entries.push((0, 0, -1.0));
        r_entries.push((0, 1, 1.0));

        for i in 0..(n - 2) {
            let si = s_ext[i];
            let si1 = s_ext[i + 1];
            l_entries.push((i + 1, i, 1.0 / 6.0));
            l_entries.push((i + 1, i + 1, (si * si + si) / 3.0));
            l_entries.push((i + 1, i + 2, si * si1 * si1 / 6.0));
            r_entries.push((i + 1, i, 1.0));
            r_entries.push((i + 1, i + 1, -(1.0 + si)));
            r_entries.push((i + 1, i + 2, si));
        }

        l_entries.push((n - 1, n - 2, 1.0 / 6.0));
        l_entries.push((n - 1, n - 1, 1.0 / 3.0));
        r_entries.push((n - 1, n - 2, 1.0));
        r_entries.push((n - 1, n - 1, -1.0));

        bx[0] = -(psi_s + FRAC_PI_2).cos();
        by[0] = -(psi_s + FRAC_PI_2).sin();
        bx[n - 1] = (psi_e + FRAC_PI_2).cos();
        by[n - 1] = (psi_e + FRAC_PI_2).sin();
    }

    let mut rhs_x = bx.clone();
    let mut rhs_y = by.clone();
    for &(i, j, v) in &r_entries {
        rhs_x[i] += v * px[j];
        rhs_y[i] += v * py[j];
    }
    let u0 = solve_tridiag_system(n, closed, &l_entries, &rhs_x).ok_or("failed")?;
    let v0 = solve_tridiag_system(n, closed, &l_entries, &rhs_y).ok_or("failed")?;

    let mut xp = vec![0.0; n];
    let mut yp = vec![0.0; n];
    if closed {
        for i in 0..n {
            let j = (i + 1) % n;
            let s2 = s_ext[i] * s_ext[i];
            xp[i] = (px[j] - px[i]) - u0[i] / 3.0 - s2 * u0[j] / 6.0;
            yp[i] = (py[j] - py[i]) - v0[i] / 3.0 - s2 * v0[j] / 6.0;
        }
    } else {
        for i in 0..(n - 1) {
            let s2 = s_ext[i] * s_ext[i];
            xp[i] = (px[i + 1] - px[i]) - u0[i] / 3.0 - s2 * u0[i + 1] / 6.0;
            yp[i] = (py[i + 1] - py[i]) - v0[i] / 3.0 - s2 * v0[i + 1] / 6.0;
        }
        xp[n - 1] = (psi_e + FRAC_PI_2).cos();
        yp[n - 1] = (psi_e + FRAC_PI_2).sin();
    }

    let mut curv_part = vec![0.0; n];
    let mut scale_sum = 0.0;
    for i in 0..n {
        let d2 = xp[i] * xp[i] + yp[i] * yp[i];
        let den = d2 * d2.sqrt();
        let cp = if den != 0.0 { 1.0 / den } else { 0.0 };
        curv_part[i] = cp;
        scale_sum += cp * cp * d2;
    }
    let mean_scale = scale_sum / (n as f64);
    let inv_scale = if mean_scale > 0.0 { 1.0 / mean_scale } else { 1.0 };

    let mut pxx = vec![0.0; n];
    let mut pyy = vec![0.0; n];
    let mut pxy = vec![0.0; n];
    let mut qx = vec![0.0; n];
    let mut qy = vec![0.0; n];
    let mut gu = vec![0.0; n];
    let mut gv = vec![0.0; n];
    let mut b_ineq = vec![0.0; 4 * n];

    for i in 0..n {
        let cp = curv_part[i];
        let cp2 = cp * cp * inv_scale;
        pxx[i] = cp2 * yp[i] * yp[i];
        pyy[i] = cp2 * xp[i] * xp[i];
        pxy[i] = -2.0 * cp2 * xp[i] * yp[i];
        qx[i] = cp * yp[i];
        qy[i] = cp * xp[i];
        gu[i] = 2.0 * pxx[i] * u0[i] + pxy[i] * v0[i];
        gv[i] = pxy[i] * u0[i] + 2.0 * pyy[i] * v0[i];
        let kref = qy[i] * v0[i] - qx[i] * u0[i];
        b_ineq[i] = wr[i];
        b_ineq[n + i] = wl[i];
        b_ineq[2 * n + i] = kappa_bound - kref;
        b_ineq[3 * n + i] = kappa_bound + kref;
    }

    let mut al = vec![0.0; n];
    let mut du = vec![0.0; n];
    let mut dv = vec![0.0; n];
    let mut lx = vec![0.0; n];
    let mut ly = vec![0.0; n];
    let mut s = vec![1.0; 4 * n];
    let mut z = vec![1.0; 4 * n];

    let mut r_al = vec![0.0; n];
    let mut r_du = vec![0.0; n];
    let mut r_dv = vec![0.0; n];
    let mut r_eqx = vec![0.0; n];
    let mut r_eqy = vec![0.0; n];
    let mut r_s = vec![0.0; 4 * n];

    let mut diag_al = vec![0.0; n];
    let mut diag_uu = vec![0.0; n];
    let mut diag_vv = vec![0.0; n];
    let mut diag_uv = vec![0.0; n];
    let mut rhs = vec![0.0; 5 * n];
    let mut ds_a = vec![0.0; 4 * n];
    let mut dz_a = vec![0.0; 4 * n];
    let mut ds = vec![0.0; 4 * n];
    let mut dz = vec![0.0; 4 * n];

    let reg = 1e-11;
    let max_iter = 60;

    for _it in 0..max_iter {
        r_al.fill(0.0);
        r_du.fill(0.0);
        r_dv.fill(0.0);
        r_eqx.fill(0.0);
        r_eqy.fill(0.0);

        for i in 0..n {
            r_al[i] = z[i] - z[n + i];
            let zk = z[2 * n + i] - z[3 * n + i];
            r_du[i] = pxx[i] * du[i] + 0.5 * pxy[i] * dv[i] + gu[i] - qx[i] * zk;
            r_dv[i] = 0.5 * pxy[i] * du[i] + pyy[i] * dv[i] + gv[i] + qy[i] * zk;
            let dk = qy[i] * dv[i] - qx[i] * du[i];
            r_s[i] = al[i] + s[i] - b_ineq[i];
            r_s[n + i] = -al[i] + s[n + i] - b_ineq[n + i];
            r_s[2 * n + i] = dk + s[2 * n + i] - b_ineq[2 * n + i];
            r_s[3 * n + i] = -dk + s[3 * n + i] - b_ineq[3 * n + i];
        }
        for &(i, j, v) in &l_entries {
            r_eqx[i] += v * du[j];
            r_eqy[i] += v * dv[j];
            r_du[j] += v * lx[i];
            r_dv[j] += v * ly[i];
        }
        for &(i, j, v) in &r_entries {
            let vx = v * nx[j];
            let vy = v * ny[j];
            r_eqx[i] -= vx * al[j];
            r_eqy[i] -= vy * al[j];
            r_al[j] -= vx * lx[i] + vy * ly[i];
        }

        let mut pres = 0.0f64;
        for &v in r_eqx.iter().chain(&r_eqy).chain(&r_s) {
            pres = pres.max(v.abs());
        }
        let mut dres = 0.0f64;
        for &v in r_al.iter().chain(&r_du).chain(&r_dv) {
            dres = dres.max(v.abs());
        }
        let mut mu = 0.0;
        let mut z_max = 0.0f64;
        for i in 0..(4 * n) {
            mu += s[i] * z[i];
            z_max = z_max.max(z[i]);
        }
        mu /= (4 * n) as f64;

        if pres < 1e-8 && dres < 1e-8 && mu < 1e-9 {
            return Ok(al);
        }
        if !mu.is_finite() || z_max > 1e14 {
            return Err("infeasible");
        }

        for i in 0..n {
            let w0 = z[i] / s[i];
            let w1 = z[n + i] / s[n + i];
            let w2 = z[2 * n + i] / s[2 * n + i];
            let w3 = z[3 * n + i] / s[3 * n + i];
            let wa = w0 + w1 + reg;
            let wk = w2 + w3;
            diag_al[i] = wa;
            diag_uu[i] = pxx[i] + wk * qx[i] * qx[i] + reg;
            diag_vv[i] = pyy[i] + wk * qy[i] * qy[i] + reg;
            diag_uv[i] = 0.5 * pxy[i] - wk * qx[i] * qy[i];
        }

        let kkt = KktSolver::factor(
            n, closed, &diag_al, &diag_uu, &diag_vv, &diag_uv, reg, &l_entries, &r_entries, nx, ny,
        )
        .ok_or("failed")?;

        // 1. Affine predictor
        for i in 0..n {
            let t0 = (-s[i] * z[i] + z[i] * r_s[i]) / s[i];
            let t1 = (-s[n + i] * z[n + i] + z[n + i] * r_s[n + i]) / s[n + i];
            let t2 = (-s[2 * n + i] * z[2 * n + i] + z[2 * n + i] * r_s[2 * n + i]) / s[2 * n + i];
            let t3 = (-s[3 * n + i] * z[3 * n + i] + z[3 * n + i] * r_s[3 * n + i]) / s[3 * n + i];
            let b = 5 * i;
            rhs[b] = -(r_al[i] + t0 - t1);
            rhs[b + 1] = -(r_du[i] - qx[i] * (t2 - t3));
            rhs[b + 2] = -(r_dv[i] + qy[i] * (t2 - t3));
            rhs[b + 3] = -r_eqx[i];
            rhs[b + 4] = -r_eqy[i];
        }
        kkt.solve_in_place(&mut rhs);

        let mut ap_a = 1.0f64;
        let mut ad_a = 1.0f64;
        for i in 0..n {
            let dal = rhs[5 * i];
            let ddu = rhs[5 * i + 1];
            let ddv = rhs[5 * i + 2];
            let ddk = qy[i] * ddv - qx[i] * ddu;
            let dc = [dal, -dal, ddk, -ddk];
            for k in 0..4 {
                let idx = k * n + i;
                let dsi = -r_s[idx] - dc[k];
                let dzi = (-s[idx] * z[idx] - z[idx] * dsi) / s[idx];
                ds_a[idx] = dsi;
                dz_a[idx] = dzi;
                if dsi < 0.0 {
                    ap_a = ap_a.min(-s[idx] / dsi);
                }
                if dzi < 0.0 {
                    ad_a = ad_a.min(-z[idx] / dzi);
                }
            }
        }
        let mut mu_aff = 0.0;
        for i in 0..(4 * n) {
            mu_aff += (s[i] + ap_a * ds_a[i]) * (z[i] + ad_a * dz_a[i]);
        }
        mu_aff /= (4 * n) as f64;
        let mut sigma = if mu > 0.0 {
            (mu_aff / mu).clamp(0.0, 1.0).powi(3)
        } else {
            0.0
        };
        if pres > 1e-4 {
            sigma = sigma.max(0.05);
        }
        let smu = sigma * mu;

        // 2. Mehrotra corrector
        for i in 0..n {
            let mut t = [0.0; 4];
            for k in 0..4 {
                let idx = k * n + i;
                let r_sz = -s[idx] * z[idx] - ds_a[idx] * dz_a[idx] + smu;
                t[k] = (r_sz + z[idx] * r_s[idx]) / s[idx];
            }
            let b = 5 * i;
            rhs[b] = -(r_al[i] + t[0] - t[1]);
            rhs[b + 1] = -(r_du[i] - qx[i] * (t[2] - t[3]));
            rhs[b + 2] = -(r_dv[i] + qy[i] * (t[2] - t[3]));
            rhs[b + 3] = -r_eqx[i];
            rhs[b + 4] = -r_eqy[i];
        }
        kkt.solve_in_place(&mut rhs);

        let mut ap = 1.0f64;
        let mut ad = 1.0f64;
        for i in 0..n {
            let dal = rhs[5 * i];
            let ddu = rhs[5 * i + 1];
            let ddv = rhs[5 * i + 2];
            let ddk = qy[i] * ddv - qx[i] * ddu;
            let dc = [dal, -dal, ddk, -ddk];
            for k in 0..4 {
                let idx = k * n + i;
                let r_sz = -s[idx] * z[idx] - ds_a[idx] * dz_a[idx] + smu;
                let dsi = -r_s[idx] - dc[k];
                let dzi = (r_sz - z[idx] * dsi) / s[idx];
                ds[idx] = dsi;
                dz[idx] = dzi;
                if dsi < 0.0 {
                    ap = ap.min(-s[idx] / dsi);
                }
                if dzi < 0.0 {
                    ad = ad.min(-z[idx] / dzi);
                }
            }
        }
        let step = (0.995 * ap.min(ad)).min(1.0);
        if step < 1e-12 && pres > 1e-5 {
            return Err("infeasible");
        }
        for i in 0..n {
            al[i] += step * rhs[5 * i];
            du[i] += step * rhs[5 * i + 1];
            dv[i] += step * rhs[5 * i + 2];
            lx[i] += step * rhs[5 * i + 3];
            ly[i] += step * rhs[5 * i + 4];
        }
        for i in 0..(4 * n) {
            s[i] = (s[i] + step * ds[i]).max(1e-16);
            z[i] = (z[i] + step * dz[i]).max(1e-16);
        }
    }

    let mut pres = 0.0f64;
    for &v in r_eqx.iter().chain(&r_eqy).chain(&r_s) {
        pres = pres.max(v.abs());
    }
    if pres < 1e-5 {
        Ok(al)
    } else {
        Err("infeasible")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn band_lu_matches_dense() {
        let m = 25;
        let kl = 4;
        let ku = 4;
        let mut blu = BandLU::new(m, kl, ku);
        let mut dense = vec![0.0; m * m];
        for i in 0..m {
            for j in i.saturating_sub(kl)..=(i + ku).min(m - 1) {
                let v = if i == j {
                    10.0 + i as f64 * 0.1
                } else {
                    ((i * 7 + j * 13) % 11) as f64 - 5.0
                };
                blu.add(i, j, v);
                dense[i * m + j] += v;
            }
        }
        assert!(blu.factor());
        let dlu = DenseLU::factor(m, dense).unwrap();
        let rhs: Vec<f64> = (0..m).map(|i| (i as f64 + 1.0) * 0.3).collect();
        let mut xb = rhs.clone();
        let mut xd = rhs.clone();
        blu.solve_in_place(&mut xb);
        dlu.solve_in_place(&mut xd);
        let max_err = xb
            .iter()
            .zip(&xd)
            .map(|(a, b)| (a - b).abs())
            .fold(0.0f64, f64::max);
        assert!(max_err < 1e-12, "max_err = {max_err}");
    }

    #[test]
    fn ipm_closed_circle_smoke() {
        let n = 40;
        let mut px = vec![0.0; n];
        let mut py = vec![0.0; n];
        let mut nx = vec![0.0; n];
        let mut ny = vec![0.0; n];
        for i in 0..n {
            let th = 2.0 * std::f64::consts::PI * (i as f64) / (n as f64);
            px[i] = 100.0 * th.cos();
            py[i] = 100.0 * th.sin();
            nx[i] = th.cos();
            ny[i] = th.sin();
        }
        let wr = vec![2.5; n];
        let wl = vec![2.5; n];
        let res = opt_min_curv_ipm(&px, &py, &wr, &wl, &nx, &ny, true, 0.125, 0.0, 0.0);
        assert!(res.is_ok(), "res = {:?}", res);
    }

    #[test]
    fn ipm_closed_1712_smoke() {
        let n = 1712;
        let mut px = vec![0.0; n];
        let mut py = vec![0.0; n];
        let mut nx = vec![0.0; n];
        let mut ny = vec![0.0; n];
        for i in 0..n {
            let th = 2.0 * std::f64::consts::PI * (i as f64) / (n as f64);
            let r = 300.0 + 40.0 * (3.0 * th).sin() + 6.0 * (11.0 * th).sin();
            px[i] = r * th.cos();
            py[i] = 0.7 * r * th.sin();
            nx[i] = th.cos();
            ny[i] = th.sin();
        }
        let wr = vec![2.5; n];
        let wl = vec![2.5; n];
        let t0 = std::time::Instant::now();
        let res = opt_min_curv_ipm(&px, &py, &wr, &wl, &nx, &ny, true, 1.0, 0.0, 0.0);
        eprintln!("1712 elapsed = {:?}, ok = {}", t0.elapsed(), res.is_ok());
        assert!(res.is_ok(), "res = {:?}", res);
    }
}
