//! Native JDLZ and EA Huffman (HUFF) decompression matching beta/tools/n2formats.py.

pub fn jdlz(d: &[u8], expected: usize) -> Result<Vec<u8>, &'static str> {
    if d.len() < 16 || &d[..4] != b"JDLZ" {
        return Err("invalid JDLZ wrapper");
    }
    let hdr_expected = u32::from_le_bytes([d[8], d[9], d[10], d[11]]) as usize;
    if hdr_expected != expected {
        return Err("invalid JDLZ wrapper");
    }
    let mut out = Vec::with_capacity(expected);
    let mut p: usize = 16;
    let mut f1: u32 = 1;
    let mut f2: u32 = 1;
    while out.len() < expected {
        if f1 == 1 {
            if p >= d.len() {
                return Err("truncated JDLZ stream");
            }
            f1 = (d[p] as u32) | 256;
            p += 1;
        }
        if f2 == 1 {
            if p >= d.len() {
                return Err("truncated JDLZ stream");
            }
            f2 = (d[p] as u32) | 256;
            p += 1;
        }
        if (f1 & 1) != 0 {
            if p + 2 > d.len() {
                return Err("truncated JDLZ stream");
            }
            let a = d[p] as usize;
            let b = d[p + 1] as usize;
            p += 2;
            let (count, dist) = if (f2 & 1) != 0 {
                ((b | ((a & 240) << 4)) + 3, (a & 15) + 1)
            } else {
                ((a & 31) + 3, (b | ((a & 224) << 3)) + 17)
            };
            if dist > out.len() || out.len() + count > expected {
                return Err("invalid JDLZ backreference");
            }
            let start = out.len() - dist;
            if count <= dist {
                out.extend_from_within(start..start + count);
            } else {
                for _ in 0..count {
                    let v = out[out.len() - dist];
                    out.push(v);
                }
            }
            f2 >>= 1;
        } else {
            if p >= d.len() {
                return Err("truncated JDLZ stream");
            }
            out.push(d[p]);
            p += 1;
        }
        f1 >>= 1;
    }
    Ok(out)
}

struct BitReader<'a> {
    data: &'a [u8],
    pos: usize,
    nbits: usize,
}

impl<'a> BitReader<'a> {
    fn new(data: &'a [u8]) -> Self {
        Self {
            data,
            pos: 0,
            nbits: data.len() * 8,
        }
    }

    #[inline(always)]
    fn get(&mut self, n: usize) -> Result<u32, &'static str> {
        if self.pos + n > self.nbits {
            return Err("truncated Huffman stream");
        }
        if n == 0 {
            return Ok(0);
        }
        let mut v: u32 = 0;
        let mut rem = n;
        let mut pos = self.pos;
        while rem > 0 {
            let byte_idx = pos >> 3;
            let bit_off = pos & 7;
            let avail = 8 - bit_off;
            let take = rem.min(avail);
            let shift = avail - take;
            let mask = ((1u32 << take) - 1) as u8;
            let bits = (self.data[byte_idx] >> shift) & mask;
            v = (v << take) | (bits as u32);
            pos += take;
            rem -= take;
        }
        self.pos = pos;
        Ok(v)
    }

    #[inline(always)]
    fn peek_padded(&self, width: usize) -> usize {
        // Reads up to 16 bits starting at self.pos, zero-padded past the end of data.
        let byte_idx = self.pos >> 3;
        let bit_off = self.pos & 7;
        let b0 = self.data.get(byte_idx).copied().unwrap_or(0) as u32;
        let b1 = self.data.get(byte_idx + 1).copied().unwrap_or(0) as u32;
        let b2 = self.data.get(byte_idx + 2).copied().unwrap_or(0) as u32;
        let word = (b0 << 16) | (b1 << 8) | b2;
        ((word >> (24 - bit_off - width)) & ((1u32 << width) - 1)) as usize
    }

    #[inline(always)]
    fn var(&mut self) -> Result<usize, &'static str> {
        let mut n: usize = 2;
        while self.get(1)? == 0 {
            n += 1;
            if n > 24 {
                return Err("invalid Huffman integer");
            }
        }
        let extra = self.get(n)? as usize;
        Ok(extra + (1usize << n) - 4)
    }
}

