"""Minimum-curvature QP for the racing lines (tools/racing_line.py).

A modified copy of opt_min_curv() from trajectory_planning_helpers 0.79
(Alexander Heilmeier, Tim Stahl, Alexander Wischnewski, Levent Ögretmen,
Institute of Automotive Technology, TU Munich), licensed under the GNU
Lesser General Public License v3.0 (THIRD_PARTY.md; the license text ships
with the library in the runtime). Modified on 29 October 2026 for the
NFSU2 PSP generator:

- the products by the row-selection matrices A_ex_b and A_ex_c (one entry
  per row) and by the diagonal matrices (x', y', the curvature parts) are
  taken by indexing instead of dense matrix products. Each of those dense
  products has one non-zero term per entry, so it is that term (+0.0, as
  the BLAS sum starting at zero leaves a -0.0): the same numbers;
- an open track's last row, with more than one term, still comes from a
  dense product (of the last two rows: the kernel and sum of the whole
  product's, checked against it);
- the curvature error after the solution, which the generator does not
  use, is not computed (0.0 is returned in its place);
- the QP is solved under a time limit (solve_qp below).

The QP and its constraints are the original's: the same alpha.
"""
import math
import os
import threading

import numpy as np
import quadprog
from scipy import sparse
from scipy.sparse.linalg import splu
from generator_diagnostics import stage

# Seconds one QP may take. quadprog's Goldfarb-Idnani loop has no iteration
# cap: on a near-degenerate problem a rounding can make it add and drop the
# same constraints for ever, with no error and the CPU busy. The largest
# course's QP takes seconds; past this it is taken as stuck.
QP_SECONDS = float(os.environ.get('NFSU2_QP_SECONDS', 600))


class QPTimeout(RuntimeError):
    pass


def solve_qp(H, a, C, b, seconds=None):
    """quadprog.solve_qp(H, a, C, b, 0)[0], or QPTimeout after `seconds`.
    quadprog releases the GIL, so it runs in a thread that can be given up
    on; a stuck one keeps spinning until its process ends (the racing lines
    give each course a process of its own). The same numbers as a direct
    call: the same code on the same arrays."""
    seconds = QP_SECONDS if seconds is None else seconds
    out = {}

    def run():
        try:
            out['x'] = quadprog.solve_qp(H, a, C, b, 0)[0]
        except BaseException as e:            # noqa: B036 - handed to the caller
            out['e'] = e

    stage('quadprog-solve', points=len(a), timeout_seconds=seconds)
    t = threading.Thread(target=run, name='quadprog', daemon=True)
    t.start()
    t.join(seconds)
    if t.is_alive():
        raise QPTimeout(f'the minimum-curvature QP ({len(a)} points) did not finish in {seconds:.0f} s')
    if 'e' in out:
        raise out['e']
    return out['x']


