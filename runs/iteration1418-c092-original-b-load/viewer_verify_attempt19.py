from __future__ import annotations

import ctypes
import hashlib
import inspect
import json
import sys
import time
import traceback
import tkinter
from ctypes import wintypes
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]
from PIL import Image, ImageGrab  # noqa: E402
from automation.host_paths import (  # noqa: E402
    immutable_input_roots, is_within, resolve_host_path)
from pak_reader import Pak  # noqa: E402
from replay import input_play  # noqa: E402
ACTIVE_ROUTE = None
PAK_READS = {}
_original_pak_read = Pak.read

def _tracked_pak_read(self, name):
    data = _original_pak_read(self, name)
    PAK_READS.setdefault(ACTIVE_ROUTE, []).append({
        'archive': Path(self.path).name, 'member': name,
        'size': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
    })
    return data

Pak.read = _tracked_pak_read

PROJECT = resolve_host_path('project_root', must_exist=True).resolve()
OUT = Path(__file__).resolve().parent
if not is_within(OUT, PROJECT):
    raise RuntimeError('acceptance output escaped project_root')
for name, protected in immutable_input_roots().items():
    if is_within(OUT, protected):
        raise RuntimeError('acceptance output overlaps immutable input %s' % name)
ATTEMPT = OUT / 'attempt19'
if ATTEMPT.exists():
    raise RuntimeError('attempt19 already exists; retain prior artifacts and use a new attempt')
from automation.host_paths import assert_writable_target
assert_writable_target(ATTEMPT, label='Iteration1418 C092 Tk consumer output')
run_started_utc = datetime.now(timezone.utc).isoformat()
ATTEMPT.mkdir(parents=True)

SOURCE_MODULES = (
    'replay/input_play.py', 'replay/rl5_checkpoint.py',
    'replay/dialogue_entry.py', 'replay/dialogue_text.py',
    'replay/ground_movement.py', 'replay/ground_routes.py',
    'replay/entity_presentation.py', 'replay/dialogue_delivery.py',
    'replay/party.py', 'replay/ui_panel.py', 'replay/scene_render.py',
    'replay/host_data.py', 'replay/pak_reader.py',
    'replay/save_browser.py', 'replay/save_reader.py',
    'automation/host_paths.py',
    'evidence/scenarios/slot1-rl5-movement.json',
    'evidence/scenarios/slot1-rl5-terrain-routing.json',
    'evidence/scenarios/slot1-rl5-route-world.json',
    'evidence/scenarios/slot1-rl5-terrain-detours.json',
    'evidence/rl5-hero-name-capture.json')

source_hashes_before = {
    name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    for name in SOURCE_MODULES}
harness_hash_before = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

def project_module_hashes():
    result = {}
    for name, module in tuple(sys.modules.items()):
        filename = getattr(module, '__file__', None)
        if not filename:
            continue
        try:
            path = Path(filename).resolve()
            if path.suffix == '.py' and is_within(path, PROJECT) and path.is_file():
                result[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        except (OSError, RuntimeError):
            continue
    return dict(sorted(result.items()))

def host_config_hash():
    return hashlib.sha256((ROOT / 'local' / 'host.json').read_bytes()).hexdigest()

from dare_audio import DareAudioBackend
_original_audio_init = DareAudioBackend.__init__
_original_audio_close = DareAudioBackend.close
_original_audio_collect = DareAudioBackend._collect_worker
AUDIO_EVENTS = {}

def _observed_audio_init(backend, sounds_pak):
    _original_audio_init(backend, sounds_pak)
    from automation.host_paths import assert_writable_target
    backend._run_root = ATTEMPT / str(ACTIVE_ROUTE) / 'audio-workers'
    assert_writable_target(backend._run_root, label='Iteration1418 C092 DARE output')
    AUDIO_EVENTS.setdefault(ACTIVE_ROUTE, {
        'initialized': True, 'close_calls': 0, 'workers_at_close': [],
        'collector_results': [],
    })

def _observed_audio_close(backend):
    report = AUDIO_EVENTS.setdefault(ACTIVE_ROUTE, {
        'initialized': False, 'close_calls': 0, 'workers_at_close': [],
        'collector_results': [],
    })
    report['close_calls'] += 1
    before = [{'pid': process.pid, 'returncode': process.poll()}
              for process in tuple(backend._processes)]
    _original_audio_close(backend)
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        with backend._lock:
            if not backend._processes:
                break
        time.sleep(0.025)
    report['workers_at_close'].append({
        'before': before,
        'remaining': [{'pid': process.pid, 'returncode': process.poll()}
                      for process in tuple(backend._processes)],
        'results': list(backend.results),
    })

def _observed_audio_collect(backend, process, run_dir):
    _original_audio_collect(backend, process, run_dir)
    AUDIO_EVENTS.setdefault(ACTIVE_ROUTE, {
        'initialized': False, 'close_calls': 0, 'workers_at_close': [],
        'collector_results': [],
    })['collector_results'].append({
        'pid': process.pid, 'returncode': process.returncode,
        'run_dir_removed': not run_dir.exists(),
    })

DareAudioBackend.__init__ = _observed_audio_init
DareAudioBackend.close = _observed_audio_close
DareAudioBackend._collect_worker = _observed_audio_collect


user32 = ctypes.WinDLL('user32', use_last_error=True)
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
user32.GetWindowThreadProcessId.argtypes = (
    wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
user32.GetWindowThreadProcessId.restype = wintypes.DWORD
user32.GetAncestor.argtypes = (wintypes.HWND, wintypes.UINT)
user32.GetAncestor.restype = wintypes.HWND
user32.GetForegroundWindow.restype = wintypes.HWND
user32.SetForegroundWindow.argtypes = (wintypes.HWND,)
user32.SetForegroundWindow.restype = wintypes.BOOL
user32.SetCursorPos.argtypes = (wintypes.INT, wintypes.INT)
user32.SetCursorPos.restype = wintypes.BOOL
user32.GetCursorPos.argtypes = (ctypes.POINTER(wintypes.POINT),)
user32.GetCursorPos.restype = wintypes.BOOL
user32.mouse_event.argtypes = (wintypes.DWORD, wintypes.DWORD,
                               wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t)
user32.mouse_event.restype = None
user32.SendInput.argtypes = (wintypes.UINT, ctypes.c_void_p, ctypes.c_int)
user32.SendInput.restype = wintypes.UINT
user32.GetKeyboardLayout.argtypes = (wintypes.DWORD,)
user32.GetKeyboardLayout.restype = ctypes.c_void_p
user32.ActivateKeyboardLayout.argtypes = (ctypes.c_void_p, wintypes.UINT)
user32.ActivateKeyboardLayout.restype = ctypes.c_void_p
user32.GetKeyboardLayoutList.argtypes = (
    ctypes.c_int, ctypes.POINTER(ctypes.c_void_p))
user32.GetKeyboardLayoutList.restype = ctypes.c_int
kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.QueryFullProcessImageNameW.argtypes = (
    wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
    ctypes.POINTER(wintypes.DWORD))
kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
kernel32.CloseHandle.restype = wintypes.BOOL


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD),
                ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD),
                ('dwExtraInfo', ctypes.c_size_t)]


