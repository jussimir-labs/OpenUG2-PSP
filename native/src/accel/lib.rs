//! C-ABI native accelerator library for the NFSU2 PSP generator.
//!
//! Pure Rust stdlib implementation (zero external dynamic dependencies).
//! Loaded optionally by beta/tools/native_accel.py via ctypes; if absent,
//! Python falls back transparently to its pure-Python/NumPy implementations.

mod audio;
mod city;
mod decompress;
mod qp;
mod texture;
mod tristrip;

use std::slice;

/// Return value convention:
///  >= 0 : bytes (or items) written into out_ptr
///  -1   : invalid arguments or malformed input
///  -2   : output buffer too small
#[no_mangle]
pub extern "C" fn nfsu2_accel_version() -> u32 {
    1
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_jdlz(
    in_ptr: *const u8,
    in_len: usize,
    out_ptr: *mut u8,
    expected: usize,
) -> isize {
    if in_ptr.is_null() || (expected > 0 && out_ptr.is_null()) {
        return -1;
    }
    let input = slice::from_raw_parts(in_ptr, in_len);
    match decompress::jdlz(input, expected) {
        Ok(res) => {
            if res.len() != expected {
                return -1;
            }
            if expected > 0 {
                let out = slice::from_raw_parts_mut(out_ptr, expected);
                out.copy_from_slice(&res);
            }
            expected as isize
        }
        Err(_) => -1,
    }
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_huff(
    in_ptr: *const u8,
    in_len: usize,
    out_ptr: *mut u8,
    expected: usize,
) -> isize {
    if in_ptr.is_null() || (expected > 0 && out_ptr.is_null()) {
        return -1;
    }
    let input = slice::from_raw_parts(in_ptr, in_len);
    match decompress::huff(input, expected) {
        Ok(res) => {
            if res.len() != expected {
                return -1;
            }
            if expected > 0 {
                let out = slice::from_raw_parts_mut(out_ptr, expected);
                out.copy_from_slice(&res);
            }
            expected as isize
        }
        Err(_) => -1,
    }
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_dxt_decode(
    in_ptr: *const u8,
    in_len: usize,
    w: usize,
    h: usize,
    fmt: u32,
    out_ptr: *mut u8,
    out_cap: usize,
) -> isize {
    if in_ptr.is_null() || out_ptr.is_null() {
        return -1;
    }
    let need = match w.checked_mul(h).and_then(|n| n.checked_mul(4)) {
        Some(n) => n,
        None => return -1,
    };
    if out_cap < need {
        return -2;
    }
    let input = slice::from_raw_parts(in_ptr, in_len);
    match texture::dxt_decode(input, w, h, fmt) {
        Ok(res) => {
            let out = slice::from_raw_parts_mut(out_ptr, need);
            out.copy_from_slice(&res);
            need as isize
        }
        Err(_) => -1,
    }
}

/// Full stripify matching beta/tools/tristrip.py:stripify().
/// Writes pieces separated by u32::MAX into out_ptr (no trailing sentinel).
#[no_mangle]
pub unsafe extern "C" fn nfsu2_stripify(
    tris_ptr: *const u32,
    ntris: usize,
    out_ptr: *mut u32,
    out_cap: usize,
) -> isize {
    if ntris == 0 {
        return 0;
    }
    if tris_ptr.is_null() || out_ptr.is_null() {
        return -1;
    }
    let raw = slice::from_raw_parts(tris_ptr, ntris * 3);
    let mut tris = Vec::with_capacity(ntris);
    for chunk in raw.chunks_exact(3) {
        tris.push((chunk[0], chunk[1], chunk[2]));
    }
    let pieces = tristrip::stripify(&tris);
    let total_len: usize = pieces.iter().map(|p| p.len()).sum::<usize>()
        + pieces.len().saturating_sub(1);
    if total_len > out_cap {
        return -2;
    }
    let out = slice::from_raw_parts_mut(out_ptr, total_len);
    let mut pos = 0usize;
    for (pi, p) in pieces.iter().enumerate() {
        if pi > 0 {
            out[pos] = u32::MAX;
            pos += 1;
        }
        out[pos..pos + p.len()].copy_from_slice(p);
        pos += p.len();
    }
    total_len as isize
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_mark_sheets(
    p_ptr: *const f64,
    n_ptr: *const f64,
    cut_ptr: *const u8,
    n_tris: usize,
    samples_ptr: *const f64,
    n_samples: usize,
    out_ptr: *mut u8,
) -> isize {
    if n_tris == 0 {
        return 0;
    }
    if p_ptr.is_null() || n_ptr.is_null() || cut_ptr.is_null() || samples_ptr.is_null() || out_ptr.is_null() {
        return -1;
    }
    let p = slice::from_raw_parts(p_ptr, n_tris * 9);
    let n = slice::from_raw_parts(n_ptr, n_tris * 3);
    let cut = slice::from_raw_parts(cut_ptr, n_tris);
    let samples = slice::from_raw_parts(samples_ptr, n_samples * 3);
    let out = slice::from_raw_parts_mut(out_ptr, n_tris);
    match city::mark_sheets(p, n, cut, samples, out) {
        Ok(()) => n_tris as isize,
        Err(_) => -1,
    }
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_quantize(
    rgba_ptr: *const u8,
    rgba_len: usize,
    out_pal: *mut u8,
    out_idx: *mut u8,
) -> isize {
    if rgba_ptr.is_null() || out_pal.is_null() || out_idx.is_null() || rgba_len % 4 != 0 {
        return -1;
    }
    let npix = rgba_len / 4;
    let rgba = slice::from_raw_parts(rgba_ptr, rgba_len);
    let pal = slice::from_raw_parts_mut(out_pal, 1024);
    let idx = slice::from_raw_parts_mut(out_idx, npix);
    match texture::quantize(rgba, pal, idx) {
        Ok(()) => npix as isize,
        Err(_) => -1,
    }
}

/// Pure-Rust banded Mehrotra IPM minimum-curvature QP solver.
/// Return codes: >=0 = n points written, -1 = invalid/failed, -3 = infeasible.
#[no_mangle]
pub unsafe extern "C" fn nfsu2_opt_min_curv(
    px: *const f64,
    py: *const f64,
    wr: *const f64,
    wl: *const f64,
    nx: *const f64,
    ny: *const f64,
    n: usize,
    closed: u32,
    kappa_bound: f64,
    psi_s: f64,
    psi_e: f64,
    out_alpha: *mut f64,
) -> isize {
    if n < 3
        || px.is_null()
        || py.is_null()
        || wr.is_null()
        || wl.is_null()
        || nx.is_null()
        || ny.is_null()
        || out_alpha.is_null()
    {
        return -1;
    }
    let res = qp::opt_min_curv_ipm(
        slice::from_raw_parts(px, n),
        slice::from_raw_parts(py, n),
        slice::from_raw_parts(wr, n),
        slice::from_raw_parts(wl, n),
        slice::from_raw_parts(nx, n),
        slice::from_raw_parts(ny, n),
        closed != 0,
        kappa_bound,
        psi_s,
        psi_e,
    );
    match res {
        Ok(alpha) => {
            let out = slice::from_raw_parts_mut(out_alpha, n);
            out.copy_from_slice(&alpha);
            n as isize
        }
        Err("infeasible") => -3,
        Err(_) => -1,
    }
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_decode_vag(
    in_ptr: *const u8,
    in_len: usize,
    nsamples: usize,
    out_ptr: *mut i16,
    out_cap: usize,
) -> isize {
    if nsamples == 0 {
        return 0;
    }
    if in_ptr.is_null() || out_ptr.is_null() {
        return -1;
    }
    let input = slice::from_raw_parts(in_ptr, in_len);
    let pcm = audio::decode_vag(input, nsamples);
    if pcm.len() > out_cap {
        return -2;
    }
    let out = slice::from_raw_parts_mut(out_ptr, pcm.len());
    out.copy_from_slice(&pcm);
    pcm.len() as isize
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_encode_ima(
    pcm_ptr: *const i16,
    nsamples: usize,
    out_ptr: *mut u8,
    out_cap: usize,
) -> isize {
    if nsamples == 0 {
        return 0;
    }
    if pcm_ptr.is_null() || out_ptr.is_null() {
        return -1;
    }
    let pcm = slice::from_raw_parts(pcm_ptr, nsamples);
    let encoded = audio::encode_ima(pcm);
    if encoded.len() > out_cap {
        return -2;
    }
    let out = slice::from_raw_parts_mut(out_ptr, encoded.len());
    out.copy_from_slice(&encoded);
    encoded.len() as isize
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_encode_xa(
    pcm_ptr: *const i16,
    nsamples: usize,
    out_ptr: *mut u8,
    out_cap: usize,
) -> isize {
    if nsamples == 0 {
        return 0;
    }
    if pcm_ptr.is_null() || out_ptr.is_null() {
        return -1;
    }
    let pcm = slice::from_raw_parts(pcm_ptr, nsamples);
    let encoded = audio::encode_xa(pcm);
    if encoded.len() > out_cap {
        return -2;
    }
    let out = slice::from_raw_parts_mut(out_ptr, encoded.len());
    out.copy_from_slice(&encoded);
    encoded.len() as isize
}

#[no_mangle]
pub unsafe extern "C" fn nfsu2_vinyl_prepare(
    design_px: *const u8,
    design_px_len: usize,
    design_pal: *const u8,
    design_pal_len: usize,
    mask_px: *const u8,
    mask_px_len: usize,
    mask_pal: *const u8,
    mask_pal_len: usize,
    w: usize,
    h: usize,
    colours: u32,
    out_ptr: *mut u8,
    out_cap: usize,
) -> isize {
    if design_px.is_null() || mask_px.is_null() || out_ptr.is_null() {
        return -1;
    }
    let dpx = slice::from_raw_parts(design_px, design_px_len);
    let dpal = if !design_pal.is_null() && design_pal_len >= 1024 {
        Some(slice::from_raw_parts(design_pal, design_pal_len))
    } else {
        None
    };
    let mpx = slice::from_raw_parts(mask_px, mask_px_len);
    let mpal = if !mask_pal.is_null() && mask_pal_len >= 1024 {
        Some(slice::from_raw_parts(mask_pal, mask_pal_len))
    } else {
        None
    };
    let need = (w / 2) * (h / 2) * 4;
    if out_cap < need {
        return -2;
    }
    let out = slice::from_raw_parts_mut(out_ptr, need);
    match texture::vinyl_prepare(dpx, dpal, mpx, mpal, w, h, colours, out) {
        Ok(()) => need as isize,
        Err(_) => -1,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn stripify_quad_and_disconnected() {
        let tris = vec![(0, 1, 2), (2, 1, 3), (4, 5, 6)];
        let pieces = tristrip::stripify(&tris);
        assert_eq!(pieces.len(), 2);
        assert_eq!(pieces[0].len(), 4);
        assert_eq!(pieces[1].len(), 3);
    }

    #[test]
    fn jdlz_literals_and_backref() {
        // 4 literals 'A','B','C','D' then backref dist=4, count=4 -> 'ABCDABCD'
        let mut blob = Vec::new();
        blob.extend_from_slice(b"JDLZ\x02\x10\x00\x00");
        blob.extend_from_slice(&8u32.to_le_bytes());
        blob.extend_from_slice(&0u32.to_le_bytes());
        // f1 = 0b0001_0000 (4 literals then 1 backref), f2 = 0b0000_0001 (short dist)
        blob.push(0x10);
        blob.push(0x01);
        blob.extend_from_slice(b"ABCD");
        // a: low 4 bits = dist-1 = 3, high 4 bits = (count-3)>>8 = 0; b = (count-3)&255 = 1
        blob.push(3);
        blob.push(1);
        let out = decompress::jdlz(&blob, 8).unwrap();
        assert_eq!(&out, b"ABCDABCD");
    }

    #[test]
    fn vag_and_ima_roundtrip_smoke() {
        let mut vag = vec![0u8; 32];
        vag[0] = 0x10;
        vag[2] = 0x12;
        let pcm = audio::decode_vag(&vag, 56);
        assert_eq!(pcm.len(), 56);
        let ima = audio::encode_ima(&pcm);
        assert_eq!(ima.len(), 36);
        let xa = audio::encode_xa(&pcm);
        assert_eq!(xa.len(), 30);
    }
}
