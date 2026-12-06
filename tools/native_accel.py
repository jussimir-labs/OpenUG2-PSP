"""Optional C-ABI Rust accelerator (beta/native/src/accel/) loaded via ctypes.

Provides drop-in native implementations of the generator's tightest CPU loops:
JDLZ/HUFF decompression, DXT1/3/5 decoding, greedy triangle stripping, and
VAG/IMA/EA-XA audio codecs. When the shared library is not built or disabled
(NFSU2_NATIVE_ACCEL=0), every helper returns None so callers transparently fall
back to their pure-Python / NumPy code paths.
"""
import array
import ctypes
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

_LIB = False  # False = uninitialized, None = unavailable, CDLL = loaded


def _lib_filename():
    if sys.platform == 'darwin':
        return 'libnfsu2_accel.dylib'
    if sys.platform == 'win32':
        return 'nfsu2_accel.dll'
    return 'libnfsu2_accel.so'


def _candidate_paths():
    name = _lib_filename()
    dirs = []
    env_dir = os.environ.get('NFSU2_NATIVE_DIR')
    if env_dir:
        dirs.append(Path(env_dir))
    bundle_root = os.environ.get('NFSU2_BUNDLE_ROOT')
    if bundle_root:
        dirs.append(Path(bundle_root) / 'runtime' / 'bin')
    dirs.extend([
        ROOT / '.tools' / 'bin',
        ROOT / 'native' / 'target' / 'release',
        ROOT / 'native' / 'target' / 'debug',
    ])
    return [d / name for d in dirs]


def _load():
    global _LIB
    if _LIB is not False:
        return _LIB
    if os.environ.get('NFSU2_NATIVE_ACCEL', '1') in ('0', 'false', 'False', 'no'):
        _LIB = None
        return None
    for path in _candidate_paths():
        if not path.is_file():
            continue
        try:
            lib = ctypes.CDLL(str(path))
            lib.nfsu2_accel_version.restype = ctypes.c_uint32
            if lib.nfsu2_accel_version() != 1:
                continue
            lib.nfsu2_jdlz.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]
            lib.nfsu2_jdlz.restype = ctypes.c_ssize_t
            lib.nfsu2_huff.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]
            lib.nfsu2_huff.restype = ctypes.c_ssize_t
            lib.nfsu2_dxt_decode.argtypes = [
                ctypes.c_char_p, ctypes.c_size_t,
                ctypes.c_size_t, ctypes.c_size_t, ctypes.c_uint32,
                ctypes.c_void_p, ctypes.c_size_t,
            ]
            lib.nfsu2_dxt_decode.restype = ctypes.c_ssize_t
            lib.nfsu2_stripify.argtypes = [
                ctypes.c_void_p, ctypes.c_size_t,
                ctypes.c_void_p, ctypes.c_size_t,
            ]
            lib.nfsu2_stripify.restype = ctypes.c_ssize_t
            lib.nfsu2_mark_sheets.argtypes = [
                ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t,
                ctypes.c_void_p,
            ]
            lib.nfsu2_mark_sheets.restype = ctypes.c_ssize_t
            lib.nfsu2_quantize.argtypes = [
                ctypes.c_char_p, ctypes.c_size_t,
                ctypes.c_void_p, ctypes.c_void_p,
            ]
            lib.nfsu2_quantize.restype = ctypes.c_ssize_t
            lib.nfsu2_opt_min_curv.argtypes = [
                ctypes.c_void_p, ctypes.c_void_p,
                ctypes.c_void_p, ctypes.c_void_p,
                ctypes.c_void_p, ctypes.c_void_p,
                ctypes.c_size_t, ctypes.c_uint32,
                ctypes.c_double, ctypes.c_double, ctypes.c_double,
                ctypes.c_void_p,
            ]
            lib.nfsu2_opt_min_curv.restype = ctypes.c_ssize_t
            lib.nfsu2_decode_vag.argtypes = [
                ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t,
                ctypes.c_void_p, ctypes.c_size_t,
            ]
            lib.nfsu2_decode_vag.restype = ctypes.c_ssize_t
            lib.nfsu2_encode_ima.argtypes = [
                ctypes.c_void_p, ctypes.c_size_t,
                ctypes.c_void_p, ctypes.c_size_t,
            ]
            lib.nfsu2_encode_ima.restype = ctypes.c_ssize_t
            lib.nfsu2_encode_xa.argtypes = [
                ctypes.c_void_p, ctypes.c_size_t,
                ctypes.c_void_p, ctypes.c_size_t,
            ]
            lib.nfsu2_encode_xa.restype = ctypes.c_ssize_t
            lib.nfsu2_vinyl_prepare.argtypes = [
                ctypes.c_char_p, ctypes.c_size_t,
                ctypes.c_char_p, ctypes.c_size_t,
                ctypes.c_char_p, ctypes.c_size_t,
                ctypes.c_char_p, ctypes.c_size_t,
                ctypes.c_size_t, ctypes.c_size_t, ctypes.c_uint32,
                ctypes.c_void_p, ctypes.c_size_t,
            ]
            lib.nfsu2_vinyl_prepare.restype = ctypes.c_ssize_t
            _LIB = lib
            return lib
        except OSError:
            continue
    _LIB = None
    return None