class INPUTUNION(ctypes.Union):
    _fields_ = [('ki', KEYBDINPUT), ('padding', ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _anonymous_ = ('u',)
    _fields_ = [('type', wintypes.DWORD), ('u', INPUTUNION)]


if ctypes.sizeof(INPUT) != 40:
    raise RuntimeError('unexpected Win32 INPUT size: %d' % ctypes.sizeof(INPUT))


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [('cbSize', wintypes.DWORD), ('dwTime', wintypes.DWORD)]


user32.GetLastInputInfo.argtypes = (ctypes.POINTER(LASTINPUTINFO),)
user32.GetLastInputInfo.restype = wintypes.BOOL
user32.GetWindowTextLengthW.argtypes = (wintypes.HWND,)
user32.GetWindowTextLengthW.restype = ctypes.c_int
user32.GetWindowTextW.argtypes = (wintypes.HWND, wintypes.LPWSTR, ctypes.c_int)
user32.GetWindowTextW.restype = ctypes.c_int


def current_last_input_time():
    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(info)
    if not user32.GetLastInputInfo(ctypes.byref(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    return int(info.dwTime)


def win32_window_title(hwnd):
    hwnd = int(hwnd or 0)
    if not hwnd:
        return ''
    length = int(user32.GetWindowTextLengthW(wintypes.HWND(hwnd)))
    buffer = ctypes.create_unicode_buffer(max(2, length + 1))
    user32.GetWindowTextW(wintypes.HWND(hwnd), buffer, len(buffer))
    return buffer.value


def window_process_identity(hwnd):
    hwnd = int(hwnd or 0)
    if not hwnd:
        raise RuntimeError('no HWND for process identity')
    pid = wintypes.DWORD()
    if not user32.GetWindowThreadProcessId(wintypes.HWND(hwnd), ctypes.byref(pid)) or not pid.value:
        raise ctypes.WinError(ctypes.get_last_error())
    process = kernel32.OpenProcess(0x1000, False, pid.value)
    if not process:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        image = ctypes.create_unicode_buffer(32768)
        size = wintypes.DWORD(len(image))
        if not kernel32.QueryFullProcessImageNameW(
                process, 0, image, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        return {'hwnd': hwnd, 'pid': int(pid.value), 'image_path': image.value}
    finally:
        kernel32.CloseHandle(process)


def same_process(left, right):
    return bool(left and right
                and left.get('pid') == right.get('pid')
                and left.get('image_path') == right.get('image_path'))


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


ARCHIVE_NAMES = (
    'levels.pak', 'scripts.pak', 'persons.pak', 'sdb.pak',
    'items.pak', 'sounds.pak', 'engineres.pak')


def archive_hashes(data_root):
    return {name: file_sha256(data_root / name) for name in ARCHIVE_NAMES}


def capture_observed_key_binding(self, sequence=None, func=None, add=None):
    if sequence == '<Key>' and callable(func):
        original_func = func
        def observed_on_key(event):
            keysym = getattr(event, 'keysym', '')
            probe = {
                'kind': 'tk_key_binding_event',
                'keysym': keysym,
                'keysym_num': getattr(event, 'keysym_num', None),
                'keycode': getattr(event, 'keycode', None),
                'state': getattr(event, 'state', None),
                'focus_class': None,
            }
            try:
                probe['focus_class'] = (
                    event.widget.winfo_class() if event.widget else None)
            except Exception:
                probe['focus_probe_error'] = traceback.format_exc()
            if isinstance(keysym, str) and keysym.casefold() == 'j':
                try:
                    context = inspect.getclosurevars(
                        original_func).nonlocals.get(
                            'journal_action_context_allowed')
                    probe['journal_context_before'] = (
                        context() if context else None)
                except Exception:
                    probe['probe_error'] = traceback.format_exc()
            result = original_func(event)
            probe['handler_result'] = result
            if isinstance(keysym, str) and keysym.casefold() == 'j':
                try:
                    probe['journal_window_after'] = bool(
                        route_state.get('quest_window') is not None
                        and route_state['quest_window'].winfo_exists())
                except Exception:
                    probe['window_probe_error'] = traceback.format_exc()
            key_event_log.append(probe)
            return result
        observed_on_key.__name__ = original_func.__name__
        observed_on_key.__wrapped__ = original_func
        captured_key_bindings.append((self, observed_on_key, add))
        return old_bind_all(self, sequence, observed_on_key, add)
    return old_bind_all(self, sequence, func, add)
buttons = []
button_commands = []
button_callbacks = {}
captured_key_bindings = []
old_button_init = tkinter.Button.__init__
old_mainloop = tkinter.Tk.mainloop
old_bind_all = tkinter.Misc.bind_all
route_evidence = {}
active_route = None
active_scale = None
foreground_return_hwnd = 0
foreground_return_identity = None
route_state = {}
key_event_log = []

def capture_button(self, *args, **kwargs):
    old_button_init(self, *args, **kwargs)
    buttons.append(self)
    command = kwargs.get('command')
    button_commands.append(command)
    text = str(kwargs.get('text', ''))
    code = getattr(command, '__code__', None)
    button_callbacks[id(self)] = {
        'callable': command if callable(command) else None,
        'callback_id': id(command) if callable(command) else None,
        'callback_code_id': id(code) if code is not None else None,
        'callback_defaults': tuple(getattr(command, '__defaults__', ()) or ()),
        'is_dialogue_choice': (text.startswith('[key ') or text.startswith('Choose ')),
        'parent': self.master,
    }


def capture_bind_all(self, sequence=None, func=None, add=None):
    return capture_observed_key_binding(self, sequence, func, add)


def live_button(prefix):
    for button in reversed(buttons):
        try:
            if (button.winfo_exists() and button.winfo_viewable()
                    and str(button.cget('text')).startswith(prefix)):
                return button
        except tkinter.TclError:
            pass
    raise AssertionError('live visible button not found: ' + prefix)


def live_choice(key):
    ordinary_prefix = 'Choose 0x%04X:' % key
    calculated_prefix = ('Choose calculated PORT_ONLY (native reply not observed) '
                         '0x%04X:' % key)
    for button in reversed(buttons):
        try:
            if not button.winfo_exists() or not button.winfo_viewable():
                continue
            text = str(button.cget('text'))
            if text.startswith('[key ') and '] ' in text:
                text = text.split('] ', 1)[1]
            if text.startswith(ordinary_prefix) or text.startswith(calculated_prefix):
                return button
        except tkinter.TclError:
            pass
    raise AssertionError('live visible choice button not found: 0x%04X' % key)
def digit_for_choice(page, key):
    matches = [digit for digit in (1, 2)
               if input_play._dialogue_choice_for_digit(page, digit) == key]
    if len(matches) != 1:
        raise AssertionError('choice 0x%04X maps to digits %r' % (key, matches))
    return matches[0]


def mainloop(root, *args, **kwargs):
    global route_state, key_event_log
    from ui_panel import image_point_to_frame, scaled_point_in_rect

    root.geometry('+20+20')
    run_started = datetime.now(timezone.utc).isoformat()
    events = []
    journal_events = []
    input_events = []
    button_events = []
    errors = []
    module_hashes_before = {}
    module_hashes_after = {}
    host_config_before = None
    host_config_after = None
    clock_events = {}
    key_event_log = []
    key_connection = {'handler': None, 'before_script': None, 'restored': False}
    ablation = {}
    layout_fault = {}
    stale_choice_command = {'callable': None}
    cursor_point = wintypes.POINT()
    if not user32.GetCursorPos(ctypes.byref(cursor_point)):
        raise ctypes.WinError(ctypes.get_last_error())
    cursor_before = [int(cursor_point.x), int(cursor_point.y)]
    foreground_at_mainloop = int(user32.GetForegroundWindow() or 0)
    foreground_at_mainloop_identity = (
        window_process_identity(foreground_at_mainloop)
        if foreground_at_mainloop else None)
    foreground_before = int(foreground_return_hwnd or 0)
    foreground_before_process_identity = foreground_return_identity
    input_aborted = False
    input_abort_reason = None
    last_owned_input_tick = None
    target_windows = {}
    root_hwnd = 0
    root_process_identity = None

    def top_hwnd(window):
        child = int(window.winfo_id())
        return int(user32.GetAncestor(wintypes.HWND(child), 2) or child)

    root_hwnd = top_hwnd(root)
    root_process_identity = window_process_identity(root_hwnd)
    if root_process_identity['pid'] != window_process_identity(
            int(root.winfo_id()))['pid']:
        raise AssertionError('root HWND identity does not match Tk process')

    def refuse_input(action, reason):
        nonlocal input_aborted, input_abort_reason
        input_aborted = True
        input_abort_reason = {'action': action, 'reason': str(reason)}
        raise AssertionError('%s input refused: %s' % (action, reason))

    def capture_owned_input_time():
        nonlocal last_owned_input_tick
        last_owned_input_tick = current_last_input_time()
        return last_owned_input_tick

    def foreground_gate(window, action, focus_widget=None):
        if not window.winfo_exists() or not window.winfo_viewable():
            refuse_input(action, 'target is not a visible Tk window')
        if focus_widget is not None and focus_widget.winfo_toplevel() is not window:
            refuse_input(action, 'focus widget belongs to another Toplevel')
        if window is not root and window is not state.get('quest_window'):
            refuse_input(action, 'target is not the viewer root or its live Journal window')
        ancestor = window
        while ancestor is not None and ancestor is not root:
            ancestor = getattr(ancestor, 'master', None)
        if ancestor is not root:
            refuse_input(action, 'target is not owned by the verified test viewer')
        hwnd = top_hwnd(window)
        identity = window_process_identity(hwnd)
        title = win32_window_title(hwnd)
        if not title or title != str(window.title()):
            refuse_input(action, 'Win32 title does not match the live Tk target')
        if (identity['pid'] != root_process_identity['pid']
                or identity['image_path'] != root_process_identity['image_path']):
            refuse_input(action, 'target process identity differs from the viewer')
        known = target_windows.get(hwnd)
        if known is None:
            target_windows[hwnd] = {
                'hwnd': hwnd, 'pid': identity['pid'],
                'image_path': identity['image_path'], 'title': title,
            }
        elif (known['pid'] != identity['pid']
              or known['image_path'] != identity['image_path']
              or known['title'] != title):
            refuse_input(action, 'verified HWND identity or title changed')
        foreground = int(user32.GetForegroundWindow() or 0)
        if foreground != hwnd:
            refuse_input(action, 'foreground HWND %r is not target HWND %r'
                         % (foreground, hwnd))
        foreground_identity = window_process_identity(foreground)
        if (foreground_identity['pid'] != identity['pid']
                or foreground_identity['image_path'] != identity['image_path']):
            refuse_input(action, 'foreground process identity changed')
        if last_owned_input_tick is None:
            refuse_input(action, 'owned-input baseline is not established')
        current_input_tick = current_last_input_time()
        if current_input_tick != last_owned_input_tick:
            refuse_input(action, 'unowned keyboard/pointer input detected since the prior action')
        if focus_widget is not None and window.focus_get() is not focus_widget:
            refuse_input(action, 'Tk focus is not on the requested widget')
        return hwnd, identity

    def activate_target_window(window, action):
        if window is root:
            return foreground_gate(window, action)
        if window is not state.get('quest_window'):
            refuse_input(action, 'activation target is not the live Journal window')
        if not window.winfo_exists() or not window.winfo_viewable():
            refuse_input(action, 'Journal activation target is not visible')
        foreground_gate(root, action + '-before-journal-activation')
        hwnd = top_hwnd(window)
        identity = window_process_identity(hwnd)
        title = win32_window_title(hwnd)
        if (not title or title != str(window.title())
                or identity['pid'] != root_process_identity['pid']
                or identity['image_path'] != root_process_identity['image_path']):
            refuse_input(action, 'Journal HWND/title/process identity is not verified')
        known = target_windows.get(hwnd)
        if known is not None and (known['pid'] != identity['pid']
                                  or known['image_path'] != identity['image_path']
                                  or known['title'] != title):
            refuse_input(action, 'Journal HWND identity changed before activation')
        target_windows[hwnd] = {
            'hwnd': hwnd, 'pid': identity['pid'],
            'image_path': identity['image_path'], 'title': title,
        }
        if int(user32.GetForegroundWindow() or 0) != root_hwnd:
            refuse_input(action, 'viewer root lost foreground before Journal activation')
        if not user32.SetForegroundWindow(wintypes.HWND(hwnd)):
            if int(user32.GetForegroundWindow() or 0) != hwnd:
                refuse_input(action, 'Windows refused verified Journal activation')
        if int(user32.GetForegroundWindow() or 0) != hwnd:
            refuse_input(action, 'foreground did not become the verified Journal')
        return foreground_gate(window, action + '-after-journal-activation')

    def mouse_click(window, x, y, action):
        hwnd, identity = foreground_gate(window, action + '-before-cursor')
        if not user32.SetCursorPos(int(x), int(y)):
            raise ctypes.WinError(ctypes.get_last_error())
        cursor = wintypes.POINT()
        if not user32.GetCursorPos(ctypes.byref(cursor)):
            raise ctypes.WinError(ctypes.get_last_error())
        if (int(cursor.x), int(cursor.y)) != (int(x), int(y)):
            refuse_input(action, 'cursor did not reach the verified widget center')
        # SetCursorPos is the harness-owned move to the already verified control.
        capture_owned_input_time()
        foreground_gate(window, action + '-before-button-down')
        user32.mouse_event(0x0002, 0, 0, 0, 0)
        capture_owned_input_time()
        interrupted = None
        try:
            time.sleep(0.08)
            try:
                foreground_gate(window, action + '-while-button-down')
            except Exception as exc:
                interrupted = exc
        finally:
            # Always release the harness-owned button-down, even after a gate refusal.
            if interrupted is None:
                try:
                    foreground_gate(window, action + '-before-button-up')
                except Exception as exc:
                    interrupted = exc
            user32.mouse_event(0x0004, 0, 0, 0, 0)
            if interrupted is None:
                capture_owned_input_time()
        if interrupted is not None:
            raise interrupted
        if int(user32.GetForegroundWindow() or 0) != hwnd:
            refuse_input(action, 'foreground changed after the pointer click')
        return hwnd, identity, win32_window_title(hwnd)

    def ensure_widget_visible(widget, action):
        window = widget.winfo_toplevel()
        ancestor = getattr(widget, 'master', None)
        canvas = None
        while ancestor is not None and ancestor is not window:
            if isinstance(ancestor, tkinter.Canvas):
                canvas = ancestor
                break
            ancestor = getattr(ancestor, 'master', None)
        if canvas is None:
            return None
        if canvas.winfo_toplevel() is not window:
            raise AssertionError('%s scroll canvas belongs to another window' % action)
        screen_width = int(user32.GetSystemMetrics(0))
        screen_height = int(user32.GetSystemMetrics(1))
        for step in range(80):
            root.update_idletasks()
            if not widget.winfo_exists() or not widget.winfo_viewable():
                raise AssertionError('%s widget disappeared while scrolling' % action)
            x = int(widget.winfo_rootx()) + int(widget.winfo_width()) // 2
            y = int(widget.winfo_rooty()) + int(widget.winfo_height()) // 2
            canvas_x = int(canvas.winfo_rootx())
            canvas_y = int(canvas.winfo_rooty())
            canvas_width = int(canvas.winfo_width())
            canvas_height = int(canvas.winfo_height())
            canvas_bottom = canvas_y + canvas_height
            if (0 <= x < screen_width and 0 <= y < screen_height
                    and canvas_x <= x < canvas_x + canvas_width
                    and canvas_y <= y < canvas_bottom):
                return canvas
            if (not canvas.winfo_viewable() or canvas_width <= 0
                    or canvas_height <= 0):
                raise AssertionError('%s details canvas is not visible' % action)
            before = tuple(float(value) for value in canvas.yview())
            delta = 120 if y < canvas_y else -120
            pointer = (canvas_x + canvas_width // 2,
                       canvas_y + canvas_height // 2)
            if not (0 <= pointer[0] < screen_width
                    and 0 <= pointer[1] < screen_height):
                raise AssertionError('%s scroll pointer is outside the screen' % action)
            hwnd, identity = foreground_gate(window, action + '-before-wheel')
            if not user32.SetCursorPos(*pointer):
                raise ctypes.WinError(ctypes.get_last_error())
            cursor = wintypes.POINT()
            if not user32.GetCursorPos(ctypes.byref(cursor)):
                raise ctypes.WinError(ctypes.get_last_error())
            if (int(cursor.x), int(cursor.y)) != pointer:
                refuse_input(action, 'wheel pointer did not reach the details canvas')
            capture_owned_input_time()
            foreground_gate(window, action + '-before-wheel-event')
            user32.mouse_event(0x0800, 0, 0, delta, 0)
            capture_owned_input_time()
            root.update()
            foreground_gate(window, action + '-after-wheel-event')
            after = tuple(float(value) for value in canvas.yview())
            wheel_event = {
                'action': 'reveal-' + action, 'step': step + 1,
                'wheel_delta': delta, 'yview_before': list(before),
                'yview_after': list(after), 'cursor_xy': list(pointer),
                'target_hwnd': hwnd, 'target_title': win32_window_title(hwnd),
                'target_process_identity': identity,
                'foreground_after': int(user32.GetForegroundWindow() or 0),
                'last_input_time_after': last_owned_input_tick,
            }
            scroll_events.append(wheel_event)
            input_events.append(dict(wheel_event, kind='mouse_wheel'))
            if after == before:
                raise AssertionError('%s wheel did not scroll the details canvas' % action)
        raise AssertionError('%s remained outside the visible details viewport' % action)

    def click_widget(widget, action):
        root.update_idletasks()
        window = widget.winfo_toplevel()
        if not widget.winfo_exists() or not widget.winfo_viewable():
            raise AssertionError('%s widget is not visible' % action)
        canvas = ensure_widget_visible(widget, action)
        if action in ('save-closed-initial-checkpoint',
                      'save-closed-repeat-checkpoint'):
            if canvas is None:
                raise AssertionError('%s save control has no fitted details canvas' % action)
            control_x = int(widget.winfo_rootx())
            control_y = int(widget.winfo_rooty())
            control_width = int(widget.winfo_width())
            control_height = int(widget.winfo_height())
            center_x = control_x + control_width // 2
            center_y = control_y + control_height // 2
            canvas_rect = (int(canvas.winfo_rootx()), int(canvas.winfo_rooty()),
                           int(canvas.winfo_rootx()) + int(canvas.winfo_width()),
                           int(canvas.winfo_rooty()) + int(canvas.winfo_height()))
            visible = (canvas_rect[0] <= center_x < canvas_rect[2]
                       and canvas_rect[1] <= center_y < canvas_rect[3])
            if not visible:
                raise AssertionError('%s save control center is clipped' % action)
            control_snapshot = snapshot(action + '-visible-before-click')
            visible_control_events.append({
                'action': action, 'label': str(widget.cget('text')),
                'state': str(widget.cget('state')),
                'screen_rect': [control_x, control_y, control_width, control_height],
                'details_canvas_rect': list(canvas_rect),
                'center_visible_in_canvas': visible,
                'yview': [float(value) for value in canvas.yview()],
                'screenshot': control_snapshot['screenshot'],
                'screenshot_sha256': control_snapshot['sha256'],
            })
        width = int(widget.winfo_width())
        height = int(widget.winfo_height())
        if width <= 0 or height <= 0:
            raise AssertionError('%s widget has empty geometry' % action)
        x = int(widget.winfo_rootx()) + width // 2
        y = int(widget.winfo_rooty()) + height // 2
        screen_width = int(user32.GetSystemMetrics(0))
        screen_height = int(user32.GetSystemMetrics(1))
        if not (0 <= x < screen_width and 0 <= y < screen_height):
            raise AssertionError('%s click center is outside the screen' % action)
        hwnd, identity = foreground_gate(window, action)
        hwnd, identity, title = mouse_click(window, x, y, action)
        input_events.append({'kind': 'mouse_click', 'action': action,
                             'screen_xy': [x, y], 'target_hwnd': hwnd,
                             'target_title': title,
                             'target_process_identity': identity,
                             'foreground_after': int(user32.GetForegroundWindow() or 0),
                             'last_input_time_after': last_owned_input_tick})

    def send_digit(action, digit, expected_key=None, focus_window=None,
                   focus_widget=None):
        nonlocal last_owned_input_tick
        scan_codes = {1: 0x02, 2: 0x03, 3: 0x04}
        if digit not in scan_codes:
            raise AssertionError('test digit is outside the bounded scan set')
        target_window = root if focus_window is None else focus_window
        page = state.get('dialogue_page')
        selected = input_play._dialogue_choice_for_digit(page, digit)
        if expected_key is not None and selected != expected_key:
            raise AssertionError('%s maps to %r, expected %r'
                                 % (action, selected, expected_key))
        hwnd, identity = foreground_gate(target_window, action, focus_widget)
        focus = target_window.focus_get()
        scan = scan_codes[digit]
        down = INPUT()
        down.type = 1
        down.ki = KEYBDINPUT(0, scan, 0x0008, 0, 0)
        up = INPUT()
        up.type = 1
        up.ki = KEYBDINPUT(0, scan, 0x000A, 0, 0)
        items = (INPUT * 2)(down, up)
        foreground_gate(target_window, action + '-immediately-before-send', focus_widget)
        sent = int(user32.SendInput(2, ctypes.cast(items, ctypes.c_void_p),
                                    ctypes.sizeof(INPUT)))
        if sent != 2:
            raise ctypes.WinError(ctypes.get_last_error())
        last_owned_input_tick = current_last_input_time()
        input_events.append({
            'kind': 'keyboard_sendinput', 'action': action, 'digit': digit,
            'scan_code': '0x%02X' % scan, 'keyeventf_scancode': True,
            'down_up_count': sent,
            'display_keys_before': [] if not isinstance(page, dict)
                                   else list(page.get('display_keys', ())),
            'selectable_keys_before': [] if not isinstance(page, dict)
                                       else list(page.get('selectable_keys', ())),
            'calculated_current_row': None if selected is None else hex(selected),
            'focus_class': None if focus is None else focus.winfo_class(),
            'target_hwnd': hwnd, 'target_title': win32_window_title(hwnd),
            'target_process_identity': identity,
            'foreground_after': int(user32.GetForegroundWindow() or 0),
            'last_input_time_after': last_owned_input_tick})
        if int(user32.GetForegroundWindow() or 0) != hwnd:
            refuse_input(action, 'foreground changed during keyboard injection')
        root.update()

    def send_virtual_key(action, virtual_key, keysym):
        nonlocal last_owned_input_tick
        hwnd, identity = foreground_gate(root, action)
        focus = root.focus_get()
        if focus is None or focus.winfo_toplevel() is not root:
            refuse_input(action, 'lacks primary-window Tk focus')
        down = INPUT()
        down.type = 1
        down.ki = KEYBDINPUT(virtual_key, 0, 0, 0, 0)
        up = INPUT()
        up.type = 1
        up.ki = KEYBDINPUT(virtual_key, 0, 0x0002, 0, 0)
        items = (INPUT * 2)(down, up)
        foreground_gate(root, action + '-immediately-before-send')
        sent = int(user32.SendInput(2, ctypes.cast(items, ctypes.c_void_p),
                                    ctypes.sizeof(INPUT)))
        if sent != 2:
            raise ctypes.WinError(ctypes.get_last_error())
        last_owned_input_tick = current_last_input_time()
        input_events.append({
            'kind': 'keyboard_sendinput', 'action': action,
            'virtual_key': '0x%02X' % virtual_key, 'keysym': keysym,
            'down_up_count': sent, 'target_hwnd': hwnd,
            'target_title': win32_window_title(hwnd),
            'target_process_identity': identity,
            'foreground_after': int(user32.GetForegroundWindow() or 0),
            'last_input_time_after': last_owned_input_tick})
        if int(user32.GetForegroundWindow() or 0) != hwnd:
            refuse_input(action, 'foreground changed during keyboard injection')
        root.update()

    def send_english_letter(action, virtual_key, keysym):
        nonlocal last_owned_input_tick
        hwnd, identity = foreground_gate(root, action)
        focus = root.focus_get()
        if focus is None or focus.winfo_toplevel() is not root:
            refuse_input(action, 'lacks primary-window Tk focus')
        layout_before = int(user32.GetKeyboardLayout(0) or 0)
        layout_count = int(user32.GetKeyboardLayoutList(0, None))
        layout_handles = (ctypes.c_void_p * layout_count)()
        user32.GetKeyboardLayoutList(layout_count, layout_handles)
        english_layout = next(
            (int(value) for value in layout_handles
             if value and int(value) & 0xFFFF == 0x0409), None)
        if english_layout is None:
            raise AssertionError('English keyboard layout is not already loaded')
        activated_from = int(user32.ActivateKeyboardLayout(english_layout, 0) or 0)
        if activated_from != layout_before:
            raise AssertionError('thread keyboard-layout activation changed unexpectedly')
        layout_during = int(user32.GetKeyboardLayout(0) or 0)
        if layout_during != english_layout:
            user32.ActivateKeyboardLayout(layout_before, 0)
            raise AssertionError('English thread layout did not become active')
        down = INPUT()
        down.type = 1
        down.ki = KEYBDINPUT(virtual_key, 0, 0, 0, 0)
        up = INPUT()
        up.type = 1
        up.ki = KEYBDINPUT(virtual_key, 0, 0x0002, 0, 0)
        items = (INPUT * 2)(down, up)
        sent = 0
        restore_from = 0
        layout_after = 0
        try:
            foreground_gate(root, action + '-immediately-before-send')
            sent = int(user32.SendInput(
                2, ctypes.cast(items, ctypes.c_void_p), ctypes.sizeof(INPUT)))
            if sent == 2:
                last_owned_input_tick = current_last_input_time()
                root.update()
        finally:
            restore_from = int(user32.ActivateKeyboardLayout(layout_before, 0) or 0)
            layout_after = int(user32.GetKeyboardLayout(0) or 0)
            input_events.append({
                'kind': 'keyboard_sendinput', 'action': action,
                'virtual_key': '0x%02X' % virtual_key, 'keysym': keysym,
                'down_up_count': sent,
                'keyboard_layout_before': hex(layout_before),
                'keyboard_layout_during': hex(layout_during),
                'keyboard_layout_after': hex(layout_after),
                'keyboard_layout_restored': layout_after == layout_before,
                'layout_restore_returned': hex(restore_from),
                'english_layout_was_preloaded': True,
                'focus_class': focus.winfo_class(),
                'target_hwnd': hwnd, 'target_title': win32_window_title(hwnd),
                'target_process_identity': identity,
                'foreground_after': int(user32.GetForegroundWindow() or 0),
                'last_input_time_after': last_owned_input_tick})
        if layout_after != layout_before:
            raise AssertionError('thread keyboard layout was not restored')
        if sent != 2:
            raise ctypes.WinError(ctypes.get_last_error())
        if int(user32.GetForegroundWindow() or 0) != hwnd:
            refuse_input(action, 'foreground changed during keyboard injection')

    def send_j(action):
        send_english_letter(action, 0x4A, 'j')

    def journal_text():
        body = state.get('quest_body')
        return None if body is None else body.get('1.0', 'end-1c')

    def journal_visible():
        window = state.get('quest_window')
        return bool(window is not None and window.winfo_exists()
                    and window.winfo_viewable())

    def choice_widget_inventory(page):
        state_widgets = tuple(state.get('dialogue_choice_buttons') or ())
        frame = state_widgets[0].master if state_widgets else None
        if frame is None:
            for metadata in reversed(tuple(button_callbacks.values())):
                if not metadata.get('is_dialogue_choice'):
                    continue
                candidate = metadata.get('parent')
                try:
                    if candidate is not None and candidate.winfo_exists():
                        frame = candidate
                        break
                except tkinter.TclError:
                    continue

        display_keys = tuple(page.get('display_keys', ())) if page is not None else ()
        selectable_keys = tuple(page.get('selectable_keys', ())) if page is not None else ()
        selectable = set(selectable_keys)
        expected_keys = [key for key in display_keys[1:] if key in selectable]

        def record_widget(widget):
            metadata = button_callbacks.get(id(widget), {})
            defaults = tuple(metadata.get('callback_defaults', ()))
            result = {
                'tk_path': str(widget),
                'python_object_id': id(widget),
                'is_dialogue_choice': bool(metadata.get('is_dialogue_choice')),
                'callback_python_id': metadata.get('callback_id'),
                'callback_code_id': metadata.get('callback_code_id'),
                'callback_defaults': list(defaults),
                'callback_selected_key': defaults[0] if defaults else None,
                'callback_epoch': defaults[1] if len(defaults) > 1 else None,
                'exists': False,
            }
            try:
                exists = bool(widget.winfo_exists())
            except tkinter.TclError:
                exists = False
            result['exists'] = exists
            if not exists:
                return result
            try:
                is_button = isinstance(widget, tkinter.Button)
                screen_x = int(widget.winfo_rootx())
                screen_y = int(widget.winfo_rooty())
                width = int(widget.winfo_width())
                height = int(widget.winfo_height())
                result.update({
                    'widget_class': str(widget.winfo_class()),
                    'native_winfo_id': int(widget.winfo_id()),
                    'is_button': is_button,
                    'parent_tk_path': str(widget.master),
                    'manager': str(widget.winfo_manager()),
                    'mapped': bool(widget.winfo_ismapped()),
                    'viewable': bool(widget.winfo_viewable()),
                    'screen_rect': [screen_x, screen_y, width, height],
                    'local_rect': [int(widget.winfo_x()), int(widget.winfo_y()), width, height],
                    'text': str(widget.cget('text')) if is_button else None,
                    'state': str(widget.cget('state')) if is_button else None,
                    'callback_command_tcl_id': str(widget.cget('command')) if is_button else None,
                })
            except tkinter.TclError as exc:
                result['probe_error'] = str(exc)
            return result

        if frame is None:
            return {
                'frame': None,
                'state_widget_records': [record_widget(widget) for widget in state_widgets],
                'frame_child_records': [],
                'frame_button_records': [],
                'state_widget_paths': [str(widget) for widget in state_widgets],
                'frame_button_paths': [],
                'expected_selectable_keys': expected_keys,
            }

        try:
            frame_exists = bool(frame.winfo_exists())
        except tkinter.TclError:
            frame_exists = False
        if frame_exists:
            frame_screen_rect = [
                int(frame.winfo_rootx()), int(frame.winfo_rooty()),
                int(frame.winfo_width()), int(frame.winfo_height())]
            frame_record = {
                'tk_path': str(frame),
                'python_object_id': id(frame),
                'native_winfo_id': int(frame.winfo_id()),
                'widget_class': str(frame.winfo_class()),
                'exists': True,
                'mapped': bool(frame.winfo_ismapped()),
                'viewable': bool(frame.winfo_viewable()),
                'manager': str(frame.winfo_manager()),
                'screen_rect': frame_screen_rect,
            }
            children = tuple(frame.winfo_children())
        else:
            frame_screen_rect = None
            frame_record = {
                'tk_path': str(frame), 'python_object_id': id(frame), 'exists': False}
            children = ()
        child_records = [record_widget(widget) for widget in children]
        button_records = [record for record in child_records if record.get('is_button')]
        return {
            'frame': frame_record,
            'state_widget_records': [record_widget(widget) for widget in state_widgets],
            'frame_child_records': child_records,
            'frame_button_records': button_records,
            'state_widget_paths': [str(widget) for widget in state_widgets],
            'frame_button_paths': [record['tk_path'] for record in button_records],
            'expected_selectable_keys': expected_keys,
        }

    def choice_settle_region(image, inventory, root_box):
        frame = inventory.get('frame')
        if not frame or not frame.get('exists') or frame.get('screen_rect') is None:
            return None
        root_left, root_top, root_right, root_bottom = root_box
        frame_left, frame_top, frame_width, frame_height = frame['screen_rect']
        row_heights = [row['screen_rect'][3]
                       for row in inventory.get('frame_button_records', ())
                       if row.get('exists') and row.get('screen_rect')]
        extension = max([1] + row_heights) * 3
        left = max(root_left, frame_left)
        top = max(root_top, frame_top)
        right = min(root_right, frame_left + frame_width)
        bottom = min(root_bottom, frame_top + frame_height + extension)
        if right <= left or bottom <= top:
            return None
        root_width = max(1, root_right - root_left)
        root_height = max(1, root_bottom - root_top)
        scale_x = image.width / float(root_width)
        scale_y = image.height / float(root_height)
        pixel_box = (
            int(round((left - root_left) * scale_x)),
            int(round((top - root_top) * scale_y)),
            int(round((right - root_left) * scale_x)),
            int(round((bottom - root_top) * scale_y)),
        )
        region = image.crop(pixel_box).convert('RGB')
        return {
            'purpose': 'settlement-only pixel stability; full-root captures remain unmodified',
            'full_root_capture_retained': True,
            'screen_bbox': [left, top, right, bottom],
            'pixel_bbox': list(pixel_box),
            'size': [int(region.width), int(region.height)],
            'pixels_sha256': hashlib.sha256(region.tobytes()).hexdigest(),
            'extra_button_row_heights_included': 3,
        }

    def snapshot(name):
        root.update_idletasks()
        hwnd, identity = foreground_gate(root, 'capture-' + name)
        box = (root.winfo_rootx(), root.winfo_rooty(),
               root.winfo_rootx() + root.winfo_width(),
               root.winfo_rooty() + root.winfo_height())
        page = state.get('dialogue_page')
        choice_inventory = choice_widget_inventory(page)
        owner = state.get('current_person_owner')
        owner_row = None if owner is None else owner.current_owner
        delivery = state.get('dialogue_delivery')
        quests = state.get('current_quests')
        diary = state.get('current_diary')
        movement = ctx.get('movement')
        viewport = ctx.get('viewport')
        path = ATTEMPT / active_route / (name + '.png')
        path.parent.mkdir(parents=True, exist_ok=True)
        image = ImageGrab.grab(bbox=box)
        image.save(path)
        settle_region = choice_settle_region(image, choice_inventory, box)
        event = {
            'name': name,
            'screenshot': path.relative_to(PROJECT).as_posix(),
            'sha256': sha256(path),
            'screenshot_size': [int(image.width), int(image.height)],
            'root_screen_bbox': list(box),
            'capture_pixels_sha256': hashlib.sha256(
                image.convert('RGB').tobytes()).hexdigest(),
            'choice_settle_region': settle_region,
            'requested_scale': active_scale,
            'display_size': holder.get('display_size'),
            'source_frame_size': holder.get('pre_fit_size'),
            'dialogue_admission': state.get('dialogue_admission'),
            'game_clock_snapshot': (None if state.get('game_clock') is None
                                    else list(state['game_clock'].snapshot())),
            'game_clock_active': (None if state.get('game_clock') is None
                                  else state['game_clock'].active),
            'game_clock_last_tick': (None if state.get('game_clock') is None
                                     else state['game_clock'].last_tick),
            'capture_target_hwnd': hwnd,
            'capture_target_title': win32_window_title(hwnd),
            'capture_target_process_identity': identity,
            'dialogue_index': state.get('dialogue_index'),
            'dialogue_page_kind': state.get('dialogue_page_kind'),
            'dialogue_callback_epoch': state.get('dialogue_callback_epoch'),
            'page_epoch': {
                'dialogue_index': state.get('dialogue_index'),
                'dialogue_page_kind': state.get('dialogue_page_kind'),
                'page_object_id': None if page is None else id(page),
                'dialogue_callback_epoch': state.get('dialogue_callback_epoch'),
                'delivery_generation': None if delivery is None else delivery.generation,
                'delivery_active': None if delivery is None else delivery.active,
                'presentation_cached_id': presentation.cached_id,
                'presentation_mirror_id': presentation.mirror_id,
                'presentation_closed': presentation.closed,
            },
            'choice_widget_inventory': choice_inventory,
            'keys': [] if page is None else list(page.get('keys', ())),
            'display_keys': [] if page is None else list(page.get('display_keys', ())),
            'lines': [] if page is None else list(page.get('lines', ())),
            'selectable_keys': [] if page is None else list(page.get('selectable_keys', ())),
            'script_state': dict(state.get('script_state') or {}),
            'owner': None if owner_row is None else asdict(owner_row),
            'owner_ref1019_count': (None if owner_row is None
                                    else owner_row.count_reference(1019)),
            'owner_money': None if owner_row is None else owner_row.money,
            'quest_pending': None if quests is None else quests.notification_count,
            'quest_roots': [] if quests is None else [asdict(row) for row in quests.roots],
            'diary_roots': [] if diary is None else [asdict(row) for row in diary.roots],
            'delivery_generation': None if delivery is None else delivery.generation,
            'delivery_active': None if delivery is None else delivery.active,
            'presentation_cached_id': presentation.cached_id,
            'presentation_mirror_id': presentation.mirror_id,
            'presentation_closed': presentation.closed,
            'journal_text': journal_text(),
            'journal_visible': journal_visible(),
            'dialogue_error': state.get('dialogue_error'),
            'walking': state.get('walking'),
            'done': state.get('done'),
            'scene_changed': state.get('scene_changed'),
            'inventory_visible': state.get('inventory_visible'),
            'speaker': None if page is None else page.get('speaker'),
            'state_writes': [] if page is None else list(page.get('state_writes', ())),
            'item_commands': [] if page is None else list(page.get('item_commands', ())),
            'deferred_commands': [] if page is None else list(page.get('deferred_commands', ())),
            'close_requested': False if page is None else page.get('close_requested'),
            'player_position': (None if ctx.get('player') is None else
                                [int(ctx['player'].x), int(ctx['player'].y)]),
            'camera': repr(getattr(movement, 'camera', None)),
            'viewport_offset': (list(viewport.get('offset', ()))
                                if isinstance(viewport, dict) else None),
        }
        events.append(event)
        return event

    def validate_choice_observation(event, expected_keys, expected_generation,
                                    forbidden_keys=()):
        page = event.get('choice_widget_inventory') or {}
        if event.get('selectable_keys') != list(expected_keys):
            raise AssertionError('%s selectable keys %r != %r' % (
                event.get('name'), event.get('selectable_keys'), list(expected_keys)))
        display_keys = event.get('display_keys') or []
        selectable = set(event.get('selectable_keys') or ())
        derived = [key for key in display_keys[1:] if key in selectable]
        if derived != list(expected_keys) or page.get('expected_selectable_keys') != list(expected_keys):
            raise AssertionError('%s page does not offer the exact expected controls' % event.get('name'))
        epoch = event.get('page_epoch') or {}
        if type(epoch.get('dialogue_callback_epoch')) is not int:
            raise AssertionError('%s has no live dialogue callback epoch' % event.get('name'))
        if epoch.get('delivery_generation') != expected_generation or epoch.get('delivery_active') is not True:
            raise AssertionError('%s delivery epoch is not the expected active generation' % event.get('name'))
        if (epoch.get('presentation_cached_id') != expected_generation
                or epoch.get('presentation_mirror_id') != expected_generation
                or epoch.get('presentation_closed') is not False):
            raise AssertionError('%s presentation epoch does not match its delivery' % event.get('name'))
        frame = page.get('frame')
        if not frame or not frame.get('exists') or not frame.get('mapped') or not frame.get('viewable'):
            raise AssertionError('%s choice frame is not live and visible' % event.get('name'))
        state_records = page.get('state_widget_records') or []
        button_records = page.get('frame_button_records') or []
        if any(not record.get('exists') for record in state_records):
            raise AssertionError('%s state choice list contains a dead widget' % event.get('name'))
        if set(page.get('state_widget_paths') or ()) != set(page.get('frame_button_paths') or ()):
            raise AssertionError('%s state choice list differs from all live frame buttons' % event.get('name'))
        if len(page.get('frame_child_records') or ()) != len(button_records):
            raise AssertionError('%s choice frame contains a non-button child' % event.get('name'))
        if len({row.get('native_winfo_id') for row in button_records}) != len(button_records):
            raise AssertionError('%s choice widgets do not have unique native IDs' % event.get('name'))
        if len({row.get('callback_python_id') for row in button_records}) != len(button_records):
            raise AssertionError('%s choice callbacks do not have unique identities' % event.get('name'))
        ordered = sorted(button_records, key=lambda row: (
            (row.get('screen_rect') or [0, 0])[1],
            (row.get('screen_rect') or [0, 0])[0]))
        actual_keys = [row.get('callback_selected_key') for row in ordered]
        if actual_keys != list(expected_keys):
            raise AssertionError('%s live button callbacks %r != %r' % (
                event.get('name'), actual_keys, list(expected_keys)))
        epoch_value = epoch['dialogue_callback_epoch']
        root_left, root_top, root_right, root_bottom = event['root_screen_bbox']
        for row in ordered:
            if (not row.get('is_dialogue_choice') or row.get('state') != 'normal'
                    or not row.get('mapped') or not row.get('viewable')
                    or row.get('manager') != 'pack'):
                raise AssertionError('%s has a non-live or non-enabled choice button: %r' % (
                    event.get('name'), row))
            if row.get('callback_epoch') != epoch_value or row.get('callback_python_id') is None:
                raise AssertionError('%s button callback belongs to another page epoch' % event.get('name'))
            if not row.get('callback_command_tcl_id'):
                raise AssertionError('%s button lacks its registered Tk command' % event.get('name'))
            key = row.get('callback_selected_key')
            if '0x%04X:' % key not in (row.get('text') or ''):
                raise AssertionError('%s button text and callback key disagree' % event.get('name'))
            rect = row.get('screen_rect') or [0, 0, 0, 0]
            x, y, width, height = rect
            if (width <= 0 or height <= 0 or x < root_left or y < root_top
                    or x + width > root_right or y + height > root_bottom):
                raise AssertionError('%s choice geometry is outside its full capture' % event.get('name'))
        joined_text = '\n'.join(row.get('text') or '' for row in ordered).upper()
        for key in forbidden_keys:
            if '0x%04X' % key in joined_text:
                raise AssertionError('%s unexpectedly retains forbidden choice text 0x%04X' % (
                    event.get('name'), key))
        if not event.get('choice_settle_region'):
            raise AssertionError('%s screenshot lacks the expanded choice settle region' % event.get('name'))
        return actual_keys

    def observe_settled_choice_page(name, expected_keys, expected_generation,
                                    continuation, forbidden_keys=()):
        samples = []
        initial_delay_ms = 250
        interval_ms = 150
        max_samples = 12

        def take_sample():
            try:
                if not root.winfo_exists():
                    return
            except tkinter.TclError:
                return
            sample_name = '%s-settle-%02d' % (name, len(samples) + 1)
            event = snapshot(sample_name)
            actual_keys = validate_choice_observation(
                event, expected_keys, expected_generation, forbidden_keys)
            signature = json.dumps({
                'page_epoch': event.get('page_epoch'),
                'keys': event.get('keys'),
                'display_keys': event.get('display_keys'),
                'lines': event.get('lines'),
                'selectable_keys': event.get('selectable_keys'),
                'choice_widget_inventory': event.get('choice_widget_inventory'),
            }, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
            region_hash = event['choice_settle_region']['pixels_sha256']
            sample_record = {
                'capture_name': event['name'],
                'screenshot': event['screenshot'],
                'screenshot_sha256': event['sha256'],
                'full_capture_pixels_sha256': event['capture_pixels_sha256'],
                'choice_region_pixels_sha256': region_hash,
                'page_widget_signature_sha256': hashlib.sha256(
                    signature.encode('utf-8')).hexdigest(),
            }
            if samples:
                previous = samples[-1]
                same_state = previous['signature'] == signature
                same_pixels = previous['region_hash'] == region_hash
                if same_state and same_pixels:
                    event['capture_name'] = event['name']
                    event['name'] = name
                    event['settled_choice_observation'] = {
                        'method': 'two identical expanded-choice-region captures in the ordinary outer Tk mainloop',
                        'initial_delay_ms': initial_delay_ms,
                        'inter_sample_delay_ms': interval_ms,
                        'sample_count': len(samples) + 1,
                        'page_widget_epoch_stable': True,
                        'choice_region_pixels_stable': True,
                        'full_root_captures_retained': [
                            previous['record']['screenshot'], event['screenshot']],
                        'sample_records': [previous['record'], sample_record],
                        'expected_choice_keys': list(expected_keys),
                        'observed_choice_keys': actual_keys,
                        'forbidden_keys': list(forbidden_keys),
                        'full_root_screenshots_not_cropped_or_modified': True,
                    }
                    continuation(event)
                    return
            samples.append({
                'signature': signature,
                'region_hash': region_hash,
                'record': sample_record,
            })
            if len(samples) >= max_samples:
                raise AssertionError('%s did not settle within %d outer-loop samples' % (
                    name, max_samples))
            root.after(interval_ms, lambda: guarded(take_sample))

        root.after(initial_delay_ms, lambda: guarded(take_sample))

    def journal_capture(name):
        window = state.get('quest_window')
        if not journal_visible():
            raise AssertionError('%s Journal window is not visible' % name)
        activate_target_window(window, 'capture-' + name)
        hwnd, identity = foreground_gate(window, 'capture-' + name)
        window.update_idletasks()
        box = (window.winfo_rootx(), window.winfo_rooty(),
               window.winfo_rootx() + window.winfo_width(),
               window.winfo_rooty() + window.winfo_height())
        path = ATTEMPT / active_route / (name + '.png')
        image = ImageGrab.grab(bbox=box)
        image.save(path)
        return {'name': name, 'text': journal_text(),
                'screenshot': path.relative_to(PROJECT).as_posix(),
                'sha256': sha256(path), 'window_identity': identity,
                'window_title': win32_window_title(hwnd),
                'foreground_hwnd': int(user32.GetForegroundWindow() or 0)}

    def state_signature(event):
        fields = ('dialogue_index', 'dialogue_page_kind', 'dialogue_admission',
                  'keys', 'display_keys', 'selectable_keys', 'script_state',
                  'owner', 'owner_ref1019_count', 'owner_money', 'quest_pending',
                  'quest_roots', 'diary_roots', 'delivery_generation',
                  'delivery_active', 'dialogue_callback_epoch',
                  'presentation_cached_id', 'presentation_mirror_id',
                  'presentation_closed', 'walking', 'done', 'scene_changed',
                  'inventory_visible', 'camera', 'viewport_offset',
                  'player_position', 'game_clock_active')
        return {field: event.get(field) for field in fields}

    def refused_digit(action, digit, focus_window=None, focus_widget=None):
        before = snapshot('before-' + action)
        send_digit(action, digit, focus_window=focus_window,
                   focus_widget=focus_widget)
        after = snapshot('after-' + action)
        if state_signature(before) != state_signature(after):
            raise AssertionError('%s changed the supported session' % action)
        return before, after

    def guarded(fn):
        try:
            fn()
        except Exception:
            errors.append(traceback.format_exc())
            try:
                root.destroy()
            except tkinter.TclError:
                pass

    def report_callback_exception(exc_type, exc_value, tb):
        errors.append(''.join(traceback.format_exception(exc_type, exc_value, tb)))
        try:
            root.destroy()
        except tkinter.TclError:
            pass

    root.report_callback_exception = report_callback_exception

    def later(fn, delay=450):
        root.after(delay, lambda: guarded(fn))

    def choose(key, next_fn):
        button = live_choice(key)
        button_events.append({'route': active_route, 'scale': active_scale,
                              'choice': hex(key), 'input': 'Win32 pointer'})
        click_widget(button, 'dialogue-choice-%04x' % key)
        later(next_fn)

    checkpoint_dir = ATTEMPT / active_route / 'checkpoints'
    checkpoint_initial_path = checkpoint_dir / 'closed_initial.json'
    checkpoint_repeat_path = checkpoint_dir / 'closed_repeat.json'
    for checkpoint_path in (checkpoint_initial_path, checkpoint_repeat_path):
        assert_writable_target(checkpoint_path, label='Iteration1412 C089 checkpoint')
        if checkpoint_path.exists():
            raise RuntimeError('checkpoint output already exists: %s' % checkpoint_path)
    checkpoint_events = []
    checkpoint_failures = []
    page_refusal = {}
    stale_callback_event = {}
    inventory_events = []
    pan_events = []
    scroll_events = []
    visible_control_events = []
    fault_state = {'original': None, 'wrapper': None}
    repeat_page_event = {}
    closed_event = {}
    closed_repeat_event = {}
    loaded_initial_event = {}
    saved_initial_bytes = None
    saved_repeat_bytes = None
    load_button_widget = None
    save_button_widget = None

    def checkpoint_callback(button):
        record = button_callbacks.get(id(button))
        callback = None if record is None else record.get('callable')
        if not callable(callback):
            raise AssertionError('checkpoint control has no captured Python callback')
        return callback

    def checkpoint_status_widget(button):
        callback = checkpoint_callback(button)
        label = inspect.getclosurevars(callback).nonlocals.get(
            'checkpoint_status_label')
        if label is None or not label.winfo_exists():
            raise AssertionError('checkpoint status label is not live')
        return label

    def checkpoint_path_cell(callback):
        names = tuple(callback.__code__.co_freevars)
        if 'checkpoint_path' not in names or callback.__closure__ is None:
            raise AssertionError('checkpoint callback does not capture its configured path')
        return callback.__closure__[names.index('checkpoint_path')]

    def set_checkpoint_path(path):
        path = Path(path).resolve()
        assert_writable_target(path, label='Iteration1412 C089 active checkpoint path')
        load_button = live_button('Load calculated Kotar checkpoint')
        save_button = live_button('Save calculated Kotar checkpoint')
        cells = []
        for button in (load_button, save_button):
            cell = checkpoint_path_cell(checkpoint_callback(button))
            if all(cell is not existing for existing in cells):
                cells.append(cell)
        for cell in cells:
            cell.cell_contents = str(path)
        if any(cell.cell_contents != str(path) for cell in cells):
            raise AssertionError('ordinary save/load controls did not share the selected path')
        return load_button, save_button, str(path)

    def phase_signature(event):
        fields = ('dialogue_admission', 'dialogue_index', 'dialogue_page_kind',
                  'script_state', 'owner', 'owner_ref1019_count', 'owner_money',
                  'quest_pending', 'quest_roots', 'diary_roots',
                  'delivery_active', 'presentation_closed')
        return {field: event.get(field) for field in fields}

    def page_refusal_check():
        button = live_button('Load waits for a drained closed Kotar session')
        if str(button.cget('state')) != 'disabled':
            raise AssertionError('Load control is not visibly disabled on an active page')
        callback = checkpoint_callback(button)
        status = checkpoint_status_widget(button)
        before = snapshot('before-active-page-load-handler-refusal')
        if checkpoint_initial_path.exists():
            raise AssertionError('active-page refusal unexpectedly has a checkpoint file')
        callback()
        after = snapshot('after-active-page-load-handler-refusal')
        text = str(status.cget('text'))
        if state_signature(before) != state_signature(after):
            raise AssertionError('direct active-page load refusal changed supported session state')
        if not text.startswith('Load refused:') or 'supported closed boundary' not in text:
            raise AssertionError('active-page handler did not publish the named refusal: %r' % text)
        if checkpoint_initial_path.exists():
            raise AssertionError('active-page refusal created a checkpoint file')
        page_refusal.update({
            'visible_button_text': str(button.cget('text')),
            'visible_button_state': str(button.cget('state')),
            'button_id': id(button), 'callback_id': id(callback),
            'direct_handler_called': True, 'status_text': text,
            'state_unchanged': True, 'checkpoint_path_absent': True,
            'before_screenshot': before['screenshot'],
            'after_screenshot': after['screenshot'],
        })

    def initial_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x40A2, 0x3551], page
        def continue_initial(_event):
            page_refusal_check()
            choose(0x3551, second_page)
        observe_settled_choice_page(
            'initial-page-before-3551', [0x3551], 1, continue_initial)

    def second_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x31A7, 0x3AAD, 0x31AD], page
        assert page.get('selectable_keys') == [0x3AAD, 0x31AD], page
        def continue_second(_event):
            live_choice(0x3AAD)
            choose(0x3AAD, terminal_page)
        observe_settled_choice_page(
            'stage2-source-page-before-3aad', [0x3AAD, 0x31AD], 2, continue_second)

    def terminal_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x3B2F, 0x3583], page
        assert page['calculated_only_selectable_keys'] == [0x3583], page
        def continue_farewell(_event):
            choose(0x3583, await_closed)
        observe_settled_choice_page(
            'farewell-before-3583', [0x3583], 3, continue_farewell,
            forbidden_keys=(0x31AD,))

    def await_closed():
        quests = state.get('current_quests')
        if quests is None:
            raise AssertionError('Kotar quest session disappeared')
        if quests.notification_count:
            later(await_closed, 200)
            return
        event = snapshot('closed-initial-after-settlement')
        closed_event.clear()
        closed_event.update(event)
        assert event['presentation_closed'] is True and event['dialogue_index'] is None, event
        assert event['dialogue_admission'] == 'closed_initial', event
        assert event['script_state'].get('Kotar_povtor') == 1.0, event
        assert event['script_state']['L1_Svetlograd_s1_MainQuest'] == 1.0, event
        assert event['script_state']['L1_Svetlograd_n1_GetWeapon'] == 0.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0 and event['quest_roots'], event
        diary = state['current_diary']
        matches = [row for row in diary.roots if row.key == 482]
        assert len(matches) == 1, diary
        assert matches[0].date_words == (1124, 5, 11), matches[0]
        assert matches[0].children == (483,), matches[0]
        assert quests.pending == (), quests
        send_j('open-earned-journal-key')
        later(earned_journal_opened)

    def earned_journal_opened():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('actual J did not open the dated earned Journal')
        journal_events.append(journal_capture('journal-earned-opened-by-j'))
        click_widget(live_button('Close journal'), 'close-earned-journal-after-open')
        later(reopen_earned_journal)

    def reopen_earned_journal():
        if state.get('quest_window') is not None or state.get('quest_body') is not None:
            raise AssertionError('Journal must close before same-session J reopen')
        send_j('reopen-earned-journal-key')
        later(restored_journal_opened)

    def restored_journal_opened():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('actual J did not reopen the same dated Journal')
        journal_events.append(journal_capture('journal-earned-reopened-by-j'))
        click_widget(live_button('Close journal'), 'close-earned-journal-after-reopen')
        later(save_closed_initial)

    def save_closed_initial():
        nonlocal save_button_widget
        load_button, save_button, _path = set_checkpoint_path(checkpoint_initial_path)
        if str(save_button.cget('state')) != 'normal' or str(load_button.cget('state')) != 'normal':
            raise AssertionError('closed_initial checkpoint actions are not enabled')
        save_button_widget = save_button
        click_widget(save_button, 'save-closed-initial-checkpoint')
        later(check_closed_initial_saved)

    def check_closed_initial_saved():
        nonlocal saved_initial_bytes
        if not checkpoint_initial_path.is_file():
            raise AssertionError('ordinary Save control did not publish closed_initial bytes')
        saved_initial_bytes = checkpoint_initial_path.read_bytes()
        if not saved_initial_bytes:
            raise AssertionError('closed_initial checkpoint is empty')
        status = checkpoint_status_widget(save_button_widget)
        status_text = str(status.cget('text'))
        if not status_text.startswith('Saved ') or 'not a native save' not in status_text:
            raise AssertionError('visible save status did not identify the PORT_ONLY checkpoint')
        event = snapshot('closed-initial-after-save')
        checkpoint_events.append({
            'kind': 'save', 'phase': 'closed_initial',
            'path': checkpoint_initial_path.relative_to(PROJECT).as_posix(),
            'size': len(saved_initial_bytes),
            'sha256': hashlib.sha256(saved_initial_bytes).hexdigest(),
            'status_text': status_text, 'state': phase_signature(event),
            'screenshot': event['screenshot'],
        })
        start_first_repeat()

    def start_first_repeat():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal must be closed before retained repeat')
        button = live_button('Open admitted retained-state Kotar repeat')
        if str(button.cget('state')) != 'normal':
            raise AssertionError('closed_initial repeat admission is not enabled')
        click_widget(button, 'open-first-admitted-retained-repeat')
        later(first_repeat_page)

    def first_repeat_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x3203, 0x321A], page
        assert page['lines'] == ['Не задерживайся здесь. ', 'Да, учитель...'], page
        assert state['dialogue_admission'] == 'retained_repeat', state
        assert not page['state_writes'] and not page['item_commands'], page
        assert not page['deferred_commands'] and not page['close_requested'], page
        owner = state['current_person_owner'].current_owner
        assert owner.count_reference(1019) == 1 and owner.money == 1000, owner
        assert state['current_quests'].notification_count == 0
        def continue_repeat(event):
            repeat_page_event.clear()
            repeat_page_event.update(event)
            button = live_choice(0x321A)
            stale_choice_command['callable'] = button_callbacks[id(button)]['callable']
            stale_choice_command['epoch'] = state['dialogue_callback_epoch']
            stale_choice_command['button_id'] = id(button)
            stale_choice_command['callback_id'] = id(stale_choice_command['callable'])
            choose(0x321A, first_repeat_closed)
        observe_settled_choice_page(
            'retained-repeat-before-first-321a', [0x321A],
            state['dialogue_delivery'].generation, continue_repeat)

    def first_repeat_closed():
        nonlocal load_button_widget
        event = snapshot('closed-repeat-after-first-321a')
        closed_repeat_event.clear()
        closed_repeat_event.update(event)
        assert event['presentation_closed'] is True and event['dialogue_index'] is None, event
        assert event['dialogue_admission'] == 'closed_repeat', event
        assert event['script_state'].get('Kotar_povtor') == 2.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0, event
        if (event['quest_roots'] != closed_event['quest_roots']
                or event['diary_roots'] != closed_event['diary_roots']):
            raise AssertionError('first retained repeat duplicated quest or diary roots')
        if saved_initial_bytes is None or not checkpoint_initial_path.is_file():
            raise AssertionError('closed_initial source checkpoint is not retained')
        load_button_widget, _save_button, _path = set_checkpoint_path(checkpoint_initial_path)
        if str(load_button_widget.cget('state')) != 'normal':
            raise AssertionError('Load control is not enabled at closed_repeat')
        begin_preparation_fault()

    def begin_preparation_fault():
        nonlocal load_button_widget
        original = input_play._prepare_kotar_checkpoint_replacement
        if fault_state['wrapper'] is not None:
            raise AssertionError('a checkpoint preparation fault is already installed')
        calls = {'count': 0}
        def fail_prepare_once(*args, **kwargs):
            calls['count'] += 1
            if calls['count'] == 1:
                input_play._prepare_kotar_checkpoint_replacement = original
                raise OSError('injected C089 candidate preparation failure')
            return original(*args, **kwargs)
        fault_state.update({'original': original, 'wrapper': fail_prepare_once,
                            'calls': calls})
        input_play._prepare_kotar_checkpoint_replacement = fail_prepare_once
        before = snapshot('before-candidate-preparation-fault')
        status = checkpoint_status_widget(load_button_widget)
        label = ctx.get('label')
        if label is None:
            raise AssertionError('ordinary fitted image label is unavailable')
        fault_record = {
            'fault_edge': 'input_play._prepare_kotar_checkpoint_replacement before publication',
            'checkpoint_path': checkpoint_initial_path.relative_to(PROJECT).as_posix(),
            'checkpoint_sha256_before': hashlib.sha256(
                checkpoint_initial_path.read_bytes()).hexdigest(),
            'button_id': id(load_button_widget),
            'callback_id': id(checkpoint_callback(load_button_widget)),
            'before_state': state_signature(before),
            'frame_object_id_before': id(holder.get('frame')),
            'photo_object_id_before': id(holder.get('img')),
            'widget_image_before': str(label.cget('image')),
        }
        checkpoint_failures.append(fault_record)
        click_widget(load_button_widget, 'load-closed-initial-injected-preparation-failure')
        later(check_preparation_fault)

    def check_preparation_fault():
        before = checkpoint_failures[0]
        after = snapshot('after-candidate-preparation-fault')
        status = checkpoint_status_widget(load_button_widget)
        status_text = str(status.cget('text'))
        label = ctx['label']
        original = fault_state['original']
        frame_retained = id(holder.get('frame')) == before['frame_object_id_before']
        photo_retained = id(holder.get('img')) == before['photo_object_id_before']
        widget_image_retained = str(label.cget('image')) == before['widget_image_before']
        state_retained = state_signature(after) == before['before_state']
        file_bytes_retained = hashlib.sha256(checkpoint_initial_path.read_bytes()).hexdigest() == before['checkpoint_sha256_before']
        exact_callable_restored = input_play._prepare_kotar_checkpoint_replacement is original
        if not (fault_state['calls']['count'] == 1 and exact_callable_restored
                and status_text.startswith('Load refused; current calculated session is unchanged:')
                and 'injected C089 candidate preparation failure' in status_text
                and frame_retained and photo_retained and widget_image_retained
                and state_retained and file_bytes_retained):
            raise AssertionError('candidate preparation refusal did not retain live state/file/presentation')
        before.update({
            'injected_calls': fault_state['calls']['count'],
            'injected_exception': {'type': 'OSError',
                                   'message': 'injected C089 candidate preparation failure'},
            'status_text': status_text, 'exact_original_callable_restored': exact_callable_restored,
            'prior_frame_retained': frame_retained, 'prior_photo_retained': photo_retained,
            'prior_widget_image_retained': widget_image_retained,
            'supported_state_unchanged': state_retained,
            'checkpoint_bytes_unchanged': file_bytes_retained,
            'after_screenshot': after['screenshot'],
        })
        same_button = live_button('Load calculated Kotar checkpoint')
        if id(same_button) != before['button_id']:
            raise AssertionError('same-action retry replaced the visible Load control')
        click_widget(same_button, 'retry-same-closed-initial-load-after-preparation-failure')
        later(loaded_initial_after_preparation_retry)

    def loaded_initial_after_preparation_retry():
        nonlocal loaded_initial_event
        event = snapshot('closed-initial-after-preparation-retry-load')
        loaded_initial_event = event
        if event['dialogue_admission'] != 'closed_initial' or event['script_state'].get('Kotar_povtor') != 1.0:
            raise AssertionError('same-action preparation retry did not restore closed_initial')
        if event['owner_ref1019_count'] != 1 or event['quest_pending'] != 0:
            raise AssertionError('closed_initial retry did not restore the earned owner/queue')
        if event['quest_roots'] != closed_event['quest_roots'] or event['diary_roots'] != closed_event['diary_roots']:
            raise AssertionError('closed_initial retry did not restore the earned Journal roots')
        if (event['player_position'] != closed_repeat_event['player_position']
                or event['camera'] != closed_repeat_event['camera']
                or event['viewport_offset'] != closed_repeat_event['viewport_offset']):
            raise AssertionError('checkpoint load changed non-codec player/camera/world view')
        if hashlib.sha256(checkpoint_initial_path.read_bytes()).hexdigest() != checkpoint_failures[0]['checkpoint_sha256_before']:
            raise AssertionError('successful initial load modified the checkpoint bytes')
        if id(holder.get('frame')) == checkpoint_failures[0]['frame_object_id_before']:
            raise AssertionError('successful checkpoint load did not refresh the fitted frame')
        checkpoint_events.append({
            'kind': 'load', 'phase': 'closed_initial',
            'path': checkpoint_initial_path.relative_to(PROJECT).as_posix(),
            'sha256_after': hashlib.sha256(checkpoint_initial_path.read_bytes()).hexdigest(),
            'dialogue_callback_epoch': event['dialogue_callback_epoch'],
            'presentation_closed': event['presentation_closed'],
            'delivery_active': event['delivery_active'],
            'player_position_unchanged': True, 'camera_unchanged': True,
            'viewport_unchanged': True, 'screenshot': event['screenshot'],
        })
        stale = stale_choice_command.get('callable')
        if not callable(stale):
            raise AssertionError('pre-load 0x321A callback was not retained')
        old_epoch = stale_choice_command['epoch']
        if event['dialogue_callback_epoch'] <= old_epoch:
            raise AssertionError('successful load did not invalidate the retained callback epoch')
        before_stale = snapshot('before-stale-repeat-callback-invocation')
        stale()
        after_stale = snapshot('after-stale-repeat-callback-invocation')
        stale_unchanged = state_signature(before_stale) == state_signature(after_stale)
        if not stale_unchanged:
            raise AssertionError('stale 0x321A callback changed the restored session')
        stale_callback_event.update({
            'callback_id': stale_choice_command['callback_id'],
            'button_id': stale_choice_command['button_id'],
            'old_epoch': old_epoch,
            'new_epoch': event['dialogue_callback_epoch'],
            'invoked_after_load': True, 'state_unchanged': stale_unchanged,
            'before_screenshot': before_stale['screenshot'],
            'after_screenshot': after_stale['screenshot'],
        })
        root.after(1300, lambda: guarded(check_rebased_clock_advance))

    def clock_order(event):
        clock = event.get('game_clock_snapshot')
        if clock is None:
            return None
        return (tuple(clock[:3]) + tuple(clock[4:8]))

    def check_rebased_clock_advance():
        event = snapshot('after-rebased-clock-advance')
        earlier = clock_order(loaded_initial_event)
        later_value = clock_order(event)
        if not (event['game_clock_active'] is True and earlier is not None
                and later_value is not None and later_value > earlier):
            raise AssertionError('rebased calculated clock did not advance while playing')
        checkpoint_events.append({
            'kind': 'clock-advance-after-load',
            'clock_at_load': loaded_initial_event['game_clock_snapshot'],
            'clock_after_wait': event['game_clock_snapshot'],
            'active': event['game_clock_active'],
            'screenshot': event['screenshot'],
        })
        open_inventory_after_load()

    def open_inventory_after_load():
        button = live_button('Show inventory preview (PORT_ONLY)')
        click_widget(button, 'open-inventory-preview-after-checkpoint-load')
        later(check_inventory_after_load)

    def check_inventory_after_load():
        event = snapshot('inventory-preview-after-checkpoint-load')
        if not event['inventory_visible'] or event['owner_ref1019_count'] != 1:
            raise AssertionError('loaded owner inventory did not refresh visibly')
        inventory_events.append({
            'name': event['name'], 'inventory_visible': event['inventory_visible'],
            'owner_ref1019_count': event['owner_ref1019_count'],
            'screenshot': event['screenshot'], 'sha256': event['sha256'],
        })
        click_widget(live_button('Hide inventory preview (PORT_ONLY)'),
                     'close-inventory-preview-after-checkpoint-load')
        later(open_journal_after_load)

    def open_journal_after_load():
        if state.get('quest_window') is not None or state.get('quest_body') is not None:
            raise AssertionError('Journal should be closed before post-load refresh check')
        send_j('open-journal-after-checkpoint-load')
        later(check_journal_after_load)

    def check_journal_after_load():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('post-load J did not refresh the dated earned Journal')
        journal_events.append(journal_capture('journal-after-checkpoint-load'))
        click_widget(live_button('Close journal'), 'close-journal-after-checkpoint-load')
        later(start_restored_repeat)

    def start_restored_repeat():
        if state.get('quest_window') is not None:
            raise AssertionError('post-load Journal must close before the restored repeat')
        button = live_button('Open admitted retained-state Kotar repeat')
        if str(button.cget('state')) != 'normal':
            raise AssertionError('restored closed_initial repeat admission is not enabled')
        click_widget(button, 'open-restored-admitted-retained-repeat')
        later(restored_repeat_page)

    def restored_repeat_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x3203, 0x321A], page
        assert page['lines'] == ['Не задерживайся здесь. ', 'Да, учитель...'], page
        assert state['dialogue_admission'] == 'retained_repeat', state
        assert not page['state_writes'] and not page['item_commands'], page
        assert not page['deferred_commands'] and not page['close_requested'], page
        owner = state['current_person_owner'].current_owner
        assert owner.count_reference(1019) == 1 and owner.money == 1000, owner
        def continue_restored_repeat(event):
            repeat_page_event.update({'restored': event})
            choose(0x321A, restored_repeat_closed)
        observe_settled_choice_page(
            'retained-repeat-before-restored-321a', [0x321A],
            state['dialogue_delivery'].generation, continue_restored_repeat)

    def restored_repeat_closed():
        event = snapshot('closed-repeat-after-restored-321a')
        assert event['presentation_closed'] is True and event['dialogue_index'] is None, event
        assert event['dialogue_admission'] == 'closed_repeat', event
        assert event['script_state'].get('Kotar_povtor') == 2.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0, event
        if (event['quest_roots'] != closed_event['quest_roots']
                or event['diary_roots'] != closed_event['diary_roots']):
            raise AssertionError('restored 0x321A repeat duplicated quest or diary roots')
        save_button = live_button('Save calculated Kotar checkpoint')
        load_button = live_button('Load calculated Kotar checkpoint')
        set_checkpoint_path(checkpoint_repeat_path)
        if str(save_button.cget('state')) != 'normal' or str(load_button.cget('state')) != 'normal':
            raise AssertionError('closed_repeat save/load actions are not enabled')
        click_widget(save_button, 'save-closed-repeat-checkpoint')
        later(check_closed_repeat_saved)

    def check_closed_repeat_saved():
        nonlocal saved_repeat_bytes
        if not checkpoint_repeat_path.is_file():
            raise AssertionError('ordinary Save control did not publish closed_repeat bytes')
        saved_repeat_bytes = checkpoint_repeat_path.read_bytes()
        if not saved_repeat_bytes:
            raise AssertionError('closed_repeat checkpoint is empty')
        status = checkpoint_status_widget(live_button('Save calculated Kotar checkpoint'))
        status_text = str(status.cget('text'))
        if not status_text.startswith('Saved ') or 'not a native save' not in status_text:
            raise AssertionError('visible repeat save status did not identify the PORT_ONLY checkpoint')
        event = snapshot('closed-repeat-after-save')
        checkpoint_events.append({
            'kind': 'save', 'phase': 'closed_repeat',
            'path': checkpoint_repeat_path.relative_to(PROJECT).as_posix(),
            'size': len(saved_repeat_bytes),
            'sha256': hashlib.sha256(saved_repeat_bytes).hexdigest(),
            'status_text': status_text, 'state': phase_signature(event),
            'screenshot': event['screenshot'],
        })
        begin_corrupt_file_refusal()

    def begin_corrupt_file_refusal():
        nonlocal load_button_widget
        load_button_widget, _save_button, _path = set_checkpoint_path(checkpoint_initial_path)
        original_bytes = checkpoint_initial_path.read_bytes()
        if original_bytes != saved_initial_bytes:
            raise AssertionError('closed_initial checkpoint changed before corrupt-file test')
        before = snapshot('before-corrupt-checkpoint-refusal')
        status = checkpoint_status_widget(load_button_widget)
        label = ctx.get('label')
        if label is None:
            raise AssertionError('ordinary fitted image label is unavailable')
        corrupted_bytes = b'{'
        checkpoint_initial_path.write_bytes(corrupted_bytes)
        if checkpoint_initial_path.read_bytes() != corrupted_bytes:
            raise AssertionError('truncated checkpoint bytes did not reach the project-local path')
        record = {
            'path': checkpoint_initial_path.relative_to(PROJECT).as_posix(),
            'original_sha256': hashlib.sha256(original_bytes).hexdigest(),
            'corrupted_sha256': hashlib.sha256(corrupted_bytes).hexdigest(),
            'corrupted_bytes': corrupted_bytes.hex(),
            'button_id': id(load_button_widget),
            'callback_id': id(checkpoint_callback(load_button_widget)),
            'before_state': state_signature(before),
            'frame_object_id_before': id(holder.get('frame')),
            'photo_object_id_before': id(holder.get('img')),
            'widget_image_before': str(label.cget('image')),
        }
        checkpoint_failures.append(record)
        click_widget(load_button_widget, 'load-truncated-checkpoint-refusal')
        later(check_corrupt_file_refusal)

    def check_corrupt_file_refusal():
        record = checkpoint_failures[-1]
        after = snapshot('after-corrupt-checkpoint-refusal')
        status = checkpoint_status_widget(load_button_widget)
        status_text = str(status.cget('text'))
        label = ctx['label']
        frame_retained = id(holder.get('frame')) == record['frame_object_id_before']
        photo_retained = id(holder.get('img')) == record['photo_object_id_before']
        widget_image_retained = str(label.cget('image')) == record['widget_image_before']
        state_retained = state_signature(after) == record['before_state']
        corrupted_bytes = bytes.fromhex(record['corrupted_bytes'])
        file_still_corrupt = checkpoint_initial_path.read_bytes() == corrupted_bytes
        if not (status_text.startswith('Load refused; current calculated session is unchanged:')
                and frame_retained and photo_retained and widget_image_retained
                and state_retained and file_still_corrupt):
            raise AssertionError('corrupt checkpoint refusal did not retain live state/file/presentation')
        record.update({
            'status_text': status_text, 'visible_named_refusal': True,
            'prior_frame_retained': frame_retained,
            'prior_photo_retained': photo_retained,
            'prior_widget_image_retained': widget_image_retained,
            'supported_state_unchanged': state_retained,
            'corrupt_bytes_unchanged_after_refusal': file_still_corrupt,
            'after_screenshot': after['screenshot'],
        })
        checkpoint_initial_path.write_bytes(saved_initial_bytes)
        if checkpoint_initial_path.read_bytes() != saved_initial_bytes:
            raise AssertionError('exact original checkpoint bytes did not restore at the same path')
        record['exact_bytes_restored_at_same_path'] = True
        same_button = live_button('Load calculated Kotar checkpoint')
        if id(same_button) != record['button_id']:
            raise AssertionError('same-action corrupt-file retry replaced the visible Load control')
        click_widget(same_button, 'retry-same-closed-initial-load-after-exact-file-restore')
        later(loaded_initial_after_corrupt_retry)

    def loaded_initial_after_corrupt_retry():
        event = snapshot('closed-initial-after-corrupt-file-same-path-retry')
        if event['dialogue_admission'] != 'closed_initial' or event['script_state'].get('Kotar_povtor') != 1.0:
            raise AssertionError('exact-file same-path retry did not load closed_initial')
        if checkpoint_initial_path.read_bytes() != saved_initial_bytes:
            raise AssertionError('successful same-path retry modified restored checkpoint bytes')
        record = checkpoint_failures[-1]
        record.update({
            'same_action_retried': True,
            'successful_retry_phase': event['dialogue_admission'],
            'retry_screenshot': event['screenshot'],
            'checkpoint_sha256_after_retry': hashlib.sha256(
                checkpoint_initial_path.read_bytes()).hexdigest(),
        })
        checkpoint_events.append({
            'kind': 'load', 'phase': 'closed_initial',
            'path': checkpoint_initial_path.relative_to(PROJECT).as_posix(),
            'sha256_after': hashlib.sha256(checkpoint_initial_path.read_bytes()).hexdigest(),
            'after_corrupt_restore_retry': True,
            'screenshot': event['screenshot'],
        })
        set_checkpoint_path(checkpoint_repeat_path)
        load_button = live_button('Load calculated Kotar checkpoint')
        click_widget(load_button, 'load-valid-closed-repeat-checkpoint')
        later(loaded_closed_repeat_checkpoint)

    def loaded_closed_repeat_checkpoint():
        event = snapshot('closed-repeat-after-valid-checkpoint-load')
        if event['dialogue_admission'] != 'closed_repeat' or event['script_state'].get('Kotar_povtor') != 2.0:
            raise AssertionError('valid repeat checkpoint did not remain consumed')
        if event['owner_ref1019_count'] != 1 or event['quest_pending'] != 0:
            raise AssertionError('valid repeat checkpoint duplicated the item or left pending quests')
        if (event['quest_roots'] != closed_event['quest_roots']
                or event['diary_roots'] != closed_event['diary_roots']):
            raise AssertionError('valid repeat checkpoint duplicated quest or Journal roots')
        button = live_button('Further Kotar repeat counts are unsupported')
        if str(button.cget('state')) != 'disabled':
            raise AssertionError('consumed closed_repeat admission is not visibly disabled')
        if saved_repeat_bytes is None or checkpoint_repeat_path.read_bytes() != saved_repeat_bytes:
            raise AssertionError('valid closed_repeat load changed its checkpoint bytes')
        checkpoint_events.append({
            'kind': 'load', 'phase': 'closed_repeat',
            'path': checkpoint_repeat_path.relative_to(PROJECT).as_posix(),
            'sha256_after': hashlib.sha256(checkpoint_repeat_path.read_bytes()).hexdigest(),
            'repeat_consumed': True,
            'admission_button_text': str(button.cget('text')),
            'admission_button_state': str(button.cget('state')),
            'screenshot': event['screenshot'],
        })
        move_after_final_load()

    def move_after_final_load():
        before = snapshot('before-ordinary-right-movement-after-repeat-load')
        if before['dialogue_index'] is not None or before['walking']:
            raise AssertionError('movement requires a closed, settled dialogue boundary')
        position_before = before.get('player_position')
        if position_before is None:
            raise AssertionError('live player position is unavailable')
        send_virtual_key('ordinary-right-after-repeat-load', 0x27, 'Right')
        after = snapshot('after-ordinary-right-movement-after-repeat-load')
        position_after = after.get('player_position')
        if position_after is None or position_after == position_before:
            raise AssertionError('ordinary Right input did not move the live player')
        later(pan_after_final_load)

    def pan_after_final_load():
        before = snapshot('before-view-pan-after-repeat-load')
        offset_before = before.get('viewport_offset')
        if offset_before is None:
            raise AssertionError('live fitted viewport offset is unavailable')
        key = ('l', 0x4C)
        send_english_letter('pan-view-after-repeat-load', key[1], key[0])
        after = snapshot('after-view-pan-after-repeat-load')
        if after.get('viewport_offset') == offset_before:
            key = ('h', 0x48)
            send_english_letter('pan-view-reverse-after-repeat-load', key[1], key[0])
            after = snapshot('after-view-pan-after-repeat-load')
        if after.get('viewport_offset') == offset_before:
            raise AssertionError('ordinary pan input did not move the fitted viewport')
        pan_events.append({
            'offset_before': offset_before, 'offset_after': after.get('viewport_offset'),
            'keysym': key[0], 'screenshot': after['screenshot'],
        })
        later(quit_after_movement)

    def quit_after_movement():
        snapshot('before-clean-quit')
        click_widget(live_button('Quit viewer'), 'visible-quit-after-movement-and-pan')

    def begin_dialogue():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal must be closed before dialogue')
        click_widget(live_button('Start admitted Kotar'), 'start-admitted-kotar')
        later(initial_page)

    def begin():
        if state.get('dialogue_page') is not None:
            raise AssertionError('dialogue page appeared before the admitted start')
        later(begin_dialogue)

    def timeout():
        raise RuntimeError('Iteration1412 C089 same-window checkpoint route timed out')

    def close_cleanup():
        wrapper = fault_state.get('wrapper')
        original = fault_state.get('original')
        if wrapper is not None and input_play._prepare_kotar_checkpoint_replacement is wrapper:
            input_play._prepare_kotar_checkpoint_replacement = original
            fault_state['cleanup_restored_exact_callable'] = (
                input_play._prepare_kotar_checkpoint_replacement is original)

    root.after(800, lambda: guarded(begin))
    root.after(180000, lambda: guarded(timeout))
    mainloop_returned = False
    try:
        root.deiconify()
        root.lift()
        root.update_idletasks()
        initial_focus_force = tkinter.Misc.focus_force
        initial_focus_force(root)
        root.update()
        if int(user32.GetForegroundWindow() or 0) != root_hwnd:
            if not user32.SetForegroundWindow(wintypes.HWND(root_hwnd)):
                raise ctypes.WinError(ctypes.get_last_error())
            root.update()
        target_title = win32_window_title(root_hwnd)
        if (not root.winfo_viewable() or not target_title
                or target_title != str(root.title())
                or int(user32.GetForegroundWindow() or 0) != root_hwnd):
            raise AssertionError('initial viewer HWND/PID/title foreground verification failed')
        target_windows[root_hwnd] = {
            'hwnd': root_hwnd, 'pid': root_process_identity['pid'],
            'image_path': root_process_identity['image_path'],
            'title': target_title,
        }
        capture_owned_input_time()
        focus_force_original = tkinter.Misc.focus_force
        def guarded_focus_force(widget):
            try:
                widget_hwnd = top_hwnd(widget.winfo_toplevel())
                foreground = int(user32.GetForegroundWindow() or 0)
                if foreground in (root_hwnd, widget_hwnd):
                    return focus_force_original(widget)
            except Exception:
                pass
            return widget
        tkinter.Misc.focus_force = guarded_focus_force
        start_command = next(
            command for command in reversed(button_commands)
            if getattr(command, '__name__', '') == 'start_kotar_dialogue')
        refresh = inspect.getclosurevars(start_command).nonlocals['refresh']
        ctx = inspect.getclosurevars(refresh).nonlocals
        state = ctx['state']
        holder = ctx['holder']
        presentation = ctx['presentation']
        route_state = state
        key_event_log = []
        module_hashes_before = project_module_hashes()
        host_config_before = host_config_hash()
        clock_events = {'initial_id': state.get('clock_after_id'),
                        'initial_callback': None, 'scheduled': 0,
                        'executed': 0, 'cancelled': []}
        if clock_events['initial_id'] is not None:
            clock_events['initial_callback'] = str(
                root.tk.call('after', 'info', clock_events['initial_id']))
        original_after = tkinter.Misc.after
        original_after_cancel = tkinter.Misc.after_cancel
        def observed_after(widget, ms=None, func=None, *callback_args):
            if callable(func) and getattr(func, '__name__', '') == 'clock_tick':
                clock_events['scheduled'] += 1
                clock_callback = func
                def observed_tick(*args):
                    clock_events['executed'] += 1
                    return clock_callback(*args)
                observed_tick.__name__ = 'observed_clock_tick'
                func = observed_tick
            return original_after(widget, ms, func, *callback_args)
        def observed_after_cancel(widget, after_id):
            if after_id == state.get('clock_after_id'):
                clock_events['cancelled'].append(after_id)
            return original_after_cancel(widget, after_id)
        tkinter.Misc.after = observed_after
        tkinter.Misc.after_cancel = observed_after_cancel
        old_mainloop(root, *args, **kwargs)
        module_hashes_after = project_module_hashes()
        host_config_after = host_config_hash()
        mainloop_returned = True
        tkinter.Misc.after = original_after
        tkinter.Misc.after_cancel = original_after_cancel
        close_cleanup()
        mainloop_returned = True
    except Exception:
        errors.append(traceback.format_exc())
    finally:
        if 'original_after' in locals():
            tkinter.Misc.after = original_after
            tkinter.Misc.after_cancel = original_after_cancel
        if 'focus_force_original' in locals() and focus_force_original is not None:
            tkinter.Misc.focus_force = focus_force_original
        close_cleanup()

    try:
        root_exists = bool(root.winfo_exists())
    except tkinter.TclError:
        root_exists = False
    if root_exists:
        errors.append('root remained alive after the original mainloop returned')
        try:
            root.destroy()
        except tkinter.TclError:
            pass
    cursor_after = wintypes.POINT()
    if not user32.GetCursorPos(ctypes.byref(cursor_after)):
        errors.append('GetCursorPos failed during cleanup verification')
        cursor_after_xy = None
    else:
        cursor_after_xy = [int(cursor_after.x), int(cursor_after.y)]
    foreground_after = int(user32.GetForegroundWindow() or 0)
    foreground_after_identity = (window_process_identity(foreground_after)
                                 if foreground_after else None)
    route_evidence[active_route] = {
        'route': active_route, 'requested_scale': active_scale,
        'events': events, 'journal_events': journal_events,
        'choices': button_events, 'input_events': input_events,
        'errors': errors, 'clean_exit': not errors,
        'mainloop_returned': mainloop_returned,
        'root_destroyed_after_return': not root_exists,
        'input_aborted': input_aborted,
        'input_abort_reason': input_abort_reason,
        'target_windows': target_windows,
        'root_process_identity': root_process_identity,
        'foreground_before': foreground_before,
        'foreground_before_process_identity': foreground_before_process_identity,
        'foreground_at_mainloop_process_identity': foreground_at_mainloop_identity,
        'foreground_after': foreground_after,
        'foreground_after_process_identity': foreground_after_identity,
        'cursor_before': cursor_before, 'cursor_after': cursor_after_xy,
        'cursor_restore_attempted': False,
        'started_utc': run_started,
        'ended_utc': datetime.now(timezone.utc).isoformat(),
        'module_hashes_before_input': module_hashes_before,
        'module_hashes_after_mainloop': module_hashes_after,
        'module_hashes_common_unchanged': all(
            module_hashes_before[name] == module_hashes_after[name]
            for name in module_hashes_before.keys() & module_hashes_after.keys()),
        'module_hashes_added_after_input': sorted(
            set(module_hashes_after) - set(module_hashes_before)),
        'module_hashes_removed_after_input': sorted(
            set(module_hashes_before) - set(module_hashes_after)),
        'host_config_sha256_before_input': host_config_before,
        'host_config_sha256_after_mainloop': host_config_after,
        'host_config_unchanged': host_config_before == host_config_after,
        'clock_events': clock_events,
        'tk_key_events': key_event_log,
        'page_refusal': page_refusal,
        'checkpoint_events': checkpoint_events,
        'checkpoint_failures': checkpoint_failures,
        'stale_callback': stale_callback_event,
        'inventory_events': inventory_events,
        'pan_events': pan_events,
        'scroll_events': scroll_events,
        'visible_control_events': visible_control_events,
        'checkpoint_paths': {
            'closed_initial': checkpoint_initial_path.relative_to(PROJECT).as_posix(),
            'closed_repeat': checkpoint_repeat_path.relative_to(PROJECT).as_posix(),
        },
    }
    (ATTEMPT / (active_route + '-manifest.json')).write_text(
        json.dumps(route_evidence[active_route], ensure_ascii=False, indent=2),
        encoding='utf-8')


# C092 ordinary same-window RL_5 checkpoint acceptance.
import math
import re
from automation.host_paths import assert_writable_target, resolve_host_path
from save_browser import configured_save_slots

BASE_HARNESS_PATH = ROOT / 'runs' / 'iteration1417-c092-two-slot-checkpoints' / 'viewer_verify_attempt18.py'
BASE_HARNESS_SHA256 = hashlib.sha256(BASE_HARNESS_PATH.read_bytes()).hexdigest()
BUILDER_PATH = OUT / 'build_harness_attempt19.py'
BUILDER_SHA256 = hashlib.sha256(BUILDER_PATH.read_bytes()).hexdigest()
_tick_counts = {}
_old_after = tkinter.Misc.after


def _movement_after(self, ms=None, func=None, *args):
    if callable(func) and getattr(func, '__name__', '') == 'movement_tick':
        original = func
        route = ACTIVE_ROUTE
        def counted_movement_tick(*callback_args):
            _tick_counts[route] = _tick_counts.get(route, 0) + 1
            return original(*callback_args)
        counted_movement_tick.__name__ = original.__name__
        counted_movement_tick.__wrapped__ = original
        func = counted_movement_tick
    return _old_after(self, ms, func, *args)


tkinter.Misc.after = _movement_after


def _identity(hwnd):
    hwnd = int(hwnd or 0)
    if not hwnd:
        return None
    pid = wintypes.DWORD()
    tid = int(user32.GetWindowThreadProcessId(
        wintypes.HWND(hwnd), ctypes.byref(pid)))
    if not tid or not pid.value:
        raise ctypes.WinError(ctypes.get_last_error())
    process = kernel32.OpenProcess(0x1000, False, pid.value)
    if not process:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        image = ctypes.create_unicode_buffer(32768)
        size = wintypes.DWORD(len(image))
        if not kernel32.QueryFullProcessImageNameW(
                process, 0, image, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        return {
            'hwnd': hwnd, 'pid': int(pid.value), 'tid': tid,
            'image_path': image.value, 'title': win32_window_title(hwnd),
        }
    finally:
        kernel32.CloseHandle(process)


user32.GetSystemMetrics.argtypes = (ctypes.c_int,)
user32.GetSystemMetrics.restype = ctypes.c_int


def _top_hwnd(window):
    child = int(window.winfo_id())
    return int(user32.GetAncestor(wintypes.HWND(child), 2) or child)


def _normalize(value, seen=None):
    if seen is None:
        seen = set()
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else repr(value)
    if isinstance(value, bytes):
        return {'size': len(value), 'sha256': hashlib.sha256(value).hexdigest()}
    if isinstance(value, dict):
        marker = id(value)
        if marker in seen:
            return {'cycle': 'dict'}
        seen.add(marker)
        try:
            return {str(key): _normalize(item, seen)
                    for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))}
        finally:
            seen.remove(marker)
    if isinstance(value, (tuple, list)):
        marker = id(value)
        if marker in seen:
            return {'cycle': type(value).__name__}
        seen.add(marker)
        try:
            return [_normalize(item, seen) for item in value]
        finally:
            seen.remove(marker)
    if isinstance(value, set):
        return sorted((_normalize(item, seen) for item in value), key=repr)
    if callable(value):
        return {
            'callable': '%s.%s' % (
                getattr(value, '__module__', ''),
                getattr(value, '__qualname__', type(value).__name__)),
            'id': id(value),
        }
    return {'type': '%s.%s' % (type(value).__module__, type(value).__qualname__),
            'id': id(value)}


def _mover_snapshot(movement):
    mover_fields = {}
    for name, value in vars(movement).items():
        if name in ('controlled', 'route_world'):
            continue
        mover_fields[name] = _normalize(value)
    route_world = movement.route_world
    route_world_fields = {
        'id': id(route_world),
        'native_occupancy_enabled': getattr(
            route_world, 'native_occupancy_enabled', None),
        'frozen_occupancy_enabled': getattr(
            route_world, 'frozen_occupancy_enabled', None),
        'snapshot_id': getattr(route_world, 'snapshot_id', None),
    }
    return {
        'fields': mover_fields,
        'route_world': route_world_fields,
        'controlled': _normalize(vars(movement.controlled)),
    }


def _object_snapshot(value):
    if value is None:
        return None
    try:
        fields = vars(value)
    except TypeError:
        return {'type': type(value).__qualname__, 'id': id(value)}
    return {'type': type(value).__qualname__, 'id': id(value),
            'fields': _normalize(fields)}


def _closure_nonlocals(function):
    cells = function.__closure__ or ()
    values = {}
    for name, cell in zip(function.__code__.co_freevars, cells):
        try:
            values[name] = cell.cell_contents
        except ValueError:
            continue
    return values


def _root_context(root):
    load_button = None
    save_button = None
    for button in reversed(buttons):
        try:
            if not button.winfo_exists():
                continue
            command = button_callbacks.get(id(button), {}).get('callable')
            name = getattr(command, '__name__', '')
            if name == 'load_rl5_checkpoint' and load_button is None:
                load_button = button
            elif name == 'save_rl5_checkpoint' and save_button is None:
                save_button = button
        except tkinter.TclError:
            continue
    if load_button is None or save_button is None:
        raise AssertionError('ordinary RL_5 Save/Load buttons were not captured')
    load_command = button_callbacks[id(load_button)]['callable']
    save_command = button_callbacks[id(save_button)]['callable']
    load_closure = inspect.getclosurevars(load_command).nonlocals
    save_closure = inspect.getclosurevars(save_command).nonlocals
    refresh = load_closure['refresh']
    refresh_closure = _closure_nonlocals(refresh)
    required_ui = ('label', 'holder')
    missing = [name for name in required_ui if name not in refresh_closure]
    if missing:
        raise AssertionError('renderer closure lacks retained readers: %r' % missing)
    status_label = load_closure.get('checkpoint_status_label')
    if status_label is None:
        raise AssertionError('RL_5 Load status label is not captured')
    return {
        'root': root, 'load_button': load_button, 'save_button': save_button,
        'load_command': load_command, 'save_command': save_command,
        'load_closure': load_closure, 'save_closure': save_closure,
        'status_label': status_label,
        'label': refresh_closure['label'], 'holder': refresh_closure['holder'],
        'refresh': refresh,
    }


def _current_context(root, prior):
    load_closure = inspect.getclosurevars(prior['load_command']).nonlocals
    save_closure = inspect.getclosurevars(prior['save_command']).nonlocals
    refresh = load_closure['refresh']
    refresh_closure = _closure_nonlocals(refresh)
    result = dict(prior)
    result.update({
        'load_closure': load_closure, 'save_closure': save_closure,
        'refresh': refresh, 'label': refresh_closure['label'],
        'holder': refresh_closure['holder'], 'root': root,
    })
    return result


def _session_snapshot(ctx):
    ctx = _current_context(ctx['root'], ctx)
    closure = ctx['load_closure']
    state = closure['state']
    movement = closure['movement']
    policy = state['zemfira_policies']
    from dialogue_entry import ZEMFIRA_PERSON_ID
    person = ZEMFIRA_PERSON_ID
    entity_presentation = closure.get('entity_presentation')
    presentation = closure.get('presentation')
    delivery = state.get('dialogue_delivery')
    selected_state = _normalize(state)
    entity_state = (entity_presentation.state()
                    if entity_presentation is not None else None)
    return {
        'state': selected_state,
        'movement': _mover_snapshot(movement),
        'player_is_controlled': closure['player'] is movement.controlled,
        'party_members': _normalize(state.get('hero_party_members')),
        'session_overrides': _normalize(state.get('zemfira_session_state')),
        'policy_code': policy.policy_of(person) if policy is not None else None,
        'policy_flag': policy.flag_of(person) if policy is not None else None,
        'decisions': _normalize(state.get('zemfira_decisions')),
        'target': _normalize(state.get('zemfira_target')),
        'page_keys': (list(state['zemfira_page'].get('keys', ()))
                      if state.get('zemfira_page') is not None else None),
        'delivery': _object_snapshot(delivery),
        'presentation': _object_snapshot(presentation),
        'entity_presentation': _normalize(entity_state),
        'movement_after_id': state.get('movement_after_id'),
        'clock_after_id': state.get('clock_after_id'),
    }


def _render_identity(ctx):
    ctx = _current_context(ctx['root'], ctx)
    holder = ctx['holder']
    label = ctx['label']
    frame = holder.get('frame')
    photo = holder.get('img')
    return {
        'photo_id': id(photo) if photo is not None else None,
        'photo_name': str(label.cget('image')),
        'frame_size': tuple(frame.size) if frame is not None else None,
        'frame_sha256': (hashlib.sha256(frame.tobytes()).hexdigest()
                         if frame is not None else None),
        'display_size': tuple(holder.get('display_size', ())),
    }


def _live_join(ctx, document):
    ctx = _current_context(ctx['root'], ctx)
    closure = ctx['load_closure']
    state = closure['state']
    movement = closure['movement']
    from dialogue_entry import ZEMFIRA_PERSON_ID
    person = ZEMFIRA_PERSON_ID
    policy = state['zemfira_policies']
    expected_code = document['policies'].get(str(person))
    expected_flag = document['policy_flags'].get(str(person))
    actual = {
        'world_position': list(movement.controlled.world_position),
        'float_world': list(movement.controlled.float_world),
        'cell': list(movement.current_cell),
        'heading': movement.heading,
        'camera': list(movement.camera),
        'camera_follow_enabled': movement.camera_follow_enabled,
        'party_members': list(state['hero_party_members'] or ()),
        'session_overrides': dict(state['zemfira_session_state'] or {}),
        'policy_code': policy.policy_of(person),
        'policy_flag': policy.flag_of(person),
        'movement_settled': (not movement.moving and not movement.turning
                             and (movement.destination is None
                                  or movement.current_cell == movement.destination)
                             and movement.route_error is None),
        'player_is_controlled': closure['player'] is movement.controlled,
    }
    expected = {
        'world_position': document['world_position'],
        'float_world': document['float_world'],
        'cell': document['cell'],
        'heading': document['heading'],
        'camera': document['camera'],
        'camera_follow_enabled': document['camera_follow_enabled'],
        'party_members': document['party_members'],
        'session_overrides': document['session_overrides'],
        'policy_code': expected_code,
        'policy_flag': expected_flag,
        'movement_settled': True,
        'player_is_controlled': True,
    }
    if actual != expected:
        raise AssertionError('live/document join mismatch: %r != %r' % (actual, expected))
    return {'document': expected, 'live': actual, 'equal': True}


def _policy_code(ctx):
    ctx = _current_context(ctx['root'], ctx)
    from dialogue_entry import ZEMFIRA_PERSON_ID
    policies = ctx['load_closure']['state'].get('zemfira_policies')
    return policies.policy_of(ZEMFIRA_PERSON_ID) if policies is not None else None


def _policy_flag(ctx):
    ctx = _current_context(ctx['root'], ctx)
    from dialogue_entry import ZEMFIRA_PERSON_ID
    policies = ctx['load_closure']['state'].get('zemfira_policies')
    return policies.flag_of(ZEMFIRA_PERSON_ID) if policies is not None else None


def _current_page_keys(ctx):
    ctx = _current_context(ctx['root'], ctx)
    page = ctx['load_closure']['state'].get('zemfira_page')
    return tuple(page.get('keys', ())) if page is not None else None


def _status(ctx):
    try:
        return str(ctx['status_label'].cget('text'))
    except tkinter.TclError:
        return '<status widget destroyed>'


def _save_path(ctx):
    ctx = _current_context(ctx['root'], ctx)
    return Path(ctx['save_closure']['checkpoint_path']).resolve()


def _write_project_file(path, payload, label):
    path = Path(path).resolve()
    assert_writable_target(path, label=label)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return path


def _write_json(path, value, label):
    payload = (json.dumps(value, ensure_ascii=False, sort_keys=True,
                          indent=2, allow_nan=False) + '\n').encode('utf-8')
    _write_project_file(path, payload, label)
    return hashlib.sha256(payload).hexdigest()


def _configured_save_path():
    slots = [slot for slot in configured_save_slots()
             if slot.saved_area_key == 'RL_5']
    if len(slots) != 1:
        raise AssertionError('expected one configured RL_5 save, found %d' % len(slots))
    return (resolve_host_path('authoritative_zlato2', must_exist=True)
            / 'Saves' / slots[0].file_name).resolve()


def _current_blob_pins():
    blobs = input_play._rl5_checkpoint_resource_blobs(None)
    return {name: hashlib.sha256(payload).hexdigest()
            for name, payload in sorted(blobs.items())}


def mainloop_c092(root, *args, **kwargs):
    global route_state, key_event_log, ACTIVE_ROOT
    ACTIVE_ROOT = root
    route_state = {}
    key_event_log = []
    route = ACTIVE_ROUTE
    scale = int(_active_scale)
    run_dir = ATTEMPT / route
    assert_writable_target(run_dir, label='Iteration1418 C092 scale output')
    run_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = run_dir / 'screenshots'
    assert_writable_target(frames_dir, label='Iteration1418 C092 screenshots')
    frames_dir.mkdir(parents=True, exist_ok=True)
    run = {
        'iteration': 1418, 'cycle': 'RE-C092 r4/G5', 'scale': scale,
        'route': route, 'command': [
            'python', '-m', 'replay.input_play', '--play', 'rl_5',
            '--scale', str(scale), '--output',
            str(ATTEMPT / (route + '-render')), '--checkpoint-path',
            str(run_dir / 'checkpoint.json')],
        'input_policy': 'USER_AWAY_RUNTIME_ALLOWED; each Win32 pointer action requires unchanged verified viewer HWND/PID/TID/title and no unowned LastInputInfo change',
        'foreground_before_activation': None,
        'foreground_after_activation': None,
        'target_identity': None, 'target_title': None,
        'input_events': [], 'direct_boundary_checks': [], 'screenshots': [],
        'documents': {}, 'joins': {}, 'events': [], 'callback_errors': [],
        'movement_ticks_before': _tick_counts.get(route, 0),
        'clean_quit': False, 'mainloop_entered': True,
        'mainloop_returned': False, 'root_destroyed': False,
        'errors': [],
    }
    route_evidence[route] = run
    errors = run['callback_errors']
    ctx = None
    root_hwnd = 0
    root_identity = None
    root_title = None
    target_windows = {}
    last_owned_input_tick = None
    input_aborted = False

    def callback_exception(exc_type, exc_value, exc_tb):
        errors.append(''.join(traceback.format_exception(
            exc_type, exc_value, exc_tb)))

    root.report_callback_exception = callback_exception
    initial_hwnd = int(user32.GetForegroundWindow() or 0)
    run['foreground_before_activation'] = _identity(initial_hwnd)
    root.geometry('+20+20')
    root.wm_attributes('-topmost', True)
    root.update_idletasks()
    root.deiconify()
    root.lift()
    root.focus_force()
    root.update()
    root.wm_attributes('-topmost', False)
    root.lift()
    root.focus_force()
    root.update()
    root_hwnd = _top_hwnd(root)
    root_identity = _identity(root_hwnd)
    root_title = str(root.title())
    if 'rl_5' not in root_title.casefold():
        raise AssertionError('target title is not the RL_5 viewer: %r' % root_title)
    run['target_identity'] = root_identity
    run['target_title'] = root_title
    foreground_hwnd = int(user32.GetForegroundWindow() or 0)
    run['foreground_after_activation'] = _identity(foreground_hwnd)
    if foreground_hwnd != root_hwnd:
        raise AssertionError('foreground gate refused: verified RL_5 viewer is not foreground')
    if not root.winfo_exists() or not root.winfo_viewable():
        raise AssertionError('verified RL_5 viewer root is not visible')
    target_windows[root_hwnd] = dict(root_identity)
    last_owned_input_tick = current_last_input_time()
    ctx = _root_context(root)
    ctx['status_label'] = ctx['load_closure']['checkpoint_status_label']
    ctx['run'] = run
    load_button = ctx['load_button']
    save_button = ctx['save_button']
    load_command = ctx['load_command']
    save_command = ctx['save_command']
    checkpoint_path = _save_path(ctx)
    run['checkpoint_path'] = str(checkpoint_path)
    run['initial_display_size'] = tuple(ctx['holder'].get('display_size', ()))
    run['initial_display_scale'] = tuple(ctx['holder'].get('fit_scale', ()))
    run['mainloop_entry_identity'] = dict(root_identity)

    def gate(action, widget=None):
        nonlocal input_aborted, last_owned_input_tick
        if input_aborted:
            raise AssertionError('input refused after earlier gate failure')
        try:
            if not root.winfo_exists() or not root.winfo_viewable():
                raise AssertionError('viewer root is not visible')
            if widget is not None:
                if not widget.winfo_exists() or not widget.winfo_viewable():
                    raise AssertionError('target widget is not visible')
                if widget.winfo_toplevel() is not root:
                    raise AssertionError('target widget is not owned by the verified root')
            live_hwnd = _top_hwnd(root)
            live_identity = _identity(live_hwnd)
            live_title = str(root.title())
            if (live_hwnd != root_hwnd or live_identity != root_identity
                    or live_title != root_title
                    or win32_window_title(live_hwnd) != root_title):
                raise AssertionError('verified target HWND/PID/TID/title changed')
            foreground = int(user32.GetForegroundWindow() or 0)
            foreground_identity = _identity(foreground)
            if foreground != root_hwnd or foreground_identity != root_identity:
                raise AssertionError('foreground changed away from the verified viewer')
            current_input_tick = current_last_input_time()
            if (last_owned_input_tick is not None
                    and current_input_tick != last_owned_input_tick):
                raise AssertionError('unowned pointer/keyboard input changed LastInputInfo')
            row = {
                'action': action, 'target': dict(root_identity),
                'target_title': root_title, 'foreground': foreground_identity,
                'last_input_tick': current_input_tick,
            }
            run.setdefault('gate_observations', []).append(row)
            return row
        except Exception as error:
            input_aborted = True
            run['input_abort'] = {'action': action, 'reason': str(error)}
            raise AssertionError('%s: foreground gate refused: %s' % (action, error)) from error

    def screenshot(label):
        root.update_idletasks()
        if not root.winfo_exists() or not root.winfo_viewable():
            raise AssertionError('cannot capture a destroyed/hidden root')
        x = int(root.winfo_rootx())
        y = int(root.winfo_rooty())
        width = int(root.winfo_width())
        height = int(root.winfo_height())
        if width <= 1 or height <= 1:
            raise AssertionError('viewer has no settled full-root geometry')
        screen_width = int(user32.GetSystemMetrics(0))
        screen_height = int(user32.GetSystemMetrics(1))
        if (x < 0 or y < 0 or x + width > screen_width
                or y + height > screen_height):
            raise AssertionError('full viewer root is outside the visible screen')
        gate('screenshot:' + label, None)
        shot_path = frames_dir / (re.sub(r'[^A-Za-z0-9_-]+', '-', label).strip('-') + '.png')
        if shot_path.exists():
            raise AssertionError('refusing to overwrite screenshot: %s' % shot_path)
        assert_writable_target(shot_path, label='Iteration1418 C092 screenshot')
        image = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        image.save(shot_path)
        row = {
            'label': label, 'path': str(shot_path.relative_to(PROJECT)).replace('\\', '/'),
            'sha256': hashlib.sha256(shot_path.read_bytes()).hexdigest(),
            'size': list(image.size), 'window_rect': [x, y, width, height],
            'foreground': _identity(int(user32.GetForegroundWindow() or 0)),
        }
        run['screenshots'].append(row)
        return row

    def point_geometry(widget, x, y):
        width = int(widget.winfo_width())
        height = int(widget.winfo_height())
        if width <= 0 or height <= 0:
            raise AssertionError('target widget has no geometry')
        if not (0 <= x < width and 0 <= y < height):
            raise AssertionError('input point falls outside its live widget')
        screen_x = int(widget.winfo_rootx()) + int(x)
        screen_y = int(widget.winfo_rooty()) + int(y)
        screen_width = int(user32.GetSystemMetrics(0))
        screen_height = int(user32.GetSystemMetrics(1))
        if not (0 <= screen_x < screen_width and 0 <= screen_y < screen_height):
            raise AssertionError('input point is outside the visible desktop')
        return {
            'widget_class': widget.winfo_class(), 'widget_text': str(
                widget.cget('text')) if widget.winfo_class() == 'Button' else None,
            'widget_rect': [int(widget.winfo_rootx()), int(widget.winfo_rooty()),
                            width, height],
            'point': [int(x), int(y)], 'screen_point': [screen_x, screen_y],
        }

    def click_at(widget, x, y, action, control_record=None):
        nonlocal last_owned_input_tick
        geometry = point_geometry(widget, x, y)
        gate(action + ':before-move', widget)
        if not user32.SetCursorPos(*geometry['screen_point']):
            raise ctypes.WinError(ctypes.get_last_error())
        last_owned_input_tick = current_last_input_time()
        gate(action + ':before-button-down', widget)
        user32.mouse_event(0x0002, 0, 0, 0, 0)
        last_owned_input_tick = current_last_input_time()
        gate(action + ':before-button-up', widget)
        user32.mouse_event(0x0004, 0, 0, 0, 0)
        last_owned_input_tick = current_last_input_time()
        gate(action + ':after-button-up', widget)
        root.update()
        row = {
            'action': action, 'input': 'Win32 SetCursorPos + mouse_event',
            'target_identity': dict(root_identity), 'target_title': root_title,
            'geometry': geometry, 'control': control_record,
            'last_input_tick_after': last_owned_input_tick,
        }
        run['input_events'].append(row)
        gate(action + ':after-ui-pump', None)
        if errors:
            raise AssertionError('Tk callback exception during %s' % action)
        return row

    def click_button(button, action, before_input=None):
        if str(button.cget('state')) != 'normal':
            raise AssertionError('%s control is not enabled: %s' % (
                action, button.cget('state')))
        if not button.winfo_viewable():
            raise AssertionError('%s control is not visible' % action)
        control = {
            'text': str(button.cget('text')), 'state': str(button.cget('state')),
            'id': id(button), 'command_name': getattr(
                button_callbacks[id(button)]['callable'], '__name__', None),
        }
        rect = point_geometry(button, button.winfo_width() // 2,
                              button.winfo_height() // 2)
        control.update(rect)
        control['screenshot_before'] = screenshot('before-' + action)['path']
        if before_input is not None:
            before_input()
        return click_at(button, button.winfo_width() // 2,
                        button.winfo_height() // 2, action, control)

    def click_live_button(prefix, action):
        return click_button(live_button(prefix), action)

    def click_choice(key, action, expected_next=None, retain=False):
        button = live_choice(key)
        command = button_callbacks[id(button)]['callable']
        if not callable(command):
            raise AssertionError('visible choice has no source callback')
        if retain:
            retained_callbacks.append(command)
            run.setdefault('retained_choice_callback_records', []).append({
                'key': key, 'widget_id': id(button),
                'command_name': getattr(command, '__name__', None),
            })
        click_button(button, action)
        if expected_next is None:
            wait_for(lambda: _current_page_keys(ctx) is None,
                     action + ': closed page')
        else:
            wait_for(lambda: _current_page_keys(ctx) == tuple(expected_next),
                     action + ': next source page')
        run['events'].append({
            'action': action, 'reply_key': key,
            'page_keys_after': _current_page_keys(ctx),
            'policy_code': _policy_code(ctx), 'policy_flag': _policy_flag(ctx),
        })
        return command

    def wait_for(predicate, label, timeout=12.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if errors:
                raise AssertionError('Tk callback exception while waiting: %s' % label)
            if not root.winfo_exists():
                raise AssertionError('viewer root destroyed while waiting: %s' % label)
            root.update()
            if predicate():
                return
            time.sleep(0.015)
        raise AssertionError('timed out waiting for %s' % label)

    def wait_for_next_tick(label):
        before = _tick_counts.get(route, 0)
        wait_for(lambda: _tick_counts.get(route, 0) > before,
                 label + ': movement timer tick', timeout=3.0)
        return _tick_counts.get(route, 0)

    def current_page():
        return _current_context(root, ctx)['load_closure']['state'].get('zemfira_page')

    def fitted_view_point(x, y, holder):
        # Ground-click handlers multiply Tk event coordinates by viewer scale.
        source_width, source_height = holder['pre_fit_size']
        display_width, display_height = holder['display_size']
        return (
            int(round(float(x) * display_width / (source_width * scale))),
            int(round(float(y) * display_height / (source_height * scale))),
        )

    def open_marker(action):
        current = _current_context(root, ctx)
        state = current['load_closure']['state']
        marker = state.get('zemfira_target')
        if marker is None:
            raise AssertionError('current-camera Zemfira marker is missing')
        if state.get('zemfira_page') is not None:
            raise AssertionError('cannot open the marker with an active page')
        holder = current['holder']
        sx, sy = marker['screen_point']
        x, y = fitted_view_point(sx, sy, holder)
        label = current['label']
        shot = screenshot('before-' + action)
        click_at(label, x, y, action, {
            'target_marker': _normalize(marker),
            'source_display_size': list(holder['pre_fit_size']),
            'fitted_display_size': list(holder['display_size']),
            'screenshot_before': shot['path'],
        })
        wait_for(lambda: _current_page_keys(ctx) is not None,
                 action + ': source-backed page opened')
        return current_page()

    def wait_for_settled(label):
        wait_for(lambda: (not _current_context(root, ctx)['load_closure']['movement'].moving
                          and not _current_context(root, ctx)['load_closure']['movement'].turning),
                 label + ': movement settled', timeout=20.0)
        current = _current_context(root, ctx)
        movement = current['load_closure']['movement']
        if movement.route_error is not None or movement.current_cell != movement.destination:
            raise AssertionError('%s did not settle at its commanded destination: %r' % (
                label, _mover_snapshot(movement)))
        run['events'].append({
            'action': label, 'world_position': list(movement.controlled.world_position),
            'float_world': list(movement.controlled.float_world),
            'cell': list(movement.current_cell), 'destination': movement.destination,
            'camera': list(movement.camera), 'camera_follow_enabled': movement.camera_follow_enabled,
        })

    def click_viewport(x, y, action):
        current = _current_context(root, ctx)
        holder = current['holder']
        pixel_x, pixel_y = fitted_view_point(x, y, holder)
        movement = current['load_closure']['movement']
        old_cell = tuple(movement.current_cell)
        old_world = tuple(movement.controlled.world_position)
        old_camera = tuple(movement.camera)
        screenshot('before-' + action)
        click_at(current['label'], pixel_x, pixel_y, action, {
            'source_point': [x, y], 'fitted_point': [pixel_x, pixel_y],
            'old_cell': list(old_cell), 'old_world_position': list(old_world),
            'old_camera': list(old_camera),
            'source_display_size': list(holder['pre_fit_size']),
            'fitted_display_size': list(holder['display_size']),
        })
        current = _current_context(root, ctx)
        movement = current['load_closure']['movement']
        if not movement.moving and not movement.turning and movement.current_cell == old_cell:
            raise AssertionError('%s did not issue a real viewer movement command' % action)
        wait_for_settled(action)
        if tuple(movement.controlled.world_position) == old_world:
            raise AssertionError('%s did not change world position' % action)
        return {'old_camera': old_camera, 'new_camera': tuple(movement.camera),
                'old_cell': old_cell, 'new_cell': tuple(movement.current_cell)}

    def click_from_actor_view_offset(offset_x, offset_y, action):
        current = _current_context(root, ctx)
        movement = current['load_closure']['movement']
        actor_float = tuple(movement.controlled.float_world)
        camera = tuple(movement.camera)
        actor_projection = (actor_float[0] - camera[0],
                            actor_float[1] - camera[1])
        source_point = (
            int(round(actor_projection[0] + offset_x)),
            int(round(actor_projection[1] + offset_y)))
        source_width, source_height = current['holder']['pre_fit_size']
        source_width *= scale
        source_height *= scale
        if not (0 <= source_point[0] < source_width
                and 0 <= source_point[1] < source_height):
            raise AssertionError('%s camera-relative click is outside the fitted source image: %r'
                                 % (action, source_point))
        result = click_viewport(source_point[0], source_point[1], action)
        result['source_point'] = list(source_point)
        result['actor_projection_before'] = list(actor_projection)
        result['actor_view_offset'] = [offset_x, offset_y]
        return result

    def save_variant(name):
        current = _current_context(root, ctx)
        if current['load_closure']['state'].get('zemfira_page') is not None:
            raise AssertionError('attempted Save on an active dialogue page')
        click_button(save_button, 'save-' + name)
        wait_for(lambda: checkpoint_path.is_file()
                 and _status(ctx).startswith('Saved '), 'Save ' + name)
        blob = checkpoint_path.read_bytes()
        document = json.loads(blob.decode('utf-8'))
        if document.get('schema') != 2 or document.get('scene') != 'RL_5':
            raise AssertionError('Save emitted an unexpected checkpoint document')
        run['documents'][name] = {
            'path': str((run_dir / 'checkpoint.json').relative_to(PROJECT)).replace('\\', '/'),
            'size': len(blob), 'sha256': hashlib.sha256(blob).hexdigest(),
            'document': document,
        }
        run.setdefault('_saved_bytes', {})[name] = blob
        return document

    def direct_refusal(label, expected_condition):
        before = _session_snapshot(ctx)
        rendered_before = _render_identity(ctx)
        button_state_before = str(load_button.cget('state'))
        visible_text_before = str(load_button.cget('text'))
        status_before = _status(ctx)
        load_command()
        root.update_idletasks()
        after = _session_snapshot(ctx)
        rendered_after = _render_identity(ctx)
        if before != after or rendered_before != rendered_after:
            raise AssertionError('%s refusal changed live session or rendered widget' % label)
        status_after = _status(ctx)
        if not status_after.startswith('Load refused:'):
            raise AssertionError('%s direct action did not report a named boundary refusal: %r'
                                 % (label, status_after))
        if str(load_button.cget('state')) != 'disabled':
            raise AssertionError('%s Load eligibility is not visibly disabled' % label)
        record = {
            'label': label, 'expected_condition': expected_condition,
            'action': 'captured direct Load callback; no pointer/key input',
            'before_snapshot': before, 'after_snapshot': after,
            'render_before': rendered_before, 'render_after': rendered_after,
            'button_state_before': button_state_before,
            'button_state_after': str(load_button.cget('state')),
            'button_text_before': visible_text_before,
            'button_text_after': str(load_button.cget('text')),
            'status_before': status_before, 'status_after': status_after,
            'input_event_count': len(run['input_events']),
        }
        record['screenshot_after'] = screenshot(label + '-visible-refusal')['path']
        run['direct_boundary_checks'].append(record)
        return record

    def click_load(action, before_input=None):
        if str(load_button.cget('state')) != 'normal':
            raise AssertionError('%s Load is visibly disabled: %s' % (
                action, load_button.cget('text')))
        widget_id = id(load_button)
        click_button(load_button, action, before_input=before_input)
        if id(load_button) != widget_id:
            raise AssertionError('same-window Load widget identity changed')
        return widget_id
    def click_load_observed(action, label):
        observed = {}
        callback = button_callbacks[id(load_button)]['callable']
        def observe_callback():
            observed['before'] = _session_snapshot(ctx)
            observed['render_before'] = _render_identity(ctx)
            observed['checkpoint_before'] = (
                checkpoint_path.read_bytes() if checkpoint_path.is_file() else None)
            try:
                return callback()
            finally:
                observed['after'] = _session_snapshot(ctx)
                observed['render_after'] = _render_identity(ctx)
                observed['checkpoint_after'] = (
                    checkpoint_path.read_bytes() if checkpoint_path.is_file() else None)
        def install_callback():
            wait_for_next_tick(label + ' callback baseline')
            load_button.configure(command=observe_callback)
        try:
            widget_id = click_load(action, before_input=install_callback)
        finally:
            load_button.configure(command=callback)
        observed['callback_id'] = id(callback)
        observed['callback_restored'] = (
            button_callbacks[id(load_button)]['callable'] is callback)
        return widget_id, observed
    retained_callbacks = []
    failure = None
    root_destroy_observation = {'called': False}
    original_root_destroy = None
    try:
        if checkpoint_path.exists():
            raise AssertionError('fresh RL_5 slot 1 already exists')
        initial = _current_context(root, ctx)
        initial_state = initial['load_closure']['state']
        initial_movement = initial['load_closure']['movement']
        initial_world = tuple(initial_movement.controlled.world_position)
        initial_camera = tuple(initial_movement.camera)
        if tuple(initial['holder']['display_size']) != (
                1024 // scale, 768 // scale):
            raise AssertionError('actual fitted RL_5 render size differs from requested scale: %r'
                                 % (initial['holder']['display_size'],))
        run['initial_world_position'] = list(initial_world)
        run['initial_camera'] = list(initial_camera)
        run['initial_roster'] = list(initial_state['hero_party_members'] or ())
        initial_policy_code = _policy_code(ctx)
        initial_policy_flag = _policy_flag(ctx)
        initial_render = _render_identity(ctx)
        run['initial_load_state'] = str(load_button.cget('state'))
        run['initial_load_text'] = str(load_button.cget('text'))
        if str(load_button.cget('state')) != 'normal':
            raise AssertionError('closed initial RL_5 Load boundary is not enabled')
        restart_button = live_button('Restart calculated RL_5 scenario (PORT_ONLY)')
        restart_command = button_callbacks[id(restart_button)]['callable']
        if getattr(restart_command, '__name__', '') != 'restart_rl5_scenario':
            raise AssertionError('visible Restart is not the ordinary RL_5 handler')
        slot1_button = live_button('Select slot 1')
        slot2_button = live_button('Select slot 2')
        save_button_id = id(save_button)
        load_button_id = id(load_button)
        restart_button_id = id(restart_button)
        slot1_button_id = id(slot1_button)
        slot2_button_id = id(slot2_button)
        root_widget_id = id(ctx['label'])

        def selection_handler_nonlocals():
            command = button_callbacks[id(slot1_button)]['callable']
            if not callable(command):
                raise AssertionError('slot selector has no captured callback')
            handler = inspect.getclosurevars(command).nonlocals.get(
                'select_rl5_checkpoint_slot')
            if not callable(handler):
                raise AssertionError('slot selector does not call the ordinary selection handler')
            return inspect.getclosurevars(handler).nonlocals

        def slot_paths():
            paths = selection_handler_nonlocals().get('rl5_checkpoint_slot_paths')
            if not isinstance(paths, dict) or set(paths) != {1, 2}:
                raise AssertionError('viewer did not expose exactly two calculated slot paths')
            return {slot: Path(path).resolve() for slot, path in paths.items()}

        def selected_slot():
            value = selection_handler_nonlocals().get('selected_checkpoint_slot')
            if type(value) is not int or value not in (1, 2):
                raise AssertionError('viewer selected-slot state is invalid: %r' % (value,))
            return value

        def selected_path():
            return _save_path(ctx)

        def file_bytes():
            return {slot: path.read_bytes() if path.is_file() else None
                    for slot, path in slot_paths().items()}

        def file_hashes():
            return {slot: (hashlib.sha256(path.read_bytes()).hexdigest()
                           if path.is_file() else None)
                    for slot, path in slot_paths().items()}

        def semantic_session():
            result = _session_snapshot(ctx)
            result.pop('movement_after_id', None)
            result.pop('clock_after_id', None)
            state_snapshot = result.get('state')
            if isinstance(state_snapshot, dict):
                state_snapshot.pop('movement_after_id', None)
                state_snapshot.pop('clock_after_id', None)
            return result

        def selection_snapshot():
            return {
                'session': semantic_session(),
                'render': _render_identity(ctx),
                'files': file_bytes(),
                'selected_slot': selected_slot(),
                'selected_path': str(selected_path()),
            }

        def callback_snapshot():
            return {
                'session': semantic_session(),
                'render': _render_identity(ctx),
                'files': file_bytes(),
                'selected_slot': selected_slot(),
                'selected_path': str(selected_path()),
            }

        def destination_text():
            current = _current_context(root, ctx)
            refresh_handler = current['load_closure'].get(
                'refresh_checkpoint_button')
            if not callable(refresh_handler):
                raise AssertionError('ordinary refresh handler is not captured')
            destination = inspect.getclosurevars(
                refresh_handler).nonlocals.get('checkpoint_destination_label')
            if destination is None:
                raise AssertionError('visible calculated destination status is missing')
            return str(destination.cget('text'))

        def relative(path):
            return str(Path(path).resolve().relative_to(PROJECT)).replace('\\', '/')

        def clicked_callback(button, callback, action, capture):
            observed = {}
            def observe_callback():
                observed['before'] = capture()
                try:
                    return callback()
                finally:
                    observed['after'] = capture()
            original_command = button_callbacks[id(button)]['callable']
            if original_command is not callback:
                raise AssertionError('%s callback identity changed before observation' % action)
            def install_callback():
                button.configure(command=observe_callback)
            try:
                event = click_button(button, action,
                                     before_input=install_callback)
            finally:
                button.configure(command=callback)
            observed['callback_restored'] = (
                button_callbacks[id(button)]['callable'] is callback
                and bool(str(button.cget('command'))))
            observed['event'] = event
            if not observed.get('callback_restored'):
                raise AssertionError('%s callback was not restored exactly' % action)
            return observed

        def click_selection(button, action, expected_slot):
            if str(button.cget('state')) != 'normal':
                raise AssertionError('%s selector is not enabled' % action)
            callback = button_callbacks[id(button)]['callable']
            before_slot = selected_slot()
            before_path = selected_path()
            observed = clicked_callback(button, callback, action,
                                        selection_snapshot)
            immediate_before = observed['before']
            immediate_after = observed['after']
            if (immediate_before['session'] != immediate_after['session']
                    or immediate_before['render'] != immediate_after['render']
                    or immediate_before['files'] != immediate_after['files']):
                raise AssertionError('%s changed session, rendered image, or checkpoint bytes'
                                     % action)
            if selected_slot() != expected_slot:
                raise AssertionError('%s selected slot %r, expected %r'
                                     % (action, selected_slot(), expected_slot))
            paths = slot_paths()
            if selected_path() != paths[expected_slot]:
                raise AssertionError('%s did not route the shared Save/Load path'
                                     % action)
            visible = destination_text()
            expected_display = relative(paths[expected_slot])
            if ('Selected slot %d: %s' % (expected_slot, expected_display)) not in visible:
                raise AssertionError('%s did not update the visible destination status'
                                     % action)
            if not str(save_button.cget('text')).startswith(
                    'Save RL_5 slot %d ' % expected_slot):
                raise AssertionError('%s did not update the visible Save target' % action)
            if not str(load_button.cget('text')).startswith(
                    'Load RL_5 slot %d ' % expected_slot):
                raise AssertionError('%s did not update the visible Load target' % action)
            after = selection_snapshot()
            run['events'].append({
                'action': action,
                'selected_slot_before': before_slot,
                'selected_slot_after': selected_slot(),
                'selected_path_before': relative(before_path),
                'selected_path_after': relative(selected_path()),
                'session_unchanged_during_callback': (
                    immediate_before['session'] == immediate_after['session']),
                'render_unchanged_during_callback': (
                    immediate_before['render'] == immediate_after['render']),
                'slot_bytes_unchanged_during_callback': (
                    immediate_before['files'] == immediate_after['files']),
                'callback_restored': observed['callback_restored'],
                'destination_status': visible,
                'slot_hashes_after_click': file_hashes(),
                'input_event': observed['event'],
            })
            return after

        def direct_selector_refusal(label, button, expected_condition):
            before = selection_snapshot()
            if str(button.cget('state')) != 'disabled':
                raise AssertionError('%s selector is not visibly disabled' % label)
            callback = button_callbacks[id(button)]['callable']
            input_count = len(run['input_events'])
            callback()
            root.update_idletasks()
            after = selection_snapshot()
            status = _status(ctx)
            if (before['session'] != after['session']
                    or before['render'] != after['render']
                    or before['files'] != after['files']
                    or before['selected_slot'] != after['selected_slot']
                    or before['selected_path'] != after['selected_path']):
                raise AssertionError('%s direct refusal changed session, frame, files, or selection'
                                     % label)
            if not status.startswith('Slot selection refused:'):
                raise AssertionError('%s direct callback did not name its refusal: %r'
                                     % (label, status))
            if len(run['input_events']) != input_count:
                raise AssertionError('%s direct callback unexpectedly sent pointer/key input'
                                     % label)
            record = {
                'label': label,
                'expected_condition': expected_condition,
                'action': 'captured direct slot-selector callback; no pointer/key input',
                'before': {
                    'selected_slot': before['selected_slot'],
                    'selected_path': relative(before['selected_path']),
                    'slot_hashes': {slot: (hashlib.sha256(payload).hexdigest()
                                           if payload is not None else None)
                                    for slot, payload in before['files'].items()},
                    'session': before['session'], 'render': before['render'],
                },
                'after': {
                    'selected_slot': after['selected_slot'],
                    'selected_path': relative(after['selected_path']),
                    'slot_hashes': {slot: (hashlib.sha256(payload).hexdigest()
                                           if payload is not None else None)
                                    for slot, payload in after['files'].items()},
                    'session': after['session'], 'render': after['render'],
                },
                'button_state_after': str(button.cget('state')),
                'status_after': status,
                'input_event_count_before': input_count,
                'input_event_count_after': len(run['input_events']),
            }
            record['screenshot_after'] = screenshot(label + '-visible-refusal')['path']
            run['direct_boundary_checks'].append(record)
            return record

        def direct_stale_selector_refusal(label, button, expected_condition,
                                          mutate, restore):
            if str(button.cget('state')) != 'normal':
                raise AssertionError('%s selector was not enabled before stale-callback mutation'
                                     % label)
            callback = button_callbacks[id(button)]['callable']
            input_count = len(run['input_events'])
            mutate()
            try:
                before = selection_snapshot()
                callback()
                root.update_idletasks()
                after = selection_snapshot()
                status = _status(ctx)
                if (before['session'] != after['session']
                        or before['render'] != after['render']
                        or before['files'] != after['files']
                        or before['selected_slot'] != after['selected_slot']
                        or before['selected_path'] != after['selected_path']):
                    raise AssertionError(
                        '%s stale callback changed session, frame, files, or selection'
                        % label)
                if not status.startswith('Slot selection refused:'):
                    raise AssertionError(
                        '%s stale callback did not name its refusal: %r'
                        % (label, status))
                if len(run['input_events']) != input_count:
                    raise AssertionError(
                        '%s stale callback unexpectedly sent pointer/key input'
                        % label)
                record = {
                    'label': label,
                    'expected_condition': expected_condition,
                    'action': ('captured direct stale slot-selector callback; '
                               'no pointer/key input'),
                    'before': {
                        'selected_slot': before['selected_slot'],
                        'selected_path': relative(before['selected_path']),
                        'slot_hashes': {
                            slot: (hashlib.sha256(payload).hexdigest()
                                   if payload is not None else None)
                            for slot, payload in before['files'].items()},
                        'session': before['session'],
                        'render': before['render'],
                    },
                    'after': {
                        'selected_slot': after['selected_slot'],
                        'selected_path': relative(after['selected_path']),
                        'slot_hashes': {
                            slot: (hashlib.sha256(payload).hexdigest()
                                   if payload is not None else None)
                            for slot, payload in after['files'].items()},
                        'session': after['session'],
                        'render': after['render'],
                    },
                    'button_state_after': str(button.cget('state')),
                    'status_after': status,
                    'input_event_count_before': input_count,
                    'input_event_count_after': len(run['input_events']),
                }
                record['screenshot_after'] = screenshot(
                    label + '-visible-refusal')['path']
                run['direct_boundary_checks'].append(record)
                return record
            finally:
                restore()
                refresh = _current_context(root, ctx)['load_closure'].get(
                    'refresh_checkpoint_button')
                if callable(refresh):
                    refresh()
                    root.update_idletasks()


        paths = slot_paths()
        if selected_slot() != 1 or selected_path() != paths[1]:
            raise AssertionError('default RL_5 selection is not configured slot 1')
        if paths[2] != paths[1].with_name(paths[1].stem + '-slot2' + paths[1].suffix):
            raise AssertionError('slot 2 is not the deterministic sibling of slot 1')
        if not is_within(paths[1], PROJECT) or not is_within(paths[2], PROJECT):
            raise AssertionError('calculated slots escaped the resolved project root')
        for path in paths.values():
            assert_writable_target(path, label='Iteration1418 C092 calculated slot preflight')
            if path.exists():
                raise AssertionError('fresh acceptance slot already exists: %s' % path)
        run['slot_paths'] = {slot: relative(path) for slot, path in paths.items()}
        run['initial_selected_slot'] = selected_slot()
        run['initial_destination_status'] = destination_text()
        if ('PORT_ONLY' not in run['initial_destination_status']
                or relative(paths[1]) not in run['initial_destination_status']
                or relative(paths[2]) not in run['initial_destination_status']):
            raise AssertionError('visible destination status omitted PORT_ONLY or a slot path')
        if str(slot1_button.cget('state')) != 'normal' or str(slot2_button.cget('state')) != 'normal':
            raise AssertionError('settled closed RL_5 slot selectors are not enabled')
        screenshot('initial-closed-two-slot-boundary')

        click_selection(slot2_button, 'select-slot2-read-only', 2)
        click_selection(slot1_button, 'select-slot1-read-only', 1)
        selector_nonlocals = selection_handler_nonlocals()
        selector_guard = inspect.getclosurevars(
            selector_nonlocals['rl5_checkpoint_load_ready']).nonlocals
        scene_ref = selector_guard['scene']
        state_ref = selector_guard['state']
        original_scene_name = scene_ref.name
        if original_scene_name.casefold() != 'rl_5':
            raise AssertionError('stale selector tests require the RL_5 scene')
        direct_stale_selector_refusal(
            'wrong-scene-selector-refusal', slot2_button,
            'active scene name differs from RL_5',
            lambda: setattr(scene_ref, 'name', 'L1_3'),
            lambda: setattr(scene_ref, 'name', original_scene_name))
        original_scene_changed = state_ref['scene_changed']
        direct_stale_selector_refusal(
            'changed-scene-selector-refusal', slot2_button,
            'scene_changed flag is true',
            lambda: state_ref.__setitem__('scene_changed', True),
            lambda: state_ref.__setitem__('scene_changed',
                                          original_scene_changed))
        original_done = state_ref['done']
        direct_stale_selector_refusal(
            'done-session-selector-refusal', slot2_button,
            'done flag is true while the root remains alive',
            lambda: state_ref.__setitem__('done', True),
            lambda: state_ref.__setitem__('done', original_done))


        page = open_marker('open-initial-page-for-selector-refusal')
        if page is None or _current_page_keys(ctx) is None:
            raise AssertionError('source-backed initial page did not open')
        direct_selector_refusal('active-page-selector-refusal', slot2_button,
                                'calculated dialogue page open')
        click_live_button('Close calculated Земфира page',
                          'close-initial-page-after-selector-refusal')
        wait_for(lambda: _current_page_keys(ctx) is None,
                 'closed page after selector refusal')

        current = _current_context(root, ctx)
        point = fitted_view_point(514, 300, current['holder'])
        click_at(current['label'], point[0], point[1],
                 'ordinary-walk-start-for-unsettled-selector-refusal',
                 {'source_point': [514, 300]})
        movement = _current_context(root, ctx)['load_closure']['movement']
        if not movement.moving and not movement.turning:
            raise AssertionError('unsettled selector refusal setup did not start movement')
        direct_selector_refusal('unsettled-movement-selector-refusal', slot2_button,
                                'mover moving or turning')
        wait_for_settled('settled-after-unsettled-selector-refusal')
        if (str(slot1_button.cget('state')) != 'normal'
                or str(slot2_button.cget('state')) != 'normal'):
            raise AssertionError('settled selectors did not re-enable after movement')

        def record_page_observation(action, page):
            page_map = page if isinstance(page, dict) else {}
            keys = list(page_map.get('keys') or ())
            display_keys = list(page_map.get('display_keys') or ())
            selectable_keys = list(page_map.get('selectable_keys') or ())
            selectable_set = set(selectable_keys)
            expected_selectable_keys = [
                key for key in display_keys[1:] if key in selectable_set]
            widget_records = []
            for button in reversed(tuple(buttons)):
                metadata = button_callbacks.get(id(button), {})
                if not metadata.get('is_dialogue_choice'):
                    continue
                defaults = list(metadata.get('callback_defaults') or ())
                callback_key = defaults[0] if defaults else None
                record = {
                    'tk_path': str(button),
                    'callback_selected_key': callback_key,
                    'callback_epoch': defaults[1] if len(defaults) > 1 else None,
                    'exists': False,
                    'mapped': False,
                    'viewable': False,
                    'state': None,
                    'text': None,
                }
                try:
                    record['exists'] = bool(button.winfo_exists())
                    if record['exists']:
                        record['mapped'] = bool(button.winfo_ismapped())
                        record['viewable'] = bool(button.winfo_viewable())
                        record['state'] = str(button.cget('state'))
                        record['text'] = str(button.cget('text'))
                except tkinter.TclError as exc:
                    record['probe_error'] = str(exc)
                widget_records.append(record)
            visible_enabled_reply_keys = sorted({
                record['callback_selected_key'] for record in widget_records
                if record['exists'] and record['viewable']
                and record['state'] == 'normal'
                and isinstance(record['callback_selected_key'], int)
            })
            observation = {
                'action': action,
                'source': page_map.get('source'),
                'keys': keys,
                'display_keys': display_keys,
                'selectable_keys': selectable_keys,
                'expected_selectable_keys': expected_selectable_keys,
                'visible_enabled_reply_keys': visible_enabled_reply_keys,
                'visible_choice_widgets': widget_records,
                'page_snapshot': _normalize(page) if page is not None else None,
            }
            run['events'].append(observation)
            image = screenshot('observed-' + action)
            observation['screenshot_after'] = image.get('path') if isinstance(image, dict) else None
            return observation

        person_id = __import__('dialogue_entry').ZEMFIRA_PERSON_ID
        def ensure_camera_follow(action):
            current_movement = _current_context(root, ctx)['load_closure']['movement']
            if not current_movement.camera_follow_enabled:
                click_button(live_button('Enable camera follow (PORT_ONLY)'), action)
            current_movement = _current_context(root, ctx)['load_closure']['movement']
            if not current_movement.camera_follow_enabled:
                raise AssertionError('%s did not enable camera follow' % action)
        def save_selected(document_name, action, expected_slot):
            path = paths[expected_slot]
            if selected_slot() != expected_slot or selected_path() != path:
                raise AssertionError('%s is not routed to selected slot %d' % (
                    action, expected_slot))
            if not str(save_button.cget('text')).startswith(
                    'Save RL_5 slot %d ' % expected_slot):
                raise AssertionError('%s visible Save target does not match selection' % action)
            before = callback_snapshot()
            callback = button_callbacks[id(save_button)]['callable']
            observed = clicked_callback(save_button, callback, action,
                                        callback_snapshot)
            wait_for(lambda: path.is_file() and _status(ctx).startswith('Saved '),
                     action + ': selected checkpoint published')
            after = callback_snapshot()
            if (observed['before']['session'] != observed['after']['session']
                    or observed['before']['render'] != observed['after']['render']):
                raise AssertionError('%s Save changed live session or rendered frame' % action)
            other_slot = 2 if expected_slot == 1 else 1
            if after['files'][other_slot] != before['files'][other_slot]:
                raise AssertionError('%s Save changed the unselected slot' % action)
            blob = path.read_bytes()
            document = json.loads(blob.decode('utf-8'))
            if document.get('schema') != 2 or document.get('scene') != 'RL_5':
                raise AssertionError('%s emitted an unexpected raw checkpoint document' % action)
            run['documents'][document_name] = {
                'version_identity': document_name,
                'path': relative(path), 'size': len(blob),
                'sha256': hashlib.sha256(blob).hexdigest(),
                'document': document,
            }
            run.setdefault('_saved_bytes', {})[document_name] = blob
            join = _live_join(ctx, document)
            run['joins'][document_name] = join
            run['events'].append({
                'action': action + '-published',
                'selected_slot': selected_slot(), 'path': relative(path),
                'sha256': hashlib.sha256(blob).hexdigest(),
                'session_unchanged_during_save': (
                    observed['before']['session'] == observed['after']['session']),
                'render_unchanged_during_save': (
                    observed['before']['render'] == observed['after']['render']),
                'unselected_slot_unchanged': (
                    after['files'][other_slot] == before['files'][other_slot]),
                'live_join': join,
            })
            screenshot(action + '-saved')
            return document, blob

        click_selection(slot2_button, 'select-slot2-before-branch-b', 2)
        page = open_marker('open-order-page-branch-b')
        branch_b_initial_page = record_page_observation(
            'initial-order-page-before-B-code1', page)
        if (branch_b_initial_page['source'] != 'CSCRIPT_CALCULATED'
                or branch_b_initial_page['keys'] != [886, 892, 6645, 4391]
                or 4391 not in branch_b_initial_page['selectable_keys']
                or 4391 not in branch_b_initial_page['visible_enabled_reply_keys']):
            raise AssertionError('B-first initial order page lacked the recorded selectable 4391 route')
        click_choice(4391, 'open-order-menu-branch-b',
                     expected_next=(4394, 4443, 4462, 4502))
        click_choice(4443, 'choose-code1-branch-b',
                     expected_next=(9741, 568))
        click_choice(568, 'close-code1-branch-b', expected_next=None)
        if _policy_code(ctx) != 1 or _policy_flag(ctx) is not None:
            raise AssertionError('branch B authored code-1 order did not preserve the unevaluated state flag')
        state = _current_context(root, ctx)['load_closure']['state']
        if tuple(state['hero_party_members']) != tuple(run['initial_roster']):
            raise AssertionError('branch B authored order changed the fresh party roster')

        walk_b = click_from_actor_view_offset(0, 30, 'ordinary-walk-branch-b')
        ensure_camera_follow('enable-camera-follow-branch-b')
        camera_before_branch_b_pan = tuple(
            _current_context(root, ctx)['load_closure']['movement'].camera)
        for index, direction in enumerate(
                ('Pan view right', 'Pan view left', 'Pan view down', 'Pan view up')):
            movement = _current_context(root, ctx)['load_closure']['movement']
            if tuple(movement.camera) != initial_camera:
                break
            click_button(live_button(direction),
                         'pan-camera-branch-b-%d' % index)
        ensure_camera_follow('reenable-camera-follow-branch-b')
        movement = _current_context(root, ctx)['load_closure']['movement']
        if (tuple(movement.controlled.world_position) == initial_world
                or tuple(movement.camera) == initial_camera):
            raise AssertionError('branch B did not diverge in world position and camera from the initial state')
        if not movement.camera_follow_enabled:
            raise AssertionError('branch B did not save enabled camera follow')
        doc_b, bytes_b = save_selected('branch-b-slot2-original', 'save-branch-b-slot2', 2)
        if (tuple(doc_b['party_members']) != tuple(run['initial_roster'])
                or len(doc_b['party_members']) != 1):
            raise AssertionError('branch B did not preserve the configured one-member startup roster')
        if (tuple(doc_b['world_position']) == initial_world
                or tuple(doc_b['camera']) == initial_camera
                or doc_b['policies'].get(str(person_id)) != 1
                or doc_b['policy_flags'].get(str(person_id)) is not None):
            raise AssertionError('saved B omitted its distinct progressed position/camera/code-1 boundary')
        branch_b_pan_result = tuple(doc_b['camera'])
        page = open_marker('reenter-initial-order-page-before-A-removal-after-B')
        pre_removal_page = record_page_observation(
            'pre-removal-initial-order-page-after-B', page)
        if (pre_removal_page['source'] != 'CSCRIPT_CALCULATED'
                or pre_removal_page['keys'] != [886, 892, 6645, 4391]
                or 4391 not in pre_removal_page['selectable_keys']
                or 4391 not in pre_removal_page['visible_enabled_reply_keys']):
            raise AssertionError('pre-removal initial page lacked the recorded selectable 4391 route')
        click_choice(4391, 'open-order-menu-branch-a',
                     expected_next=(4394, 4443, 4462, 4502))
        click_choice(4462, 'choose-code0-branch-a',
                     expected_next=(4512, 568))
        click_choice(568, 'close-code0-branch-a', expected_next=None)
        if _policy_code(ctx) != 0 or _policy_flag(ctx) != 1:
            raise AssertionError('branch A authored order/close did not read back')
        click_selection(slot1_button, 'select-slot1-before-branch-a-removal', 1)
        page = open_marker('open-party-removal-page-branch-a')
        if page is None:
            raise AssertionError('branch A party page is missing')
        click_choice(6645, 'enter-party-removal-branch-a',
                     expected_next=(899, 900))
        click_choice(900, 'remove-party-branch-a', expected_next=None)
        state = _current_context(root, ctx)['load_closure']['state']
        if tuple(state['hero_party_members']) != ():
            raise AssertionError('branch A party removal did not empty the roster')
        if _policy_code(ctx) != 0 or _policy_flag(ctx) != 1:
            raise AssertionError('branch A off-roster order/flag was not retained')

        walk_a = click_from_actor_view_offset(0, 30, 'ordinary-walk-branch-a')
        ensure_camera_follow('enable-camera-follow-branch-a')
        click_button(live_button('Pan view right'), 'pan-camera-branch-a')
        ensure_camera_follow('reenable-camera-follow-branch-a')
        movement = _current_context(root, ctx)['load_closure']['movement']
        if tuple(movement.camera) == initial_camera:
            raise AssertionError('branch A walk/follow/pan left the initial camera unchanged')
        if not movement.camera_follow_enabled:
            raise AssertionError('branch A did not save enabled camera follow')

        doc_a, bytes_a = save_selected('branch-a-slot1', 'save-branch-a-slot1', 1)
        if (doc_a['world_position'] == list(initial_world)
                or doc_a['camera'] == list(initial_camera)
                or doc_a['camera_follow_enabled'] is not True
                or doc_a['party_members'] != []
                or doc_a['policies'].get(str(person_id)) != 0
                or doc_a['policy_flags'].get(str(person_id)) != 1):
            raise AssertionError('branch A document omitted progressed walk/camera/party/order state')

        if (doc_b['world_position'] == doc_a['world_position']
                or doc_b['camera'] == doc_a['camera']
                or doc_b['party_members'] == doc_a['party_members']
                or doc_b['policies'].get(str(person_id)) == doc_a['policies'].get(str(person_id))
                or doc_b['policy_flags'].get(str(person_id)) is not None):
            raise AssertionError('branch A/B documents do not differ in world, camera, party, and order')
        if doc_b['policies'].get(str(person_id)) != 1:
            raise AssertionError('branch B document did not retain authored code-1 policy')
        run['initial_branch_comparison'] = {
            'slot1_sha256': hashlib.sha256(bytes_a).hexdigest(),
            'slot2_sha256': hashlib.sha256(bytes_b).hexdigest(),
            'documents_byte_distinct': bytes_a != bytes_b,
            'world_position_distinct': doc_a['world_position'] != doc_b['world_position'],
            'camera_distinct': doc_a['camera'] != doc_b['camera'],
            'party_distinct': doc_a['party_members'] != doc_b['party_members'],
            'policy_distinct': doc_a['policies'] != doc_b['policies'],
            'session_overrides_a': doc_a['session_overrides'],
            'session_overrides_b': doc_b['session_overrides'],
            'branch_a_walk': walk_a,
            'branch_b_walk': walk_b,
            'branch_b_camera_before_pan': list(camera_before_branch_b_pan),
            'branch_b_pan_result': list(branch_b_pan_result),
        }

        before_b_reunion_context = _current_context(root, ctx)
        before_b_reunion_state = before_b_reunion_context['load_closure']['state']
        party_before_reunion = tuple(before_b_reunion_state['hero_party_members'] or ())
        expected_reunion_party = tuple(run['initial_roster'])
        if len(expected_reunion_party) != 1:
            raise AssertionError('C092 authored reunion requires the one-member startup roster')
        if party_before_reunion:
            raise AssertionError('slot-1 absent-party boundary is not live before reunion')
        if _policy_code(ctx) != 0 or _policy_flag(ctx) != 1:
            raise AssertionError('absent-party A lost its authored code-0/flag-1 boundary')
        marker_before_reunion = before_b_reunion_state.get('zemfira_target')
        if not isinstance(marker_before_reunion, dict) or not marker_before_reunion.get('source'):
            raise AssertionError('absent-party A has no source-backed current-camera reunion marker')
        marker_record = _normalize(marker_before_reunion)
        files_before_reunion = file_bytes()
        hashes_before_reunion = file_hashes()
        selection_before_reunion = (selected_slot(), selected_path())
        page = open_marker('reopen-current-camera-reunion-after-absent-A')
        reunion_page_source = page.get('source') if page is not None else None
        reunion_page_keys = tuple(page.get('keys', ())) if page is not None else ()
        if reunion_page_source != 'CSCRIPT_CALCULATED' or not reunion_page_keys:
            raise AssertionError('absent-party reunion did not open a source-backed calculated page')
        reunion_context = _current_context(root, ctx)
        reunion_state = reunion_context['load_closure']['state']
        party_after_reunion = tuple(reunion_state['hero_party_members'] or ())
        if party_after_reunion != expected_reunion_party or len(party_after_reunion) != 1:
            raise AssertionError('authored reunion did not read back exactly one companion')
        if _policy_code(ctx) != 0 or _policy_flag(ctx) != 1:
            raise AssertionError('authored reunion changed absent-party A order or state flag')
        if ((selected_slot(), selected_path()) != selection_before_reunion
                or file_bytes() != files_before_reunion):
            raise AssertionError('authored reunion changed selected destination or checkpoint bytes')
        click_live_button('Close calculated Земфира page',
                          'close-absent-A-reunion-after-branch-B-save')
        if _current_page_keys(ctx) is not None:
            raise AssertionError('authored reunion page did not close before branch-B continuation')
        closed_reunion_state = _current_context(root, ctx)['load_closure']['state']
        party_after_close = tuple(closed_reunion_state['hero_party_members'] or ())
        reunion_page_closed = party_after_close == party_after_reunion
        if (not reunion_page_closed or _policy_code(ctx) != 0 or _policy_flag(ctx) != 1
                or (selected_slot(), selected_path()) != selection_before_reunion
                or file_bytes() != files_before_reunion):
            raise AssertionError('closing the reunion page changed the earned party/session boundary')
        run['events'].append({
            'action': 'absent-A-authored-reunion-after-branch-b-save',
            'marker_source': marker_record.get('source'),
            'marker': marker_record,
            'page_source': reunion_page_source,
            'page_keys': list(reunion_page_keys),
            'party_before': list(party_before_reunion),
            'party_after': list(party_after_reunion),
            'expected_party': list(expected_reunion_party),
            'companion_count': len(party_after_reunion),
            'page_closed_after': reunion_page_closed,
            'policy_code_before': 0, 'policy_flag_before': 1,
            'policy_code_after': _policy_code(ctx),
            'policy_flag_after': _policy_flag(ctx),
            'selected_slot_before': selection_before_reunion[0],
            'selected_slot_after': selected_slot(),
            'selected_path_before': relative(selection_before_reunion[1]),
            'selected_path_after': relative(selected_path()),
            'slot_hashes_before': hashes_before_reunion,
            'slot_hashes_after': file_hashes(),
            'slot_bytes_unchanged': file_bytes() == files_before_reunion,
            'selection_unchanged': (
                (selected_slot(), selected_path()) == selection_before_reunion),
        })
        screenshot('absent-A-authored-reunion-after-branch-B-save')
        reunion_walk_context_before = _current_context(root, ctx)
        reunion_walk_movement_before = reunion_walk_context_before['load_closure']['movement']
        reunion_walk_world_before = tuple(
            reunion_walk_movement_before.controlled.world_position)
        reunion_walk_camera_before = tuple(reunion_walk_movement_before.camera)
        reunion_walk_selection_before = (selected_slot(), selected_path())
        reunion_walk_files_before = file_bytes()
        if (_current_page_keys(ctx) is not None
                or tuple(reunion_walk_context_before['load_closure']['state']['hero_party_members'] or ())
                   != expected_reunion_party
                or _policy_code(ctx) != 0 or _policy_flag(ctx) != 1):
            raise AssertionError('post-reunion walk did not start from the closed absent-A earned boundary')
        reunion_walk = click_from_actor_view_offset(
            0, 30, 'ordinary-walk-after-absent-A-reunion')
        reunion_walk_context_after = _current_context(root, ctx)
        reunion_walk_movement_after = reunion_walk_context_after['load_closure']['movement']
        reunion_walk_world_after = tuple(
            reunion_walk_movement_after.controlled.world_position)
        reunion_walk_camera_after = tuple(reunion_walk_movement_after.camera)
        reunion_walk_settled = (
            not reunion_walk_movement_after.moving
            and not reunion_walk_movement_after.turning
            and reunion_walk_movement_after.current_cell == reunion_walk_movement_after.destination
            and reunion_walk_movement_after.route_error is None)
        reunion_walk_selection_unchanged = (
            (selected_slot(), selected_path()) == reunion_walk_selection_before)
        reunion_walk_files_unchanged = file_bytes() == reunion_walk_files_before
        reunion_walk_party = tuple(
            reunion_walk_context_after['load_closure']['state']['hero_party_members'] or ())
        if (not reunion_walk_settled
                or reunion_walk_world_after == reunion_walk_world_before
                or not reunion_walk_selection_unchanged
                or not reunion_walk_files_unchanged
                or reunion_walk_party != expected_reunion_party
                or _policy_code(ctx) != 0 or _policy_flag(ctx) != 1
                or not reunion_walk_movement_after.camera_follow_enabled):
            raise AssertionError('post-reunion ordinary walk failed settlement or changed saved branches/selection')
        run['events'].append({
            'action': 'post-reunion-walk-boundary',
            'walk': reunion_walk,
            'world_position_before': list(reunion_walk_world_before),
            'world_position_after': list(reunion_walk_world_after),
            'camera_before': list(reunion_walk_camera_before),
            'camera_after': list(reunion_walk_camera_after),
            'movement_settled': reunion_walk_settled,
            'camera_follow_enabled': reunion_walk_movement_after.camera_follow_enabled,
            'party_members': list(reunion_walk_party),
            'policy_code': _policy_code(ctx),
            'policy_flag': _policy_flag(ctx),
            'selection_unchanged': reunion_walk_selection_unchanged,
            'slot_bytes_unchanged': reunion_walk_files_unchanged,
        })
        screenshot('ordinary-walk-after-absent-A-reunion')
        def load_selected(document_name, action, expected_slot, document, expected_files,
                          loaded_document_identity=None):
            path = paths[expected_slot]
            expected_payload = expected_files.get(expected_slot)
            if expected_payload is None or path.read_bytes() != expected_payload:
                raise AssertionError('%s expected document bytes are not the selected file'
                                     % action)
            expected_document_sha256 = hashlib.sha256(expected_payload).hexdigest()
            if json.loads(expected_payload.decode('utf-8')) != document:
                raise AssertionError('%s document identity does not match selected bytes'
                                     % action)
            if selected_slot() != expected_slot or selected_path() != path:
                raise AssertionError('%s is not routed to selected slot %d' % (
                    action, expected_slot))
            if not str(load_button.cget('text')).startswith(
                    'Load RL_5 slot %d ' % expected_slot):
                raise AssertionError('%s visible Load target does not match selection' % action)
            widget_id = id(load_button)
            click_button(load_button, action)
            if _status(ctx).startswith('Load refused'):
                raise AssertionError('%s visible Load refused a valid branch: %s'
                                     % (action, _status(ctx)))
            joined = _live_join(ctx, document)
            if file_bytes() != expected_files:
                raise AssertionError('%s Load changed selected or unselected checkpoint bytes'
                                     % action)
            if id(load_button) != widget_id or selected_path() != path:
                raise AssertionError('%s changed the ordinary Load widget or selected path'
                                     % action)
            run['joins'][document_name] = joined
            run['events'].append({
                'action': action, 'selected_slot': selected_slot(),
                'join_identity': document_name,
                'loaded_document_identity': loaded_document_identity or document_name,
                'loaded_document_sha256': expected_document_sha256,
                'path': relative(path), 'live_join': joined,
                'slot_hashes_after': file_hashes(),
                'unselected_slot_sha256': hashlib.sha256(
                    paths[2 if expected_slot == 1 else 1].read_bytes()).hexdigest(),
                'load_widget_id': widget_id,
            })
            screenshot(action + '-joined')
            return joined

        click_selection(slot2_button,
                        'select-slot2-before-original-B-load-after-reunion', 2)
        original_b_files_before_load = file_bytes()
        original_b_hash = hashlib.sha256(bytes_b).hexdigest()
        if (original_b_files_before_load.get(1) != bytes_a
                or original_b_files_before_load.get(2) != bytes_b):
            raise AssertionError('original B Load precondition lost a saved slot version')
        original_b_load_join = load_selected(
            'branch-b-slot2-original-after-reunion',
            'load-slot2-original-B-after-reunion', 2, doc_b,
            original_b_files_before_load,
            loaded_document_identity='branch-b-slot2-original')
        original_b_load_event = run['events'][-1]
        if (not original_b_load_join.get('equal')
                or original_b_load_join['live']['policy_code'] != 1
                or original_b_load_join['live']['policy_flag'] is not None
                or tuple(original_b_load_join['live']['party_members'])
                   != tuple(run['initial_roster'])
                or original_b_load_event.get('loaded_document_identity')
                   != 'branch-b-slot2-original'
                or original_b_load_event.get('loaded_document_sha256') != original_b_hash):
            raise AssertionError('ordinary post-reunion Load did not consume the immutable original code-1 B')
        import rl5_checkpoint as checkpoint_module
        exact_replace = checkpoint_module.os.replace
        slot1_before_fault = paths[1].read_bytes()
        slot2_before_fault = paths[2].read_bytes()
        writer_fault = {'calls': 0, 'callable_id': id(exact_replace)}
        def fail_slot2_replace(source, destination):
            temporary = Path(source).resolve()
            target = Path(destination).resolve()
            writer_fault['calls'] += 1
            writer_fault['temporary'] = str(temporary)
            writer_fault['destination'] = relative(target)
            writer_fault['temporary_exists_at_replace'] = temporary.is_file()
            writer_fault['temporary_same_directory'] = temporary.parent == target.parent
            writer_fault['destination_is_selected_slot2'] = target == paths[2]
            writer_fault['temporary_sha256'] = (
                hashlib.sha256(temporary.read_bytes()).hexdigest()
                if temporary.is_file() else None)
            checkpoint_module.os.replace = exact_replace
            raise OSError('C092 injected selected-slot os.replace failure')
        before_fault_save_widget = {
            'id': id(save_button), 'text': str(save_button.cget('text')),
            'state': str(save_button.cget('state')),
        }
        if selected_slot() != 2 or selected_path() != paths[2]:
            raise AssertionError('writer fault precondition is not selected slot 2')
        if not before_fault_save_widget['text'].startswith('Save RL_5 slot 2 '):
            raise AssertionError('writer fault is not attached to the visible slot-2 Save')
        checkpoint_module.os.replace = fail_slot2_replace
        try:
            observed_fault = clicked_callback(
                save_button, button_callbacks[id(save_button)]['callable'],
                'slot2-atomic-writer-fault', callback_snapshot)
        finally:
            checkpoint_module.os.replace = exact_replace
        fault_status = _status(ctx)
        temporary = Path(writer_fault.get('temporary', '')) if writer_fault.get('temporary') else None
        fault_checks = {
            'replace_called_once': writer_fault.get('calls') == 1,
            'temporary_existed_at_replace': writer_fault.get('temporary_exists_at_replace') is True,
            'temporary_shared_destination_directory': writer_fault.get('temporary_same_directory') is True,
            'destination_was_slot2': writer_fault.get('destination_is_selected_slot2') is True,
            'replace_callable_restored': checkpoint_module.os.replace is exact_replace,
            'temporary_cleaned': temporary is not None and not temporary.exists(),
            'slot1_bytes_preserved': paths[1].read_bytes() == slot1_before_fault,
            'slot2_old_bytes_preserved': paths[2].read_bytes() == slot2_before_fault,
            'session_preserved': (
                observed_fault['before']['session'] ==
                observed_fault['after']['session']),
            'rendered_image_preserved': (
                observed_fault['before']['render'] ==
                observed_fault['after']['render']),
            'selection_preserved': (selected_slot() == 2
                                    and selected_path() == paths[2]),
            'callback_boundary_preserved': (
                observed_fault['before']['session'] == observed_fault['after']['session']
                and observed_fault['before']['render'] == observed_fault['after']['render']
                and observed_fault['before']['files'] == observed_fault['after']['files']),
            'visible_refusal': fault_status.startswith('Checkpoint refused:'),
            'same_save_button': id(save_button) == before_fault_save_widget['id'],
            'save_target_still_slot2': str(save_button.cget('text')).startswith(
                'Save RL_5 slot 2 '),
        }
        if not all(fault_checks.values()):
            raise AssertionError('selected slot writer fault failed checks: %r'
                                 % {name: result for name, result in fault_checks.items()
                                    if not result})
        run['events'].append({
            'action': 'slot2-atomic-write-fault', 'checks': fault_checks,
            'fault': writer_fault, 'status': fault_status,
            'slot1_sha256': hashlib.sha256(paths[1].read_bytes()).hexdigest(),
            'slot2_sha256': hashlib.sha256(paths[2].read_bytes()).hexdigest(),
            'save_widget': before_fault_save_widget,
        })
        screenshot('slot2-atomic-write-fault-visible-refusal')
        click_selection(slot2_button, 'select-slot2-same-selection-after-fault', 2)
        retry_b_doc, retry_b_bytes = save_selected(
            'branch-b-slot2-retry-after-reunion', 'slot2-same-save-retry', 2)
        if paths[1].read_bytes() != slot1_before_fault:
            raise AssertionError('slot-2 retry changed the unselected slot 1 bytes')
        original_b_record = run['documents']['branch-b-slot2-original']
        retry_b_record = run['documents']['branch-b-slot2-retry-after-reunion']
        retry_b_hash = hashlib.sha256(retry_b_bytes).hexdigest()
        if (run['_saved_bytes'].get('branch-b-slot2-original') != bytes_b
                or original_b_record.get('version_identity') != 'branch-b-slot2-original'
                or original_b_record.get('sha256') != original_b_hash
                or retry_b_record.get('version_identity') != 'branch-b-slot2-retry-after-reunion'
                or retry_b_record.get('sha256') != retry_b_hash
                or original_b_record is retry_b_record):
            raise AssertionError('same-save retry overwrote or lost the immutable original B version')
        retry_b_join = run['joins']['branch-b-slot2-retry-after-reunion']
        if (not retry_b_join.get('equal')
                or retry_b_join['live']['policy_code'] != 1
                or retry_b_join['live']['policy_flag'] is not None
                or tuple(retry_b_join['live']['party_members']) != tuple(run['initial_roster'])):
            raise AssertionError('same-save retry did not preserve the reloaded code-1 B state')
        event_actions = [event.get('action') for event in run['events']]
        required_ordered_actions = (
            'load-slot2-original-B-after-reunion',
            'slot2-atomic-write-fault',
            'slot2-same-save-retry-published')
        if any(event_actions.count(action) != 1 for action in required_ordered_actions):
            raise AssertionError('original-B Load/fault/retry events are not unique')
        if not (event_actions.index(required_ordered_actions[0])
                < event_actions.index(required_ordered_actions[1])
                < event_actions.index(required_ordered_actions[2])):
            raise AssertionError('writer fault/retry did not follow ordinary Load of original B')
        run['events'].append({
            'action': 'slot2-same-save-retry', 'same_save_widget': id(save_button),
            'selected_slot': selected_slot(), 'path': relative(selected_path()),
            'original_b_identity': 'branch-b-slot2-original',
            'original_b_sha256': original_b_hash,
            'retry_b_identity': 'branch-b-slot2-retry-after-reunion',
            'sha256': retry_b_hash,
            'slot1_unchanged': paths[1].read_bytes() == slot1_before_fault,
            'retry_live_join': retry_b_join,
            'save_status': _status(ctx),
        })

        final_slot1_bytes = paths[1].read_bytes()
        final_slot2_bytes = paths[2].read_bytes()
        if final_slot1_bytes != bytes_a or final_slot2_bytes != retry_b_bytes:
            raise AssertionError('final branch comparison did not capture the actual saved A/retry-B files')
        final_slot1_document = json.loads(final_slot1_bytes.decode('utf-8'))
        final_slot2_document = json.loads(final_slot2_bytes.decode('utf-8'))
        final_slot1_sha256 = hashlib.sha256(final_slot1_bytes).hexdigest()
        final_slot2_sha256 = hashlib.sha256(final_slot2_bytes).hexdigest()
        final_slot1_record = run['documents']['branch-a-slot1']
        final_slot2_record = run['documents']['branch-b-slot2-retry-after-reunion']
        original_b_record = run['documents']['branch-b-slot2-original']
        if (final_slot1_document != doc_a
                or final_slot2_document != retry_b_doc
                or final_slot1_document != final_slot1_record['document']
                or final_slot2_document != final_slot2_record['document']):
            raise AssertionError('final checkpoint bytes do not decode to their recorded version identities')
        hashes_match_consumed_documents = (
            final_slot1_sha256 == final_slot1_record['sha256']
            and final_slot2_sha256 == final_slot2_record['sha256']
            and final_slot1_sha256 == hashlib.sha256(bytes_a).hexdigest()
            and final_slot2_sha256 == hashlib.sha256(retry_b_bytes).hexdigest())
        separate_version_identities = (
            original_b_record.get('version_identity') == 'branch-b-slot2-original'
            and final_slot2_record.get('version_identity') == 'branch-b-slot2-retry-after-reunion'
            and original_b_record is not final_slot2_record
            and 'branch-b-slot2-original' in run['_saved_bytes']
            and 'branch-b-slot2-retry-after-reunion' in run['_saved_bytes'])
        final_b_code = final_slot2_document['policies'].get(str(person_id))
        final_b_flag = final_slot2_document['policy_flags'].get(str(person_id))
        final_b_party = list(final_slot2_document['party_members'])
        run['branch_comparison'] = {
            'slot1_identity': 'branch-a-slot1',
            'slot2_identity': 'branch-b-slot2-retry-after-reunion',
            'slot1_sha256': final_slot1_sha256,
            'slot2_sha256': final_slot2_sha256,
            'slot1_document_sha256': final_slot1_record['sha256'],
            'slot2_document_sha256': final_slot2_record['sha256'],
            'hashes_match_consumed_documents': hashes_match_consumed_documents,
            'bytes_match_saved_versions': (
                final_slot1_bytes == bytes_a and final_slot2_bytes == retry_b_bytes),
            'original_b_identity': 'branch-b-slot2-original',
            'original_b_sha256': original_b_hash,
            'original_b_load_identity': original_b_load_event.get('loaded_document_identity'),
            'original_b_loaded_document_sha256': original_b_load_event.get(
                'loaded_document_sha256'),
            'original_b_load_join_equal': original_b_load_join.get('equal'),
            'original_b_hash_immutable': (
                run['_saved_bytes'].get('branch-b-slot2-original') == bytes_b
                and original_b_record.get('sha256') == original_b_hash),
            'original_b_loaded_after_reunion_before_writer_fault': True,
            'retry_b_identity': 'branch-b-slot2-retry-after-reunion',
            'retry_b_sha256': final_slot2_sha256,
            'separate_version_identities': separate_version_identities,
            'compared_before_restart': True,
            'documents_byte_distinct': final_slot1_bytes != final_slot2_bytes,
            'world_position_distinct': (
                final_slot1_document['world_position'] != final_slot2_document['world_position']),
            'camera_distinct': final_slot1_document['camera'] != final_slot2_document['camera'],
            'party_distinct': (
                final_slot1_document['party_members'] != final_slot2_document['party_members']),
            'policy_distinct': final_slot1_document['policies'] != final_slot2_document['policies'],
            'policy_flags_distinct': (
                final_slot1_document['policy_flags'] != final_slot2_document['policy_flags']),
            'session_overrides_distinct': (
                final_slot1_document['session_overrides']
                != final_slot2_document['session_overrides']),
            'session_overrides_a': final_slot1_document['session_overrides'],
            'session_overrides_b': final_slot2_document['session_overrides'],
            'branch_b_policy_code_after_retry': final_b_code,
            'branch_b_policy_flag_after_retry': final_b_flag,
            'branch_b_party_members_after_retry': final_b_party,
            'branch_a_walk': walk_a,
            'branch_b_walk': walk_b,
            'branch_b_camera_before_pan': list(camera_before_branch_b_pan),
            'branch_b_pan_result': list(branch_b_pan_result),
        }
        required_comparison_checks = (
            'hashes_match_consumed_documents', 'bytes_match_saved_versions',
            'original_b_hash_immutable', 'original_b_load_join_equal',
            'separate_version_identities', 'compared_before_restart',
            'documents_byte_distinct', 'world_position_distinct',
            'camera_distinct', 'party_distinct', 'policy_distinct',
            'policy_flags_distinct', 'session_overrides_distinct')
        if (not all(run['branch_comparison'].get(name) is True
                    for name in required_comparison_checks)
                or run['branch_comparison']['original_b_load_identity']
                   != 'branch-b-slot2-original'
                or run['branch_comparison']['original_b_loaded_document_sha256']
                   != original_b_hash
                or final_b_code != 1 or final_b_flag is not None
                or final_b_party != list(run['initial_roster'])):
            raise AssertionError('final A/B comparison is not hash-bound to the actual consumed branch documents')
        run['events'].append({
            'action': 'final-branch-comparison-before-restart',
            **run['branch_comparison'],
        })

        branch_files_before_restart = file_bytes()
        selection_before_restart = (selected_slot(), selected_path())
        action_widget_ids = (id(save_button), id(load_button), id(restart_button),
                             id(slot1_button), id(slot2_button), id(ctx['label']))
        click_button(restart_button, 'restart-with-both-calculated-slots')
        wait_for(lambda: (not _current_context(root, ctx)['load_closure']['movement'].moving
                          and not _current_context(root, ctx)['load_closure']['movement'].turning
                          and _current_context(root, ctx)['load_closure']['state']['zemfira_page'] is None),
                 'settled Restart with both slots')
        if file_bytes() != branch_files_before_restart:
            raise AssertionError('Restart changed one or both calculated checkpoint files')
        if (selected_slot(), selected_path()) != selection_before_restart:
            raise AssertionError('Restart changed the selected slot or destination')
        if action_widget_ids != (id(save_button), id(load_button), id(restart_button),
                                 id(slot1_button), id(slot2_button), id(ctx['label'])):
            raise AssertionError('Restart replaced the viewer window or ordinary action widgets')
        restart_movement = _current_context(root, ctx)['load_closure']['movement']
        if (tuple(restart_movement.controlled.world_position) != initial_world
                or tuple(restart_movement.camera) != initial_camera
                or tuple(_current_context(root, ctx)['load_closure']['state']['hero_party_members'] or ())
                   != tuple(run['initial_roster'])):
            raise AssertionError('Restart did not return to the configured calculated startup boundary')
        if 'Selected slot 2:' not in destination_text():
            raise AssertionError('Restart changed the visible selected destination')
        run['events'].append({
            'action': 'restart-with-both-slots-preserved',
            'selected_slot': selected_slot(), 'selected_path': relative(selected_path()),
            'slot_hashes_before': {
                slot: (hashlib.sha256(payload).hexdigest() if payload is not None else None)
                for slot, payload in branch_files_before_restart.items()},
            'slot_hashes_after': file_hashes(),
            'both_files_byte_identical': file_bytes() == branch_files_before_restart,
            'same_window_widget_ids': list(action_widget_ids),
        })
        screenshot('restart-with-both-slots-preserved')

        fresh_files_before = file_bytes()
        fresh_hashes_before = file_hashes()
        fresh_selection_before = (selected_slot(), selected_path())
        fresh_context_before = _current_context(root, ctx)
        fresh_state_before = fresh_context_before['load_closure']['state']
        fresh_movement_before = fresh_context_before['load_closure']['movement']
        fresh_world_before = tuple(fresh_movement_before.controlled.world_position)
        fresh_camera_before = tuple(fresh_movement_before.camera)
        configured_restart_state = (
            tuple(fresh_movement_before.controlled.world_position) == initial_world
            and tuple(fresh_movement_before.camera) == initial_camera
            and tuple(fresh_state_before['hero_party_members'] or ()) == tuple(run['initial_roster'])
            and _policy_code(ctx) == initial_policy_code
            and _policy_flag(ctx) == initial_policy_flag)
        if not configured_restart_state:
            raise AssertionError('both-slot Restart did not restore the configured fresh session')
        if (selected_slot(), selected_path()) != fresh_selection_before or selected_slot() != 2:
            raise AssertionError('fresh post-Restart route did not retain selected slot 2')
        if not all(fresh_files_before.get(slot) is not None for slot in (1, 2)):
            raise AssertionError('fresh post-Restart route requires both good slot files')
        marker_before_fresh_play = fresh_state_before.get('zemfira_target')
        if not isinstance(marker_before_fresh_play, dict) or not marker_before_fresh_play.get('source'):
            raise AssertionError('fresh configured session lacks a source-backed current-camera marker')
        marker_record = _normalize(marker_before_fresh_play)
        page = open_marker('fresh-authored-order-after-both-slot-restart-before-load')
        fresh_page_source = page.get('source') if page is not None else None
        fresh_page_keys = tuple(page.get('keys', ())) if page is not None else ()
        if (fresh_page_source != 'CSCRIPT_CALCULATED'
                or fresh_page_keys != (886, 892, 6645, 4391)):
            raise AssertionError('fresh post-Restart route did not open the authored initial page')
        click_choice(4391, 'open-order-menu-after-both-slot-restart-before-load',
                     expected_next=(4394, 4443, 4462, 4502))
        click_choice(4443, 'choose-code1-after-both-slot-restart-before-load',
                     expected_next=(9741, 568))
        click_choice(568, 'close-order-after-both-slot-restart-before-load',
                     expected_next=None)
        if _policy_code(ctx) != 1 or _policy_flag(ctx) is not None:
            raise AssertionError('fresh authored post-Restart order was not read back')
        fresh_party_after_order = tuple(
            _current_context(root, ctx)['load_closure']['state']['hero_party_members'] or ())
        if fresh_party_after_order != tuple(run['initial_roster']):
            raise AssertionError('fresh authored order changed the configured party roster')
        fresh_walk = click_viewport(514, 300,
                                    'settled-walk-after-both-slot-restart-before-load')
        fresh_context_after = _current_context(root, ctx)
        fresh_movement_after = fresh_context_after['load_closure']['movement']
        fresh_world_after = tuple(fresh_movement_after.controlled.world_position)
        movement_settled = (
            not fresh_movement_after.moving and not fresh_movement_after.turning
            and fresh_movement_after.current_cell == fresh_movement_after.destination
            and fresh_movement_after.route_error is None)
        files_unchanged_during_fresh_play = file_bytes() == fresh_files_before
        selection_unchanged_during_fresh_play = (
            (selected_slot(), selected_path()) == fresh_selection_before)
        if (not movement_settled
                or fresh_world_after == fresh_world_before
                or not files_unchanged_during_fresh_play
                or not selection_unchanged_during_fresh_play
                or _current_page_keys(ctx) is not None):
            raise AssertionError('fresh post-Restart authored play/walk changed files/selection or failed arrival')
        run['events'].append({
            'action': 'fresh-authored-play-walk-after-both-slot-restart-before-load',
            'marker_source': marker_record.get('source'),
            'marker': marker_record,
            'page_source': fresh_page_source,
            'page_keys': list(fresh_page_keys),
            'authored_choice_keys': [4391, 4443, 568],
            'configured_restart_state': configured_restart_state,
            'party_after_order': list(fresh_party_after_order),
            'policy_code_after_order': _policy_code(ctx),
            'policy_flag_after_order': _policy_flag(ctx),
            'selected_slot_before': fresh_selection_before[0],
            'selected_slot_after': selected_slot(),
            'selected_path_before': relative(fresh_selection_before[1]),
            'selected_path_after': relative(selected_path()),
            'slot_hashes_before': fresh_hashes_before,
            'slot_hashes_after': file_hashes(),
            'both_slot_bytes_unchanged': files_unchanged_during_fresh_play,
            'selection_unchanged': selection_unchanged_during_fresh_play,
            'world_position_before': list(fresh_world_before),
            'world_position_after': list(fresh_world_after),
            'cell_after': list(fresh_movement_after.current_cell),
            'destination_after': fresh_movement_after.destination,
            'route_error_after': fresh_movement_after.route_error,
            'movement_settled': movement_settled,
            'walk': fresh_walk,
        })
        screenshot('fresh-play-walk-after-both-slot-restart-before-load')



        expected_files = file_bytes()
        click_selection(slot1_button, 'select-slot1-after-restart', 1)
        join_a = load_selected('branch-a-slot1-after-restart',
                               'load-slot1-after-restart', 1, doc_a, expected_files,
                               loaded_document_identity='branch-a-slot1')
        walk_after_a = click_viewport(514, 331, 'walk-after-load-slot1')
        if file_bytes() != expected_files:
            raise AssertionError('ordinary walking after slot-1 Load changed either file')
        run['events'].append({'action': 'walk-after-load-slot1', 'walk': walk_after_a})

        click_selection(slot2_button, 'select-slot2-after-restart', 2)
        join_b = load_selected('branch-b-slot2-after-restart',
                               'load-slot2-after-restart', 2, retry_b_doc, expected_files,
                               loaded_document_identity='branch-b-slot2-retry-after-reunion')
        walk_after_b = click_viewport(514, 331, 'walk-after-load-slot2')
        if file_bytes() != expected_files:
            raise AssertionError('ordinary walking after slot-2 Load changed either file')
        run['events'].append({'action': 'walk-after-load-slot2', 'walk': walk_after_b})

        slot2_bytes_before_corrupt = paths[2].read_bytes()
        slot1_bytes_before_corrupt = paths[1].read_bytes()
        if selected_slot() != 2 or selected_path() != paths[2]:
            raise AssertionError('corrupt Load precondition is not selected slot 2')
        assert_writable_target(paths[2], label='Iteration1418 C092 temporary corrupt-slot fixture')
        corrupt_bytes = b'{"schema":2'
        paths[2].write_bytes(corrupt_bytes)
        try:
            load_before_corrupt = callback_snapshot()
            load_callback = button_callbacks[id(load_button)]['callable']
            observed_corrupt = clicked_callback(
                load_button, load_callback, 'corrupt-selected-slot2-load',
                callback_snapshot)
            corrupt_status = _status(ctx)
            load_after_corrupt = callback_snapshot()
            corrupt_checks = {
                'named_refusal': corrupt_status.startswith('Load refused;'),
                'session_unchanged': (
                    observed_corrupt['before']['session'] == observed_corrupt['after']['session']),
                'rendered_photo_and_image_unchanged': (
                    observed_corrupt['before']['render'] == observed_corrupt['after']['render']),
                'selected_slot_unchanged': (
                    selected_slot() == 2 and selected_path() == paths[2]),
                'unselected_slot_unchanged': (
                    paths[1].read_bytes() == slot1_bytes_before_corrupt),
                'corrupt_selected_bytes_unchanged': (
                    paths[2].read_bytes() == corrupt_bytes),
                'load_callback_restored': observed_corrupt['callback_restored'],
                'same_load_widget': id(load_button) == load_button_id,
            }
            if not all(corrupt_checks.values()):
                raise AssertionError('corrupt selected Load failed checks: %r'
                                     % {name: result for name, result in corrupt_checks.items()
                                        if not result})
            run['events'].append({
                'action': 'corrupt-slot2-load-refused', 'checks': corrupt_checks,
                'status': corrupt_status,
                'before': {
                    key: observed_corrupt['before'][key]
                    for key in ('session', 'render', 'selected_slot',
                                'selected_path')},
                'after': {
                    key: observed_corrupt['after'][key]
                    for key in ('session', 'render', 'selected_slot',
                                'selected_path')},
                'slot1_sha256': hashlib.sha256(paths[1].read_bytes()).hexdigest(),
                'corrupt_slot2_sha256': hashlib.sha256(paths[2].read_bytes()).hexdigest(),
                'slot2_bytes_before_corrupt_sha256': hashlib.sha256(
                    slot2_bytes_before_corrupt).hexdigest(),
                'load_widget_id': id(load_button),
            })
            screenshot('corrupt-slot2-load-refusal-visible')
        finally:
            paths[2].write_bytes(slot2_bytes_before_corrupt)
        if paths[2].read_bytes() != slot2_bytes_before_corrupt:
            raise AssertionError('exact original slot-2 bytes were not restored after corrupt Load')
        if paths[1].read_bytes() != slot1_bytes_before_corrupt:
            raise AssertionError('slot-1 bytes changed during corrupt Load and restoration')
        if selected_slot() != 2 or selected_path() != paths[2]:
            raise AssertionError('corrupt Load or restoration changed selected slot 2')
        click_button(load_button, 'same-load-slot2-retry-after-restoration')
        restored_retry_sha256 = hashlib.sha256(slot2_bytes_before_corrupt).hexdigest()
        if restored_retry_sha256 != run['documents'][
                'branch-b-slot2-retry-after-reunion']['sha256']:
            raise AssertionError('restored same-Load retry bytes do not match the saved retry version')
        retry_join = _live_join(ctx, retry_b_doc)
        if (id(load_button) != load_button_id
                or selected_path() != paths[2]
                or file_bytes() != {1: slot1_bytes_before_corrupt,
                                    2: slot2_bytes_before_corrupt}):
            raise AssertionError('same selected Load retry changed widget, selection, or checkpoint bytes')
        run['joins']['same-load-slot2-retry-after-restoration'] = retry_join
        run['events'].append({
            'action': 'same-load-slot2-retry-after-restoration',
            'load_widget_id': id(load_button), 'selected_slot': selected_slot(),
            'path': relative(selected_path()), 'live_join': retry_join,
            'loaded_document_identity': 'branch-b-slot2-retry-after-reunion',
            'loaded_document_sha256': restored_retry_sha256,
            'slot_hashes_after': file_hashes(),
        })
        screenshot('same-load-slot2-retry-joined')

        run['checkpoint_slots_before_quit'] = {
            'paths': {slot: relative(path) for slot, path in paths.items()},
            'sha256': file_hashes(),
            'selected_slot': selected_slot(),
            'selected_path': relative(selected_path()),
        }
        screenshot('settled-before-visible-quit')
        quit_button = live_button('Quit viewer')
        quit_geometry = point_geometry(
            quit_button, quit_button.winfo_width() // 2,
            quit_button.winfo_height() // 2)
        quit_text = str(quit_button.cget('text'))
        quit_state = str(quit_button.cget('state'))
        quit_widget_id = id(quit_button)
        screenshot('visible-quit-before-root-destroy')
        gate('visible-quit-button-invoke', quit_button)
        original_root_destroy = root.destroy
        def observed_root_destroy():
            root_destroy_observation['called'] = True
            return original_root_destroy()
        root.destroy = observed_root_destroy
        quit_button.invoke()
        state = ctx['load_closure']['state']
        if not state.get('done'):
            raise AssertionError('visible Quit did not set the application done state')
        if state.get('movement_after_id') is not None or state.get('clock_after_id') is not None:
            raise AssertionError('visible Quit left a scheduled movement/clock timer')
        if not root_destroy_observation['called']:
            raise AssertionError('visible Quit did not destroy the root')
        dead_guard = inspect.getclosurevars(
            selection_handler_nonlocals()['rl5_checkpoint_load_ready']
        ).nonlocals
        root_alive = dead_guard['root_alive']
        if root_alive():
            raise AssertionError('visible Quit did not leave a dead Tk root')
        dead_state = dead_guard['state']
        previous_done = dead_state['done']
        dead_state['done'] = False
        try:
            dead_before = {
                'session': semantic_session(),
                'files': file_bytes(),
                'selected_slot': selected_slot(),
                'selected_path': str(selected_path()),
            }
            dead_input_count = len(run['input_events'])
            button_callbacks[id(slot2_button)]['callable']()
            dead_after = {
                'session': semantic_session(),
                'files': file_bytes(),
                'selected_slot': selected_slot(),
                'selected_path': str(selected_path()),
            }
            if dead_before != dead_after:
                raise AssertionError(
                    'dead-root stale selector changed session, files, or selection')
            if root_alive():
                raise AssertionError('dead-root selector callback revived the Tk root')
            if len(run['input_events']) != dead_input_count:
                raise AssertionError(
                    'dead-root stale selector unexpectedly sent pointer/key input')
            run['direct_boundary_checks'].append({
                'label': 'dead-root-selector-refusal',
                'expected_condition': (
                    'root destroyed and root_alive false while done is isolated false'),
                'action': ('captured stale slot-2 callback after visible Quit '
                           'destroyed the root; no pointer/key input'),
                'done_temporarily_set_false_to_isolate_root_guard': True,
                'root_alive_before': False,
                'root_alive_after': False,
                'before': {
                    'session': dead_before['session'],
                    'selected_slot': dead_before['selected_slot'],
                    'selected_path': relative(dead_before['selected_path']),
                    'slot_hashes': {
                        slot: (hashlib.sha256(payload).hexdigest()
                               if payload is not None else None)
                        for slot, payload in dead_before['files'].items()},
                },
                'after': {
                    'session': dead_after['session'],
                    'selected_slot': dead_after['selected_slot'],
                    'selected_path': relative(dead_after['selected_path']),
                    'slot_hashes': {
                        slot: (hashlib.sha256(payload).hexdigest()
                               if payload is not None else None)
                        for slot, payload in dead_after['files'].items()},
                },
                'status_after': None,
                'screenshot_after': None,
                'input_event_count_before': dead_input_count,
                'input_event_count_after': len(run['input_events']),
            })
        finally:
            dead_state['done'] = previous_done

        run['clean_quit'] = True
        run['quit_control'] = {
            'text': quit_text, 'state': quit_state,
            'widget_id': quit_widget_id, 'geometry': quit_geometry,
            'invocation': 'Button.invoke()',
            'root_destroy_called': root_destroy_observation['called'],
        }
        run['movement_ticks_after_quit'] = _tick_counts.get(route, 0)
        if run['movement_ticks_after_quit'] <= run['movement_ticks_before']:
            raise AssertionError('viewer movement timer did not execute during acceptance')
    except BaseException:
        failure = traceback.format_exc()
        run['errors'].append(failure)
    finally:
        run['mainloop_returned'] = True
        try:
            alive = bool(root.winfo_exists())
        except tkinter.TclError:
            alive = False
        if alive:
            try:
                root.destroy()
            except Exception:
                run['errors'].append('root cleanup: ' + traceback.format_exc())
        run['root_destroyed'] = root_destroy_observation['called'] or not alive
        if original_root_destroy is not None:
            del root.destroy
        run['movement_ticks_after_destroy'] = _tick_counts.get(route, 0)
        run['run_finished_utc'] = datetime.now(timezone.utc).isoformat()
        run['audio_lifecycle'] = AUDIO_EVENTS.get(route, {
            'initialized': False, 'close_calls': 0,
            'workers_at_close': [], 'collector_results': []})
        run['callback_errors'] = list(errors)
        run['foreground_after_cleanup'] = _identity(
            int(user32.GetForegroundWindow() or 0))
        run['input_gate_count'] = len(run.get('gate_observations', ()))
        run['input_abort'] = run.get('input_abort')
        run['failure'] = failure
        saved = run.pop('_saved_bytes', {})
        run['saved_document_names'] = sorted(saved)
        for name, payload in saved.items():
            artifact = run_dir / 'checkpoints' / (name + '.json')
            _write_project_file(artifact, payload,
                                'Iteration1418 C092 raw source-backed saved document')
            run['documents'][name]['artifact_path'] = str(
                artifact.relative_to(PROJECT)).replace('\\', '/')
        run['movement_ticks_after'] = _tick_counts.get(route, 0)
        run['checkpoint_after'] = ({
            'exists': checkpoint_path.is_file(),
            'size': checkpoint_path.stat().st_size if checkpoint_path.is_file() else None,
            'sha256': hashlib.sha256(checkpoint_path.read_bytes()).hexdigest()
            if checkpoint_path.is_file() else None,
        })
        run['run_dir'] = str(run_dir.relative_to(PROJECT)).replace('\\', '/')
        run['final_status'] = _status(ctx) if ctx is not None else None
        _write_json(run_dir / 'manifest.json', run,
                    'Iteration1418 C092 scale manifest')
    if failure is not None:
        raise RuntimeError('C092 fitted Tk scale%d acceptance failed' % scale)


def _stream_sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


from automation.host_paths import assert_writable_target
ORIGINAL_AUTHORITATIVE_ROOT = resolve_host_path(
    'authoritative_zlato2', must_exist=True).resolve()
GUARDED_ROOT = OUT / 'guarded-authoritative-zlato2-attempt19'




assert_writable_target(GUARDED_ROOT, label='Iteration1418 C092 guarded input copy')
if GUARDED_ROOT.exists():
    raise RuntimeError('guarded copy already exists; refusing to overwrite it')
GUARDED_ROOT.mkdir()
GUARDED_SOURCE_PATHS = {}
GUARDED_DEST_PATHS = {}
import os
import shutil
for folder, suffix in (('Data', '.pak'), ('Saves', '.sav')):
    source_dir = ORIGINAL_AUTHORITATIVE_ROOT / folder
    source_files = sorted(
        (path for path in source_dir.iterdir()
         if path.is_file() and path.suffix.casefold() == suffix),
        key=lambda path: path.name.casefold())
    if not source_files:
        raise RuntimeError('configured %s input set is empty' % folder)
    for source_path in source_files:
        relative = source_path.relative_to(ORIGINAL_AUTHORITATIVE_ROOT).as_posix()
        destination = GUARDED_ROOT / folder / source_path.name
        assert_writable_target(destination, label='Iteration1418 C092 guarded copy file')
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            raise RuntimeError('guarded copy destination already exists: %s' % destination)
        shutil.copyfile(source_path, destination)
        GUARDED_SOURCE_PATHS[relative] = source_path
        GUARDED_DEST_PATHS[relative] = destination


def _pin_map(paths):
    return {name: _stream_sha256(path) for name, path in sorted(paths.items())}


GUARDED_SOURCE_PINS_BEFORE = _pin_map(GUARDED_SOURCE_PATHS)
GUARDED_COPY_PINS_BEFORE = _pin_map(GUARDED_DEST_PATHS)
if GUARDED_COPY_PINS_BEFORE != GUARDED_SOURCE_PINS_BEFORE:
    raise RuntimeError('project-local guarded inputs are not byte-identical to configured sources')
original_rl5_slots = [slot for slot in configured_save_slots()
                      if slot.saved_area_key == 'RL_5']
if len(original_rl5_slots) != 1:
    raise RuntimeError('expected exactly one configured source RL_5 save')
GUARDED_SAVE_KEY = 'Saves/' + original_rl5_slots[0].file_name
GUARDED_SAVE_PATH = GUARDED_DEST_PATHS[GUARDED_SAVE_KEY]
GUARDED_SAVE_BYTES = GUARDED_SAVE_PATH.read_bytes()
for guarded_path in GUARDED_DEST_PATHS.values():
    assert_writable_target(guarded_path, label='Iteration1418 C092 guarded path preflight')
os.environ['ZLATO2RE_AUTHORITATIVE_ZLATO2'] = str(GUARDED_ROOT)
if resolve_host_path('authoritative_zlato2', must_exist=True).resolve() != GUARDED_ROOT.resolve():
    raise RuntimeError('configured authoritative-root environment redirect did not take effect')


ACTIVE_ROOT = None
old_tk_mainloop = tkinter.Tk.mainloop
for _active_scale in (1, 2):
    active_route = 'viewer-scale%d' % _active_scale
    ACTIVE_ROUTE = active_route
    _tick_counts[active_route] = 0
    PAK_READS[active_route] = []
    buttons.clear()
    button_commands.clear()
    button_callbacks.clear()
    captured_key_bindings.clear()
    route_state = {}
    key_event_log = []
    run_dir = ATTEMPT / active_route
    assert_writable_target(run_dir, label='Iteration1418 C092 scale output')
    run_dir.mkdir(parents=True, exist_ok=True)
    checkpoint = run_dir / 'checkpoint.json'
    if checkpoint.exists():
        raise RuntimeError('scale checkpoint path already exists: %s' % checkpoint)
    data_root_before = Path(input_play.pak_data_dir()).resolve()
    archive_before = archive_hashes(data_root_before)
    source_before = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                     for name in SOURCE_MODULES}
    modules_before = project_module_hashes()
    host_before = host_config_hash()
    save_path = _configured_save_path()
    save_before = file_sha256(save_path)
    blob_pins_before = _current_blob_pins()
    foreground_before = _identity(int(user32.GetForegroundWindow() or 0))
    tkinter.Button.__init__ = capture_button
    tkinter.Tk.mainloop = mainloop_c092
    mainloop_error = None
    try:
        input_play.main([
            '--play', 'rl_5', '--scale', str(_active_scale),
            '--output', str(ATTEMPT / (active_route + '-render')),
            '--checkpoint-path', str(checkpoint)])
    except BaseException:
        mainloop_error = traceback.format_exc()
        partial = route_evidence.get(active_route)
        if partial is not None:
            partial.setdefault('errors', []).append(mainloop_error)
            partial['failure'] = mainloop_error
        if ACTIVE_ROOT is not None:
            try:
                if ACTIVE_ROOT.winfo_exists():
                    ACTIVE_ROOT.destroy()
                if partial is not None:
                    partial['root_destroyed'] = not bool(ACTIVE_ROOT.winfo_exists())
            except tkinter.TclError:
                if partial is not None:
                    partial['root_destroyed'] = True
            except Exception:
                if partial is not None:
                    partial.setdefault('errors', []).append(
                        'outer root cleanup: ' + traceback.format_exc())
    finally:
        tkinter.Button.__init__ = old_button_init
        tkinter.Tk.mainloop = old_tk_mainloop
        ACTIVE_ROOT = None
    current = route_evidence.get(active_route, {})
    data_root_after = Path(input_play.pak_data_dir()).resolve()
    archive_after = archive_hashes(data_root_after)
    source_after = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                    for name in SOURCE_MODULES}
    modules_after = project_module_hashes()
    host_after = host_config_hash()
    save_after = file_sha256(save_path)
    blob_pins_after = _current_blob_pins()
    current.update({
        'data_root_before': str(data_root_before),
        'data_root_after': str(data_root_after),
        'archive_hashes_before': archive_before,
        'archive_hashes_after': archive_after,
        'archive_inputs_unchanged': data_root_before == data_root_after
            and archive_before == archive_after,
        'source_hashes_before': source_before,
        'source_hashes_after': source_after,
        'source_inputs_unchanged': source_before == source_after,
        'project_module_hashes_before': modules_before,
        'project_module_hashes_after': modules_after,
        'project_module_hashes_preserved': all(
            modules_after.get(name) == digest
            for name, digest in modules_before.items()),
        'project_module_names_added_during_run': sorted(
            set(modules_after) - set(modules_before)),
        'host_config_sha256_before': host_before,
        'host_config_sha256_after': host_after,
        'host_config_unchanged': host_before == host_after,
        'configured_save_path': str(save_path),
        'configured_save_sha256_before': save_before,
        'configured_save_sha256_after': save_after,
        'configured_save_unchanged': save_before == save_after,
        'checkpoint_resource_blob_hashes_before': blob_pins_before,
        'checkpoint_resource_blob_hashes_after': blob_pins_after,
        'checkpoint_resource_blobs_unchanged': blob_pins_before == blob_pins_after,
        'guarded_copy_root': str(GUARDED_ROOT.relative_to(PROJECT)).replace('\\', '/'),
        'guarded_copy_input_count': len(GUARDED_DEST_PATHS),
        'guarded_copy_byte_identical_before': GUARDED_COPY_PINS_BEFORE == GUARDED_SOURCE_PINS_BEFORE,
        'guarded_copy_sha256_before': GUARDED_COPY_PINS_BEFORE,
        'guarded_copy_sha256_after': _pin_map(GUARDED_DEST_PATHS),
        'guarded_copy_unchanged_after': _pin_map(GUARDED_DEST_PATHS) == GUARDED_COPY_PINS_BEFORE,
        'authoritative_input_sha256_before': GUARDED_SOURCE_PINS_BEFORE,
        'authoritative_input_sha256_after': _pin_map(GUARDED_SOURCE_PATHS),
        'authoritative_inputs_unchanged': _pin_map(GUARDED_SOURCE_PATHS) == GUARDED_SOURCE_PINS_BEFORE,
        'pak_reads': PAK_READS.get(active_route, []),
        'source_identity': source_before,
        'harness_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'base_harness_sha256': BASE_HARNESS_SHA256,
        'builder_sha256': BUILDER_SHA256,
        'foreground_before_launch': foreground_before,
        'audio_lifecycle': AUDIO_EVENTS.get(active_route, {
            'initialized': False, 'close_calls': 0,
            'workers_at_close': [], 'collector_results': []}),
    })
    _write_json(ATTEMPT / active_route / 'manifest.json', current,
                'Iteration1418 C092 final scale manifest')
    if (not current.get('clean_quit') or not current.get('root_destroyed')
            or not current.get('archive_inputs_unchanged')
            or not current.get('source_inputs_unchanged')
            or not current.get('host_config_unchanged')
            or not current.get('configured_save_unchanged')
            or not current.get('checkpoint_resource_blobs_unchanged')
            or not current.get('guarded_copy_byte_identical_before')
            or not current.get('guarded_copy_unchanged_after')
            or not current.get('authoritative_inputs_unchanged')
            or not current.get('project_module_hashes_preserved')
            or current.get('errors') or current.get('callback_errors')):
        break

tkinter.Misc.after = _old_after

scale1 = route_evidence.get('viewer-scale1', {})
scale2 = route_evidence.get('viewer-scale2', {})
if scale1.get('clean_quit') and scale2.get('clean_quit'):
    size1 = tuple(scale1['initial_display_size'])
    size2 = tuple(scale2['initial_display_size'])
    if size2 != tuple(value // 2 for value in size1):
        raise AssertionError('scale2 fitted render is not half scale1: %r vs %r' % (size1, size2))
    required_events = {
        'select-slot2-read-only', 'select-slot1-read-only',
        'select-slot2-before-branch-b',
        'initial-order-page-before-B-code1', 'open-order-menu-branch-b',
        'choose-code1-branch-b', 'close-code1-branch-b',
        'ordinary-walk-branch-b', 'save-branch-b-slot2-published',
        'pre-removal-initial-order-page-after-B',
        'open-order-menu-branch-a', 'choose-code0-branch-a',
        'close-code0-branch-a', 'select-slot1-before-branch-a-removal',
        'remove-party-branch-a', 'ordinary-walk-branch-a',
        'save-branch-a-slot1-published',
        'absent-A-authored-reunion-after-branch-b-save',
        'ordinary-walk-after-absent-A-reunion',
        'post-reunion-walk-boundary',
        'select-slot2-before-original-B-load-after-reunion',
        'slot2-atomic-write-fault',
        'select-slot2-same-selection-after-fault',
        'slot2-same-save-retry-published',
        'load-slot2-original-B-after-reunion',
        'final-branch-comparison-before-restart',
        'restart-with-both-slots-preserved',
        'fresh-authored-play-walk-after-both-slot-restart-before-load',
        'load-slot1-after-restart', 'load-slot2-after-restart',
        'corrupt-slot2-load-refused',
        'same-load-slot2-retry-after-restoration',
        'walk-after-load-slot1', 'walk-after-load-slot2'}
    required_joins = {
        'branch-a-slot1', 'branch-b-slot2-original',
        'branch-b-slot2-original-after-reunion',
        'branch-b-slot2-retry-after-reunion',
        'branch-a-slot1-after-restart', 'branch-b-slot2-after-restart',
        'same-load-slot2-retry-after-restoration'}
    expected_boundaries = {
        'wrong-scene-selector-refusal',
        'changed-scene-selector-refusal',
        'done-session-selector-refusal',
        'dead-root-selector-refusal',
        'active-page-selector-refusal',
        'unsettled-movement-selector-refusal'}
    for route in ('viewer-scale1', 'viewer-scale2'):
        current = route_evidence[route]
        if not current.get('input_events') or not current.get('input_gate_count'):
            raise AssertionError('%s has no attributable gated real pointer input' % route)
        if not current.get('project_module_hashes_preserved'):
            raise AssertionError('%s project module hashes changed during acceptance' % route)
        event_names = {event.get('action') for event in current.get('events', ())}
        if not required_events <= event_names:
            raise AssertionError('%s is missing two-slot acceptance events: %r'
                                 % (route, sorted(required_events - event_names)))
        def indexed_event(name):
            matches = [(index, event) for index, event in
                       enumerate(current.get('events', ()))
                       if event.get('action') == name]
            if len(matches) != 1:
                raise AssertionError('%s expected one %s event, found %d'
                                     % (route, name, len(matches)))
            return matches[0]

        select_b_index, _ = indexed_event('select-slot2-before-branch-b')
        order_b_index, _ = indexed_event('open-order-menu-branch-b')
        walk_b_index, _ = indexed_event('ordinary-walk-branch-b')
        save_b_index, _ = indexed_event('save-branch-b-slot2-published')
        pre_removal_index, pre_removal = indexed_event(
            'pre-removal-initial-order-page-after-B')
        code0_index, _ = indexed_event('choose-code0-branch-a')
        select_a_index, _ = indexed_event(
            'select-slot1-before-branch-a-removal')
        remove_a_index, _ = indexed_event('remove-party-branch-a')
        save_a_index, _ = indexed_event('save-branch-a-slot1-published')
        reunion_index, reunion = indexed_event(
            'absent-A-authored-reunion-after-branch-b-save')
        reunion_walk_index, _ = indexed_event(
            'ordinary-walk-after-absent-A-reunion')
        reunion_walk_boundary_index, reunion_walk_boundary = indexed_event(
            'post-reunion-walk-boundary')
        select_original_b_index, _ = indexed_event(
            'select-slot2-before-original-B-load-after-reunion')
        original_b_load_index, original_b_load_event = indexed_event(
            'load-slot2-original-B-after-reunion')
        fault_index, _ = indexed_event('slot2-atomic-write-fault')
        retry_save_index, _ = indexed_event('slot2-same-save-retry-published')
        final_comparison_index, final_comparison_event = indexed_event(
            'final-branch-comparison-before-restart')
        restart_index, _ = indexed_event('restart-with-both-slots-preserved')
        fresh_index, _ = indexed_event(
            'fresh-authored-play-walk-after-both-slot-restart-before-load')
        load_a_index, load_a_event = indexed_event('load-slot1-after-restart')
        load_b_index, load_b_event = indexed_event('load-slot2-after-restart')
        if not (select_b_index < order_b_index < walk_b_index < save_b_index
                < pre_removal_index < code0_index < select_a_index
                < remove_a_index < save_a_index < reunion_index
                < reunion_walk_index < reunion_walk_boundary_index
                < select_original_b_index < original_b_load_index < fault_index
                < retry_save_index < final_comparison_index < restart_index
                < fresh_index < load_a_index < load_b_index):
            raise AssertionError('%s did not load original B before the writer fault, compare final A/retry-B before Restart, then Load both branches' % route)
        branch = current.get('branch_comparison', {})
        if (original_b_load_event.get('loaded_document_identity')
                != 'branch-b-slot2-original'
                or original_b_load_event.get('loaded_document_sha256')
                   != branch.get('original_b_sha256')
                or not original_b_load_event.get('live_join', {}).get('equal')
                or final_comparison_event.get('hashes_match_consumed_documents') is not True
                or final_comparison_event.get('compared_before_restart') is not True
                or load_a_event.get('loaded_document_identity') != 'branch-a-slot1'
                or load_a_event.get('loaded_document_sha256') != branch.get('slot1_sha256')
                or load_b_event.get('loaded_document_identity')
                   != 'branch-b-slot2-retry-after-reunion'
                or load_b_event.get('loaded_document_sha256') != branch.get('slot2_sha256')):
            raise AssertionError('%s ordinary Load events are not bound to the original B and final saved A/retry-B hashes' % route)
        if (pre_removal.get('source') != 'CSCRIPT_CALCULATED'
                or pre_removal.get('keys') != [886, 892, 6645, 4391]
                or 4391 not in pre_removal.get('selectable_keys', ())
                or 4391 not in pre_removal.get('visible_enabled_reply_keys', ())):
            raise AssertionError('%s pre-removal page/source/selectability was not captured correctly' % route)
        if (not reunion_walk_boundary.get('movement_settled')
                or reunion_walk_boundary.get('world_position_before')
                   == reunion_walk_boundary.get('world_position_after')
                or not reunion_walk_boundary.get('selection_unchanged')
                or not reunion_walk_boundary.get('slot_bytes_unchanged')
                or reunion_walk_boundary.get('party_members') != reunion.get('expected_party')
                or reunion_walk_boundary.get('policy_code') != 0
                or reunion_walk_boundary.get('policy_flag') != 1):
            raise AssertionError('%s post-reunion settled walk did not preserve absent-A branches/selection' % route)
        if (reunion.get('marker_source') is None
                or reunion.get('page_source') != 'CSCRIPT_CALCULATED'
                or not reunion.get('page_keys')
                or reunion.get('party_before') != []
                or reunion.get('party_after') != reunion.get('expected_party')
                or reunion.get('companion_count') != 1
                or not reunion.get('page_closed_after')
                or reunion.get('policy_code_after') != 0
                or reunion.get('policy_flag_after') != 1
                or not reunion.get('slot_bytes_unchanged')
                or not reunion.get('selection_unchanged')):
            raise AssertionError('%s absent-party A authored reunion evidence is incomplete' % route)

        restart_index, _ = indexed_event('restart-with-both-slots-preserved')
        fresh_index, fresh = indexed_event(
            'fresh-authored-play-walk-after-both-slot-restart-before-load')
        first_load_index, _ = indexed_event('load-slot1-after-restart')
        if not restart_index < fresh_index < first_load_index:
            raise AssertionError('%s did not play/walk after both-slot Restart before Load' % route)
        if (fresh.get('marker_source') is None
                or fresh.get('page_source') != 'CSCRIPT_CALCULATED'
                or fresh.get('authored_choice_keys') != [4391, 4443, 568]
                or not fresh.get('configured_restart_state')
                or fresh.get('selected_slot_before') != 2
                or fresh.get('selected_slot_after') != 2
                or fresh.get('selected_path_before') != fresh.get('selected_path_after')
                or not fresh.get('both_slot_bytes_unchanged')
                or not fresh.get('selection_unchanged')
                or fresh.get('world_position_before') == fresh.get('world_position_after')
                or not fresh.get('movement_settled')
                or fresh.get('route_error_after') is not None):
            raise AssertionError('%s fresh both-slot Restart play/walk evidence is incomplete' % route)
        joins = current.get('joins', {})
        if not required_joins <= set(joins):
            raise AssertionError('%s is missing raw-document/live joins: %r'
                                 % (route, sorted(required_joins - set(joins))))
        boundary_labels = {item.get('label') for item in
                           current.get('direct_boundary_checks', ())}
        if not expected_boundaries <= boundary_labels:
            raise AssertionError('%s is missing wrong/changed-scene, done/dead-root, active/unsettled selector refusals' % route)
        branch = current.get('branch_comparison', {})
        if (not branch.get('documents_byte_distinct')
                or not branch.get('world_position_distinct')
                or not branch.get('camera_distinct')
                or not branch.get('party_distinct')
                or not branch.get('policy_distinct')
                or not branch.get('policy_flags_distinct')
                or not branch.get('session_overrides_distinct')
                or branch.get('hashes_match_consumed_documents') is not True
                or branch.get('bytes_match_saved_versions') is not True
                or branch.get('original_b_hash_immutable') is not True
                or branch.get('original_b_loaded_after_reunion_before_writer_fault') is not True
                or branch.get('separate_version_identities') is not True
                or branch.get('compared_before_restart') is not True
                or branch.get('branch_b_policy_code_after_retry') != 1
                or branch.get('branch_b_policy_flag_after_retry') is not None
                or branch.get('branch_b_party_members_after_retry') != current.get('initial_roster')):
            raise AssertionError('%s final branch documents are not distinct, hash-bound consumed versions with original-B preservation' % route)
        slots = current.get('checkpoint_slots_before_quit', {})
        if (slots.get('selected_slot') != 2
                or set(slots.get('sha256', {})) != {1, 2}
                or not all(slots.get('sha256', {}).values())):
            raise AssertionError('%s did not finish with both good slot files and slot 2 selected' % route)
        if len(current.get('screenshots', ())) < 12:
            raise AssertionError('%s lacks settled full-root screenshot coverage' % route)
        if (not current.get('root_destroyed')
                or not current.get('archive_inputs_unchanged')
                or not current.get('source_inputs_unchanged')
                or not current.get('host_config_unchanged')
                or not current.get('configured_save_unchanged')
                or not current.get('checkpoint_resource_blobs_unchanged')
                or not current.get('guarded_copy_byte_identical_before')
                or not current.get('guarded_copy_unchanged_after')
                or not current.get('authoritative_inputs_unchanged')
                or current.get('errors') or current.get('callback_errors')):
            raise AssertionError('%s runtime cleanup or immutable-input checks failed' % route)
    top = {
        'iteration': 1418, 'cycle': 'RE-C092 r4/G5',
        'status': 'PASS',
        'command': 'python runs/iteration1418-c092-original-b-load/viewer_verify_attempt19.py',
        'base_harness': BASE_HARNESS_PATH.relative_to(ROOT).as_posix(),
        'base_harness_sha256': BASE_HARNESS_SHA256,
        'builder': BUILDER_PATH.relative_to(ROOT).as_posix(),
        'builder_sha256': BUILDER_SHA256,
        'harness_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'guarded_input_copy': {
            'root': GUARDED_ROOT.relative_to(PROJECT).as_posix(),
            'file_count': len(GUARDED_DEST_PATHS),
            'byte_identical_to_authoritative_before': (
                GUARDED_COPY_PINS_BEFORE == GUARDED_SOURCE_PINS_BEFORE),
            'unchanged_after_both_scales': (
                _pin_map(GUARDED_DEST_PATHS) == GUARDED_COPY_PINS_BEFORE),
            'authoritative_inputs_unchanged': (
                _pin_map(GUARDED_SOURCE_PATHS) == GUARDED_SOURCE_PINS_BEFORE),
        },
        'branch_contract': {
            'slot1_semantics': 'configured/default --checkpoint-path',
            'slot2_semantics': 'guarded deterministic -slot2 sibling',
            'selection_restart_write_nothing': True,
            'same_window_loads_after_restart': True,
            'branch_b_code1_one_member_saved_before_a_removal': True,
            'pre_removal_initial_page_source_keys_selectability_recorded_before_assertion': True,
            'absent_party_a_authored_reunion_after_branch_b_save': True,
            'post_reunion_settled_walk_preserves_both_files_and_selection': True,
            'fresh_authored_play_and_settled_walk_after_both_slot_restart_before_load': True,
            'corrupt_selected_load_refusal_and_same-path_retry': True,
            'writer_replace_fault_after_temp_creation_and_same-save-retry': True,
            'original_b_ordinary_load_after_reunion_before_writer_fault': all(
                route_evidence[key]['branch_comparison'][
                    'original_b_loaded_after_reunion_before_writer_fault']
                for key in ('viewer-scale1', 'viewer-scale2')),
            'writer_retry_has_separate_version_identity': all(
                route_evidence[key]['branch_comparison']['separate_version_identities']
                for key in ('viewer-scale1', 'viewer-scale2')),
            'final_branch_comparison_hash_bound_before_restart': all(
                route_evidence[key]['branch_comparison'][
                    'hashes_match_consumed_documents']
                and route_evidence[key]['branch_comparison']['compared_before_restart']
                for key in ('viewer-scale1', 'viewer-scale2')),
        },
        'scales': {key: {
            'manifest': (ATTEMPT / key / 'manifest.json').relative_to(ROOT).as_posix(),
            'manifest_sha256': hashlib.sha256((ATTEMPT / key / 'manifest.json').read_bytes()).hexdigest(),
            'clean_quit': route_evidence[key]['clean_quit'],
            'root_destroyed': route_evidence[key]['root_destroyed'],
            'input_events': len(route_evidence[key]['input_events']),
            'screenshots': len(route_evidence[key]['screenshots']),
            'movement_ticks': route_evidence[key]['movement_ticks_after'],
            'slot_paths': route_evidence[key]['slot_paths'],
            'slot_sha256': route_evidence[key]['checkpoint_slots_before_quit']['sha256'],
            'selected_slot_at_exit': route_evidence[key]['checkpoint_slots_before_quit']['selected_slot'],
            'branch_document_sha256': {
                name: route_evidence[key]['documents'][name]['sha256']
                for name in ('branch-a-slot1', 'branch-b-slot2-original',
                             'branch-b-slot2-retry-after-reunion')},
            'joined_boundaries': sorted(route_evidence[key]['joins']),
            'source_inputs_unchanged': route_evidence[key]['source_inputs_unchanged'],
            'project_module_hashes_preserved': route_evidence[key]['project_module_hashes_preserved'],
            'project_module_names_added_during_run': len(
                route_evidence[key]['project_module_names_added_during_run']),
        } for key in ('viewer-scale1', 'viewer-scale2')},
    }
    _write_json(ATTEMPT / 'acceptance.json', top,
                'Iteration1418 C092 joined acceptance summary')
else:
    raise AssertionError('both fitted scale consumer runs did not complete cleanly')
