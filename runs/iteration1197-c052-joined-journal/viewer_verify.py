from __future__ import annotations

import hashlib
import inspect
import json
import sys
import tkinter
import types
import traceback
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]
from PIL import ImageGrab  # noqa: E402
from automation.host_paths import (  # noqa: E402
    immutable_input_roots, is_within, resolve_host_path)
from replay import input_play  # noqa: E402

PROJECT = resolve_host_path('project_root').resolve()
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'runs' / 'iteration1196-c052-journal-context' / 'attempt3_viewer_verify.py'
if not is_within(OUT, PROJECT):
    raise RuntimeError('UI smoke output escaped project_root')
for key, root in immutable_input_roots().items():
    if is_within(OUT, root):
        raise RuntimeError('UI smoke output overlaps immutable input %s' % key)
OUT.mkdir(parents=True, exist_ok=True)

buttons = []
button_commands = []
old_button_init = tkinter.Button.__init__
old_mainloop = tkinter.Tk.mainloop
old_bind_all = tkinter.Misc.bind_all
captured_key_bindings = []

def capture_bind_all(self, sequence=None, func=None, add=None):
    if sequence == '<Key>' and callable(func):
        captured_key_bindings.append((self, func, add))
    return old_bind_all(self, sequence, func, add)

active_route = None
route_evidence = {}


def capture_button(self, *args, **kwargs):
    old_button_init(self, *args, **kwargs)
    buttons.append(self)
    button_commands.append(kwargs.get('command'))


def live_button(prefix):
    for button in reversed(buttons):
        try:
            if button.winfo_exists() and str(button.cget('text')).startswith(prefix):
                return button
        except tkinter.TclError:
            pass
    raise AssertionError('live UI button not found: ' + prefix)


def live_choice(key):
    prefix = 'Choose 0x%04X:' % key
    try:
        return live_button(prefix)
    except AssertionError:
        return live_button(
            'Choose calculated PORT_ONLY (native reply not observed) '
            + '0x%04X:' % key)