def available():
    return _load() is not None


def jdlz(data, expected):
    lib = _load()
    if lib is None:
        return None
    buf = bytes(data) if not isinstance(data, bytes) else data
    out = ctypes.create_string_buffer(expected)
    rc = lib.nfsu2_jdlz(buf, len(buf), out, expected)
    if rc < 0:
        raise ValueError('invalid JDLZ stream')
    return out.raw[:rc]


def huff(data, expected):
    lib = _load()
    if lib is None:
        return None
    buf = bytes(data) if not isinstance(data, bytes) else data
    out = ctypes.create_string_buffer(expected)
    rc = lib.nfsu2_huff(buf, len(buf), out, expected)
    if rc < 0:
        raise ValueError('invalid HUFF stream')
    return out.raw[:rc]


def dxt_decode(raw, w, h, fmt):
    lib = _load()
    if lib is None:
        return None
    buf = bytes(raw) if not isinstance(raw, bytes) else raw
    need = w * h * 4
    out = ctypes.create_string_buffer(need)
    rc = lib.nfsu2_dxt_decode(buf, len(buf), w, h, fmt, out, need)
    if rc < 0:
        raise ValueError(f'unsupported/truncated Xbox texture: {fmt:x}')
    return bytearray(out.raw[:rc])


def stripify(tris):
    lib = _load()
    if lib is None or not tris:
        return None
    ntris = len(tris)
    flat = array.array('I')
    flat.fromlist([v for tri in tris for v in tri])
    in_addr, _ = flat.buffer_info()
    # Worst case: every triangle is a separate 3-vertex piece + 1 separator = 4 * ntris.
    cap = ntris * 4 + 4
    out = array.array('I', [0]) * cap
    out_addr, _ = out.buffer_info()
    rc = lib.nfsu2_stripify(in_addr, ntris, out_addr, cap)
    if rc < 0:
        return None
    if rc == 0:
        return []
    raw = out[:rc].tolist()
    pieces = []
    cur = []
    for v in raw:
        if v == 0xFFFFFFFF:
            pieces.append(cur)
            cur = []
        else:
            cur.append(v)
    if cur:
        pieces.append(cur)
    return pieces


def mark_sheets(P_idx, N_idx, cut_idx, samples):
    lib = _load()
    if lib is None:
        return None
    import numpy as np
    P_c = np.ascontiguousarray(P_idx, dtype=np.float64)
    N_c = np.ascontiguousarray(N_idx, dtype=np.float64)
    C_c = np.ascontiguousarray(cut_idx, dtype=np.uint8)
    S_c = np.ascontiguousarray(samples, dtype=np.float64)
    n_tris = len(C_c)
    out = np.empty(n_tris, dtype=np.uint8)
    rc = lib.nfsu2_mark_sheets(
        P_c.ctypes.data, N_c.ctypes.data, C_c.ctypes.data,
        n_tris, S_c.ctypes.data, len(S_c),
        out.ctypes.data,
    )
    if rc < 0:
        return None
    return out


