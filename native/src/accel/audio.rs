//! Native VAG decode, IMA ADPCM encode, and EA-XA v2 encode matching beta/tools/convert_audio.py.

const VAG_COEF: [(i32, i32); 5] = [(0, 0), (60, 0), (115, -52), (98, -55), (122, -60)];

const IMA_STEP: [i32; 89] = [
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66,
    73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449,
    494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272,
    2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493,
    10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767,
];

const IMA_INDEX: [i32; 16] = [-1, -1, -1, -1, 2, 4, 6, 8, -1, -1, -1, -1, 2, 4, 6, 8];

const XA_COEF: [(i32, i32); 4] = [(0, 0), (240, 0), (460, -208), (392, -220)];

pub fn decode_vag(data: &[u8], nsamples: usize) -> Vec<i16> {
    let mut out = Vec::with_capacity(nsamples);
    let mut h1: i32 = 0;
    let mut h2: i32 = 0;
    let mut at = 0usize;
    while at + 16 <= data.len() {
        let hdr = data[at];
        let (f0, f1) = VAG_COEF[((hdr >> 4) as usize).min(4)];
        let shift = (hdr & 15) as u32;
        for &b in &data[at + 2..at + 16] {
            for nib in [(b & 15) as i32, (b >> 4) as i32] {
                let raw = (nib << 12) - if (nib & 8) != 0 { 0x10000 } else { 0 };
                let v = (raw >> shift) + ((h1 * f0 + h2 * f1 + 32) >> 6);
                let v = v.clamp(-32768, 32767);
                h2 = h1;
                h1 = v;
                out.push(v as i16);
            }
        }
        if out.len() >= nsamples {
            break;
        }
        at += 16;
    }
    out.truncate(nsamples);
    out
}

pub fn encode_ima(pcm: &[i16]) -> Vec<u8> {
    if pcm.is_empty() {
        return Vec::new();
    }
    let blocks = (pcm.len() + 63) / 64;
    let mut out = Vec::with_capacity(blocks * 36);
    let mut pred: i32 = pcm[0] as i32;
    let mut idx: i32 = 0;
    let last = *pcm.last().unwrap() as i32;
    for at in (0..pcm.len()).step_by(64) {
        out.extend_from_slice(&(pred as i16).to_le_bytes());
        out.push(idx as u8);
        out.push(0);
        let mut nibs = [0u8; 64];
        for i in 0..64 {
            let x = if at + i < pcm.len() {
                pcm[at + i] as i32
            } else {
                last
            };
            let step = IMA_STEP[idx as usize];
            let mut d = x - pred;
            let mut nib: u8 = 0;
            if d < 0 {
                nib = 8;
                d = -d;
            }
            let mut diff = step >> 3;
            if d >= step {
                nib |= 4;
                d -= step;
                diff += step;
            }
            if d >= (step >> 1) {
                nib |= 2;
                d -= step >> 1;
                diff += step >> 1;
            }
            if d >= (step >> 2) {
                nib |= 1;
                diff += step >> 2;
            }
            pred = if (nib & 8) != 0 {
                pred - diff
            } else {
                pred + diff
            }
            .clamp(-32768, 32767);
            idx = (idx + IMA_INDEX[nib as usize]).clamp(0, 88);
            nibs[i] = nib;
        }
        for k in (0..64).step_by(2) {
            out.push(nibs[k] | (nibs[k + 1] << 4));
        }
    }
    out
}

pub fn encode_xa(pcm: &[i16]) -> Vec<u8> {
    if pcm.is_empty() {
        return Vec::new();
    }
    let frames = (pcm.len() + 27) / 28;
    let mut out = Vec::with_capacity(frames * 15);
    let mut p1: i32 = 0;
    let mut p2: i32 = 0;
    for at in (0..pcm.len()).step_by(28) {
        let mut x = [0i32; 28];
        for i in 0..28 {
            if at + i < pcm.len() {
                x[i] = pcm[at + i] as i32;
            }
        }
        let mut best_err: i64 = i64::MAX;
        let mut best_hdr: u8 = 0;
        let mut best_nibs = [0i32; 28];
        let mut best_p1: i32 = p1;
        let mut best_p2: i32 = p2;

        for (ci, &(c0, c1)) in XA_COEF.iter().enumerate() {
            let mut q1 = p1;
            let mut q2 = p2;
            let mut peak: i32 = 0;
            for &v in &x {
                let r = (v * 256 - q1 * c0 - q2 * c1).abs();
                if r > peak {
                    peak = r;
                }
                q2 = q1;
                q1 = v;
            }
            let mut shift: i32 = 8;
            while shift < 20 && (peak >> shift) > 7 {
                shift += 1;
            }
            let sh_lo = (shift - 1).max(8);
            let candidates = if sh_lo == shift { [shift, -1] } else { [sh_lo, shift] };
            for &sh in &candidates {
                if sh < 0 {
                    continue;
                }
                let mut r1 = p1;
                let mut r2 = p2;
                let mut err: i64 = 0;
                let mut nibs = [0i32; 28];
                let denom = (1i64 << sh) as f64;
                for (i, &v) in x.iter().enumerate() {
                    let pred = r1 * c0 + r2 * c1 + 0x80;
                    let n = ((((v * 256 - pred) as f64) / denom).round_ties_even() as i32)
                        .clamp(-8, 7);
                    let y = (((n << sh) + pred) >> 8).clamp(-32768, 32767);
                    let diff = (y - v) as i64;
                    err += diff * diff;
                    nibs[i] = n & 15;
                    r2 = r1;
                    r1 = y;
                }
                if err < best_err {
                    best_err = err;
                    best_hdr = ((ci as u8) << 4) | ((20 - sh) as u8);
                    best_nibs = nibs;
                    best_p1 = r1;
                    best_p2 = r2;
                }
            }
        }

        out.push(best_hdr);
        for k in (0..28).step_by(2) {
            out.push(((best_nibs[k] << 4) | best_nibs[k + 1]) as u8);
        }
        p1 = best_p1;
        p2 = best_p2;
    }
    out
}
