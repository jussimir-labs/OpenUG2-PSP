#!/usr/bin/env python3
"""Local browser interface. No ISO upload and no changes to the PSP/card.

The existing build_game.py remains the single conversion recipe. This helper
only selects files, checks prerequisites and supervises that command.
"""
import argparse
import base64
import copy
import hmac
import json
import mimetypes
import os
from pathlib import Path, PureWindowsPath
import re
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit
import webbrowser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
import native_runtime
from process_control import WindowsJob, lock_file
ROOT = native_runtime.local_path(ROOT)
sys.dont_write_bytecode = True


class UserError(Exception):
    pass


def launcher_folder(name):
    """Set by the native launcher: the extracted package (outputs live beside
    the installed versions) and its update state."""
    value = os.environ.get(name)
    return native_runtime.local_path(value) if value and Path(value).is_dir() else None


LAUNCHER_ROOT = launcher_folder('NFSU2_LAUNCHER_ROOT')
LAUNCHER_STATE = launcher_folder('NFSU2_LAUNCHER_STATE')
LAST_GENERATION = 'last-generation.json'
FRESH_GENERATION = ('The update did not produce a verified game. Generate it from scratch instead: '
                    'choose a new, empty output folder. Your current game folder was not deleted.')


def python_runtime(root=ROOT):
    if native_runtime.bundled():
        return sys.executable
    for candidate in (root / '.venv/bin/python', shutil.which('python3.12'),
                      shutil.which('python3.13'), shutil.which('python3'), sys.executable):
        if candidate and Path(candidate).is_file():
            return str(candidate)
    return sys.executable


def clean_path_input(value, *, nt=None):
    """Normalize a typed or pasted path (whitespace, Copy-as-path quotes, and file:// URIs)."""
    if not isinstance(value, str):
        return ''
    if nt is None:
        nt = os.name == 'nt'
    text = value.strip()
    while len(text) >= 2 and text[0] == text[-1] and text[0] in ('"', "'"):
        text = text[1:-1].strip()
    if nt:
        # Windows filenames cannot contain '"', so strip stray edge quotes too.
        text = text.strip('"').strip()
    if text.lower().startswith('file://'):
        parsed = urlsplit(text)
        raw_path = unquote(parsed.path or '')
        if nt:
            if parsed.netloc and parsed.netloc.lower() != 'localhost':
                text = '\\\\' + parsed.netloc + raw_path.replace('/', '\\')
            else:
                if len(raw_path) >= 3 and raw_path[0] == '/' and raw_path[2] == ':':
                    raw_path = raw_path[1:]
                text = raw_path.replace('/', '\\')
        else:
            text = raw_path
    elif not nt and '\\ ' in text and not Path(text).expanduser().exists():
        unescaped = text.replace('\\ ', ' ')
        if Path(unescaped).expanduser().exists():
            text = unescaped
    return text.strip()


def validate_paths(iso, output, root=ROOT):
    root = native_runtime.local_path(root)
    iso_text = clean_path_input(iso)
    output_text = clean_path_input(output)
    if not iso_text or not output_text:
        raise UserError('Choose your ISO and output folder.')
    if os.name == 'nt' and (re.fullmatch(r'[A-Za-z]:', iso_text) or re.fullmatch(r'[A-Za-z]:', output_text)):
        raise UserError('Enter a full Windows path including the folder or file name (for example D:\\OpenUG2-PSP).')
    try:
        disc, out = native_runtime.local_path(iso_text), native_runtime.local_path(output_text)
        if disc.is_dir():
            raise UserError('The ISO path points to a folder. Choose your Underground 2 .iso file.')
        if not disc.exists():
            raise UserError('The ISO file could not be found. Check the full path and filename.')
        iso_is_file = disc.is_file()
    except UserError:
        raise
    except (OSError, ValueError) as exc:
        raise UserError(f'Invalid path or inaccessible drive ({exc}). Check the full ISO and output paths.') from exc
    if not iso_is_file or disc.suffix.lower() != '.iso':
        raise UserError('Choose a complete US Underground 2 .iso file.')
    if out == root or out in root.parents or disc == out or out in disc.parents:
        raise UserError('Choose an output folder separate from the tool and ISO.')
    for tool in {root, LAUNCHER_ROOT} - {None}:
        if out == tool or (tool in out.parents and out.relative_to(tool).parts[0].lower() not in {'output', 'saida'}):
            raise UserError('Inside the tool, use the output folder. Otherwise choose an external output folder.')
    try:
        if out.exists():
            if not out.is_dir():
                raise UserError('The output must be a folder.')
            if any(out.iterdir()) and not (out / '.nfsu2-psp-build').is_file():
                raise UserError('This folder already contains files. Choose a new folder; nothing will be deleted.')
            if (out / 'PSP').exists() and not previous_generation(out):
                raise UserError('This output already contains a PSP folder. Keep it and choose a new output.')
            if any((p.is_symlink() or getattr(p, 'is_junction', lambda: False)()) and p.is_dir() for p in out.rglob('*')):
                raise UserError('The output contains a linked folder. Choose a new output to keep external files untouched.')
            if any(out.rglob('SAVEDATA')) or any(out.rglob('*.sav')):
                raise UserError('The output contains saves. Choose another folder; your saves will be preserved.')
        parent = out
        while not parent.exists():
            next_parent = parent.parent
            if next_parent == parent:
                raise UserError('The destination drive or parent folder does not exist. Choose an existing drive.')
            parent = next_parent
        free_bytes = shutil.disk_usage(parent).free
    except UserError:
        raise
    except OSError as exc:
        raise UserError(f'The output folder or drive could not be accessed ({exc}).') from exc
    if free_bytes < 12 * 10**9:
        raise UserError('The destination needs at least 12 GB free for conversion.')
    return disc, out