def calc_splines_sparse(path: np.ndarray, psi_s: float = None, psi_e: float = None,
                        use_dist_scaling: bool = True):
    """Sparse equivalent of trajectory_planning_helpers.calc_splines.calc_splines().

    Builds the 4*no_splines x 4*no_splines cubic spline linear system directly
    as a CSC sparse matrix (O(N) memory instead of O(N^2)) and solves it with
    sparse LU. Returns (coeffs_x, coeffs_y, A_csc, normvec_normalized).
    """
    closed = bool(np.all(np.isclose(path[0], path[-1])) and psi_s is None)
    if not closed and (psi_s is None or psi_e is None):
        raise RuntimeError("Headings must be provided for unclosed spline calculation!")

    no_splines = path.shape[0] - 1
    if use_dist_scaling:
        el_lengths = np.sqrt(np.sum(np.power(np.diff(path, axis=0), 2), axis=1))
        if closed:
            el_lengths = np.append(el_lengths, el_lengths[0])
        scaling = el_lengths[:-1] / el_lengths[1:]
    else:
        el_lengths = None
        scaling = np.ones(no_splines - 1)

    n = no_splines * 4
    rows = []
    cols = []
    vals = []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    b_x = np.zeros(n, dtype=np.float64)
    b_y = np.zeros(n, dtype=np.float64)

    for i in range(no_splines):
        j = i * 4
        # Row j: a_0i = p_i
        add(j, j, 1.0)
        # Row j+1: a_0i + a_1i + a_2i + a_3i = p_{i+1}
        add(j + 1, j, 1.0)
        add(j + 1, j + 1, 1.0)
        add(j + 1, j + 2, 1.0)
        add(j + 1, j + 3, 1.0)
        if i < no_splines - 1:
            s = float(scaling[i])
            # Row j+2: a_1i + 2 a_2i + 3 a_3i - s * a_1(i+1) = 0
            add(j + 2, j + 1, 1.0)
            add(j + 2, j + 2, 2.0)
            add(j + 2, j + 3, 3.0)
            add(j + 2, j + 5, -s)
            # Row j+3: 2 a_2i + 6 a_3i - 2 s^2 * a_2(i+1) = 0
            add(j + 3, j + 2, 2.0)
            add(j + 3, j + 3, 6.0)
            add(j + 3, j + 6, -2.0 * s * s)
        b_x[j] = path[i, 0]
        b_x[j + 1] = path[i + 1, 0]
        b_y[j] = path[i, 1]
        b_y[j + 1] = path[i + 1, 1]

    if not closed:
        add(n - 2, 1, 1.0)
        el_s = 1.0 if el_lengths is None else float(el_lengths[0])
        b_x[n - 2] = math.cos(psi_s + math.pi / 2) * el_s
        b_y[n - 2] = math.sin(psi_s + math.pi / 2) * el_s

        add(n - 1, n - 3, 1.0)
        add(n - 1, n - 2, 2.0)
        add(n - 1, n - 1, 3.0)
        el_e = 1.0 if el_lengths is None else float(el_lengths[-1])
        b_x[n - 1] = math.cos(psi_e + math.pi / 2) * el_e
        b_y[n - 1] = math.sin(psi_e + math.pi / 2) * el_e
    else:
        s = float(scaling[-1])
        add(n - 2, 1, s)
        add(n - 2, n - 3, -1.0)
        add(n - 2, n - 2, -2.0)
        add(n - 2, n - 1, -3.0)

        add(n - 1, 2, 2.0 * s * s)
        add(n - 1, n - 2, -2.0)
        add(n - 1, n - 1, -6.0)

    A = sparse.csc_matrix((vals, (rows, cols)), shape=(n, n), dtype=np.float64)
    lu = splu(A)
    x_les = lu.solve(b_x)
    y_les = lu.solve(b_y)
    coeffs_x = x_les.reshape((no_splines, 4))
    coeffs_y = y_les.reshape((no_splines, 4))
    normvec = np.stack((coeffs_y[:, 1], -coeffs_x[:, 1]), axis=1)
    norm_factors = 1.0 / np.sqrt(np.sum(np.power(normvec, 2), axis=1))
    normvec_normalized = norm_factors[:, None] * normvec
    return coeffs_x, coeffs_y, A, normvec_normalized


def _apply_ex_b(v, no_points, no_splines, closed):
    out = np.empty(no_points, dtype=np.float64)
    out[:no_splines] = v[1::4]
    if not closed:
        out[-1] = v[-3] + 2.0 * v[-2] + 3.0 * v[-1]
    return out


def _apply_ex_c(v, no_points, no_splines, closed):
    out = np.empty(no_points, dtype=np.float64)
    out[:no_splines] = 2.0 * v[2::4]
    if not closed:
        out[-1] = 2.0 * v[-2] + 6.0 * v[-1]
    return out


def _factor_spline_matrix(A):
    A_csc = A.tocsc() if sparse.issparse(A) else sparse.csc_matrix(A)
    return splu(A_csc)


