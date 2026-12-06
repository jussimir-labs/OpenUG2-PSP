"""PS2 NTSC-U disc source. Uses only files from the user's own ISO."""
import hashlib
import json
import sys
from pathlib import Path

from . import SourceError

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'tools'))
from extract_ps2 import Iso9660, boot_file, extract as extract_disc

class Source:
    name = 'ps2'
    available = True
    note = ''
    known_isos = {}
    executable = 'SLUS_210.65'

    def __init__(self):
        self.expected = json.loads((HERE / 'ps2-files.json').read_text())['files']
        self.file_count = len(self.expected)

    def recognise(self, iso):
        try:
            with Iso9660(iso) as image:
                return bool(boot_file(image))
        except (OSError, ValueError, UnicodeError):
            return False

    def extract(self, iso, dest, say):
        try:
            with Iso9660(iso) as image:
                boot = boot_file(image)
            if boot != self.executable:
                raise SourceError(f'PS2: unsupported executable {boot!r}. Use the US NTSC-U edition ({self.executable}).')
            dest.mkdir(parents=True, exist_ok=True)
            extract_disc(iso, dest, say)
        except (OSError, ValueError) as exc:
            raise SourceError(f'Invalid or incomplete PS2 ISO: {exc}') from exc

    def verify(self, dest):
        bad = []
        for name, (size, digest) in sorted(self.expected.items()):
            path = dest / name
            if not path.is_file() or path.is_symlink() or path.stat().st_size != size:
                bad.append(name)
                continue
            h = hashlib.sha256()
            with path.open('rb') as f:
                while chunk := f.read(8 << 20):
                    h.update(chunk)
            if h.hexdigest() != digest:
                bad.append(name)
        return bad

    def prepare_direct(self, iso, dest, say):
        """Verify all expected files directly from the ISO without extracting
        multi-GB ZZDATA archives to disk. Extracts only SYSTEM.CNF, the PS2
        executable and NFSUNDER/ZDIR.BIN, and writes NFSUNDER/.iso-map.json."""
        iso = Path(iso).resolve()
        try:
            with Iso9660(iso) as image:
                boot = boot_file(image)
                if boot != self.executable:
                    raise SourceError(
                        f'PS2: unsupported executable {boot!r}. Use the US NTSC-U edition ({self.executable}).'
                    )
                entries = list(image.walk())
                by_rel = {rel.as_posix(): (ext, size) for rel, ext, size in entries}
                by_upper = {k.upper(): (k, v) for k, v in by_rel.items()}
                if 'NFSUNDER/ZDIR.BIN' not in by_upper:
                    raise SourceError('Invalid or incomplete PS2 ISO: missing NFSUNDER/ZDIR.BIN')
                dest.mkdir(parents=True, exist_ok=True)
                keep_on_disk = {'SYSTEM.CNF', self.executable.upper(), 'NFSUNDER/ZDIR.BIN'}
                zz_map = {}
                bad = []
                total = sum(sz for sz, _ in self.expected.values()) or 1
                done = 0
                for name, (exp_size, exp_digest) in sorted(self.expected.items()):
                    hit = by_rel.get(name)
                    if hit is None:
                        u = by_upper.get(name.upper())
                        hit = u[1] if u else None
                    if hit is None:
                        bad.append(name)
                        continue
                    ext, size = hit
                    if size != exp_size or (size and ext * 2048 + size > image.size):
                        bad.append(name)
                        continue
                    up = name.upper()
                    if up in keep_on_disk:
                        out = dest / name
                        out.parent.mkdir(parents=True, exist_ok=True)
                        got = image.extract(ext, size, out)
                    else:
                        h = hashlib.sha256()
                        if size:
                            image.f.seek(ext * 2048)
                            left = size
                            while left:
                                chunk = image.f.read(min(left, 8 << 20))
                                if not chunk:
                                    raise SourceError(f'Invalid or incomplete PS2 ISO: short read on {name}')
                                h.update(chunk)
                                left -= len(chunk)
                        got = h.hexdigest()
                        if up.startswith('NFSUNDER/ZZDATA') and up.endswith('.BIN'):
                            zz_map[Path(name).name.upper()] = [ext * 2048, size]
                    if got != exp_digest:
                        bad.append(name)
                    done += size
                # Also record any ZZDATA*.BIN present on the ISO not in expected (defensive).
                for rel_str, (ext, size) in by_rel.items():
                    up = rel_str.upper()
                    if up.startswith('NFSUNDER/ZZDATA') and up.endswith('.BIN'):
                        zz_map.setdefault(Path(rel_str).name.upper(), [ext * 2048, size])
                map_path = dest / 'NFSUNDER/.iso-map.json'
                map_path.parent.mkdir(parents=True, exist_ok=True)
                map_path.write_text(json.dumps({'schema': 1, 'iso': str(iso), 'files': zz_map}, indent=1) + '\n',
                                    encoding='utf-8')
                say(f'  direct ISO mode: verified {len(self.expected)} files ({done / 2**30:.1f} GB) without extracting ZZDATA.')
                return bad
        except (OSError, ValueError) as exc:
            raise SourceError(f'Invalid or incomplete PS2 ISO: {exc}') from exc

    def game_root(self, dest):
        return dest / 'NFSUNDER'