def previous_generation(out):
    """A folder this tool generated before: it is updated in place (build_game.py --update)."""
    out = Path(out)
    return (out / '.nfsu2-psp-build').is_file() and (
        (out / 'PSP/GAME/OpenUG2-PSP/EBOOT.PBP').is_file()
        or (out / 'PSP/GAME/NFSU2VIEW/EBOOT.PBP').is_file()
    )


def remember_generation(job, version, state=None):
    """The last verified game, so a newer version can offer to update it."""
    state = state or LAUNCHER_STATE
    if not state:
        return
    record = dict(iso=job['iso'], output=job['output'], source=job['source'], version=version)
    try:
        tmp = state / (LAST_GENERATION + '.tmp')
        tmp.write_text(json.dumps(record, indent=2) + '\n')
        tmp.replace(state / LAST_GENERATION)
    except OSError:
        pass


def suggested_update(version, state=None):
    """The game generated by an earlier version, if it can be updated."""
    state = state or LAUNCHER_STATE
    try:
        last = json.loads((state / LAST_GENERATION).read_text()) if state else None
    except (OSError, ValueError):
        return None
    if not isinstance(last, dict) or not all(isinstance(last.get(k), str) for k in ('iso', 'output', 'source', 'version')):
        return None
    if last['version'] == version or not previous_generation(last['output']) or not Path(last['iso']).is_file():
        return None
    return dict(iso=last['iso'], output=last['output'], source=last['source'], from_version=last['version'],
                to_version=version, launcher_updated=bool(os.environ.get('NFSU2_UPDATED_FROM')))


def default_jobs():
    """Leave one logical CPU free from the conversion worker budget when possible."""
    get_affinity = getattr(os, 'sched_getaffinity', None)
    if get_affinity is not None:
        try:
            available = len(get_affinity(0))
        except OSError:
            available = os.cpu_count() or 4
    else:
        available = os.cpu_count() or 4
    return max(1, min(8, available - 1))


def probe(root=ROOT):
    """Runs in the conversion interpreter, not the UI thread."""
    sys.path.insert(0, str(root))
    try:
        import build_game as builder
        problems, _ = builder.preflight(argparse.Namespace(skip_movies=False, cjpegli=None))
        try:
            builder.validate_release()
        except Exception as exc:
            problems.append(str(exc))
        def friendly(problem):
            if native_runtime.bundled():
                return 'An included converter or library is missing. Extract the complete native download again. Details: ' + problem
            if problem.startswith('missing Python modules:'):
                return 'Python conversion libraries need setup. Use Prepare this computer.'
            if problem.startswith('missing cjpegli'):
                return 'The movie encoder needs setup. All 28 movies are included in this workflow.'
            if problem.startswith('missing program '):
                return 'The ' + problem.split()[2] + ' program is missing. Setup can install it where supported.'
            if problem.startswith('missing C compiler'):
                return 'A C compiler is required. Install the system developer tools, then prepare again.'
            return problem
        return dict(ready=not problems, problems=[friendly(p) for p in problems], details=problems, platform=sys.platform,
                    python=sys.version.split()[0])
    except Exception as exc:
        return dict(ready=False, problems=[str(exc)], platform=sys.platform,
                    python=sys.version.split()[0])


def detect_source(iso, requested, root=ROOT):
    sys.path.insert(0, str(root))
    from sources import SOURCES
    if requested not in ('auto', 'xbox', 'ps2'):
        raise UserError('Invalid source.')
    source = SOURCES.get(requested) if requested != 'auto' else next(
        (s for s in SOURCES.values() if s.recognise(iso)), None)
    if not source or not source.available or not source.recognise(iso):
        raise UserError('The image was not recognized as a supported Xbox/PS2 source. Full validation takes place before conversion.')
    return source.name


_ACTIVE_PICKER_LOCK = threading.Lock()
_ACTIVE_PICKER = None


