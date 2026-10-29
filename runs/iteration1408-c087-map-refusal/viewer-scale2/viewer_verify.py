"""Real-Tk acceptance observer for the C087 named map refusal.

Runs replay.input_play.main in this process so the actual Tk button, error dialog,
map windows, key binding, and clean Quit control are observed together.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import dataclasses
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import time
import traceback

for _candidate in (Path(__file__).resolve(), *Path(__file__).resolve().parents):
    if (_candidate / 'automation' / 'host_paths.py').is_file():
        ROOT = _candidate
        break
else:
    raise RuntimeError('cannot locate project root from observer path')
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))

from automation.host_paths import (  # noqa: E402
    CONFIG_ENV, ROOT as HOST_ROOT, assert_writable_target, resolve_host_path,
)

RUN_DIR = ROOT / 'runs' / 'iteration1408-c087-map-refusal'
OUT_DIR = RUN_DIR / 'viewer-scale2'
VIEWER_OUT = OUT_DIR / 'viewer-output'
MANIFEST = OUT_DIR / 'globalmap-ui-acceptance.json'
OBSERVER = Path(__file__).resolve()
REQUIRED_MEMBER = 'sdb\\user_interface.sdb'
REFUSAL_TITLE = 'Global map preview — named refusal'

assert ROOT == HOST_ROOT
assert_writable_target(RUN_DIR)
assert_writable_target(OUT_DIR)
assert_writable_target(VIEWER_OUT)
OUT_DIR.mkdir(parents=True, exist_ok=True)
VIEWER_OUT.mkdir(parents=True, exist_ok=True)


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_identity(path: Path) -> dict:
    digest = hashlib.sha256()
    size = 0
    with path.open('rb') as stream:
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            digest.update(chunk)
    return {'path': str(path), 'size': size, 'sha256': digest.hexdigest()}


def _member_id(pak, member: str) -> dict:
    data = pak.read(member)
    return {'size': len(data), 'sha256': sha_bytes(data)}


def execution_identity() -> dict:
    config_path = Path(
        os.environ.get(CONFIG_ENV) or (ROOT / 'local' / 'host.json')).resolve()
    data_dir = resolve_host_path('pak_data_dir', must_exist=True)
    code_paths = (
        'replay/input_play.py',
        'replay/global_map.py',
        'replay/sound_map.py',
        'replay/pak_reader.py',
        'replay/host_data.py',
        'replay/scene_render.py',
        'replay/ui_font.py',
        'automation/host_paths.py',
    )
    code = {name: file_identity(ROOT / name) for name in code_paths}
    config = {
        'path': str(config_path),
        'sha256': file_identity(config_path)['sha256'],
        'pak_data_dir': str(data_dir),
        'authoritative_zlato2': str(resolve_host_path('authoritative_zlato2')),
        'config_override': os.environ.get(CONFIG_ENV),
        'authoritative_root_override': os.environ.get(
            'ZLATO2RE_AUTHORITATIVE_ZLATO2'),
    }

    from pak_reader import Pak
    from sound_map import load_locimages

    scripts_path = data_dir / 'scripts.pak'
    engine_path = data_dir / 'engineres.pak'
    sdb_path = data_dir / 'sdb.pak'
    scripts = Pak(str(scripts_path))
    engine = Pak(str(engine_path))
    sdb = Pak(str(sdb_path))
    engine_names = {name.casefold(): name for name in engine.by_name}
    pin_records = load_locimages(scripts)
    pin_members = set()
    for _level, _x, _y, image_key in pin_records:
        candidate = ('engineres\\globalmap\\pictures\\' +
                     image_key + '.bmp').casefold()
        actual = engine_names.get(candidate)
        if actual is None:
            pin_members.add('MISSING:' + candidate)
        else:
            pin_members.add(actual)
    resources = {
        'scripts.pak': {
            **file_identity(scripts_path),
            'members': {
                name: _member_id(scripts, name)
                for name in (
                    'scripts\\globalmap\\region_names.scr',
                    'scripts\\globalmap\\pictures.scr',
                )
            },
        },
        'engineres.pak': {
            **file_identity(engine_path),
            'members': {
                name: _member_id(engine, name)
                for name in sorted({
                    'engineres\\globalmap\\map_visible.bmp', *pin_members
                }) if not name.startswith('MISSING:')
            },
            'missing_pin_members': sorted(
                name for name in pin_members if name.startswith('MISSING:')),
        },
        'sdb.pak': {
            **file_identity(sdb_path),
            'members': {REQUIRED_MEMBER: _member_id(sdb, REQUIRED_MEMBER)},
        },
    }
    return {
        'observer': file_identity(OBSERVER),
        'product_code': code,
        'configuration': config,
        'consumed_resources': resources,
    }


def _stable(value, seen=None, depth=5):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if seen is None:
        seen = set()
    oid = id(value)
    typename = type(value).__module__ + '.' + type(value).__qualname__
    if oid in seen or depth <= 0:
        return {'type': typename, 'id': oid}
    seen.add(oid)
    if isinstance(value, dict):
        result = {str(key): _stable(item, seen, depth - 1)
                  for key, item in sorted(value.items(), key=lambda row: str(row[0]))}
        seen.remove(oid)
        return result
    if isinstance(value, (list, tuple)):
        result = [_stable(item, seen, depth - 1) for item in value]
        seen.remove(oid)
        return result
    if isinstance(value, set):
        result = sorted((_stable(item, seen, depth - 1) for item in value),
                        key=lambda item: repr(item))
        seen.remove(oid)
        return result
    if dataclasses.is_dataclass(value):
        attrs = {field.name: _stable(getattr(value, field.name), seen, depth - 1)
                 for field in dataclasses.fields(value)}
        seen.remove(oid)
        return {'type': typename, 'id': oid, 'fields': attrs}
    attrs = getattr(value, '__dict__', None)
    if attrs is None:
        slots = getattr(type(value), '__slots__', ())
        if isinstance(slots, str):
            slots = (slots,)
        attrs = {name: getattr(value, name) for name in slots
                 if hasattr(value, name)}
    if isinstance(attrs, dict):
        safe_attrs = {
            str(key): _stable(item, seen, depth - 1)
            for key, item in sorted(attrs.items(), key=lambda row: str(row[0]))
            if not callable(item)
        }
        seen.remove(oid)
        return {'type': typename, 'id': oid, 'fields': safe_attrs}
    seen.remove(oid)
    return {'type': typename, 'id': oid}


def _owner_summary(binding) -> dict:
    if binding is None:
        return {'present': False}
    owner = getattr(binding, 'current_owner', None)
    items = getattr(owner, 'items', ()) if owner is not None else ()
    return {
        'present': True,
        'person_name': getattr(binding, 'person_name', None),
        'binding_object_id': id(binding),
        'owner_object_id': id(owner) if owner is not None else None,
        'money': getattr(owner, 'money', None) if owner is not None else None,
        'items': [
            {name: getattr(item, name, None) for name in (
                'kind', 'item_reference', 'amount', 'raw_flags', 'stack_limit')}
            for item in items
        ],
    }


def _core_snapshot(state, player) -> dict:
    keys = (
        'done', 'dialogue_admission', 'dialogue_index', 'dialogue_page_kind',
        'dialogue_page', 'dialogue_reply_selected', 'dialogue_delivery',
        'script_state', 'current_person_owner', 'current_quests', 'current_diary',
        'game_clock', 'inventory_visible', 'scene_changed', 'port_only_active',
        'port_only_speaker', 'carried_weight_units', 'fresh_restart_pending',
    )
    values = {key: _stable(state.get(key)) for key in keys}
    return {
        'state_object_id': id(state),
        'player_object_id': id(player),
        'player_position': [player.x, player.y],
        'owner': _owner_summary(state.get('current_person_owner')),
        'clock_active': getattr(state.get('game_clock'), 'active', None),
        'domain_state': values,
    }


def _core_without_live_clock(snapshot: dict) -> dict:
    result = dict(snapshot)
    domain_state = dict(snapshot['domain_state'])
    domain_state.pop('game_clock', None)
    result['domain_state'] = domain_state
    return result



def _core_without_position(snapshot: dict) -> dict:
    result = dict(snapshot)
    result.pop('player_position', None)
    return result


def _core_without_position_or_clock(snapshot: dict) -> dict:
    return _core_without_position(_core_without_live_clock(snapshot))


def _widgets(root):
    stack = list(root.winfo_children())
    while stack:
        widget = stack.pop()
        yield widget
        try:
            stack.extend(widget.winfo_children())
        except Exception:
            pass


def _find_button(root, text: str):
    for widget in _widgets(root):
        try:
            if widget.winfo_class() == 'Button' and widget.cget('text') == text:
                return widget
        except Exception:
            continue
    raise AssertionError('button not found: ' + text)


def _capture_desktop(name: str) -> dict:
    from PIL import ImageGrab

    path = OUT_DIR / name
    image = ImageGrab.grab()
    image.save(path)
    return {
        'path': path.relative_to(ROOT).as_posix(),
        'dimensions': list(image.size),
        'sha256': file_identity(path)['sha256'],
    }


def _capture_widget(widget, name: str) -> dict:
    from PIL import ImageGrab

    widget.update_idletasks()
    if not widget.winfo_exists() or not widget.winfo_ismapped():
        raise AssertionError('requested Tk surface is not mapped')
    rect = (
        widget.winfo_rootx(), widget.winfo_rooty(),
        widget.winfo_rootx() + widget.winfo_width(),
        widget.winfo_rooty() + widget.winfo_height(),
    )
    if rect[2] <= rect[0] or rect[3] <= rect[1]:
        raise AssertionError('Tk surface has empty bounds: %r' % (rect,))
    path = OUT_DIR / name
    image = ImageGrab.grab(bbox=rect)
    image.save(path)
    return {
        'path': path.relative_to(ROOT).as_posix(),
        'dimensions': list(image.size),
        'screen_rect': list(rect),
        'fully_visible': True,
        'sha256': file_identity(path)['sha256'],
    }


def _dialog_worker(title: str, screenshot_name: str, box: dict,
                   finished: threading.Event) -> None:
    user32 = ctypes.WinDLL('user32', use_last_error=True)
    user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    user32.FindWindowW.restype = wintypes.HWND
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetWindowRect.restype = wintypes.BOOL
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND,
                                    wintypes.LPCWSTR, wintypes.LPCWSTR]
    user32.FindWindowExW.restype = wintypes.HWND
    user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetClassNameW.restype = ctypes.c_int
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT,
                                    wintypes.WPARAM, wintypes.LPARAM]
    user32.SendMessageW.restype = ctypes.c_ssize_t
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT,
                                    wintypes.WPARAM, wintypes.LPARAM]
    user32.PostMessageW.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.restype = wintypes.BOOL

    def window_text(hwnd) -> str:
        buf = ctypes.create_unicode_buffer(2048)
        user32.GetWindowTextW(hwnd, buf, len(buf))
        return buf.value

    def current_dialog():
        candidate = user32.FindWindowW(None, title)
        if not candidate:
            return None
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(candidate, ctypes.byref(pid))
        return candidate if pid.value == os.getpid() else None

    def wait_for_hwnd_destroyed(hwnd, timeout: float) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if not user32.IsWindow(hwnd):
                return True
            time.sleep(0.025)
        return not user32.IsWindow(hwnd)

    try:
        deadline = time.monotonic() + 20.0
        hwnd = None
        while time.monotonic() < deadline:
            candidate = user32.FindWindowW(None, title)
            if candidate:
                pid = wintypes.DWORD()
                user32.GetWindowThreadProcessId(candidate, ctypes.byref(pid))
                if pid.value == os.getpid():
                    hwnd = candidate
                    break
            time.sleep(0.025)
        if not hwnd:
            raise TimeoutError('native refusal dialog did not appear: ' + title)
        time.sleep(0.2)

        rect = wintypes.RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            raise OSError('GetWindowRect failed for refusal dialog')
        child_texts = []
        child_classes = []
        ok_button = None
        ok_caption = None
        child = user32.FindWindowExW(hwnd, None, None, None)
        while child:
            caption = window_text(child)
            child_texts.append(caption)
            class_name = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(child, class_name, len(class_name))
            child_classes.append({'class': class_name.value,
                                  'text': caption})
            if (class_name.value == 'Button' and
                    caption.casefold() in ('ok', 'ок')):
                ok_button = child
                ok_caption = caption
            child = user32.FindWindowExW(hwnd, child, None, None)

        from PIL import ImageGrab
        full = ImageGrab.grab()
        full_path = OUT_DIR / 'global-map-refusal-desktop.png'
        full.save(full_path)
        bbox = (rect.left, rect.top, rect.right, rect.bottom)
        dialog_path = OUT_DIR / screenshot_name
        full.crop(bbox).save(dialog_path)
        box.update({
            'native_title': window_text(hwnd),
            'native_pid': os.getpid(),
            'screen_rect': list(bbox),
            'window_visible': bool(user32.IsWindowVisible(hwnd)),
            'is_foreground_window': user32.GetForegroundWindow() == hwnd,
            'child_controls': child_classes,
            'default_button_caption': ok_caption,
            'visible_text': '\n'.join(text for text in child_texts if text),
            'desktop_screenshot': {
                'path': full_path.relative_to(ROOT).as_posix(),
                'dimensions': list(full.size),
                'sha256': file_identity(full_path)['sha256'],
            },
            'dialog_screenshot': {
                'path': dialog_path.relative_to(ROOT).as_posix(),
                'dimensions': [rect.right - rect.left, rect.bottom - rect.top],
                'sha256': file_identity(dialog_path)['sha256'],
            },
        })
        if title not in box['native_title']:
            raise AssertionError('refusal dialog title mismatch')
        if 'sdb\\user_interface.sdb' not in box['visible_text']:
            raise AssertionError('refusal dialog omitted the required member name')
        if not box['window_visible'] or not box['is_foreground_window']:
            raise AssertionError('named refusal dialog was not visibly foregrounded')
        if ok_button is None:
            raise AssertionError('native refusal dialog has no OK button')
        # Click the actual native OK control before retrying the map action.
        user32.SendMessageW(ok_button, 0x00F5, 0, 0)  # BM_CLICK
        dismissal_method = 'ok_button_bm_click'
        if user32.IsWindow(hwnd):
            user32.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE fallback
            dismissal_method = 'wm_close_fallback'
        if not wait_for_hwnd_destroyed(hwnd, 2.0):
            raise AssertionError('refusal dialog HWND survived dismissal')
        time.sleep(0.2)  # allow the desktop compositor to repaint after destroy
        box['dismissal'] = {
            'method': dismissal_method,
            'window_handle_destroyed': True,
            'dialog_absent_before_retry': True,
        }
    except Exception:
        box['thread_error'] = traceback.format_exc()
        # Keep a failing harness from stranding its owner in a modal dialog.
        fallback = current_dialog()
        if fallback:
            user32.PostMessageW(fallback, 0x0010, 0, 0)
            box['cleanup_dialog_closed'] = wait_for_hwnd_destroyed(fallback, 2.0)
        else:
            box['cleanup_dialog_closed'] = True
    finally:
        finished.set()


def _reused_guarded_source_proof(current_identity: dict) -> dict:
    old_dir = ROOT / 'runs' / 'iteration1407-c087-globalmap-name-join'
    old_guard_path = old_dir / 'guarded-source-refusal.json'
    old_ui_path = old_dir / 'gui' / 'globalmap-ui-acceptance.json'
    old_guard = json.loads(old_guard_path.read_text(encoding='utf-8'))
    old_ui = json.loads(old_ui_path.read_text(encoding='utf-8'))
    current_resources = current_identity['consumed_resources']
    old_sdb_restored = old_guard['restoration']['restored_copy_identity']['sha256']
    old_sdb_before = old_guard['source_archives_before']['sdb.pak']['sha256']
    old_member = old_guard['baseline']['fresh_sdb_member_sha256']
    current_sdb = current_resources['sdb.pak']['sha256']
    current_member = current_resources['sdb.pak']['members'][REQUIRED_MEMBER]['sha256']
    old_code = old_ui['source_identity']
    unchanged_code = {
        name: current_identity['product_code'][name]['sha256'] ==
              old_code[name]['sha256']
        for name in ('replay/global_map.py', 'replay/sound_map.py')
    }
    return {
        'reused_from': old_guard_path.relative_to(ROOT).as_posix(),
        'reused_artifact_sha256': file_identity(old_guard_path)['sha256'],
        'ui_fault_artifact': old_ui_path.relative_to(ROOT).as_posix(),
        'prior_guarded_result': {
            'required_member_removed': old_guard['modified_sdb']['removed_exact_member'],
            'same_path_bytes_restored': old_guard['restoration']['same_path'],
            'byte_identical_to_original': old_guard['restoration']['byte_identical_to_original'],
            'fresh_reader_member_sha256': old_guard['restoration']['fresh_reader_member_sha256'],
            'fresh_renderer_recovered': old_guard['restoration']['baseline_renderer_recovered'],
            'authoritative_inputs_unchanged': old_guard['restoration']['authoritative_inputs_unchanged'],
        },
        'current_match': {
            'sdb_archive_matches_prior_restored_copy': current_sdb == old_sdb_restored,
            'sdb_archive_matches_prior_before_identity': current_sdb == old_sdb_before,
            'required_member_matches_prior_fresh_reader': current_member == old_member,
            'renderer_and_text_reader_code_sha_match': unchanged_code,
            'current_sdb_sha256': current_sdb,
            'current_member_sha256': current_member,
        },
        'reuse_valid': bool(
            current_sdb == old_sdb_restored == old_sdb_before and
            current_member == old_member and all(unchanged_code.values()) and
            old_guard['restoration']['byte_identical_to_original'] and
            old_guard['restoration']['baseline_renderer_recovered'] and
            old_guard['restoration']['authoritative_inputs_unchanged']
        ),
        'reason': 'Reused the unchanged required-source intervention only when '
                  'the current archive/member and renderer/text-reader identities match.',
    }


def run_viewer() -> dict:
    import tkinter
    import tkinter.messagebox as messagebox
    from pak_reader import Pak
    from scene_render import Player
    import replay.input_play as input_play

    watched = {
        'Open global-map preview (PORT_ONLY)', 'Close map preview', 'Quit viewer'
    }
    captured_buttons = {text: [] for text in watched}
    captured_bindings = {}
    unexpected_callback_errors = []
    driver_errors = []
    result = {
        'surface': 'replay.input_play.main real Tk; desktop ImageGrab',
        'game_or_dxwnd_launched': False,
        'invocation': [
            'replay.input_play.main', '--play', '--scale', '2',
            '--output', VIEWER_OUT.relative_to(ROOT).as_posix(), 'l1_3',
        ],
        'phases': [],
        'unexpected_callback_errors': unexpected_callback_errors,
        'driver_errors': driver_errors,
    }
    root_holder = {}
    original_mainloop = tkinter.Misc.mainloop
    original_bind_all = tkinter.Misc.bind_all
    original_button_init = tkinter.Button.__init__
    original_showerror = messagebox.showerror
    original_pak_read = Pak.read
    dialog_box = {}
    dialog_done = threading.Event()
    dialog_thread = None

    def capture_bind_all(self, sequence=None, func=None, add=None):
        if sequence == '<Key>' and callable(func):
            captured_bindings['<Key>'] = func
        return original_bind_all(self, sequence, func, add)

    def capture_button_init(self, *args, **kwargs):
        text = kwargs.get('text')
        command = kwargs.get('command')
        original_button_init(self, *args, **kwargs)
        if text in watched:
            captured_buttons[text].append({
                'widget': self,
                'callable': command,
                'command_tcl': str(self.cget('command')),
            })

    def capture_showerror(title, message, **kwargs):
        result['visible_refusal_call'] = {
            'title': title,
            'message': str(message),
            'parent_exists': bool(kwargs.get('parent').winfo_exists())
                             if kwargs.get('parent') is not None else False,
        }
        return original_showerror(title, message, **kwargs)

    messagebox.showerror = capture_showerror
    tkinter.Misc.bind_all = capture_bind_all
    tkinter.Button.__init__ = capture_button_init

    def snapshot_context():
        handler = captured_bindings.get('<Key>')
        if handler is None or handler.__closure__ is None:
            raise AssertionError('ordinary <Key> binding was not captured')
        cells = dict(zip(handler.__code__.co_freevars,
                         (cell.cell_contents for cell in handler.__closure__)))
        state = cells.get('state')
        player = cells.get('player')
        if not isinstance(state, dict) or player is None:
            raise AssertionError('key binding omitted viewer state/player closure')
        return handler, cells, state, player

    def on_callback_exception(exc_type, exc_value, exc_tb):
        unexpected_callback_errors.append({
            'type': getattr(exc_type, '__name__', str(exc_type)),
            'message': str(exc_value),
            'traceback': ''.join(traceback.format_exception(
                exc_type, exc_value, exc_tb)),
        })

    def drive(root):
        nonlocal dialog_thread
        root_holder['root'] = root
        root.report_callback_exception = on_callback_exception
        try:
            handler, cells, state, player = snapshot_context()
            root.lift()
            root.focus_force()
            root.update_idletasks()
            initial = _core_snapshot(state, player)
            result['key_binding'] = {
                'sequence': '<Key>',
                'callback': handler.__name__,
                'freevars': list(handler.__code__.co_freevars),
            }
            result['supported_session_state_before_map'] = initial
            result['viewer_before_map'] = _capture_desktop('viewer-before-map.png')

            map_record = captured_buttons[
                'Open global-map preview (PORT_ONLY)'][0]
            map_button = map_record['widget']
            map_callable = map_record['callable']
            map_command = str(map_record['command_tcl'])
            button_identity = id(map_button)
            callable_identity = id(map_callable)
            window_count_before = sum(
                1 for widget in _widgets(root)
                if widget.winfo_class() == 'Toplevel')

            def reject_required_member(pak, name):
                if str(name).casefold() == REQUIRED_MEMBER.casefold():
                    raise KeyError(name)
                return original_pak_read(pak, name)

            dialog_thread = threading.Thread(
                target=_dialog_worker,
                args=(REFUSAL_TITLE, 'global-map-named-refusal.png',
                      dialog_box, dialog_done),
                name='iteration1408-refusal-dialog-observer', daemon=True)
            dialog_thread.start()
            Pak.read = reject_required_member
            try:
                map_button.invoke()
            finally:
                Pak.read = original_pak_read
            dialog_thread.join(22.0)
            if dialog_thread.is_alive() or not dialog_done.is_set():
                raise AssertionError('refusal-dialog observer did not complete')
            if dialog_box.get('thread_error'):
                raise AssertionError(dialog_box['thread_error'])
            if not dialog_box.get('dismissal', {}).get(
                    'dialog_absent_before_retry'):
                raise AssertionError(
                    'native refusal dialog was not closed before retry')
            if Pak.read is not original_pak_read:
                raise AssertionError('exact Pak.read callable was not restored')
            session_after_refusal = _core_snapshot(state, player)
            before_clock = initial['domain_state']['game_clock']['fields']
            after_clock = session_after_refusal['domain_state']['game_clock']['fields']
            clock_fields = (
                'year', 'month', 'day', 'weekday', 'hour', 'minute',
                'second', 'millisecond', 'last_tick', 'active', 'weekday_bias')
            before_clock_order = tuple(
                before_clock[name] for name in (
                    'year', 'month', 'day', 'hour', 'minute', 'second',
                    'millisecond'))
            after_clock_order = tuple(
                after_clock[name] for name in (
                    'year', 'month', 'day', 'hour', 'minute', 'second',
                    'millisecond'))
            result['fault_refusal'] = {
                'injected_fault': 'Pak.read raises KeyError only for ' + REQUIRED_MEMBER,
                'player_visible_refusal': result.get('visible_refusal_call'),
                'native_dialog': dialog_box,
                'exact_callable_restored': Pak.read is original_pak_read,
                'original_callable_id': id(original_pak_read),
                'restored_callable_id': id(Pak.read),
                'fault_callable_id': id(reject_required_member),
                'same_action_button_id': id(map_button),
                'same_action_command_tcl': str(map_button.cget('command')),
                'same_action_callable_id': callable_identity,
                'no_partial_window_or_photo': (
                    state['global_map_window'] is None and
                    state['global_map_photo'] is None),
                'top_level_count_before': window_count_before,
                'top_level_count_after': sum(
                    1 for widget in _widgets(root)
                    if widget.winfo_class() == 'Toplevel'),
                'same_session_state_preserved': (
                    _core_without_live_clock(initial) ==
                    _core_without_live_clock(session_after_refusal)),
                'session_snapshot_equal_including_live_clock':
                    initial == session_after_refusal,
                'clock_active_before': initial['clock_active'],
                'clock_active_after': session_after_refusal['clock_active'],
                'clock_active_preserved': (
                    initial['clock_active'] is True and
                    session_after_refusal['clock_active'] is True),
                'clock_progression': {
                    'before': {key: before_clock[key] for key in clock_fields},
                    'after': {key: after_clock[key] for key in clock_fields},
                    'monotonic': after_clock_order >= before_clock_order,
                    'advanced': after_clock_order > before_clock_order,
                },
                'session_after_refusal': session_after_refusal,
            }
            if not result['visible_refusal_call']:
                raise AssertionError('production callback did not show a refusal')
            if result['visible_refusal_call']['title'] != REFUSAL_TITLE:
                raise AssertionError('player-visible refusal title differs')
            if 'sdb\\user_interface.sdb' not in result['visible_refusal_call']['message']:
                raise AssertionError('player-visible refusal omitted the required member')
            if not result['fault_refusal']['no_partial_window_or_photo']:
                raise AssertionError('refusal published a partial map')
            if not result['fault_refusal']['same_session_state_preserved']:
                raise AssertionError(
                    'refusal changed non-clock supported session state')
            if (not result['fault_refusal']['clock_active_preserved'] or
                    not result['fault_refusal']['clock_progression']['monotonic']):
                raise AssertionError(
                    'active game clock regressed during refusal')
            if result['fault_refusal']['top_level_count_after'] != window_count_before:
                raise AssertionError('refusal created a partial top-level window')
            if unexpected_callback_errors:
                raise AssertionError('Tk reported an unhandled callback exception')
            result['phases'].append({
                'phase': 'visible_named_refusal_without_partial_publication',
                'passed': True,
            })

            # Retry the exact existing button after restoring the exact reader callable.
            if (id(map_button) != button_identity or
                    id(map_record['callable']) != callable_identity or
                    str(map_button.cget('command')) != map_command):
                raise AssertionError('map action callable changed before retry')
            map_button.invoke()
            root.update_idletasks()
            map_window = state['global_map_window']
            if map_window is None or not map_window.winfo_exists():
                raise AssertionError('same-action retry did not publish the map')
            if state['global_map_photo'] is None:
                raise AssertionError('successful retry has no retained map photo')
            result['same_action_retry'] = {
                'result': 'MAP_WINDOW_PUBLISHED',
                'button_id_before_and_after': [button_identity, id(map_button)],
                'command_tcl_before_and_after': [
                    map_command, str(map_button.cget('command'))],
                'callable_id_before_and_after': [callable_identity, id(map_callable)],
                'exact_reader_callable_restored': Pak.read is original_pak_read,
                'map_window_exists': bool(map_window.winfo_exists()),
                'title': map_window.title(),
                'photo_size': [state['global_map_photo'].width(),
                               state['global_map_photo'].height()],
            }
            map_window.update_idletasks()
            if not map_window.winfo_ismapped() or not map_window.winfo_viewable():
                raise AssertionError('first map Toplevel is not mapped/viewable')
            map_image_labels = [
                widget for widget in _widgets(map_window)
                if widget.winfo_class() == 'Label' and
                str(widget.cget('image'))
            ]
            if len(map_image_labels) != 1:
                raise AssertionError('map Toplevel lacks one image label')
            map_image_label = map_image_labels[0]
            result['global_map_first_visibility'] = {
                'window_mapped': bool(map_window.winfo_ismapped()),
                'window_viewable': bool(map_window.winfo_viewable()),
                'image_label_mapped': bool(map_image_label.winfo_ismapped()),
                'image_label_viewable': bool(map_image_label.winfo_viewable()),
            }
            result['global_map_first_label'] = _capture_widget(
                map_image_label, 'global-map-first-label-widget.png')
            result['global_map_first_window'] = _capture_widget(
                map_window, 'global-map-first-window.png')
            time.sleep(0.2)
            result['global_map_first_desktop'] = _capture_desktop(
                'global-map-first-desktop.png')
            result['session_after_first_map'] = _core_snapshot(state, player)
            if (_core_without_position_or_clock(
                    result['session_after_first_map']) !=
                    _core_without_position_or_clock(initial)):
                raise AssertionError('successful map open changed supported session state')
            result['phases'].append({
                'phase': 'same_action_retry_publishes_full_map', 'passed': True,
            })

            close_button = _find_button(map_window, 'Close map preview')
            close_button.invoke()
            root.update_idletasks()
            if state['global_map_window'] is not None or state['global_map_photo'] is not None:
                raise AssertionError('first map close did not clear map UI state')
            result['viewer_after_first_close'] = _capture_desktop(
                'viewer-after-first-map-close.png')

            map_button.invoke()
            root.update_idletasks()
            reopened = state['global_map_window']
            if reopened is None or not reopened.winfo_exists():
                raise AssertionError('ordinary map reopen failed')
            reopened.update_idletasks()
            if not reopened.winfo_ismapped() or not reopened.winfo_viewable():
                raise AssertionError('reopened map Toplevel is not mapped/viewable')
            reopened_image_labels = [
                widget for widget in _widgets(reopened)
                if widget.winfo_class() == 'Label' and
                str(widget.cget('image'))
            ]
            if len(reopened_image_labels) != 1:
                raise AssertionError('reopened map lacks one image label')
            reopened_image_label = reopened_image_labels[0]
            result['global_map_reopened_visibility'] = {
                'window_mapped': bool(reopened.winfo_ismapped()),
                'window_viewable': bool(reopened.winfo_viewable()),
                'image_label_mapped': bool(reopened_image_label.winfo_ismapped()),
                'image_label_viewable': bool(reopened_image_label.winfo_viewable()),
            }
            result['global_map_reopened_label'] = _capture_widget(
                reopened_image_label, 'global-map-reopened-label-widget.png')
            result['global_map_reopened_window'] = _capture_widget(
                reopened, 'global-map-reopened-window.png')
            time.sleep(0.2)
            result['global_map_reopened_desktop'] = _capture_desktop(
                'global-map-reopened-desktop.png')
            result['global_map_reopened'] = {
                'title': reopened.title(),
                'photo_size': [state['global_map_photo'].width(),
                               state['global_map_photo'].height()],
                'same_session_state_preserved': (
                    _core_without_position_or_clock(_core_snapshot(state, player)) ==
                    _core_without_position_or_clock(initial)),
            }
            if not result['global_map_reopened']['same_session_state_preserved']:
                raise AssertionError('map reopen changed supported session state')
            result['phases'].append({
                'phase': 'ordinary_close_reopen_same_session', 'passed': True,
            })

            _find_button(reopened, 'Close map preview').invoke()
            root.update_idletasks()
            if state['global_map_window'] is not None:
                raise AssertionError('reopened map did not close')
            before_position = [player.x, player.y]
            root.focus_force()
            root.event_generate('<KeyPress>', keysym='Right')
            root.update_idletasks()
            after_position = [player.x, player.y]
            expected_position = [before_position[0] + Player.STEP,
                                 before_position[1]]
            result['ordinary_movement'] = {
                'entrypoint': "Tk bind_all('<Key>', on_key)",
                'keysym': 'Right',
                'before': before_position,
                'expected_after': expected_position,
                'after': after_position,
                'core_state_preserved': (
                    _core_without_position_or_clock(_core_snapshot(state, player)) ==
                    _core_without_position_or_clock(initial)),
            }
            if after_position != expected_position:
                raise AssertionError('ordinary Right movement did not advance one step')
            if not result['ordinary_movement']['core_state_preserved']:
                raise AssertionError(
                    'movement changed non-clock owner/dialogue/quest state')
            result['viewer_after_movement'] = _capture_desktop(
                'viewer-after-map-movement.png')
            result['phases'].append({
                'phase': 'ordinary_movement_after_map_reopen', 'passed': True,
            })

            # Quit only after movement/refresh has returned to the outer event loop.
            def quit_from_outer_event_loop():
                try:
                    quit_button = _find_button(root, 'Quit viewer')
                    quit_button.invoke()
                    result['quit_button_invoked'] = True
                except Exception:
                    driver_errors.append(traceback.format_exc())
                    try:
                        root.destroy()
                    except Exception:
                        pass

            root.after(100, quit_from_outer_event_loop)
        except Exception:
            driver_errors.append(traceback.format_exc())
            try:
                root.after(100, root.destroy)
            except Exception:
                try:
                    root.destroy()
                except Exception:
                    pass

    def instrumented_mainloop(self, n=0):
        if not root_holder.get('scheduled'):
            root_holder['scheduled'] = True
            root_holder['root'] = self
            self.after(500, lambda: drive(self))
        return original_mainloop(self, n)

    tkinter.Misc.mainloop = instrumented_mainloop
    try:
        input_play.main([
            '--play', '--scale', '2', '--output', str(VIEWER_OUT), 'l1_3'
        ])
    finally:
        tkinter.Misc.mainloop = original_mainloop
        tkinter.Misc.bind_all = original_bind_all
        tkinter.Button.__init__ = original_button_init
        messagebox.showerror = original_showerror

    root = root_holder.get('root')
    if root is not None:
        try:
            result['root_exists_after_return'] = bool(root.winfo_exists())
        except tkinter.TclError:
            result['root_exists_after_return'] = False
    result['clean_exit'] = bool(result.get('quit_button_invoked')) and not \
        result.get('root_exists_after_return', True)
    result['unexpected_callback_errors'] = unexpected_callback_errors
    result['driver_errors'] = driver_errors
    if result.get('clean_exit'):
        result['phases'].append({'phase': 'actual_quit_button_clean_exit', 'passed': True})
    return result


def main() -> int:
    output = {
        'run_id': 'iteration1408-c087-map-refusal',
        'surface': 'real Tk l1_3 viewer, PORT_ONLY static global-map preview',
        'started_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'game_or_dxwnd_launched': False,
    }
    try:
        output['execution_pre'] = execution_identity()
        output['reused_guarded_source_proof'] = _reused_guarded_source_proof(
            output['execution_pre'])
        output['viewer'] = run_viewer()
    except Exception:
        output['harness_error'] = traceback.format_exc()
    try:
        output['execution_post'] = execution_identity()
        output['pre_post_identity_equal'] = (
            output.get('execution_pre') == output.get('execution_post'))
    except Exception:
        output['execution_post_error'] = traceback.format_exc()
        output['pre_post_identity_equal'] = False
    output['finished_utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    viewer = output.get('viewer', {})
    required_phases = {
        'visible_named_refusal_without_partial_publication',
        'same_action_retry_publishes_full_map',
        'ordinary_close_reopen_same_session',
        'ordinary_movement_after_map_reopen',
        'actual_quit_button_clean_exit',
    }
    observed_phases = {row.get('phase') for row in viewer.get('phases', [])}
    phases_ok = (
        required_phases.issubset(observed_phases) and
        all(row.get('passed') for row in viewer.get('phases', [])))
    viewer_ok = (
        bool(viewer) and phases_ok and viewer.get('clean_exit') and
        not viewer.get('driver_errors') and
        not viewer.get('unexpected_callback_errors'))
    output['acceptance_result'] = (
        'PASS' if viewer_ok and output.get('pre_post_identity_equal') and
        output.get('reused_guarded_source_proof', {}).get('reuse_valid') else 'FAILED')
    assert_writable_target(MANIFEST)
    MANIFEST.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n',
                        encoding='utf-8')
    summary = {
        'acceptance_result': output['acceptance_result'],
        'manifest': MANIFEST.relative_to(ROOT).as_posix(),
        'phases': [row.get('phase') for row in viewer.get('phases', [])],
        'pre_post_identity_equal': output.get('pre_post_identity_equal'),
        'reused_guarded_source_valid': output.get(
            'reused_guarded_source_proof', {}).get('reuse_valid'),
        'harness_error': output.get('harness_error'),
    }
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if output['acceptance_result'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