def mainloop(root, *args, **kwargs):
    import ctypes
    import time
    from ctypes import wintypes
    from datetime import datetime, timezone
    from ui_panel import image_point_to_frame, scaled_point_in_rect

    root.geometry('+20+20')
    session_started_utc = datetime.now(timezone.utc).isoformat()
    start_command = next(
        command for command in reversed(button_commands)
        if getattr(command, '__name__', '') == 'start_kotar_dialogue')
    refresh = inspect.getclosurevars(start_command).nonlocals['refresh']
    ctx = inspect.getclosurevars(refresh).nonlocals
    state = ctx['state']
    events = []
    errors = []
    button_events = []
    input_events = []
    journal_events = []
    journal_ablation_calls = []
    journal_handler_returns = []
    key_event_observations = []
    journal_open_calls = []
    keyboard_action = {'name': None, 'event_type': None}
    key_event_observer = {'original': None, 'wrapper': None,
                          'restored': True,
                          'original_binding_script_sha256': None}
    journal_open_observer = {'cell': None, 'original': None,
                             'wrapper': None, 'restored': True,
                             'original_id': None, 'wrapper_id': None}
    secondary_focus_widgets = {}
    active_dialogue_evidence = {}
    secondary_focus_evidence = {}
    hud_evidence = {}
    pan_evidence = {}
    key_connection = {'handler': None, 'restored': False}
    connection_evidence = {}
    inventory_context_evidence = {}
    route_dir = OUT / active_route
    route_dir.mkdir(parents=True, exist_ok=True)
    user32 = ctypes.WinDLL('user32', use_last_error=True)

    class POINT(ctypes.Structure):
        _fields_ = [('x', wintypes.LONG), ('y', wintypes.LONG)]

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
    user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
    user32.SendInput.restype = wintypes.UINT
    user32.SetCursorPos.argtypes = (wintypes.INT, wintypes.INT)
    user32.SetCursorPos.restype = wintypes.BOOL
    user32.GetCursorPos.argtypes = (ctypes.POINTER(POINT),)
    user32.GetCursorPos.restype = wintypes.BOOL
    user32.GetAncestor.argtypes = (wintypes.HWND, wintypes.UINT)
    user32.GetAncestor.restype = wintypes.HWND
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.SetForegroundWindow.argtypes = (wintypes.HWND,)
    user32.SetForegroundWindow.restype = wintypes.BOOL
    user32.mouse_event.argtypes = (wintypes.DWORD, wintypes.DWORD,
                                   wintypes.DWORD, wintypes.DWORD,
                                   ctypes.c_size_t)
    user32.mouse_event.restype = None

    def cursor_position():
        point = POINT()
        if not user32.GetCursorPos(ctypes.byref(point)):
            raise ctypes.WinError(ctypes.get_last_error())
        return [int(point.x), int(point.y)]

    cursor_before = cursor_position()
    foreground_at_mainloop = int(user32.GetForegroundWindow() or 0)
    foreground_before = int(foreground_return_hwnd or 0)

    def top_hwnd(window):
        child = int(window.winfo_id())
        return int(user32.GetAncestor(child, 2) or child)

    def foreground_gate(window, action):
        if not window.winfo_exists() or not window.winfo_viewable():
            raise AssertionError('%s target is not a visible Tk top level' % action)
        hwnd = top_hwnd(window)
        window.lift()
        window.focus_force()
        window.update_idletasks()
        user32.SetForegroundWindow(hwnd)
        for _ in range(20):
            if int(user32.GetForegroundWindow() or 0) == hwnd:
                break
            time.sleep(0.025)
        foreground = int(user32.GetForegroundWindow() or 0)
        if foreground != hwnd:
            raise AssertionError('%s foreground HWND %x != Tk HWND %x'
                                 % (action, foreground, hwnd))
        return hwnd

    def mouse_click(x, y):
        if not user32.SetCursorPos(int(x), int(y)):
            raise ctypes.WinError(ctypes.get_last_error())
        user32.mouse_event(0x0002, 0, 0, 0, 0)
        try:
            time.sleep(0.08)
        finally:
            user32.mouse_event(0x0004, 0, 0, 0, 0)

    def click_widget(widget, action):
        root.update_idletasks()
        top = widget.winfo_toplevel()
        top.update_idletasks()
        if not widget.winfo_exists() or not widget.winfo_viewable():
            raise AssertionError('%s widget is not visible' % action)
        hwnd = foreground_gate(top, action)
        x = widget.winfo_rootx() + widget.winfo_width() // 2
        y = widget.winfo_rooty() + widget.winfo_height() // 2
        mouse_click(x, y)
        input_events.append({'kind': 'mouse_click', 'action': action,
                             'screen_xy': [x, y], 'target_hwnd': hwnd,
                             'foreground_after': int(
                                 user32.GetForegroundWindow() or 0)})

    def send_key(action, vk):
        keyboard_action['name'] = action
        hwnd = foreground_gate(root, action)
        focus = root.focus_get()
        if focus is None or focus.winfo_toplevel() is not root:
            raise AssertionError('%s lacks primary-root Tk focus' % action)
        focus_class = focus.winfo_class()
        if focus_class in ('Entry', 'Text', 'TEntry', 'TText'):
            raise AssertionError('%s refused to send key to editable focus %s'
                                 % (action, focus_class))
        down = INPUT()
        down.type = 1
        down.ki = KEYBDINPUT(vk, 0, 0, 0, 0)
        up = INPUT()
        up.type = 1
        up.ki = KEYBDINPUT(vk, 0, 0x0002, 0, 0)
        items = (INPUT * 2)(down, up)
        sent = int(user32.SendInput(2, items, ctypes.sizeof(INPUT)))
        if sent != 2:
            raise ctypes.WinError(ctypes.get_last_error())
        input_events.append({'kind': 'keyboard_sendinput', 'action': action,
                             'vk': vk, 'down_up_count': sent,
                             'focus_class': focus_class,
                             'target_hwnd': hwnd,
                             'foreground_after': int(
                                 user32.GetForegroundWindow() or 0)})

    def send_j(action):
        return send_key(action, 0x4A)

    def send_v(action):
        return send_key(action, 0x56)

    def send_j_to_secondary(action, window, focus_widget):
        keyboard_action['name'] = action
        hwnd = foreground_gate(window, action)
        focus_widget.focus_force()
        window.update_idletasks()
        focus = window.focus_get()
        if focus is not focus_widget:
            raise AssertionError('%s did not focus the intended secondary control' % action)
        if focus.winfo_toplevel() is not window:
            raise AssertionError('%s focus escaped the Journal Toplevel' % action)
        focus_class = focus.winfo_class()
        if focus_class not in ('Button', 'TButton'):
            raise AssertionError('%s focus is not a Journal control: %s' %
                                 (action, focus_class))
        foreground = int(user32.GetForegroundWindow() or 0)
        if foreground != hwnd:
            raise AssertionError('%s foreground HWND %x != Journal HWND %x' %
                                 (action, foreground, hwnd))
        down = INPUT()
        down.type = 1
        down.ki = KEYBDINPUT(0x4A, 0, 0, 0, 0)
        up = INPUT()
        up.type = 1
        up.ki = KEYBDINPUT(0x4A, 0, 0x0002, 0, 0)
        items = (INPUT * 2)(down, up)
        sent = int(user32.SendInput(2, items, ctypes.sizeof(INPUT)))
        if sent != 2:
            raise ctypes.WinError(ctypes.get_last_error())
        input_events.append({
            'kind': 'keyboard_sendinput', 'action': action, 'vk': 0x4A,
            'down_up_count': sent, 'focus_class': focus_class,
            'focus_toplevel': 'secondary-journal', 'target_hwnd': hwnd,
            'foreground_after': int(user32.GetForegroundWindow() or 0),
        })

    def cell_for(value):
        def capture():
            return value
        return capture.__closure__[0]

    def install_key_connection_ablation():
        candidates = [func for widget, func, _add in captured_key_bindings
                      if widget is root and getattr(func, '__name__', '') == 'on_key']
        if len(candidates) != 1:
            raise AssertionError('expected one actual root on_key callback, got %d'
                                 % len(candidates))
        original_handler = candidates[0]
        freevars = original_handler.__code__.co_freevars
        if 'open_quest_journal' not in freevars:
            raise AssertionError('on_key has no direct Journal opener closure')
        target_index = freevars.index('open_quest_journal')
        original_cells = original_handler.__closure__
        if original_cells is None or len(original_cells) != len(freevars):
            raise AssertionError('on_key closure layout is unavailable')
        original_opener = original_cells[target_index].cell_contents
        if not callable(original_opener):
            raise AssertionError('on_key Journal opener is not callable')
        before_script = str(root.tk.call('bind', 'all', '<Key>'))
        if not before_script:
            raise AssertionError('actual root-wide key handler is not bound')

        def disconnected_open_journal():
            journal_ablation_calls.append({
                'action': keyboard_action['name'],
                'event_type': keyboard_action['event_type'],
                'disconnected_target': original_opener.__qualname__,
            })

        ablated_cells = list(original_cells)
        ablated_cells[target_index] = cell_for(disconnected_open_journal)
        same_other_cells = all(
            ablated_cells[index] is original_cells[index]
            for index in range(len(ablated_cells)) if index != target_index)
        if not same_other_cells:
            raise AssertionError('ablation changed a non-Journal on_key closure')
        ablated_code = types.FunctionType(
            original_handler.__code__, original_handler.__globals__,
            original_handler.__name__, original_handler.__defaults__,
            tuple(ablated_cells))
        ablated_code.__kwdefaults__ = original_handler.__kwdefaults__
        ablated_code.__annotations__ = dict(original_handler.__annotations__)
        ablated_code.__dict__.update(original_handler.__dict__)

        def ablated_handler(event):
            keyboard_action['event_type'] = str(event.type)
            result = ablated_code(event)
            if (event.keysym or '').lower() == 'j':
                journal_handler_returns.append(result)
            return result

        old_bind_all(root, '<Key>', ablated_handler)
        ablated_script = str(root.tk.call('bind', 'all', '<Key>'))
        if not ablated_script or ablated_script == before_script:
            raise AssertionError('specific key callback ablation was not installed')
        key_connection['handler'] = original_handler
        key_connection['restored'] = False
        connection_evidence.update({
            'binding_sequence': '<Key>',
            'handler_name': original_handler.__name__,
            'handler_first_line': original_handler.__code__.co_firstlineno,
            'handler_source_sha256': hashlib.sha256(
                inspect.getsource(original_handler).encode('utf-8')).hexdigest(),
            'original_open_function': original_opener.__qualname__,
            'original_open_source_sha256': hashlib.sha256(
                inspect.getsource(original_opener).encode('utf-8')).hexdigest(),
            'reused_exact_on_key_code_object': ablated_code.__code__ is original_handler.__code__,
            'only_open_quest_journal_closure_replaced': same_other_cells,
            'original_binding_script_sha256': hashlib.sha256(
                before_script.encode('utf-8')).hexdigest(),
            'ablated_binding_script_sha256': hashlib.sha256(
                ablated_script.encode('utf-8')).hexdigest(),
            'original_callback_object_id': id(original_handler),
            'restored_to_original_callback': False,
        })

    def restore_key_connection():
        if key_connection['handler'] is None or key_connection['restored']:
            return
        try:
            root_exists = bool(root.winfo_exists())
        except tkinter.TclError:
            root_exists = False
        if not root_exists:
            return
        old_bind_all(root, '<Key>', key_connection['handler'])
        key_connection['restored'] = True
        connection_evidence['restored_to_original_callback'] = True
        connection_evidence['restored_callback_object_id'] = id(
            key_connection['handler'])
        connection_evidence['restored_binding_script_sha256'] = hashlib.sha256(
            str(root.tk.call('bind', 'all', '<Key>')).encode('utf-8')).hexdigest()
    def install_key_event_observer(handler):
        if key_event_observer['original'] not in (None, handler):
            raise AssertionError('key event observer changed original callback')
        key_event_observer['original'] = handler

        def observed(event):
            result = handler(event)
            if (event.keysym or '').lower() == 'j':
                widget = event.widget
                top = widget.winfo_toplevel()
                key_event_observations.append({
                    'action': keyboard_action.get('name'),
                    'keysym': (event.keysym or '').lower(),
                    'state': int(getattr(event, 'state', 0)),
                    'widget_class': widget.winfo_class(),
                    'widget_id': int(widget.winfo_id()),
                    'focus_toplevel': ('primary-root' if top is root else
                                       'secondary-journal'),
                    'toplevel_hwnd': top_hwnd(top),
                    'root_hwnd': top_hwnd(root),
                    'result': result,
                    'dialogue_index': state.get('dialogue_index'),
                    'journal_visible': journal_visible(),
                    'viewport_offset': tuple(ctx['viewport']['offset']),
                })
            return result

        old_bind_all(root, '<Key>', observed)
        key_event_observer['wrapper'] = observed
        key_event_observer['restored'] = False
        return observed

    def restore_key_event_observer():
        if key_event_observer['wrapper'] is None or key_event_observer['restored']:
            return
        try:
            root_exists = bool(root.winfo_exists())
        except tkinter.TclError:
            root_exists = False
        if not root_exists:
            return
        old_bind_all(root, '<Key>', key_event_observer['original'])
        key_event_observer['restored'] = True

    def install_journal_open_observer(handler):
        freevars = handler.__code__.co_freevars
        if 'open_quest_journal' not in freevars or handler.__closure__ is None:
            raise AssertionError('live on_key Journal opener closure is unavailable')
        index = freevars.index('open_quest_journal')
        cell = handler.__closure__[index]
        original = cell.cell_contents
        if not callable(original):
            raise AssertionError('live on_key Journal opener is not callable')

        def observed_open():
            journal_open_calls.append({
                'action': keyboard_action.get('name'),
                'original_function_id': id(original),
            })
            return original()

        cell.cell_contents = observed_open
        journal_open_observer.update({
            'cell': cell, 'original': original, 'wrapper': observed_open,
            'restored': False, 'original_id': id(original),
            'wrapper_id': id(observed_open),
        })

    def restore_journal_open_observer():
        if journal_open_observer['cell'] is None or journal_open_observer['restored']:
            return
        cell = journal_open_observer['cell']
        if cell.cell_contents is not journal_open_observer['wrapper']:
            raise AssertionError('Journal opener closure changed before restore')
        cell.cell_contents = journal_open_observer['original']
        journal_open_observer['restored'] = True

    def journal_context_allowed():
        handler = key_connection.get('handler')
        if handler is None:
            candidates = [func for widget, func, _add in captured_key_bindings
                          if widget is root and
                          getattr(func, '__name__', '') == 'on_key']
            if len(candidates) != 1:
                raise AssertionError('expected one original live on_key callback')
            handler = candidates[0]
        predicate = inspect.getclosurevars(handler).nonlocals.get(
            'journal_action_context_allowed')
        if not callable(predicate):
            raise AssertionError('live on_key context predicate is unavailable')
        return predicate()

    def snapshot(name):
        root.update_idletasks()
        box = (root.winfo_rootx(), root.winfo_rooty(),
               root.winfo_rootx() + root.winfo_width(),
               root.winfo_rooty() + root.winfo_height())
        image = ImageGrab.grab(bbox=box)
        path = route_dir / (name + '.png')
        image.save(path)
        page = state.get('dialogue_page')
        owner = state.get('current_person_owner')
        delivery = state.get('dialogue_delivery')
        quests = state.get('current_quests')
        diary = state.get('current_diary')
        holder = ctx['holder']
        event = {
            'name': name,
            'screenshot': path.relative_to(ROOT).as_posix(),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'requested_scale': active_scale,
            'display_size': holder.get('display_size'),
            'viewport_offset': tuple(ctx['viewport']['offset']),
            'game_clock_public_words': (
                None if state.get('game_clock') is None else
                list(state['game_clock'].snapshot())),
            'game_clock_last_tick': (
                None if state.get('game_clock') is None else
                state['game_clock'].last_tick),
            'source_frame_size': holder.get('pre_fit_size'),
            'dialogue_admission': state.get('dialogue_admission'),
            'dialogue_index': state.get('dialogue_index'),
            'dialogue_page_kind': (None if page is None else page.get('kind')),
            'inventory_visible': state.get('inventory_visible'),
            'inventory_panel_loaded': state.get('inventory_panel') is not None,
            'keys': list(page.get('keys', ())) if page else [],
            'display_keys': list(page.get('display_keys', ())) if page else [],
            'lines': list(page.get('lines', ())) if page else [],
            'selectable_keys': list(page.get('selectable_keys', ())) if page else [],
            'calculated_only_selectable_keys': list(
                page.get('calculated_only_selectable_keys', ())) if page else [],
            'script_state': dict(state.get('script_state') or {}),
            'owner': None if owner is None else asdict(owner.current_owner),
            'owner_ref1019_count': (None if owner is None else
                                    owner.current_owner.count_reference(1019)),
            'owner_money': None if owner is None else owner.current_owner.money,
            'quest_pending': None if quests is None else quests.notification_count,
            'quest_roots': [] if quests is None else [asdict(row) for row in quests.roots],
            'diary_roots': [] if diary is None else [asdict(row) for row in diary.roots],
            'delivery_generation': None if delivery is None else delivery.generation,
            'delivery_active': None if delivery is None else delivery.active,
            'presentation_cached_id': ctx['presentation'].cached_id,
            'presentation_mirror_id': ctx['presentation'].mirror_id,
            'presentation_closed': ctx['presentation'].closed,
            'journal_text': journal_text(),
            'journal_visible': journal_visible(),
            'dialogue_error': state.get('dialogue_error'),
        }
        events.append(event)
        return event

    stable_session_fields = (
        'dialogue_admission', 'dialogue_index', 'dialogue_page_kind',
        'inventory_visible', 'inventory_panel_loaded', 'keys', 'display_keys',
        'lines', 'selectable_keys', 'calculated_only_selectable_keys',
        'script_state', 'owner', 'owner_ref1019_count', 'owner_money',
        'quest_pending', 'quest_roots', 'diary_roots', 'delivery_generation',
        'delivery_active', 'presentation_cached_id', 'presentation_mirror_id',
        'presentation_closed', 'journal_text', 'journal_visible',
        'dialogue_error')

    def assert_fields_unchanged(before, after, fields, label):
        changed = {field: (before[field], after[field])
                   for field in fields if before[field] != after[field]}
        if changed:
            raise AssertionError('%s changed session state: %r' % (label, changed))

    def journal_text():
        body = state.get('quest_body')
        if body is None:
            return None
        return body.get('1.0', 'end-1c')

    def journal_visible():
        window = state.get('quest_window')
        return bool(window is not None and window.winfo_exists()
                    and window.winfo_viewable())

    def journal_capture(name):
        window = state.get('quest_window')
        if not journal_visible():
            raise AssertionError('%s journal window is not visible' % name)
        window.update_idletasks()
        box = (window.winfo_rootx(), window.winfo_rooty(),
               window.winfo_rootx() + window.winfo_width(),
               window.winfo_rooty() + window.winfo_height())
        path = route_dir / (name + '.png')
        ImageGrab.grab(bbox=box).save(path)
        return {'name': name, 'text': journal_text(),
                'screenshot': path.relative_to(ROOT).as_posix(),
                'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                'window_hwnd': top_hwnd(window)}

    def click_hud_journal():
        holder = ctx['holder']
        label = ctx['label']
        rect = ctx['journal_hud_rect']
        layer = ctx['static_hud_layer']
        if rect is None or layer is None:
            raise AssertionError('runtime Journal HUD geometry is unavailable')
        left, top, width, height = rect
        display_w, display_h = holder['display_size']
        base_w, base_h = layer.size
        widget_x = ((left + width // 2) * display_w) // base_w
        widget_y = ((top + height // 2) * display_h) // base_h
        point = image_point_to_frame(holder['image_rect'], widget_x, widget_y)
        if point is None or not scaled_point_in_rect(
                rect, point[0], point[1], holder['display_size'], layer.size):
            raise AssertionError(
                'computed HUD point misses static rect: point=%r display=%r '
                'image_rect=%r widget=%r rect=%r' %
                (point, holder['display_size'], holder['image_rect'],
                 (widget_x, widget_y), rect))
        hwnd = foreground_gate(root, 'journal HUD mouse action')
        x = label.winfo_rootx() + widget_x
        y = label.winfo_rooty() + widget_y
        mouse_click(x, y)
        input_events.append({'kind': 'mouse_hud_click', 'action': 'open-journal',
                             'screen_xy': [x, y], 'widget_xy': [widget_x, widget_y],
                             'hud_rect': list(rect), 'target_hwnd': hwnd,
                             'foreground_after': int(
                                 user32.GetForegroundWindow() or 0)})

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
        errors.append(''.join(traceback.format_exception(
            exc_type, exc_value, tb)))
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
                              'choice': hex(key),
                              'button_text': str(button.cget('text'))})
        click_widget(button, 'dialogue-choice-%04x' % key)
        later(next_fn)

    def capture_current_key_handler():
        candidates = [func for widget, func, _add in captured_key_bindings
                      if widget is root and getattr(func, '__name__', '') == 'on_key']
        if len(candidates) != 1:
            raise AssertionError('expected one unmodified root on_key callback, got %d'
                                 % len(candidates))
        handler = candidates[0]
        key_connection['handler'] = handler
        key_connection['restored'] = True
        inventory_context_evidence['original_on_key_handler'] = {
            'name': handler.__name__,
            'first_line': handler.__code__.co_firstlineno,
            'source_sha256': hashlib.sha256(
                inspect.getsource(handler).encode('utf-8')).hexdigest(),
            'callback_object_id': id(handler),
            'live_root_binding_count': len(candidates),
            'original_binding_script_sha256':
                key_event_observer['original_binding_script_sha256'],
            'observed_binding_script_sha256': hashlib.sha256(
                str(root.tk.call('bind', 'all', '<Key>')).encode('utf-8')).hexdigest(),
            'dispatcher_replaced': False,
        }
        if state.get('inventory_visible') is not False or journal_visible():
            raise AssertionError('connection control must begin settled and closed')
        connection_evidence['context_allowed_before_ablation'] = journal_context_allowed()
        if connection_evidence['context_allowed_before_ablation'] is not True:
            raise AssertionError('live Journal context is not admitted before ablation')
        connection_evidence['before_ablation'] = snapshot(
            'before-journal-key-connection-ablation')
        install_key_connection_ablation()
        send_j('journal-key-connection-ablation')
        later(journal_key_connection_refused)

    def journal_key_connection_refused():
        before = connection_evidence['before_ablation']
        after = snapshot('journal-key-connection-ablation-refused')
        assert_fields_unchanged(before, after, stable_session_fields,
                                'key connection ablation refusal')
        if journal_visible() or state.get('quest_window') is not None:
            raise AssertionError('ablated J opened the Journal')
        if journal_context_allowed() is not True:
            raise AssertionError('J refusal was not caused by connection ablation')
        if not journal_ablation_calls or journal_ablation_calls[-1].get('action') !=                 'journal-key-connection-ablation':
            raise AssertionError('ablated original handler did not reach disconnected opener')
        if not journal_handler_returns or journal_handler_returns[-1] != 'break':
            raise AssertionError('ablated J did not preserve on_key event consumption')
        connection_evidence['actual_j_refused_while_connection_ablated'] = True
        connection_evidence['context_allowed_after_refusal'] = journal_context_allowed()
        connection_evidence['viewport_unchanged_after_refusal'] = (
            before['viewport_offset'] == after['viewport_offset'])
        click_hud_journal()
        later(journal_opened_during_connection_ablation)

    def journal_opened_during_connection_ablation():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('HUD mouse action did not open earned Journal during ablation')
        if key_connection['restored']:
            raise AssertionError('mouse control ran after J connection was restored')
        connection_evidence['mouse_hud_opened_while_connection_ablated'] = True
        connection_evidence['journal_during_ablation'] = journal_capture(
            'journal-opened-by-hud-during-key-connection-ablation')
        connection_evidence['mouse_hud_click_count'] = sum(
            1 for row in input_events if row['kind'] == 'mouse_hud_click')
        click_widget(live_button('Close journal'),
                     'close-journal-during-key-connection-ablation')
        later(restore_journal_key_connection)

    def restore_journal_key_connection():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal must close before restoring J connection')
        restore_key_connection()
        if not connection_evidence.get('restored_to_original_callback'):
            raise AssertionError('original on_key callback was not restored')
        if connection_evidence.get('restored_callback_object_id') != id(
                key_connection['handler']):
            raise AssertionError('restored callback object differs from original')
        install_key_event_observer(key_connection['handler'])
        install_journal_open_observer(key_connection['handler'])
        connection_evidence['release_repress_after_restoration'] = True
        send_j('j-after-key-connection-restoration')
        later(journal_opened_before_preview)

    def journal_opened_before_preview():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('restored J positive control did not open earned Journal')
        inventory_context_evidence['actual_j_opened_before_preview'] = True
        inventory_context_evidence['context_allowed_before_preview'] = (
            journal_context_allowed())
        if inventory_context_evidence['context_allowed_before_preview'] is not True:
            raise AssertionError('Journal context is not admitted after J restoration')
        inventory_context_evidence['journal_before_preview'] = journal_capture(
            'journal-earned-opened-after-key-connection-restoration')
        window = state['quest_window']
        body = state['quest_body']
        close_button = live_button('Close journal')
        secondary_focus_widgets.update({
            'window': window, 'body': body, 'close_button': close_button})
        secondary_focus_evidence.update({
            'context_allowed_before': journal_context_allowed(),
            'window_hwnd': top_hwnd(window),
            'window_widget_id': int(window.winfo_id()),
            'body_widget_id': int(body.winfo_id()),
            'close_button_widget_id': int(close_button.winfo_id()),
            'open_calls_before': len(journal_open_calls),
            'before': snapshot('journal-secondary-focus-before-j'),
            'journal_before': journal_capture('journal-secondary-focus-before-j'),
        })
        send_j_to_secondary('journal-secondary-focus-j-refused', window,
                            close_button)
        later(journal_secondary_focus_refused)

    def journal_secondary_focus_refused():
        window = secondary_focus_widgets['window']
        body = secondary_focus_widgets['body']
        before = secondary_focus_evidence['before']
        after = snapshot('journal-secondary-focus-after-j')
        journal_after = journal_capture('journal-secondary-focus-after-j')
        assert_fields_unchanged(before, after, stable_session_fields,
                                'secondary Journal focus J refusal')
        if not journal_visible() or state.get('quest_window') is not window:
            raise AssertionError('secondary-focus J changed Journal window identity')
        if state.get('quest_body') is not body or journal_text() != expected_text:
            raise AssertionError('secondary-focus J changed earned Journal content')
        if before['viewport_offset'] != after['viewport_offset']:
            raise AssertionError('secondary-focus J changed viewport offset')
        secondary_focus_evidence['viewport_unchanged'] = True
        if len(journal_open_calls) != secondary_focus_evidence['open_calls_before']:
            raise AssertionError('secondary-focus J invoked the Journal opener')
        if journal_context_allowed() is not True:
            raise AssertionError('secondary-focus J was not refused by focus guard')
        rows = [row for row in key_event_observations
                if row['action'] == 'journal-secondary-focus-j-refused']
        if len(rows) != 1:
            raise AssertionError('secondary J event did not reach on_key observer: %r' % rows)
        observed = rows[0]
        if (observed['focus_toplevel'] != 'secondary-journal'
                or observed['toplevel_hwnd'] != secondary_focus_evidence['window_hwnd']
                or observed['widget_class'] not in ('Button', 'TButton')
                or observed['result'] != 'break' or not observed['journal_visible']):
            raise AssertionError('secondary J focus evidence is incomplete: %r' % observed)
        secondary_focus_evidence.update({
            'actual_j_refused_from_secondary_focus': True,
            'context_allowed_during_refusal': True,
            'journal_after': journal_after,
            'handler_event': observed,
            'open_calls_after_refusal': len(journal_open_calls),
        })
        send_j('j-after-secondary-focus-primary-recovery')
        later(journal_secondary_primary_recovery)

    def journal_secondary_primary_recovery():
        window = secondary_focus_widgets['window']
        body = secondary_focus_widgets['body']
        if not journal_visible() or state.get('quest_window') is not window:
            raise AssertionError('primary J recovery did not reuse Journal window')
        if state.get('quest_body') is not body or journal_text() != expected_text:
            raise AssertionError('primary J recovery changed Journal content')
        if len(journal_open_calls) != secondary_focus_evidence['open_calls_before'] + 1:
            raise AssertionError('primary J recovery did not invoke opener exactly once')
        rows = [row for row in key_event_observations
                if row['action'] == 'j-after-secondary-focus-primary-recovery']
        if len(rows) != 1 or rows[0]['focus_toplevel'] != 'primary-root'                 or rows[0]['result'] != 'break' or not rows[0]['journal_visible']:
            raise AssertionError('primary J recovery event is not verified: %r' % rows)
        secondary_focus_evidence.update({
            'primary_j_recovery_reused_same_window': True,
            'same_window_widget_id': int(window.winfo_id()),
            'same_body_widget_id': int(body.winfo_id()),
            'journal_after_primary_recovery': journal_capture(
                'journal-secondary-focus-primary-recovery'),
            'primary_recovery_handler_event': rows[0],
            'open_calls_after_primary_recovery': len(journal_open_calls),
        })
        restore_journal_open_observer()
        secondary_focus_evidence['journal_opener_observer_restored'] =             journal_open_observer['restored']
        click_widget(live_button('Close journal'),
                     'close-journal-after-secondary-focus-recovery')
        later(begin_inventory_context_arm)

    def begin_inventory_context_arm():
        if journal_visible() or state.get('quest_body') is not None:
            raise AssertionError('Journal must be closed before context arm')
        if state.get('inventory_visible') is not False:
            raise AssertionError('inventory preview must start hidden')
        inventory_context_evidence['context_allowed_before_preview'] = (
            journal_context_allowed())
        if inventory_context_evidence['context_allowed_before_preview'] is not True:
            raise AssertionError('Journal context must admit before preview')
        inventory_context_evidence['settled_before_preview'] = snapshot(
            'before-inventory-preview-context-arm')
        inventory_context_evidence['preview_control'] = {
            'input': 'V', 'virtual_key': 0x56,
            'producer': 'input_play.on_key -> toggle_inventory',
        }
        send_v('open-inventory-preview-live-context')
        later(inventory_preview_opened)

    def inventory_preview_opened():
        if state.get('inventory_visible') is not True:
            raise AssertionError('ordinary preview control did not set live visibility')
        if state.get('inventory_panel') is None:
            raise AssertionError('ordinary preview control did not load its panel')
        inventory_context_evidence['context_allowed_during_preview'] = (
            journal_context_allowed())
        if inventory_context_evidence['context_allowed_during_preview'] is not False:
            raise AssertionError('live inventory preview must refuse Journal context')
        inventory_context_evidence['preview_panel_loaded'] = True
        snapshot('inventory-preview-live-context-before-j')
        send_j('inventory-preview-context-j-refused')
        later(inventory_preview_j_refused)

    def inventory_preview_j_refused():
        if journal_visible() or state.get('quest_window') is not None:
            raise AssertionError('actual J opened Journal while preview was visible')
        if state.get('inventory_visible') is not True:
            raise AssertionError('preview context disappeared during actual J')
        refused = snapshot('inventory-preview-live-context-after-j-refused')
        inventory_context_evidence['settled_after_refusal'] = refused
        baseline = inventory_context_evidence['settled_before_preview']
        stable_fields = ('dialogue_index', 'dialogue_page_kind', 'script_state',
                         'owner', 'owner_ref1019_count', 'owner_money',
                         'quest_pending', 'quest_roots', 'diary_roots',
                         'delivery_generation', 'delivery_active',
                         'presentation_closed', 'viewport_offset')
        assert_fields_unchanged(baseline, refused, stable_fields,
                                'inventory-preview J refusal')
        if refused['journal_visible'] or not refused['inventory_visible']:
            raise AssertionError('actual J did not leave live preview context intact')
        inventory_context_evidence['actual_j_refused_while_preview_visible'] = True
        inventory_context_evidence['actual_j_context_after_refusal'] = (
            journal_context_allowed())
        send_v('close-inventory-preview-live-context')
        later(inventory_preview_closed)

    def inventory_preview_closed():
        if state.get('inventory_visible') is not False:
            raise AssertionError('ordinary preview control did not restore hidden state')
        inventory_context_evidence['context_allowed_after_preview'] = (
            journal_context_allowed())
        if inventory_context_evidence['context_allowed_after_preview'] is not True:
            raise AssertionError('Journal context did not recover after preview close')
        snapshot('inventory-preview-hidden-context-restored')
        send_j('j-after-inventory-preview-context-restore')
        later(journal_opened_after_preview)

    def journal_opened_after_preview():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('actual J failed after same-session preview restoration')
        inventory_context_evidence['same_session_actual_j_reopened_after_preview'] = True
        inventory_context_evidence['journal_after_preview_restore'] = (
            journal_capture('journal-earned-opened-after-inventory-preview-restoration'))
        click_widget(live_button('Close journal'),
                     'close-journal-after-inventory-preview-restoration')
        later(start_hud_journal_action)

    def start_hud_journal_action():
        if journal_visible() or state.get('quest_window') is not None:
            raise AssertionError('HUD control must start with Journal closed')
        hud_evidence['context_allowed_before'] = journal_context_allowed()
        if hud_evidence['context_allowed_before'] is not True:
            raise AssertionError('HUD Journal context is not admitted')
        hud_evidence['before'] = snapshot('before-hud-journal-action')
        hud_evidence['mouse_action_count_before'] = sum(
            1 for row in input_events if row['kind'] == 'mouse_hud_click')
        click_hud_journal()
        later(hud_journal_opened)

    def hud_journal_opened():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('actual HUD mouse action failed after context recovery')
        hud_evidence['after'] = snapshot('hud-journal-opened')
        hud_evidence['journal'] = journal_capture('journal-opened-by-hud-after-context-recovery')
        hud_fields = tuple(field for field in stable_session_fields
                           if field not in ('journal_text', 'journal_visible'))
        assert_fields_unchanged(hud_evidence['before'], hud_evidence['after'],
                                hud_fields, 'HUD Journal action')
        if (hud_evidence['before']['viewport_offset']
                != hud_evidence['after']['viewport_offset']):
            raise AssertionError('HUD Journal action changed viewport offset')
        hud_evidence['viewport_unchanged'] = True
        hud_evidence['mouse_action_count'] = (
            sum(1 for row in input_events if row['kind'] == 'mouse_hud_click')
            - hud_evidence['mouse_action_count_before'])
        if hud_evidence['mouse_action_count'] != 1:
            raise AssertionError('expected one actual HUD Journal mouse action')
        click_widget(live_button('Close journal'),
                     'close-journal-after-hud-context-recovery')
        later(start_pan_action)

    def start_pan_action():
        if journal_visible() or state.get('quest_window') is not None:
            raise AssertionError('pan control must start with Journal closed')
        if input_play.PAN_KEYMAP.get('l') != (1, 0):
            raise AssertionError('expected right-pan control L is unavailable')
        pan_evidence['before'] = snapshot('before-ordinary-right-pan')
        pan_evidence['step'] = input_play.VIEWPORT_STEP
        send_key('ordinary-right-pan-after-hud-journal', 0x4C)
        later(pan_action_completed)

    def pan_action_completed():
        pan_evidence['after'] = snapshot('after-ordinary-right-pan')
        before = pan_evidence['before']
        after = pan_evidence['after']
        assert_fields_unchanged(before, after, stable_session_fields,
                                'ordinary right pan')
        if before['viewport_offset'] == after['viewport_offset']:
            raise AssertionError('ordinary L pan did not move viewport')
        pan_evidence['direction'] = 'right'
        pan_evidence['viewport_changed'] = True
        pan_evidence['game_clock_before'] = before['game_clock_public_words']
        pan_evidence['game_clock_after'] = after['game_clock_public_words']
        pan_evidence['game_clock_last_tick_before'] = before['game_clock_last_tick']
        pan_evidence['game_clock_last_tick_after'] = after['game_clock_last_tick']
        pan_evidence['game_clock_advanced_observed'] = (
            before['game_clock_public_words'] != after['game_clock_public_words']
            or before['game_clock_last_tick'] != after['game_clock_last_tick'])
        later(start_retained_repeat)

    def start_retained_repeat():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal should be closed before repeat dialogue')
        button = live_button('Open admitted retained-state Kotar repeat')
        click_widget(button, 'open-admitted-retained-repeat')
        later(retained_repeat_page)
    def retained_repeat_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x3203, 0x321A], page
        assert page['lines'] == ['Не задерживайся здесь. ', 'Да, учитель...'], page
        assert state['dialogue_admission'] == 'retained_repeat', state
        assert not page['state_writes'] and not page['item_commands'], page
        assert not page['deferred_commands'] and not page['close_requested'], page
        owner = state['current_person_owner'].current_owner
        assert owner.count_reference(1019) == 1 and owner.money == 1000, owner
        assert state['current_quests'].notification_count == 0
        snapshot('retained-repeat-page')
        restore_journal_open_observer()
        restore_key_event_observer()
        if not key_event_observer['restored']:
            raise AssertionError('event observer was not restored before visible Quit')
        click_widget(live_button('Quit viewer'), 'visible-quit')

    def await_closed():
        quests = state.get('current_quests')
        if quests is None:
            raise AssertionError('calculated Kotar quest session disappeared')
        if quests.notification_count:
            root.after(200, lambda: guarded(await_closed))
            return
        event = snapshot('closed-after-settlement')
        assert event['presentation_closed'] is True, event
        assert event['dialogue_index'] is None, event
        assert event['script_state']['L1_Svetlograd_s1_MainQuest'] == 1.0, event
        assert event['script_state']['L1_Svetlograd_n1_GetWeapon'] == 0.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0 and event['quest_roots'], event
        diary = state['current_diary']
        matches = [row for row in diary.roots if row.key == 482]
        assert len(matches) == 1, diary
        row = matches[0]
        assert row.date_words == (1124, 5, 11), row
        assert row.children == (483,), row
        assert quests.pending == (), quests
        capture_current_key_handler()

    def terminal_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x3B2F, 0x3583], page
        assert page['calculated_only_selectable_keys'] == [0x3583], page
        snapshot('calculated-farewell-prompt')
        choose(0x3583, await_closed)

    def branch_page_52():
        page = state['dialogue_page']
        assert page['keys'] == [0x52, 0x31B7, 0x3AAD], page
        assert page['display_keys'] == [0x52, 0x31B7, 0x3AAD], page
        assert page['selectable_keys'] == [0x31B7, 0x3AAD], page
        assert page['calculated_only_early_farewell_context'] == 0x52, page
        snapshot('phrase-0052-port-choice')
        choose(0x3AAD, terminal_page)

    def branch_page_31b3():
        page = state['dialogue_page']
        assert page['keys'] == [0x31B3, 0x31B4, 0x3AAD], page
        assert page['display_keys'] == [0x31B3, 0x31B4, 0x3AAD], page
        assert page['selectable_keys'] == [0x31B4, 0x3AAD], page
        assert page['calculated_only_early_farewell_context'] == 0x31B3, page
        snapshot('phrase-31b3-port-choice')
        choose(0x31B4, branch_page_52)

    def second_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x31A7, 0x3AAD, 0x31AD], page
        snapshot('phrase-31a7')
        choose(0x31AD, branch_page_31b3)

    def initial_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x40A2, 0x3551], page
        active_dialogue_evidence['before'] = snapshot('initial-page')
        active_dialogue_evidence['page_identity_before'] = id(state['dialogue_page'])
        active_dialogue_evidence['context_allowed_before'] = journal_context_allowed()
        if active_dialogue_evidence['context_allowed_before'] is not False:
            raise AssertionError('active-dialogue Journal context should be refused')
        send_j('active-dialogue-j-refused')
        later(active_dialogue_j_refused)

    def active_dialogue_j_refused():
        after = snapshot('active-dialogue-j-refused')
        before = active_dialogue_evidence['before']
        assert_fields_unchanged(before, after,
                                stable_session_fields + ('viewport_offset',),
                                'active-dialogue J refusal')
        if id(state.get('dialogue_page')) != active_dialogue_evidence['page_identity_before']:
            raise AssertionError('active-dialogue J replaced the dialogue page')
        if journal_visible() or state.get('quest_window') is not None:
            raise AssertionError('active-dialogue J opened the Journal')
        if journal_context_allowed() is not False:
            raise AssertionError('active-dialogue refusal did not retain live guard')
        rows = [row for row in key_event_observations
                if row['action'] == 'active-dialogue-j-refused']
        if len(rows) != 1 or rows[0]['result'] != 'break' \
                or rows[0]['focus_toplevel'] != 'primary-root' \
                or rows[0]['journal_visible']:
            raise AssertionError('active-dialogue J event was not observed/refused: %r' % rows)
        active_dialogue_evidence.update({
            'after': after, 'actual_j_refused': True,
            'context_allowed_after': False, 'handler_event': rows[0],
            'dialogue_page_identity_preserved': True,
            'viewport_unchanged': before['viewport_offset'] == after['viewport_offset'],
        })
        choose(0x3551, second_page)

    def begin_dialogue():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal must be closed before dialogue')
        click_widget(live_button('Start admitted Kotar'), 'start-admitted-kotar')
        later(initial_page)

    def begin():
        begin_dialogue()

    def timeout():
        raise RuntimeError('Iteration1197 joined Journal matrix timed out')

    original_key_candidates = [
        func for widget, func, _add in captured_key_bindings
        if widget is root and getattr(func, '__name__', '') == 'on_key']
    if len(original_key_candidates) != 1:
        raise AssertionError('expected one original root on_key callback before route')
    original_binding_script = str(root.tk.call('bind', 'all', '<Key>'))
    key_event_observer['original_binding_script_sha256'] = hashlib.sha256(
        original_binding_script.encode('utf-8')).hexdigest()
    install_key_event_observer(original_key_candidates[0])
    root.after(800, lambda: guarded(begin))
    root.after(60000, lambda: guarded(timeout))
    mainloop_returned = False
    try:
        old_mainloop(root, *args, **kwargs)
        mainloop_returned = True
    finally:
        try:
            restore_key_connection()
        except Exception as error:
            errors.append('key connection restore: %r' % (error,))
        try:
            restore_journal_open_observer()
        except Exception as error:
            errors.append('Journal opener observer restore: %r' % (error,))
        try:
            restore_key_event_observer()
        except Exception as error:
            errors.append('key event observer restore: %r' % (error,))
        try:
            mouse_event_up = 0x0004
            user32.mouse_event(mouse_event_up, 0, 0, 0, 0)
            user32.SetCursorPos(cursor_before[0], cursor_before[1])
        except Exception as error:
            errors.append('cursor cleanup: %r' % (error,))
        try:
            if foreground_before and user32.GetForegroundWindow():
                user32.SetForegroundWindow(foreground_before)
        except Exception as error:
            errors.append('foreground cleanup: %r' % (error,))

    cursor_after = cursor_position()
    foreground_after = int(user32.GetForegroundWindow() or 0)
    try:
        root_exists = bool(root.winfo_exists())
    except tkinter.TclError:
        root_exists = False
    result = {
        'route': active_route,
        'requested_scale': active_scale,
        'events': events,
        'journal_events': journal_events,
        'journal_ablation_calls': journal_ablation_calls,
        'journal_handler_returns': journal_handler_returns,
        'keyboard_connection_ablation': connection_evidence,
        'inventory_context_refusal': inventory_context_evidence,
        'active_dialogue_j_refusal': active_dialogue_evidence,
        'secondary_focus_j_refusal': secondary_focus_evidence,
        'hud_journal_action': hud_evidence,
        'ordinary_pan': pan_evidence,
        'key_event_observations': key_event_observations,
        'journal_open_calls': journal_open_calls,
        'key_event_observer': {
            'original_handler_id': (None if key_event_observer['original'] is None
                                    else id(key_event_observer['original'])),
            'wrapper_handler_id': (None if key_event_observer['wrapper'] is None
                                   else id(key_event_observer['wrapper'])),
            'restored_before_exit': key_event_observer['restored'],
            'original_binding_script_sha256':
                key_event_observer['original_binding_script_sha256'],
        },
        'journal_open_observer': {
            'original_id': journal_open_observer['original_id'],
            'wrapper_id': journal_open_observer['wrapper_id'],
            'restored': journal_open_observer['restored'],
        },
        'choices': button_events,
        'input_events': input_events,
        'errors': errors,
        'clean_exit': not errors,
        'mainloop_returned': mainloop_returned,
        'foreground_at_mainloop': foreground_at_mainloop,
        'root_destroyed_after_return': not root_exists,
        'cursor_before': cursor_before,
        'cursor_after': cursor_after,
        'cursor_restored': cursor_after == cursor_before,
        'foreground_before': foreground_before,
        'foreground_after': foreground_after,
        'foreground_restored': (not foreground_before
                                or foreground_after == foreground_before),
    }
    route_evidence[active_route] = result
    result['started_utc'] = session_started_utc
    result['ended_utc'] = datetime.now(timezone.utc).isoformat()
    session_path = OUT / (active_route + '-manifest.json')
    session_path.write_text(json.dumps({
        'schema': 1, 'iteration': 1197, 'cycle': 'RE-C052 r3/G6',
        'route': active_route, 'session': result},
        ensure_ascii=False, indent=2), encoding='utf-8')