def _win32_api():
    if os.name != 'nt':
        return None
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    wndenumproc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    kernel32.GetCurrentThreadId.argtypes = []
    kernel32.GetCurrentThreadId.restype = wintypes.DWORD

    user32.AllowSetForegroundWindow.argtypes = [wintypes.DWORD]
    user32.AllowSetForegroundWindow.restype = wintypes.BOOL

    user32.GetForegroundWindow.argtypes = []
    user32.GetForegroundWindow.restype = wintypes.HWND

    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD

    user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
    user32.AttachThreadInput.restype = wintypes.BOOL

    user32.SetWindowPos.argtypes = [
        wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL

    user32.BringWindowToTop.argtypes = [wintypes.HWND]
    user32.BringWindowToTop.restype = wintypes.BOOL

    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.restype = wintypes.BOOL

    user32.SetActiveWindow.argtypes = [wintypes.HWND]
    user32.SetActiveWindow.restype = wintypes.HWND

    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL

    user32.IsIconic.argtypes = [wintypes.HWND]
    user32.IsIconic.restype = wintypes.BOOL

    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL

    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetWindowRect.restype = wintypes.BOOL

    user32.GetLastActivePopup.argtypes = [wintypes.HWND]
    user32.GetLastActivePopup.restype = wintypes.HWND

    user32.EnumWindows.argtypes = [wndenumproc, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL

    return type('Win32', (), {
        'ctypes': ctypes,
        'wintypes': wintypes,
        'WNDENUMPROC': wndenumproc,
        'user32': user32,
        'kernel32': kernel32,
        'HWND_TOPMOST': ctypes.c_void_p(-1),
        'ASFW_ANY': 0xFFFFFFFF,
        'SWP_NOSIZE': 0x0001,
        'SWP_NOMOVE': 0x0002,
        'SWP_SHOWWINDOW': 0x0040,
        'SW_RESTORE': 9,
    })()


def allow_set_foreground_window(win32=None):
    try:
        api = win32 or _win32_api()
        if api:
            api.user32.AllowSetForegroundWindow(api.ASFW_ANY)
    except OSError:
        pass


def find_process_windows(pid, win32):
    """Return visible (dialogs, owners) owned by pid so small 1x1 owners do not mask the real dialog."""
    dialogs, owners = [], []
    seen = set()

    def record(hwnd):
        if not hwnd or hwnd in seen or not win32.user32.IsWindowVisible(hwnd):
            return
        seen.add(hwnd)
        rect = win32.wintypes.RECT()
        if win32.user32.GetWindowRect(hwnd, win32.ctypes.byref(rect)):
            width = rect.right - rect.left
            height = rect.bottom - rect.top
        else:
            width = height = 0
        if width > 16 and height > 16:
            dialogs.append(hwnd)
        else:
            owners.append(hwnd)

    def visit(hwnd, _lparam):
        win_pid = win32.wintypes.DWORD(0)
        win32.user32.GetWindowThreadProcessId(hwnd, win32.ctypes.byref(win_pid))
        if win_pid.value == pid:
            popup = win32.user32.GetLastActivePopup(hwnd)
            if popup and popup != hwnd:
                record(popup)
            record(hwnd)
        return True

    cb = win32.WNDENUMPROC(visit)
    win32.user32.EnumWindows(cb, 0)
    return dialogs, owners


def bring_window_to_front(hwnd, win32):
    """Ensure a Windows dialog appears topmost above the browser and receives active focus."""
    if not hwnd or not win32:
        return False
    u32 = win32.user32
    if u32.IsIconic(hwnd):
        u32.ShowWindow(hwnd, win32.SW_RESTORE)
    fg = u32.GetForegroundWindow()
    cur_tid = win32.kernel32.GetCurrentThreadId()
    fg_tid = u32.GetWindowThreadProcessId(fg, None) if fg else 0
    dlg_tid = u32.GetWindowThreadProcessId(hwnd, None)
    attached = []
    for tid in (fg_tid, dlg_tid):
        if tid and tid != cur_tid and tid not in attached:
            if u32.AttachThreadInput(cur_tid, tid, True):
                attached.append(tid)
    try:
        flags = win32.SWP_NOMOVE | win32.SWP_NOSIZE | win32.SWP_SHOWWINDOW
        u32.SetWindowPos(hwnd, win32.HWND_TOPMOST, 0, 0, 0, 0, flags)
        u32.BringWindowToTop(hwnd)
        u32.SetForegroundWindow(hwnd)
        u32.SetActiveWindow(hwnd)
    finally:
        for tid in reversed(attached):
            u32.AttachThreadInput(cur_tid, tid, False)
    return True


def promote_process_dialog(proc, win32=None, timeout=5.0, interval=0.05):
    """Watch a newly spawned picker process and force its native dialog topmost + foreground."""
    win32 = win32 or _win32_api()
    if not win32:
        return False
    deadline = time.monotonic() + timeout
    promoted_owner = False
    while proc.poll() is None and time.monotonic() < deadline:
        dialogs, owners = find_process_windows(proc.pid, win32)
        if dialogs:
            for hwnd in dialogs:
                bring_window_to_front(hwnd, win32)
            # Re-assert once after dialog initialization completes in case Windows resets Z-order.
            time.sleep(min(0.15, max(0.0, deadline - time.monotonic())))
            if proc.poll() is None:
                dialogs_again, _ = find_process_windows(proc.pid, win32)
                for hwnd in dialogs_again or dialogs:
                    bring_window_to_front(hwnd, win32)
            return True
        if owners and not promoted_owner:
            for hwnd in owners:
                bring_window_to_front(hwnd, win32)
            promoted_owner = True
        time.sleep(interval)
    return False


def cancel_active_picker():
    with _ACTIVE_PICKER_LOCK:
        active = _ACTIVE_PICKER
    if active is None:
        return False
    proc, cancel_event = active
    cancel_event.set()
    if proc.poll() is None:
        try:
            proc.terminate()
        except OSError:
            pass
    return True


def windows_picker_script(folder):
    """Build a PowerShell WinForms picker owned by a TopMost invisible form on the cursor's screen."""
    klass = 'FolderBrowserDialog' if folder else 'OpenFileDialog'
    prop = 'SelectedPath' if folder else 'FileName'
    config = (
        "$d.Description='NFSU2 PSP - Choose an output parent folder'; $d.ShowNewFolderButton=$true;"
        if folder else
        "$d.Title='NFSU2 PSP - Select your ISO'; $d.Filter='ISO (*.iso)|*.iso'; $d.RestoreDirectory=$true;"
    )
    return (
        "Add-Type -AssemblyName System.Windows.Forms; "
        "Add-Type -AssemblyName System.Drawing; "
        "[System.Windows.Forms.Application]::EnableVisualStyles(); "
        "$owner=New-Object System.Windows.Forms.Form; "
        "$owner.Text='NFSU2 PSP'; "
        "$owner.ShowInTaskbar=$false; "
        "$owner.FormBorderStyle=[System.Windows.Forms.FormBorderStyle]::None; "
        "$owner.Size=New-Object System.Drawing.Size(1,1); "
        "$owner.Opacity=0; "
        "$owner.TopMost=$true; "
        "try{"
        "$wa=[System.Windows.Forms.Screen]::FromPoint([System.Windows.Forms.Cursor]::Position).WorkingArea; "
        "$owner.StartPosition=[System.Windows.Forms.FormStartPosition]::Manual; "
        "$owner.Location=New-Object System.Drawing.Point([int]($wa.X+$wa.Width/2),[int]($wa.Y+$wa.Height/2))"
        "}catch{$owner.StartPosition=[System.Windows.Forms.FormStartPosition]::CenterScreen}; "
        f"$d=New-Object System.Windows.Forms.{klass}; {config} "
        "try{"
        "$owner.Show(); $owner.BringToFront(); $owner.Activate(); "
        f"if($d.ShowDialog($owner) -eq [System.Windows.Forms.DialogResult]::OK){{[Console]::Write($d.{prop})}}"
        "}finally{$d.Dispose(); $owner.Dispose()}"
    )


def powershell_output(script, *, promote_foreground=False, track_picker=False):
    """Use UTF-8 stdout even on Windows profiles with a legacy console code page."""
    global _ACTIVE_PICKER
    script = '[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false); ' + script
    encoded = base64.b64encode(script.encode('utf-16le')).decode('ascii')
    executable = str(Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32/WindowsPowerShell/v1.0/powershell.exe') if os.name == 'nt' else 'powershell.exe'
    cmd = [executable, '-NoProfile', '-STA', '-EncodedCommand', encoded]
    kwargs = dict(stdin=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace')
    if os.name == 'nt':
        kwargs['creationflags'] = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    if not promote_foreground and not track_picker:
        return subprocess.run(cmd, capture_output=True, **kwargs)
    if track_picker:
        cancel_active_picker()
    if promote_foreground and os.name == 'nt':
        allow_set_foreground_window()
    cancel_event = threading.Event()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs)
    if track_picker:
        with _ACTIVE_PICKER_LOCK:
            _ACTIVE_PICKER = (proc, cancel_event)
    watcher = None
    if promote_foreground and os.name == 'nt':
        watcher = threading.Thread(target=promote_process_dialog, args=(proc,), daemon=True)
        watcher.start()
    try:
        stdout, stderr = proc.communicate()
    finally:
        if watcher is not None:
            watcher.join(timeout=0.2)
        if track_picker:
            with _ACTIVE_PICKER_LOCK:
                if _ACTIVE_PICKER is not None and _ACTIVE_PICKER[0] is proc:
                    _ACTIVE_PICKER = None
    if cancel_event.is_set():
        return subprocess.CompletedProcess(cmd, 0, '', '')
    return subprocess.CompletedProcess(cmd, proc.returncode, stdout or '', stderr or '')


def native_pick(kind):
    """An OS picker avoids copying a multi-GB ISO into a browser upload."""
    folder = kind == 'output'
    wsl = bool(os.environ.get('WSL_DISTRO_NAME'))
    windows_host = os.name == 'nt' or wsl
    try:
        if sys.platform == 'darwin':
            action = 'choose folder' if folder else 'choose file'
            script = 'POSIX path of (' + action + ' with prompt "NFSU2 PSP — ' + ('Choose an output parent folder' if folder else 'Select your ISO') + '")'
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
        elif windows_host:
            script = windows_picker_script(folder)
            result = powershell_output(script, promote_foreground=(os.name == 'nt'), track_picker=True)
        elif shutil.which('zenity'):
            args = ['zenity', '--file-selection', '--title=NFSU2 PSP']
            if folder:
                args.append('--directory')
            result = subprocess.run(args, capture_output=True, text=True)
        elif shutil.which('kdialog'):
            result = subprocess.run(['kdialog', '--getexistingdirectory' if folder else '--getopenfilename', str(Path.home())], capture_output=True, text=True)
        else:
            raise UserError('A file picker is unavailable. Paste the full path in the field. On Linux, zenity or kdialog provide a picker.')
    except OSError as exc:
        raise UserError(f'System dialog failed to start ({exc}).') from exc
    if windows_host and result.returncode:
        lines = [line.strip() for line in (result.stderr or result.stdout or '').splitlines() if line.strip()]
        detail = f': {lines[-1]}' if lines else '.'
        raise UserError('System dialog failed' + detail)
    if result.returncode or not result.stdout.strip():
        return None
    path = result.stdout.strip()
    if wsl:
        path = subprocess.check_output(['wslpath', '-u', path], text=True).strip()
    if folder:
        return str((PureWindowsPath(path) if os.name == 'nt' else Path(path)) / 'OpenUG2-PSP')
    return path


def open_local(path):
    if sys.platform == 'darwin':
        subprocess.Popen(['open', str(path)])
    elif os.environ.get('WSL_DISTRO_NAME'):
        target = subprocess.check_output(['wslpath', '-w', str(path)], text=True).strip()
        subprocess.Popen(['explorer.exe', target])
    elif os.name == 'nt':
        os.startfile(str(path))
    else:
        subprocess.Popen(['xdg-open', str(path)])


class Application:
    def __init__(self, root=ROOT):
        self.root, self.lock = root, threading.RLock()
        self.process = None
        self.process_group = None
        self.windows_job = None
        self.cancelled = threading.Event()
        self.started = None
        self.duration = None
        self.data = dict(status='idle', stage='preparation', progress=None, progress_kind='none',
                         message='Choose your ISO to get started.', logs=[], job={}, preflight=None,
                         result=None, busy=False, can_resume=False, update_failed=False,
                         os_name=os.name, default_output=str((LAUNCHER_ROOT or root) / 'output'))
        self.data['build'] = json.loads((root / 'eboot/release.json').read_text())
        self.data['suggested_update'] = suggested_update(self.data['build'].get('version'))
        self.log_path = root / '.tools/browser-generator.log'
        self.log_broken = False

    def update(self, **values):
        with self.lock:
            self.data.update(values)

    def state(self):
        with self.lock:
            data = copy.deepcopy(self.data)
            data['elapsed'] = self.duration if self.duration is not None else round(time.monotonic() - self.started) if self.started else 0
            return data

    def log(self, line):
        line = re.sub(r'#token=[^\s]+', '#token=[redacted]', line.rstrip('\r\n'))
        if not line:
            return
        with self.lock:
            self.data['logs'].append(line)
            self.data['logs'] = self.data['logs'][-2000:]
        self.save_log(line)
        stages = {'1': 'iso', '2': 'extraction', '3': 'conversion', '4': 'conversion', '5': 'verification', '6': 'verification'}
        match = re.match(r'^([1-6])\. ', line)
        if match:
            self.update(stage=stages[match[1]], progress=None, progress_kind='none', message={'1':'Checking the ISO…','2':'Extracting source files…','3':'Converting game files…','4':'Assembling the PSP folder…','5':'Verifying output identity…','6':'Writing the PSP ISO…'}[match[1]])
        match = re.search(r'\[\s*(\d+)\s*/\s*(\d+)\]\s*(\d+)%\s*(.+)', line)
        if match:
            self.update(stage='conversion', progress=min(99, int(match[3])), progress_kind='estimated', message='Converting files (step ' + match[1] + ' of ' + match[2] + ')')

    def save_log(self, line):
        """The helper's copy of the log in .tools, best effort. A disk that
        refuses it (a tester's Windows answered every append with EINVAL) must
        not stop the conversion: the page keeps the lines, and each step's
        log is in the output folder's registros."""
        if self.log_broken:
            return
        try:
            self.log_path.parent.mkdir(exist_ok=True)
            with self.log_path.open('a', encoding='utf-8') as f:
                f.write(line + '\n')
        except OSError as exc:
            self.log_broken = True
            note = f'(The helper log {self.log_path} could not be written: {exc}. The conversion goes on without it.)'
            with self.lock:
                self.data['logs'].append(note)
            print(note, file=sys.stderr, flush=True)

    def launch(self, action, values):
        if action not in ('check', 'start', 'prepare'):
            raise UserError('Invalid action.')
        with self.lock:
            if self.data['busy']:
                raise UserError('A job is already running. Wait or cancel it before starting another.')
            if action != 'prepare':
                disc, out = validate_paths(values.get('iso'), values.get('output'), self.root)
                source = values.get('source', 'auto')
                if source not in ('auto', 'xbox', 'ps2'):
                    raise UserError('Invalid source.')
                self.data['job'] = dict(iso=str(disc), output=str(out), source=source, psp_iso=values.get('psp_iso') is not False)
            cancel_active_picker()
            self.cancelled.clear()
            self.log_broken = False
            self.started = time.monotonic()
            self.duration = None
            self.data.update(status='preparing' if action == 'prepare' else 'checking', busy=True,
                             stage='preparation', message='Checking requirements…', progress=None,
                             progress_kind='none', result=None, logs=[], update_mode=False, update_failed=False)
            threading.Thread(target=self.work, args=(action,), daemon=True).start()

    def run(self, command, env=None):
        if self.cancelled.is_set():
            return 130
        command = (['nice', '-n', '15'] if os.name != 'nt' else []) + command
        proc = subprocess.Popen(command, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace',
                                start_new_session=os.name != 'nt', env=env)
        if os.name == 'nt':
            try:
                self.windows_job = WindowsJob(proc)
            except BaseException:
                proc.kill(); proc.wait(); raise
        with self.lock:
            self.process = proc
            self.process_group = proc.pid
        if self.cancelled.is_set():
            self.signal_process(signal.SIGINT)
        try:
            for line in proc.stdout:
                self.log(line)
            return proc.wait()
        finally:
            with self.lock:
                job = self.windows_job
            if job:
                try:
                    job.stop()
                finally:
                    job.close()
                    with self.lock:
                        self.windows_job = None
            elif self.cancelled.is_set():
                self.stop_group(proc.pid)
            proc.stdout.close()
            with self.lock:
                self.process = None
                self.process_group = None

    @staticmethod
    def group_alive(group):
        if os.name == 'nt':
            return False
        result = subprocess.run(['ps', '-A', '-o', 'pgid=', '-o', 'stat='], capture_output=True, text=True)
        if result.returncode:
            try:
                os.killpg(group, 0)
                return True
            except ProcessLookupError:
                return False
        return any(len(parts) >= 2 and parts[0] == str(group) and not parts[1].startswith('Z')
                   for parts in (line.split() for line in result.stdout.splitlines()))

    @classmethod
    def stop_group(cls, group):
        if os.name == 'nt':
            return
        for sig, seconds in ((signal.SIGTERM, 1), (signal.SIGKILL, 3)):
            try:
                os.killpg(group, sig)
            except ProcessLookupError:
                return
            end = time.monotonic() + seconds
            while cls.group_alive(group) and time.monotonic() < end:
                time.sleep(.05)
            if not cls.group_alive(group):
                return
        raise UserError('A converter is still running. Do not start another conversion until it has exited.')

    def work(self, action):
        try:
            if action == 'prepare' and not native_runtime.bundled():
                self.update(message='Checking the included runtime and converters.' if native_runtime.bundled() else 'Preparing converters. The first setup may take several minutes.')
                env = dict(os.environ, NFSU2_SETUP_APPROVED='1', JPEGLI_JOBS='4')
                code = self.run(['sh', str(self.root / 'setup.sh')], env)
                if code:
                    raise UserError('Setup did not finish. Check the log for missing system requirements.')
            py = python_runtime(self.root)
            check = subprocess.run([py, str(self.root / 'generator.py'), '--probe'], cwd=self.root,
                                   stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=90)
            try:
                preflight = json.loads(check.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError):
                raise UserError('Could not check Python: ' + check.stderr[-1500:])
            self.update(preflight=preflight)
            if not preflight['ready']:
                for problem in preflight.get('details', preflight['problems']):
                    self.log(problem)
                raise UserError('The included tools are incomplete. Extract the full native download again.' if native_runtime.bundled() else 'Your computer needs setup. Check the requirements below and use Prepare this computer.')
            if action == 'prepare':
                self.update(status='idle', message='Included converters are ready. Choose your ISO and generate the game.')
                return
            job = self.state()['job']
            source = detect_source(Path(job['iso']), job['source'], self.root)
            job['source'] = source
            self.update(job=job)
            if self.cancelled.is_set():
                return
            if action == 'check':
                self.update(status='idle', stage='iso', message='Requirements are ready and the source was identified. Full ISO validation happens during generation.')
                return
            out = Path(job['output'])
            validate_paths(job['iso'], str(out), self.root)
            update = previous_generation(out)
            self.update(update_mode=update, suggested_update=None)
            self.update(status='running', stage='iso', message='Checking your ISO and the previous generation…' if update else 'Checking your ISO…')
            timestamp = time.time()
            code = self.run([py, '-u', str(self.root / 'build_game.py'), job['iso'], '--output', str(out),
                             '--source', source, '--jobs', str(default_jobs())] + (['--update'] if update else [])
                            + (['--psp-iso'] if job.get('psp_iso', True) else []))
            report = None
            path = out / 'relatorio.json'
            if path.is_file() and path.stat().st_mtime >= timestamp - 1:
                report = json.loads(path.read_text())
            self.update(result=report)
            if self.cancelled.is_set():
                self.update(status='cancelled', message='Interrupted. Working files were preserved; use the same ISO and output to resume.')
            elif code == 0 and report and report.get('reference_verified') is True:
                self.update(status='complete', stage='complete', progress=100, progress_kind='steps',
                            message='The PSP folder was generated and file identity verified. Known beta limitations still apply.')
                remember_generation(job, self.data['build'].get('version'))
            elif update and (code == 2 or (code == 0 and report)):
                self.update(status='diagnostic', stage='verification', progress=None, progress_kind='none', update_failed=True,
                            message=FRESH_GENERATION)
            elif code == 2 or (code == 0 and report):
                self.update(status='diagnostic', stage='verification', progress=None, progress_kind='none',
                            message='Generation ended with reference differences. Check the report; this output has not passed identity verification.')
            else:
                raise UserError('Generation did not finish. Check the last log message. Working files were preserved.')
        except Exception as exc:
            self.log(str(exc))
            failed_update = self.data.get('update_mode') and not self.cancelled.is_set()
            self.update(status='cancelled' if self.cancelled.is_set() else 'failed',
                        message=str(exc) + (' ' + FRESH_GENERATION if failed_update else ''), update_failed=bool(failed_update))
        finally:
            if self.cancelled.is_set():
                self.update(status='cancelled', message='Interrupted. No user folder was deleted; compatible steps can be resumed.')
            job = self.state()['job']
            self.update(can_resume=bool(job.get('output') and (Path(job['output']) / '.nfsu2-psp-build').is_file() and not (Path(job['output']) / 'PSP').exists()))
            if self.started:
                self.duration = round(time.monotonic() - self.started)
            if self.process_group is None:
                self.update(busy=False)

    def signal_process(self, sig):
        with self.lock:
            proc, group, job = self.process, self.process_group, self.windows_job
        if group:
            try:
                if job:
                    job.stop()
                elif os.name != 'nt':
                    os.killpg(group, sig)
                else:
                    proc.terminate()
            except ProcessLookupError:
                pass

    def cancel(self):
        if not self.state()['busy']:
            return
        self.cancelled.set()
        self.update(status='cancelling', message='Stopping safely; wait for the converters to exit…')
        self.signal_process(signal.SIGINT)
        group = self.process_group
        if os.name == 'nt':
            return  # TerminateJobObject has already stopped the complete tree.
        def finish():
            for sig in (signal.SIGTERM, signal.SIGKILL):
                time.sleep(5)
                if self.cancelled.is_set() and self.process_group == group:
                    self.signal_process(sig)
        threading.Thread(target=finish, daemon=True).start()


def handler_for(app, token):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Never put session tokens, paths or ISO metadata in HTTP logs.

        def send(self, code, value, content_type='application/json; charset=utf-8'):
            data = json.dumps(value, ensure_ascii=False).encode() if isinstance(value, (dict, list)) else value
            self.send_response(code)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
            self.end_headers()
            self.wfile.write(data)

        def allowed_host(self):
            return self.headers.get('Host') == '127.0.0.1:' + str(self.server.server_port)

        def authorized(self):
            origin = self.headers.get('Origin')
            return self.allowed_host() and (not origin or origin == 'http://' + self.headers['Host']) and hmac.compare_digest(self.headers.get('X-NFSU2-Token', ''), token)

        def do_GET(self):
            path = urlsplit(self.path).path
            if not self.allowed_host():
                self.send(403, dict(error='Invalid host.')); return
            if path.startswith('/api/'):
                if not self.authorized():
                    self.send(403, dict(error='Reopen the launcher to start a local session.')); return
                if path == '/api/state':
                    self.send(200, app.state())
                elif path == '/api/log':
                    self.send(200, '\n'.join(app.state()['logs']).encode(), 'text/plain; charset=utf-8')
                else:
                    self.send(404, dict(error='Not found.'))
                return
            files = {'/': app.root / 'web/index.html', '/index.html': app.root / 'web/index.html',
                     '/app.js': app.root / 'web/app.js', '/style.css': app.root / 'web/style.css'}
            if path == '/docs/bug-reporting-guide-EN.pdf':
                files[path] = app.root / path.lstrip('/')
            if path == '/KNOWN_ISSUES.md':
                files[path] = app.root / path.lstrip('/')
            file = files.get(path)
            if not file or not file.is_file():
                self.send(404, dict(error='Not found.')); return
            self.send(200, file.read_bytes(), (mimetypes.guess_type(file.name)[0] or 'application/octet-stream'))

        def do_POST(self):
            if not self.authorized():
                self.send(403, dict(error='Invalid local session.')); return
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if size < 0 or size > 65536:
                    self.send(413, dict(error='Request too large. ISOs are not uploaded to this server.')); return
                values = json.loads(self.rfile.read(size) or '{}')
                if not isinstance(values, dict):
                    raise UserError('Invalid request.')
                path = urlsplit(self.path).path
                if path == '/api/pick':
                    kind = values.get('kind')
                    if kind not in ('iso', 'output'):
                        raise UserError('Invalid picker.')
                    picked = native_pick(kind)
                    self.send(200, dict(path=picked, cancelled=picked is None)); return
                if path in ('/api/check', '/api/start', '/api/prepare'):
                    app.launch(path.rsplit('/', 1)[1], values)
                elif path == '/api/cancel':
                    app.cancel()
                elif path == '/api/shutdown':
                    if app.state()['busy']:
                        raise UserError('Cancel the active job and wait before closing the helper.')
                    cancel_active_picker()
                    self.send(200, dict(ok=True))
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                    return
                elif path == '/api/open-output':
                    state = app.state()
                    if state['status'] not in ('complete', 'diagnostic', 'failed', 'cancelled') or not state['job'].get('output'):
                        raise UserError('There is no output folder to open yet.')
                    out = Path(state['job']['output'])
                    if not out.is_dir():
                        raise UserError('The output folder has not been created yet.')
                    open_local(out)
                else:
                    self.send(404, dict(error='Not found.')); return
                self.send(200, dict(ok=True))
            except (UserError, ValueError) as exc:
                self.send(400, dict(error=str(exc)))
            except Exception as exc:
                app.log(f'Unexpected helper error: {type(exc).__name__}: {exc}')
                self.send(500, dict(error='This action could not be completed. Check the local log.'))
    return Handler


def open_browser(url):
    if os.environ.get('WSL_DISTRO_NAME'):
        subprocess.Popen(['explorer.exe', url])
    else:
        webbrowser.open(url)


def announce_interface(url, launcher_pipe):
    if launcher_pipe:
        # The native launcher consumes this private pipe and opens the browser.
        print('NFSU2_GENERATOR_URL=' + url, flush=True)
    else:
        address = url if sys.stdout.isatty() else url.partition('#')[0]
        print('Local interface: ' + address, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', action='store_true')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--port', type=int, default=0)
    args = parser.parse_args()
    if args.probe:
        result = probe(); print(json.dumps(result, ensure_ascii=False)); return 0 if result['ready'] else 1
    launcher_pipe = os.environ.pop('NFSU2_LAUNCHER_PIPE', '') == '1' and args.no_browser and not sys.stdout.isatty()
    config = ROOT / '.tools'
    config.mkdir(exist_ok=True)
    lease = (config / 'browser-generator.lock').open('a+b')
    if os.name != 'nt':
        os.chmod(lease.name, 0o600)
    try:
        lock_file(lease)
    except BlockingIOError:
        lease.seek(1)  # Byte zero is locked; Windows byte-range locks are mandatory.
        previous = json.loads(lease.read())
        if not args.no_browser:
            open_browser(previous['url'])
        announce_interface(previous['url'], launcher_pipe)
        print('The generator is already open on this computer.'); return 0
    token = secrets.token_hex(32)
    app = Application()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), handler_for(app, token))
    url = 'http://127.0.0.1:' + str(server.server_port) + '/#token=' + token
    lease.seek(0); lease.truncate(); lease.write(b'\0' + json.dumps(dict(url=url, pid=os.getpid())).encode('utf-8')); lease.flush()
    announce_interface(url, launcher_pipe)
    print('NFSU2 PSP — local generator ' + ('ready at the address above' if args.no_browser else 'opened in your browser')
          + '. Keep this window open during conversion.', flush=True)
    if not args.no_browser:
        open_browser(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        app.cancel()
        while app.state()['busy']:
            time.sleep(.1)
    finally:
        cancel_active_picker()
        server.server_close()
        lease.seek(1)
        lease.truncate()
        lease.close()


if __name__ == '__main__':
    raise SystemExit(main())