def quantize(rgba):
    lib = _load()
    if lib is None:
        return None
    buf = bytes(rgba) if not isinstance(rgba, bytes) else rgba
    npix = len(buf) // 4
    pal = ctypes.create_string_buffer(1024)
    idx = ctypes.create_string_buffer(npix)
    rc = lib.nfsu2_quantize(buf, len(buf), pal, idx)
    if rc < 0:
        return None
    return pal.raw, idx.raw[:rc]


def opt_min_curv(px, py, wr, wl, nx, ny, closed, kappa_bound, psi_s=0.0, psi_e=0.0):
    """Run Rust banded Mehrotra IPM QP solver.
    Returns np.ndarray on success, raises ValueError on infeasibility, or
    returns None if the native library is unavailable or fails numerically.
    """
    lib = _load()
    if lib is None:
        return None
    import numpy as np
    px_c = np.ascontiguousarray(px, dtype=np.float64)
    py_c = np.ascontiguousarray(py, dtype=np.float64)
    wr_c = np.ascontiguousarray(wr, dtype=np.float64)
    wl_c = np.ascontiguousarray(wl, dtype=np.float64)
    nx_c = np.ascontiguousarray(nx, dtype=np.float64)
    ny_c = np.ascontiguousarray(ny, dtype=np.float64)
    n = len(px_c)
    out = np.empty(n, dtype=np.float64)
    rc = lib.nfsu2_opt_min_curv(
        px_c.ctypes.data, py_c.ctypes.data,
        wr_c.ctypes.data, wl_c.ctypes.data,
        nx_c.ctypes.data, ny_c.ctypes.data,
        n, 1 if closed else 0,
        float(kappa_bound),
        0.0 if psi_s is None else float(psi_s),
        0.0 if psi_e is None else float(psi_e),
        out.ctypes.data,
    )
    if rc == -3:
        raise ValueError('infeasible constraint')
    if rc < 0:
        return None
    return out


def decode_vag(data, nsamples):
    lib = _load()
    if lib is None:
        return None
    if nsamples <= 0:
        return []
    buf = bytes(data) if not isinstance(data, bytes) else data
    out = array.array('h', [0]) * nsamples
    out_addr, _ = out.buffer_info()
    rc = lib.nfsu2_decode_vag(buf, len(buf), nsamples, out_addr, nsamples)
    if rc < 0:
        return None
    return out[:rc].tolist()


def encode_ima(pcm):
    lib = _load()
    if lib is None:
        return None
    if not pcm:
        return b''
    arr = array.array('h', pcm)
    in_addr, n = arr.buffer_info()
    cap = ((n + 63) // 64) * 36
    out = ctypes.create_string_buffer(cap)
    rc = lib.nfsu2_encode_ima(in_addr, n, out, cap)
    if rc < 0:
        return None
    return out.raw[:rc]


def encode_xa(pcm):
    lib = _load()
    if lib is None:
        return None
    if not pcm:
        return b''
    arr = array.array('h', pcm)
    in_addr, n = arr.buffer_info()
    cap = ((n + 27) // 28) * 15
    out = ctypes.create_string_buffer(cap)
    rc = lib.nfsu2_encode_xa(in_addr, n, out, cap)
    if rc < 0:
        return None
    return out.raw[:rc]


def vinyl_prepare(design_tex, mask_tex, colours):
    lib = _load()
    if lib is None or design_tex.w != 512 or design_tex.h != 512:
        return None
    dpx = bytes(design_tex.pixels) if not isinstance(design_tex.pixels, bytes) else design_tex.pixels
    dpal = bytes(design_tex.palette[:1024]).ljust(1024, b'\0') if design_tex.palette is not None else None
    mpx = bytes(mask_tex.pixels) if not isinstance(mask_tex.pixels, bytes) else mask_tex.pixels
    mpal = bytes(mask_tex.palette[:1024]).ljust(1024, b'\0') if mask_tex.palette is not None else None
    need = 256 * 256 * 4
    out = ctypes.create_string_buffer(need)
    rc = lib.nfsu2_vinyl_prepare(
        dpx, len(dpx),
        dpal, len(dpal) if dpal is not None else 0,
        mpx, len(mpx),
        mpal, len(mpal) if mpal is not None else 0,
        design_tex.w, design_tex.h, int(colours),
        out, need,
    )
    if rc < 0:
        return None
    return out.raw[:rc]