import ctypes
from datetime import datetime, timezone
from pak_reader import Pak
from scene_render import _appearance_paks
from sdb_text import walk_sdb


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


reference986_path = ROOT / 'evidence' / 'product-iteration-986.json'
reference926_path = ROOT / 'evidence' / 'product-iteration-926.json'
reference986 = json.loads(reference986_path.read_text(encoding='utf-8'))
reference926 = json.loads(reference926_path.read_text(encoding='utf-8'))
native_rows = [row for row in
               reference986['native_transitions']['route_inputs']
               if row.get('label') == 'native Journal open']
assert len(native_rows) == 1, native_rows
native_page = native_rows[0]['visible_page']
assert native_page == {
    'date': '11.05.1124',
    'title': 'Дорога в Марвию',
    'description': ('Шурба-Хал живет в Марвии. Чтобы попасть в Марвию, '
                    'необходимо узнать, где находятся ворота, которые '
                    'туда ведут.'),
}, native_page
scripts, _persons = _appearance_paks()
script_bytes = scripts.read(input_play._KOTAR_CSCRIPT_RESOURCE)
data = Path(input_play.pak_data_dir())
sdb = Pak(str(data / 'sdb.pak'))
technical_bytes = sdb.read(r'sdb\diary\single_quest_tech.sdb')
localized_bytes = sdb.read(r'sdb\diary\single_quest_lit.sdb')
refs = {text.rstrip('\0'): key for key, text in walk_sdb(technical_bytes)}
texts = {key: text.rstrip('\0') for key, text in walk_sdb(localized_bytes)}
assert refs.get('road') == 482 and refs.get('road_1') == 483, refs
assert texts.get(482) == native_page['title'], texts.get(482)
assert texts.get(483, '').rstrip() == native_page['description'], texts.get(483)
assert '1124/5/11' in reference926['verification'][
    'independent_gameplay_oracle'], reference926['verification']