def opt_min_curv(reftrack: np.ndarray, normvectors: np.ndarray, A, kappa_bound: float, w_veh: float,
                 closed: bool = True, psi_s: float = None, psi_e: float = None, fix_s: bool = False,
                 fix_e: bool = False, *, retry_kappa_bound: float | None = None) -> tuple:
    """opt_min_curv() of trajectory_planning_helpers: the lateral shift of
    every reference point (alpha) minimising the summed curvature inside the
    track's widths, curvature within kappa_bound. Returns (alpha, 0.0).

    Uses sparse LU factorization of A (O(N) memory, milliseconds) instead of
    a dense (4N x 4N) inverse, and 1D diagonal vectors instead of N x N
    diagonal matrices.
    """
    no_points = reftrack.shape[0]
    no_splines = no_points if closed else no_points - 1
    if no_points != normvectors.shape[0]:
        raise RuntimeError("Array size of reftrack should be the same as normvectors!")
    if (no_points * 4 != A.shape[0] and closed) or (no_splines * 4 != A.shape[0] and not closed) \
            or A.shape[0] != A.shape[1]:
        raise RuntimeError("Spline equation system matrix A has wrong dimensions!")

    dev_max_right = reftrack[:, 2] - w_veh / 2
    dev_max_left = reftrack[:, 3] - w_veh / 2
    if not closed and fix_s:
        dev_max_left = dev_max_left.copy()
        dev_max_right = dev_max_right.copy()
        dev_max_left[0] = 0.05
        dev_max_right[0] = 0.05
    if not closed and fix_e:
        dev_max_left = dev_max_left.copy()
        dev_max_right = dev_max_right.copy()
        dev_max_left[-1] = 0.05
        dev_max_right[-1] = 0.05
    if np.any(-dev_max_right > dev_max_left) or np.any(-dev_max_left > dev_max_right):
        raise RuntimeError("Problem not solvable, track might be too small to run with current safety distance!")

    # Fast path: pure-Rust O(N) banded Mehrotra IPM solver (no dense H/C or quadprog).
    # If the IPM reports infeasibility on kappa_bound, fall through to quadprog so
    # the active-set solver tries kappa_bound (and retry_kappa_bound) identically.
    try:
        import native_accel
        if native_accel.available():
            stage('rust-ipm-solve', points=no_points)
            try:
                res = native_accel.opt_min_curv(
                    reftrack[:, 0], reftrack[:, 1],
                    dev_max_right, dev_max_left,
                    normvectors[:, 0], normvectors[:, 1],
                    closed, kappa_bound, psi_s, psi_e,
                )
            except ValueError:
                res = None
            if res is not None:
                return res, 0.0
    except ImportError:
        pass

    n4 = no_splines * 4
    stage('invert-spline-matrix', rows=A.shape[0],
          matrix_bytes=int(A.data.nbytes) if sparse.issparse(A) else int(A.nbytes))
    lu = _factor_spline_matrix(A)
    stage('build-qp-matrices', points=no_points)

    q_x = np.zeros(n4, dtype=np.float64)
    q_y = np.zeros(n4, dtype=np.float64)
    q_x[0::4] = reftrack[:no_splines, 0]
    q_y[0::4] = reftrack[:no_splines, 1]
    if closed:
        q_x[1::4] = np.roll(reftrack[:, 0], -1)
        q_y[1::4] = np.roll(reftrack[:, 1], -1)
    else:
        q_x[1::4] = reftrack[1:, 0]
        q_y[1::4] = reftrack[1:, 1]
        q_x[-2] = math.cos(psi_s + math.pi / 2)
        q_y[-2] = math.sin(psi_s + math.pi / 2)
        q_x[-1] = math.cos(psi_e + math.pi / 2)
        q_y[-1] = math.sin(psi_e + math.pi / 2)

    ax = lu.solve(q_x)
    ay = lu.solve(q_y)
    xp = _apply_ex_b(ax, no_points, no_splines, closed)
    yp = _apply_ex_b(ay, no_points, no_splines, closed)
    tc_qx = _apply_ex_c(ax, no_points, no_splines, closed)
    tc_qy = _apply_ex_c(ay, no_points, no_splines, closed)

    # Solve A^T X = A_ex_c^T to obtain T_c = A_ex_c @ A^{-1} without inverting A.
    rhs_c = np.zeros((n4, no_points), dtype=np.float64)
    rhs_c[np.arange(no_splines) * 4 + 2, np.arange(no_splines)] = 2.0
    if not closed:
        rhs_c[-2, -1] = 2.0
        rhs_c[-1, -1] = 6.0
    T_c = lu.solve(rhs_c, trans='T').T
    del rhs_c, lu

    # Multiply T_c by sparse M_x and M_y directly (at most 2 nonzeros per column).
    col_sum = np.zeros((no_points, no_points), dtype=np.float64)
    if closed:
        col_sum[:, :] = T_c[:, 0::4]
        col_sum[:, 1:] += T_c[:, 1:-4:4]
        col_sum[:, 0] += T_c[:, -3]
    else:
        col_sum[:, :-1] = T_c[:, 0::4]
        col_sum[:, 1:] += T_c[:, 1::4]
    del T_c
    T_nx = col_sum * normvectors[:, 0][None, :]
    T_ny = col_sum * normvectors[:, 1][None, :]
    del col_sum

    xp_sq = xp * xp
    yp_sq = yp * yp
    xp_yp = -2.0 * xp * yp
    curv_den = np.power(xp_sq + yp_sq, 1.5)
    curv_part = np.divide(1.0, curv_den, out=np.zeros_like(curv_den), where=curv_den != 0)
    curv_part_sq = curv_part * curv_part
    pxx = curv_part_sq * yp_sq
    pyy = curv_part_sq * xp_sq
    pxy = curv_part_sq * xp_yp

    Pxx_Tnx = pxx[:, None] * T_nx
    Pxy_Tnx = pxy[:, None] * T_nx
    Pxy_Tny = pxy[:, None] * T_ny
    Pyy_Tny = pyy[:, None] * T_ny
    H = (T_nx.T @ Pxx_Tnx) + (T_ny.T @ Pxy_Tnx) + (T_ny.T @ Pyy_Tny)
    H = (H + H.T) * 0.5

    f = (2.0 * (tc_qx @ Pxx_Tnx)
         + (tc_qx @ Pxy_Tny) + (tc_qy @ Pxy_Tnx)
         + 2.0 * (tc_qy @ Pyy_Tny))

    qx_d = curv_part * yp
    qy_d = curv_part * xp
    E_kappa = qy_d[:, None] * T_ny - qx_d[:, None] * T_nx
    k_kappa_ref = qy_d * tc_qy - qx_d * tc_qx

    dev_max_right = reftrack[:, 2] - w_veh / 2
    dev_max_left = reftrack[:, 3] - w_veh / 2
    if not closed and fix_s:
        dev_max_left[0] = 0.05
        dev_max_right[0] = 0.05
    if not closed and fix_e:
        dev_max_left[-1] = 0.05
        dev_max_right[-1] = 0.05
    if np.any(-dev_max_right > dev_max_left) or np.any(-dev_max_left > dev_max_right):
        raise RuntimeError("Problem not solvable, track might be too small to run with current safety distance!")
    C = -np.vstack((np.eye(no_points), -np.eye(no_points), E_kappa, -E_kappa)).T
    a = -f
    widths = np.append(dev_max_right, dev_max_left)

    def solve(bound):
        con_ge = bound - k_kappa_ref
        con_le = bound + k_kappa_ref
        return solve_qp(H, a, C, -np.concatenate((widths, con_ge, con_le)))

    # Relaxing the bound changes only the right-hand sides. The Python
    # quadprog binding copies its inputs before passing them to the solver.
    try:
        alpha_mincurv = solve(kappa_bound)
    except ValueError:
        if retry_kappa_bound is None:
            raise
        alpha_mincurv = solve(retry_kappa_bound)
    return alpha_mincurv, 0.0
