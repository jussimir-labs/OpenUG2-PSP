"""The Xbox disc (XDVDFS), the source the converters were written for.

The whole disc is extracted as it is into game/xbox (the converters read
game/xbox/NFSUNDER and game/xbox/default.xbe) and each file is checked
against xbox-files.json, the sizes and SHA-256 of the NTSC-U disc. An
image of another layout (a full Redump dump with the video partition, a
rebuilt xiso) has another hash but the same files, and passes.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

from . import SourceError

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'third_party/xdvdfs'))
from xdvdfs import Xiso, XisoError  # noqa: E402

FILES = HERE / 'xbox-files.json'


class Source:
    name = 'xbox'
    available = True
    note = ''
    known_isos = {
        '769d86d47798d8702cccd5d74743456aca7bac74b2042c5ed67ac6647df0fdbd':
            'Need for Speed Underground 2 (USA), Xbox, game partition image (2,724,986,880 bytes)',
    }

    def __init__(self):
        self.expected = json.loads(FILES.read_text())['files']
        self.file_count = len(self.expected)

    def recognise(self, iso):
        try:
            with Xiso(str(iso)):
                return True
        except (XisoError, OSError):
            return False

    def extract(self, iso, dest, say):
        try:
            image = Xiso(str(iso))
        except XisoError as e:
            raise SourceError(f'{iso.name} is not an Xbox disc image ({e}).')
        with image:
            entries = list(image.walk())
            total = sum(e.size for _, e in entries) or 1
            size = iso.stat().st_size
            done, last = 0, 0
            for directory, entry in entries:
                rel = Path(directory) / entry.name
                if rel.is_absolute() or '..' in rel.parts:
                    raise SourceError(f'unsafe ISO path: {rel}')
                if entry.sector * 2048 + entry.size + image.base > size:
                    raise SourceError(f'{rel} extends past the end of the ISO: incomplete image.')
                out = dest / rel
                image.extract(entry, str(out))
                if out.stat().st_size != entry.size:
                    raise SourceError(f'{rel} has the wrong extracted size: corrupted image.')
                done += entry.size
                if time.monotonic() - last > 2:
                    last = time.monotonic()
                    print(f'\r  extracting: {done * 100 // total}% ({len(entries)} files)', end='', flush=True)
        say(f'\r  extracted {len(entries)} files, {total / 2**30:.1f} GB')

    def verify(self, dest):
        bad = []
        for rel, (size, digest) in sorted(self.expected.items()):
            p = dest / rel
            if not p.is_file() or p.stat().st_size != size:
                bad.append(rel)
                continue
            h = hashlib.sha256()
            with open(p, 'rb') as f:
                while chunk := f.read(8 << 20):
                    h.update(chunk)
            if h.hexdigest() != digest:
                bad.append(rel)
        return bad

    def prepare_direct(self, iso, dest, say):
        """Verify all expected files directly from the Xbox ISO without
        extracting multi-GB ZZDATA archives to disk."""
        iso = Path(iso).resolve()
        try:
            image = Xiso(str(iso))
        except XisoError as e:
            raise SourceError(f'{iso.name} is not an Xbox disc image ({e}).')
        with image:
            entries = list(image.walk())
            iso_size = iso.stat().st_size
            by_rel = {}
            for directory, entry in entries:
                rel = Path(directory) / entry.name
                if rel.is_absolute() or '..' in rel.parts:
                    raise SourceError(f'unsafe ISO path: {rel}')
                if entry.sector * 2048 + entry.size + image.base > iso_size:
                    raise SourceError(f'{rel} extends past the end of the ISO: incomplete image.')
                by_rel[rel.as_posix()] = entry
            by_upper = {k.upper(): (k, v) for k, v in by_rel.items()}
            dest.mkdir(parents=True, exist_ok=True)
            keep_on_disk = {'DEFAULT.XBE', 'NFSUNDER/ZDIR.BIN'}
            zz_map = {}
            bad = []
            done = 0
            with iso.open('rb') as raw:
                for rel, (exp_size, exp_digest) in sorted(self.expected.items()):
                    entry = by_rel.get(rel)
                    if entry is None:
                        u = by_upper.get(rel.upper())
                        entry = u[1] if u else None
                    if entry is None or entry.size != exp_size:
                        bad.append(rel)
                        continue
                    off = image.base + entry.sector * 2048
                    up = rel.upper()
                    h = hashlib.sha256()
                    if up in keep_on_disk:
                        out = dest / rel
                        out.parent.mkdir(parents=True, exist_ok=True)
                        raw.seek(off)
                        with out.open('wb') as dst:
                            left = entry.size
                            while left:
                                chunk = raw.read(min(left, 8 << 20))
                                if not chunk:
                                    raise SourceError(f'{rel}: short ISO read')
                                dst.write(chunk)
                                h.update(chunk)
                                left -= len(chunk)
                    else:
                        raw.seek(off)
                        left = entry.size
                        while left:
                            chunk = raw.read(min(left, 8 << 20))
                            if not chunk:
                                raise SourceError(f'{rel}: short ISO read')
                            h.update(chunk)
                            left -= len(chunk)
                        if up.startswith('NFSUNDER/ZZDATA') and up.endswith('.BIN'):
                            zz_map[Path(rel).name.upper()] = [off, entry.size]
                    if h.hexdigest() != exp_digest:
                        bad.append(rel)
                    done += entry.size
            for rel_str, entry in by_rel.items():
                up = rel_str.upper()
                if up.startswith('NFSUNDER/ZZDATA') and up.endswith('.BIN'):
                    zz_map.setdefault(Path(rel_str).name.upper(), [image.base + entry.sector * 2048, entry.size])
            map_path = dest / 'NFSUNDER/.iso-map.json'
            map_path.parent.mkdir(parents=True, exist_ok=True)
            map_path.write_text(json.dumps({'schema': 1, 'iso': str(iso), 'files': zz_map}, indent=1) + '\n',
                                encoding='utf-8')
            say(f'  direct ISO mode: verified {len(self.expected)} files ({done / 2**30:.1f} GB) without extracting ZZDATA.')
            return bad

    def game_root(self, dest):
        return dest / 'NFSUNDER'