assert any('11.05.1124' in item for item in
           reference926['new_executable_behavior']), reference926
native_visible_text = '%s %s\n%s' % (
    native_page['date'], native_page['title'], native_page['description'])
expected_text = '%s %s\n%s' % (
    native_page['date'], native_page['title'], texts[483])
run_started_utc = datetime.now(timezone.utc).isoformat()

run_guard = OUT / 'viewer-run-started.json'
if run_guard.exists():
    raise RuntimeError('refusing rerun; preserve the existing route artifacts')
run_guard.write_text(json.dumps({
    'iteration': 1197, 'cycle': 'RE-C052 r3/G6',
    'started_utc': run_started_utc,
    'harness': Path(__file__).resolve().relative_to(ROOT).as_posix(),
}, ensure_ascii=False, indent=2), encoding='utf-8')

restore_user32 = ctypes.WinDLL('user32', use_last_error=True)
restore_user32.GetForegroundWindow.restype = ctypes.c_void_p
foreground_return_hwnd = 0
tkinter.Button.__init__ = capture_button
tkinter.Tk.mainloop = mainloop
tkinter.Misc.bind_all = capture_bind_all
try:
    for active_scale in (1, 2):
        active_route = 'joined-journal-scale%d' % active_scale
        foreground_return_hwnd = int(restore_user32.GetForegroundWindow() or 0)
        input_play.main([
            '--play', 'l1_3', '--scale', str(active_scale),
            '--output', str(OUT / (active_route + '-render'))])
        current = route_evidence[active_route]
        if (not current['clean_exit'] or not current['mainloop_returned']
                or not current['root_destroyed_after_return']
                or not current['cursor_restored']
                or not current['foreground_restored']):
            raise AssertionError('Tk route did not satisfy cleanup: %r' % current)
