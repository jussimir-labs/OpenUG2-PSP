"""Equivalence tests between beta/tools/native_accel.py (Rust) and Python fallbacks."""
import os
from pathlib import Path
import random
import struct
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import convert_audio as ca
import n2formats
import native_accel


@unittest.skipUnless(native_accel.available(), 'libnfsu2_accel not built')
class NativeAccelEquivalence(unittest.TestCase):
    def _with_accel(self, enabled, fn):
        prev_env = os.environ.get('NFSU2_NATIVE_ACCEL')
        os.environ['NFSU2_NATIVE_ACCEL'] = '1' if enabled else '0'
        native_accel._LIB = False
        try:
            return fn()
        finally:
            if prev_env is None:
                os.environ.pop('NFSU2_NATIVE_ACCEL', None)
            else:
                os.environ['NFSU2_NATIVE_ACCEL'] = prev_env
            native_accel._LIB = False

    def test_jdlz_equivalence(self):
        # 4 literals 'ABCD' then backref dist=4, count=8 -> 'ABCDABCDABCD'
        blob = bytearray(b'JDLZ\x02\x10\x00\x00')
        blob += struct.pack('<II', 12, 0)
        blob += bytes([0x10, 0x01]) + b'ABCD' + bytes([3, 5])
        rs = self._with_accel(True, lambda: n2formats.jdlz(bytes(blob), 12))
        py = self._with_accel(False, lambda: n2formats.jdlz(bytes(blob), 12))
        self.assertEqual(rs, b'ABCDABCDABCD')
        self.assertEqual(rs, py)

    def test_dxt_equivalence(self):
        rng = random.Random(7)
        for fmt, bpb in ((0x22, 8), (0x24, 16), (0x26, 16)):
            raw = bytes(rng.randint(0, 255) for _ in range(4 * 4 * bpb))
            rs = self._with_accel(True, lambda: n2formats.dxt(raw, 16, 16, fmt))
            py = self._with_accel(False, lambda: n2formats.dxt(raw, 16, 16, fmt))
            self.assertEqual(rs, py, f'DXT mismatch for format 0x{fmt:x}')

    def test_audio_codecs_equivalence(self):
        rng = random.Random(99)
        vag = b''.join(
            bytes([((rng.randint(0, 4) << 4) | rng.randint(0, 12)), 0]
                  + [rng.randint(0, 255) for _ in range(14)])
            for _ in range(80)
        )
        pcm_rs = self._with_accel(True, lambda: ca.decode_vag(vag, 2240))
        pcm_py = self._with_accel(False, lambda: ca.decode_vag(vag, 2240))
        self.assertEqual(pcm_rs, pcm_py)

        ima_rs = self._with_accel(True, lambda: ca.encode_ima(pcm_rs))
        ima_py = self._with_accel(False, lambda: ca.encode_ima(pcm_py))
        self.assertEqual(ima_rs, ima_py)

        xa_rs = self._with_accel(True, lambda: ca.encode_xa(pcm_rs))
        xa_py = self._with_accel(False, lambda: ca.encode_xa(pcm_py))
        self.assertEqual(xa_rs, xa_py)


if __name__ == '__main__':
    unittest.main()