pub fn huff(d: &[u8], expected: usize) -> Result<Vec<u8>, &'static str> {
    if d.len() < 16 || &d[..4] != b"HUFF" {
        return Err("invalid HUFF wrapper");
    }
    let hdr_expected = u32::from_le_bytes([d[8], d[9], d[10], d[11]]) as usize;
    if hdr_expected != expected {
        return Err("invalid HUFF wrapper");
    }
    let mut s = BitReader::new(&d[16..]);
    let method = s.get(16)?;
    if (method & 0xf0ff) != 0x30fb {
        return Err("unsupported Huffman method");
    }
    if (method & 256) != 0 {
        let _ = s.get(24)?;
    }
    if (s.get(24)? as usize) != expected {
        return Err("Huffman size mismatch");
    }
    let esc = s.get(8)? as u8;
    let mut counts = [0usize; 17];
    let mut code: usize = 0;
    let mut width: usize = 0;
    while width < 16 && (code << (16 - width)) < 65536 {
        width += 1;
        counts[width] = s.var()?;
        code = code * 2 + counts[width];
    }
    let total: usize = counts[1..=width].iter().sum();
    if total == 0 || total > 256 || code != (1usize << width) {
        return Err("invalid Huffman tree");
    }

    let mut values = Vec::with_capacity(total);
    let mut defined = [false; 256];
    let mut defined_count: usize = 0;
    let mut dat: usize = 255;
    for _ in 0..total {
        let mut n = s.var()? + 1;
        if n > 256 - defined_count {
            return Err("invalid Huffman symbols");
        }
        while n > 0 {
            dat = (dat + 1) & 255;
            if !defined[dat] {
                n -= 1;
            }
        }
        defined[dat] = true;
        defined_count += 1;
        values.push(dat as u8);
    }

    // Canonical prefix table: (symbol, bit_length). bit_length == 0 means invalid.
    let table_len = 1usize << width;
    let mut table = vec![(0u8, 0u8); table_len];
    let mut c: usize = 0;
    let mut idx: usize = 0;
    for w in 1..=width {
        let fill = 1usize << (width - w);
        for k in 0..counts[w] {
            let lo = (c + k) << (width - w);
            let sym = values[idx + k];
            for slot in &mut table[lo..lo + fill] {
                *slot = (sym, w as u8);
            }
        }
        c = (c + counts[w]) << 1;
        idx += counts[w];
    }

    let mut out = Vec::with_capacity(expected);
    while out.len() < expected {
        let prefix = s.peek_padded(width);
        let (sym, w) = table[prefix];
        if w == 0 {
            return Err("invalid Huffman code");
        }
        let w = w as usize;
        if s.pos + w > s.nbits {
            return Err("truncated Huffman stream");
        }
        s.pos += w;
        if sym != esc {
            out.push(sym);
        } else {
            let n = s.var()?;
            if n == 0 {
                if s.get(1)? != 0 {
                    break;
                }
                out.push(s.get(8)? as u8);
            } else {
                let last = *out.last().ok_or("invalid Huffman repeat")?;
                if out.len() + n > expected {
                    return Err("invalid Huffman repeat");
                }
                out.resize(out.len() + n, last);
            }
        }
    }

    if out.len() != expected {
        return Err("Huffman output size mismatch");
    }

    let m = method & 0xfeff;
    if m == 0x32fb || m == 0x34fb {
        let mut x: u8 = 0;
        let mut y: u8 = 0;
        let use_y = m == 0x34fb;
        for b in &mut out {
            x = x.wrapping_add(*b);
            y = y.wrapping_add(x);
            *b = if use_y { y } else { x };
        }
    }

    Ok(out)
}