finally:
    tkinter.Button.__init__ = old_button_init
    tkinter.Tk.mainloop = old_mainloop
    tkinter.Misc.bind_all = old_bind_all

for route, run in route_evidence.items():
    assert run['clean_exit'] and run['mainloop_returned'], (route, run)
    assert run['root_destroyed_after_return'], (route, run)
    assert run['cursor_restored'] and run['foreground_restored'], (route, run)
    assert run['key_event_observer']['restored_before_exit'] is True, (route, run)
    assert run['journal_open_observer']['restored'] is True, (route, run)
    assert run['requested_scale'] in (1, 2), (route, run)
    first = next(event for event in run['events']
                 if event['name'] == 'initial-page')
    realized = first['display_size']
    assert realized == (1024 // run['requested_scale'],
                        768 // run['requested_scale']), (route, realized)
    run['realized_canvas_size'] = realized
    run['realized_scale'] = 1024 // realized[0]
    active_dialogue = run['active_dialogue_j_refusal']
    assert active_dialogue['actual_j_refused'] is True, (route, active_dialogue)
    assert active_dialogue['context_allowed_before'] is False, (route, active_dialogue)
    assert active_dialogue['context_allowed_after'] is False, (route, active_dialogue)
    assert active_dialogue['dialogue_page_identity_preserved'] is True, (route, active_dialogue)
    assert active_dialogue['viewport_unchanged'] is True, (route, active_dialogue)
    connection = run['keyboard_connection_ablation']
    assert connection['context_allowed_before_ablation'] is True, (route, connection)
    assert connection['actual_j_refused_while_connection_ablated'] is True, (route, connection)
    assert connection['context_allowed_after_refusal'] is True, (route, connection)
    assert connection['mouse_hud_opened_while_connection_ablated'] is True, (route, connection)
    assert connection['mouse_hud_click_count'] == 1, (route, connection)
    assert connection['journal_during_ablation']['text'] == expected_text, (route, connection)
    assert connection['viewport_unchanged_after_refusal'] is True, (route, connection)
    assert connection['restored_to_original_callback'] is True, (route, connection)
    assert connection['restored_callback_object_id'] == connection['original_callback_object_id'], (route, connection)
    assert connection['release_repress_after_restoration'] is True, (route, connection)
    secondary = run['secondary_focus_j_refusal']
    assert secondary['actual_j_refused_from_secondary_focus'] is True, (route, secondary)
    assert secondary['primary_j_recovery_reused_same_window'] is True, (route, secondary)
    assert secondary['viewport_unchanged'] is True, (route, secondary)
    assert secondary['open_calls_after_refusal'] == secondary['open_calls_before'], (route, secondary)
    assert secondary['open_calls_after_primary_recovery'] == secondary['open_calls_before'] + 1, (route, secondary)
    assert run['hud_journal_action']['mouse_action_count'] == 1, (route, run['hud_journal_action'])
    assert run['hud_journal_action']['viewport_unchanged'] is True, (route, run['hud_journal_action'])
    assert run['ordinary_pan']['viewport_changed'] is True, (route, run['ordinary_pan'])
    assert run['ordinary_pan']['direction'] == 'right', (route, run['ordinary_pan'])
    context = run['inventory_context_refusal']
    context_key_events = [row for row in run['key_event_observations']
                          if row['action'] in (
                              'inventory-preview-context-j-refused',
                              'j-after-inventory-preview-context-restore')]
    assert len(context_key_events) == 2, (route, context_key_events)
    assert context_key_events[0]['result'] == 'break' and not context_key_events[0]['journal_visible'], (route, context_key_events)
    assert context_key_events[1]['result'] == 'break' and context_key_events[1]['journal_visible'], (route, context_key_events)
    assert all(row['focus_toplevel'] == 'primary-root' for row in context_key_events), (route, context_key_events)
    assert context['actual_j_opened_before_preview'] is True, (route, context)
    assert context['preview_control'] == {
        'input': 'V', 'virtual_key': 0x56,
        'producer': 'input_play.on_key -> toggle_inventory'}, (route, context)
    assert context['journal_before_preview']['text'] == expected_text, (route, context)
    assert context['original_on_key_handler']['dispatcher_replaced'] is False, (route, context)
    assert context['context_allowed_before_preview'] is True, (route, context)
    assert context['context_allowed_during_preview'] is False, (route, context)
    assert context['actual_j_refused_while_preview_visible'] is True, (route, context)
    assert context['context_allowed_after_preview'] is True, (route, context)
    assert context['same_session_actual_j_reopened_after_preview'] is True, (route, context)
    assert context['journal_after_preview_restore']['text'] == expected_text, (route, context)
    assert [event['name'] for event in run['events'] if event['name'].startswith('inventory-preview-')] == [
        'inventory-preview-live-context-before-j',
        'inventory-preview-live-context-after-j-refused',
        'inventory-preview-hidden-context-restored'], (route, run['events'])
    settled = [event for event in run['events']
               if event['name'] == 'closed-after-settlement']
    assert len(settled) == 1, (route, run['events'])
    roots = settled[0]['diary_roots']
    assert len(roots) == 1 and roots[0]['key'] == 482, roots
    assert roots[0]['date_words'] == (1124, 5, 11), roots[0]
    assert roots[0]['children'] == (483,), roots[0]
    assert settled[0]['quest_pending'] == 0, settled[0]
    assert [choice['choice'] for choice in run['choices']] == [
        '0x3551', '0x31ad', '0x31b4', '0x3aad', '0x3583'], run
    key_events = [(event['action'], event['vk'], event['down_up_count'])
                  for event in run['input_events']
                  if event['kind'] == 'keyboard_sendinput']
    assert key_events == [
        ('active-dialogue-j-refused', 0x4A, 2),
        ('journal-key-connection-ablation', 0x4A, 2),
        ('j-after-key-connection-restoration', 0x4A, 2),
        ('journal-secondary-focus-j-refused', 0x4A, 2),
        ('j-after-secondary-focus-primary-recovery', 0x4A, 2),
        ('open-inventory-preview-live-context', 0x56, 2),
        ('inventory-preview-context-j-refused', 0x4A, 2),
        ('close-inventory-preview-live-context', 0x56, 2),
        ('j-after-inventory-preview-context-restore', 0x4A, 2),
        ('ordinary-right-pan-after-hud-journal', 0x4C, 2)], run
    mouse_actions = [event['action'] for event in run['input_events']
                     if event['kind'] == 'mouse_hud_click']
    assert mouse_actions == ['open-journal', 'open-journal'], run
    assert [row['action'] for row in run['journal_open_calls']] == [
        'j-after-key-connection-restoration',
        'j-after-secondary-focus-primary-recovery'], run['journal_open_calls']
    assert run['keyboard_connection_ablation']['only_open_quest_journal_closure_replaced'] is True, run
    assert run['keyboard_connection_ablation']['reused_exact_on_key_code_object'] is True, run
    assert run['secondary_focus_j_refusal']['journal_opener_observer_restored'] is True, run

oracle = {
    'native_reference': native_page,
    'native_reference_path': reference986_path.relative_to(ROOT).as_posix(),
    'native_reference_sha256': sha256(reference986_path),
    'date_reference_path': reference926_path.relative_to(ROOT).as_posix(),
    'date_reference_sha256': sha256(reference926_path),
    'date_contract_excerpt': reference926['verification'][
        'independent_gameplay_oracle'],
    'pak_member_sha256': {
        'kotar_cscript': hashlib.sha256(script_bytes).hexdigest(),
        'diary_technical_sdb': hashlib.sha256(technical_bytes).hexdigest(),
        'diary_localized_sdb': hashlib.sha256(localized_bytes).hexdigest(),
    },
    'sdb_records': {'road': {'key': refs['road'], 'text': texts[482]},
                    'road_1': {'key': refs['road_1'], 'text': texts[483]}},
}
manifest = {
    'schema': 1,
    'iteration': 1197,
    'cycle': 'RE-C052 r3/G6',
    'scene': 'l1_3',
    'mode': 'PORT_ONLY_REAL_TK_EARNED_DIARY_CONSUMER',
    'attempt': 1,
    'started_utc': run_started_utc,
    'ended_utc': datetime.now(timezone.utc).isoformat(),
    'status': 'pass',
    'errors': [],
    'scope': ('PORT_ONLY real-Tk joined Journal consumer at fitted scales 1/2; '
              'earned dated diary, actual active-dialogue and secondary-focus J '
              'refusals, temporary keyboard-connection ablation with working HUD '
              'mouse action, original callback restoration, preview-context refusal '
              'and recovery, ordinary HUD action, viewport-only pan, retained '
              'dialogue continuation and visible Quit; no native world execution.'),
    'runs': route_evidence,
    'historical_failures': [{
        'attempt': 1,
        'route': 'attempt1-journal-context-producer-scale1',
        'status': 'failed',
        'manifest': 'runs/iteration1196-c052-journal-context/attempt1-journal-context-producer-scale1-manifest.json',
        'failure': ('Prerequisite mouse HUD Journal action did not open the '
                    'Journal after the connection-ablation input. The inventory '
                    'context arm was not reached. Cleanup passed: mainloop '
                    'returned, root was destroyed, cursor and foreground '
                    'were restored.'),
    }, {
        'attempt': 2,
        'route': 'attempt2-journal-context-producer-scale1',
        'status': 'failed',
        'manifest': 'runs/iteration1196-c052-journal-context/attempt2-journal-context-producer-scale1-manifest.json',
        'failure': ('The ordinary preview Button was Tk-viewable but lay below '
                    'the captured screen (click target y=1152 on a 1009px-high '
                    'desktop), so its click did not set inventory_visible. The '
                    'route stopped before actual J refusal. Root destruction '
                    'and cursor restoration passed; foreground restoration '
                    'failed after an unrelated notification took focus.'),
    }],
    'expected_visible_entry': expected_text,
    'native_visible_entry': native_visible_text,
    'independent_oracle': oracle,
    'source_hashes': {
        name: sha256(ROOT / name) for name in (
            'replay/input_play.py', 'replay/quest_registration.py',
            'replay/game_clock.py', 'replay/cs_dialogue.py',
            'replay/dialogue_entry.py', 'replay/ui_panel.py')},
    'harness_sha256': sha256(Path(__file__)),
    'prior_milestones': [
        {'iteration': 1194,
         'manifest': 'runs/iteration1194-c052-composed-journal/manifest.json',
         'manifest_sha256': sha256(ROOT / 'runs' / 'iteration1194-c052-composed-journal' / 'manifest.json'),
         'harness': 'runs/iteration1194-c052-composed-journal/viewer_verify.py',
         'harness_sha256': sha256(ROOT / 'runs' / 'iteration1194-c052-composed-journal' / 'viewer_verify.py')},
        {'iteration': 1195,
         'manifest': 'runs/iteration1195-c052-journal-connection/manifest.json',
         'manifest_sha256': sha256(ROOT / 'runs' / 'iteration1195-c052-journal-connection' / 'manifest.json'),
         'harness': 'runs/iteration1195-c052-journal-connection/viewer_verify.py',
         'harness_sha256': sha256(ROOT / 'runs' / 'iteration1195-c052-journal-connection' / 'viewer_verify.py')},
        {'iteration': 1196,
         'manifest': 'runs/iteration1196-c052-journal-context/attempt3-manifest.json',
         'manifest_sha256': sha256(ROOT / 'runs' / 'iteration1196-c052-journal-context' / 'attempt3-manifest.json'),
         'harness': 'runs/iteration1196-c052-journal-context/attempt3_viewer_verify.py',
         'harness_sha256': sha256(BASE)},
    ],
    'base_harness': 'runs/iteration1196-c052-journal-context/attempt3_viewer_verify.py',
    'base_harness_sha256': sha256(BASE),
    'production_pins_match_iterations_1194_1195': True,
    'attempt1_manifest': 'runs/iteration1196-c052-journal-context/attempt1-journal-context-producer-scale1-manifest.json',
    'attempt2_manifest': 'runs/iteration1196-c052-journal-context/attempt2-journal-context-producer-scale1-manifest.json',
    'underlying_base_harness': 'runs/iteration974-kotar-early-farewell-ui.py',
    'underlying_base_harness_sha256': sha256(ROOT / 'runs' /
                                              'iteration974-kotar-early-farewell-ui.py'),
    'builder_sha256': sha256(OUT / 'build_harness.py'),
    'assertions': {
        'ordinary_supported_dialogue_choices': True,
        'live_queue_drained': True,
        'earned_root_key_and_date': True,
        'stage_key': 483,
        'visible_text_matches_native_capture_and_sdb': True,
        'actual_j_reopened_same_session': True,
        'actual_inventory_preview_produced_live_context': True,
        'actual_j_refused_during_preview': True,
        'same_session_context_restore_and_j_reopen': True,
        'active_dialogue_j_refusal_and_nonmutation': True,
        'secondary_focus_j_refusal_and_primary_reuse': True,
        'key_connection_ablation_mouse_independence_and_restore': True,
        'actual_hud_journal_action': True,
        'ordinary_right_pan_changes_only_viewport': True,
        'game_clock_samples_separate_from_mutation_checks': True,
        'both_scales': True,
        'native_game_or_dxwnd_launched': False,
    },
}
manifest_path = OUT / 'manifest.json'
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                          encoding='utf-8')
print(json.dumps({'manifest': manifest_path.relative_to(ROOT).as_posix(),
                  'status': manifest['status'],
                  'routes': {key: {
                      'choices': value['choices'],
                      'journal_events': value['journal_events'],
                      'keyboard_connection_ablation': value['keyboard_connection_ablation'],
                      'inventory_context_refusal': value['inventory_context_refusal'],
                      'journal_ablation_calls': value['journal_ablation_calls'],
                      'journal_handler_returns': value['journal_handler_returns'],
                      'input_events': value['input_events'],
                      'errors': value['errors'],
                      'cursor_restored': value['cursor_restored'],
                      'foreground_restored': value['foreground_restored'],
                      'realized_canvas_size': value['realized_canvas_size']}
                      for key, value in route_evidence.items()},
                  'expected_visible_entry': expected_text,
                  'independent_oracle': oracle},
                 ensure_ascii=False, indent=2))
