from __future__ import annotations

import copy
import ctypes
from ctypes import wintypes
import hashlib
import inspect
import json
import os
import sys
import time
import tkinter
import traceback
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]
from PIL import ImageGrab  # noqa: E402
from automation.host_paths import (  # noqa: E402
    assert_writable_target, immutable_input_roots, is_within, resolve_host_path)
from automation.goldenctl import process_rows  # noqa: E402
from replay import input_play  # noqa: E402
from ui_panel import fit_render_size  # noqa: E402
from dare_audio import DareAudioBackend  # noqa: E402

PROJECT = resolve_host_path('project_root').resolve()
OUT = Path(__file__).resolve().parent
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
active_route = None
active_scale = None
foreground_return_identity = None
session_phase = None
route_evidence = {}
session_handoff_records = {}
scene_handoff_results = {}
recovery_results = {}
audio_backends = {}
old_audio_backend_init = DareAudioBackend.__init__


def capture_audio_backend(self, *args, **kwargs):
    old_audio_backend_init(self, *args, **kwargs)
    if active_route is None:
        raise AssertionError('DARE backend constructed outside a tracked C054 route')
    audio_backends[active_route] = self


def capture_foreground_identity(user32, hwnd):
    from ctypes import wintypes

    hwnd = int(hwnd or 0)
    if not hwnd:
        return {'status': 'unavailable', 'reason': 'foreground_hwnd_is_zero',
                'hwnd': 0}
    pid = wintypes.DWORD()
    thread_id = int(user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid)))
    if not thread_id or not pid.value:
        return {'status': 'unavailable', 'reason': 'window_owner_unresolved',
                'hwnd': hwnd, 'pid': int(pid.value), 'thread_id': thread_id}
    try:
        matches = [row for row in process_rows() if row['pid'] == int(pid.value)]
    except Exception as error:
        return {'status': 'unavailable', 'reason': 'process_inventory_failed',
                'hwnd': hwnd, 'pid': int(pid.value), 'thread_id': thread_id,
                'error': repr(error)}
    if len(matches) != 1:
        return {'status': 'unavailable', 'reason': 'process_inventory_not_unique',
                'hwnd': hwnd, 'pid': int(pid.value), 'thread_id': thread_id,
                'matching_rows': len(matches)}
    row = matches[0]
    if not row.get('name') or not row.get('executable_path'):
        return {'status': 'unavailable', 'reason': 'process_image_identity_incomplete',
                'hwnd': hwnd, 'pid': int(pid.value), 'thread_id': thread_id,
                'process_row': row}
    return {'status': 'captured', 'hwnd': hwnd, 'thread_id': thread_id,
            'pid': int(pid.value), 'name': row['name'],
            'parent_pid': row['parent_pid'],
            'executable_path': row['executable_path']}


def same_foreground_identity(expected, observed):
    fields = ('hwnd', 'thread_id', 'pid', 'name', 'parent_pid', 'executable_path')
    return (isinstance(expected, dict) and isinstance(observed, dict)
            and expected.get('status') == 'captured'
            and observed.get('status') == 'captured'
            and all(expected.get(field) == observed.get(field) for field in fields))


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

    root.geometry('+20+0')
    session_started_utc = datetime.now(timezone.utc).isoformat()
    start_command = next(
        command for command in reversed(button_commands)
        if getattr(command, '__name__', '') == 'start_kotar_dialogue')
    refresh = inspect.getclosurevars(start_command).nonlocals['refresh']
    ctx = inspect.getclosurevars(refresh).nonlocals
    state = ctx['state']
    clock_action_receipts = []
    clock_toggle_button = live_button('Hold calculated clock (PORT_ONLY)')
    clock_toggle_index = next(index for index, button in enumerate(buttons)
                              if button is clock_toggle_button)
    original_clock_toggle = button_commands[clock_toggle_index]
    if not callable(original_clock_toggle):
        raise AssertionError('visible clock toggle has no original command')
    def observed_clock_toggle():
        before = state.get('game_clock')
        receipt = {
            'button_text': str(clock_toggle_button.cget('text')),
            'command_started_ns': time.monotonic_ns(),
            'before_snapshot': None if before is None else list(before.snapshot()),
            'before_last_tick': None if before is None else int(before.last_tick),
            'before_active': None if before is None else bool(before.active),
        }
        original_clock_toggle()
        after = state.get('game_clock')
        receipt.update({
            'command_completed_ns': time.monotonic_ns(),
            'after_snapshot': None if after is None else list(after.snapshot()),
            'after_last_tick': None if after is None else int(after.last_tick),
            'after_active': None if after is None else bool(after.active),
        })
        clock_action_receipts.append(receipt)
    clock_toggle_button.configure(command=observed_clock_toggle)
    phase = session_phase
    events = []
    errors = []
    button_events = []
    input_events = []
    journal_events = []
    held_clock_snapshot = None
    held_poll_receipts = []
    restored_hold_poll_receipts = []
    ablation_calls = []
    ablation_result = {}
    hold_class = None
    original_hold = None
    stale_clock_button = None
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
    user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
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
    foreground_identity_before = copy.deepcopy(foreground_return_identity)

    def top_hwnd(window):
        child = int(window.winfo_id())
        return int(user32.GetAncestor(child, 2) or child)

    root_hwnd = top_hwnd(root)
    root_pid = wintypes.DWORD()
    root_thread = user32.GetWindowThreadProcessId(root_hwnd, ctypes.byref(root_pid))
    if not root_thread or root_pid.value != os.getpid():
        raise AssertionError("pre-input HWND/PID does not identify this harness process")
    target_process_identity = {"pid": os.getpid(),
                              "image": str(Path(sys.executable).resolve()),
                              "hwnd": root_hwnd,
                              "window_pid": int(root_pid.value),
                              "thread_id": int(root_thread)}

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
        owner_pid = wintypes.DWORD()
        owner_thread = user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner_pid))
        if not owner_thread or owner_pid.value != os.getpid():
            raise AssertionError("actual pointer target HWND/PID differs from harness process")
        if hwnd != target_process_identity["hwnd"]:
            raise AssertionError("actual pointer target HWND differs from pre-input HWND")
        x = widget.winfo_rootx() + widget.winfo_width() // 2
        y = widget.winfo_rooty() + widget.winfo_height() // 2
        before_game = gameplay_snapshot()
        c054_result.setdefault('pre_action_snapshots', []).append({
            'label': action, 'gameplay_signature': before_game})
        mouse_click(x, y)
        input_events.append({'kind': 'mouse_click', 'action': action,
                             'screen_xy': [x, y], 'target_hwnd': hwnd,
                             'target_pid': int(owner_pid.value),
                             'process_image': target_process_identity['image'],
                             'foreground_after': int(
                                 user32.GetForegroundWindow() or 0)})

    def send_j(action):
        hwnd = foreground_gate(root, action)
        focus = root.focus_get()
        if focus is None or focus.winfo_toplevel() is not root:
            raise AssertionError('%s lacks primary-root Tk focus' % action)
        focus_class = focus.winfo_class()
        if focus_class in ('Entry', 'Text', 'TEntry', 'TText'):
            raise AssertionError('%s refused to send J to editable focus %s'
                                 % (action, focus_class))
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
        input_events.append({'kind': 'keyboard_sendinput', 'action': action,
                             'vk': 0x4A, 'down_up_count': sent,
                             'focus_class': focus_class,
                             'target_hwnd': hwnd,
                             'foreground_after': int(
                                 user32.GetForegroundWindow() or 0)})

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
            'host_monotonic_ns': time.monotonic_ns(),
            'display_size': holder.get('display_size'),
            'source_frame_size': holder.get('pre_fit_size'),
            'client_size': holder.get('client_size'),
            'reference_size': holder.get('reference_size'),
            'fit_scale': holder.get('fit_scale'),
            'dialogue_admission': state.get('dialogue_admission'),
            'dialogue_index': state.get('dialogue_index'),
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
            'clock_snapshot': (None if state.get('game_clock') is None else
                               list(state['game_clock'].snapshot())),
            'clock_active': (None if state.get('game_clock') is None else
                             state['game_clock'].active),
            'clock_last_tick': (None if state.get('game_clock') is None else
                                int(state['game_clock'].last_tick)),
            'scene_changed': state.get('scene_changed'),
            'travel_status': state.get('travel_status'),
            'dialogue_page_effects': (None if page is None else {
                key: page.get(key) for key in (
                    'state_writes', 'item_commands', 'deferred_commands',
                    'party_commands', 'policy_commands', 'close_requested',
                    'audio_commands', 'audio_playbacks')}),
            'dialogue_callback_epoch': state.get('dialogue_callback_epoch'),
            'camera_state': {
                'viewport_offset': (None if ctx.get('viewport') is None else
                                    ctx['viewport'].get('offset')),
                'movement_camera': (None if ctx.get('movement') is None else
                                    ctx['movement'].camera),
            },
        }
        events.append(event)
        return event

    def gameplay_signature():
        owner = state.get('current_person_owner')
        owner_row = None if owner is None else asdict(owner.current_owner)
        quests = state.get('current_quests')
        diary = state.get('current_diary')
        clock = state.get('game_clock')
        return {
            'script_state': dict(state.get('script_state') or {}),
            'owner_identity': None if owner is None else id(owner),
            'owner': owner_row,
            'quest_identity': None if quests is None else id(quests),
            'quest_pending': None if quests is None else quests.notification_count,
            'quest_pending_rows': None if quests is None else [asdict(row) for row in quests.pending],
            'quest_roots': None if quests is None else [asdict(row) for row in quests.roots],
            'diary_identity': None if diary is None else id(diary),
            'diary_roots': None if diary is None else [asdict(row) for row in diary.roots],
            'clock_active': None if clock is None else bool(clock.active),
            'clock_weekday_bias': None if clock is None else int(clock.weekday_bias),
            'camera_state': {
                'viewport_offset': None if ctx.get('viewport') is None else ctx['viewport'].get('offset'),
                'movement_camera': None if ctx.get('movement') is None else ctx['movement'].camera,
            },
        }

    def presentation_signature():
        page = state.get('dialogue_page')
        delivery = state.get('dialogue_delivery')
        presentation = ctx['presentation']
        return {
            'scene_changed': state.get('scene_changed'),
            'admission': state.get('dialogue_admission'),
            'dialogue_index': state.get('dialogue_index'),
            'page_keys': [] if page is None else list(page.get('keys', ())),
            'delivery_generation': None if delivery is None else delivery.generation,
            'delivery_active': None if delivery is None else delivery.active,
            'presentation_cached_id': presentation.cached_id,
            'presentation_mirror_id': presentation.mirror_id,
            'presentation_closed': presentation.closed,
            'presentation_content_is_page': presentation.content is page,
            'dialogue_error': state.get('dialogue_error'),
        }

    def assert_effect_free_initial(event):
        effects = event['dialogue_page_effects']
        assert effects is not None, event
        for field in ('state_writes', 'item_commands', 'deferred_commands',
                      'party_commands', 'policy_commands'):
            assert not effects[field], (field, effects)
        assert effects['close_requested'] is False, effects

    def gameplay_snapshot():
        return copy.deepcopy(gameplay_signature())

    def record_pre_action(label, expected_baseline):
        before = gameplay_snapshot()
        assert before == expected_baseline, (label, expected_baseline, before)
        return before

    def assert_initial_page(name):
        page = state.get('dialogue_page')
        assert page is not None and page.get('keys') == [0x40A2, 0x3551], page
        assert state.get('dialogue_admission') == 'initial' and state.get('dialogue_index') == 0, state
        delivery = state.get('dialogue_delivery')
        presentation = ctx['presentation']
        assert delivery is not None and delivery.active, delivery
        assert not presentation.closed and presentation.content is page, presentation
        assert delivery.generation == presentation.cached_id == presentation.mirror_id, (delivery, presentation)
        event = snapshot(name)
        assert_effect_free_initial(event)
        assert not button_events, (name, button_events)
        return event

    def capture_page_callbacks():
        captured = {}
        for label, button in (
                ('dismiss', live_button('Dismiss unanswered initial Kotar page')),
                ('reply', live_choice(0x3551))):
            index = next(i for i, candidate in enumerate(buttons) if candidate is button)
            command = button_commands[index]
            if not callable(command):
                raise AssertionError('missing %s command closure' % label)
            captured[label] = command
        return captured

    def click_dismiss(action, expected_baseline):
        record_pre_action(action, expected_baseline)
        button = live_button('Dismiss unanswered initial Kotar page')
        if str(button.cget('state')) != 'normal':
            raise AssertionError('PORT_ONLY dismissal control is not enabled')
        click_widget(button, action)

    def click_reentry(action, expected_baseline):
        record_pre_action(action, expected_baseline)
        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'), action)

    def assert_dismissed(name, baseline):
        event = snapshot(name)
        assert state.get('dialogue_admission') == 'dismissed_initial', event
        assert state.get('dialogue_index') is None and state.get('dialogue_page') is None, event
        delivery = state.get('dialogue_delivery')
        assert delivery is not None and delivery.active is False, event
        presentation = ctx['presentation']
        assert presentation.closed and presentation.content is None, event
        assert delivery.generation == presentation.cached_id == presentation.mirror_id, event
        current_gameplay = gameplay_snapshot()
        assert current_gameplay == baseline, (name, baseline, current_gameplay)
        assert not any(button.winfo_exists() and str(button.cget('text')).startswith(
            'Dismiss unanswered initial Kotar page') for button in buttons), event
        return event

    def assert_initial_reentry(name, baseline):
        event = assert_initial_page(name)
        current_gameplay = gameplay_snapshot()
        assert current_gameplay == baseline, (name, baseline, current_gameplay)
        c054_result.setdefault('baseline_comparisons', []).append({
            'name': name, 'matches_saved_pre_dismissal_baseline': True,
            'gameplay_signature': current_gameplay})
        return event

    def check_stale_callbacks(captured, label):
        per_callback = []
        for name, command in captured.items():
            before_game = gameplay_snapshot()
            before_page = presentation_signature()
            c054_result.setdefault('pre_action_snapshots', []).append({
                'label': label + ':' + name, 'gameplay_signature': before_game})
            command()
            after_game = gameplay_snapshot()
            after_page = presentation_signature()
            assert before_game == after_game, (label, name, before_game, after_game)
            assert before_page == after_page, (label, name, before_page, after_page)
            per_callback.append({
                'callback': name, 'gameplay_before': before_game,
                'gameplay_after': after_game, 'presentation_before': before_page,
                'presentation_after': after_page})
        c054_result.setdefault('stale_callback_checks', []).append({
            'label': label, 'callbacks': sorted(captured), 'per_callback': per_callback,
            'state_unchanged': True, 'presentation_unchanged': True,
            'gameplay_signature': gameplay_snapshot(),
            'presentation_signature': presentation_signature()})

    def c054_acceptance_begin():
        c054_result['pre_start_gameplay'] = gameplay_snapshot()
        click_widget(live_button('Start admitted Kotar'), 'c054-start-initial-kotar')
        later(c054_acceptance_initial)

    def c054_acceptance_initial():
        event = assert_initial_page('initial-kotar-before-dismissal')
        c054_result['initial_page'] = event
        c054_result['baseline_gameplay'] = gameplay_snapshot()
        callback_refs['first_page'] = capture_page_callbacks()
        c054_result['epoch_first_page'] = state.get('dialogue_callback_epoch')
        click_dismiss('c054-dismiss-first-initial-page', c054_result['baseline_gameplay'])
        later(c054_acceptance_dismissed)

    def c054_acceptance_dismissed():
        baseline = c054_result['baseline_gameplay']
        event = assert_dismissed('first-dismissal-clear', baseline)
        c054_result.setdefault('dismissals', []).append({
            'event': event, 'callback_epoch_before': c054_result['epoch_first_page'],
            'callback_epoch_after': state.get('dialogue_callback_epoch')})
        assert state.get('dialogue_callback_epoch') != c054_result['epoch_first_page'], state
        click_reentry('c054-reenter-after-first-dismissal', c054_result['baseline_gameplay'])
        later(c054_acceptance_reentered)

    def c054_acceptance_reentered():
        baseline = c054_result['baseline_gameplay']
        event = assert_initial_reentry('first-same-session-reentry', baseline)
        c054_result.setdefault('reentries', []).append(event)
        check_stale_callbacks(callback_refs['first_page'], 'stale-first-page-after-reentry')
        callback_refs['second_page'] = capture_page_callbacks()
        c054_result['epoch_second_page'] = state.get('dialogue_callback_epoch')
        click_dismiss('c054-dismiss-reentered-initial-page', c054_result['baseline_gameplay'])
        later(c054_acceptance_second_dismissed)

    def c054_acceptance_second_dismissed():
        baseline = c054_result['baseline_gameplay']
        event = assert_dismissed('second-dismissal-clear', baseline)
        c054_result['dismissals'].append({
            'event': event, 'callback_epoch_before': c054_result['epoch_second_page'],
            'callback_epoch_after': state.get('dialogue_callback_epoch')})
        click_reentry('c054-reenter-after-second-dismissal', c054_result['baseline_gameplay'])
        later(c054_acceptance_second_reentered)

    def c054_acceptance_second_reentered():
        baseline = c054_result['baseline_gameplay']
        event = assert_initial_reentry('second-same-session-reentry', baseline)
        c054_result['reentries'].append(event)
        check_stale_callbacks(callback_refs['second_page'], 'stale-second-page-after-reentry')
        choose(0x3551, c054_second_page)

    def c054_second_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x31A7, 0x3AAD, 0x31AD], page
        if any(button.winfo_exists() and str(button.cget('text')).startswith(
                'Dismiss unanswered initial Kotar page') for button in buttons):
            raise AssertionError('dismissal remained available on a later dialogue page')
        before = presentation_signature()
        stale_dismiss = callback_refs['second_page']['dismiss']
        stale_dismiss()
        assert presentation_signature() == before, (before, presentation_signature())
        snapshot('later-page-dismissal-refusal')
        choose(0x31AD, c054_branch_31b3)

    def c054_branch_31b3():
        page = state['dialogue_page']
        assert page['keys'] == [0x31B3, 0x31B4, 0x3AAD], page
        snapshot('later-page-31b3')
        choose(0x31B4, c054_branch_52)

    def c054_branch_52():
        page = state['dialogue_page']
        assert page['keys'] == [0x52, 0x31B7, 0x3AAD], page
        snapshot('later-page-0052')
        choose(0x3AAD, c054_terminal_page)

    def c054_terminal_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x3B2F, 0x3583], page
        assert page['calculated_only_selectable_keys'] == [0x3583], page
        snapshot('calculated-farewell-before-close')
        choose(0x3583, c054_await_closed)

    def c054_await_closed():
        quests = state.get('current_quests')
        if quests is None:
            raise AssertionError('earned close removed the live quest registry')
        if quests.notification_count:
            root.after(200, lambda: guarded(c054_await_closed))
            return
        event = snapshot('earned-close-after-quest-settlement')
        assert event['presentation_closed'] is True and event['dialogue_index'] is None, event
        assert event['script_state']['L1_Svetlograd_s1_MainQuest'] == 1.0, event
        assert event['script_state']['L1_Svetlograd_n1_GetWeapon'] == 0.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0 and len(event['quest_roots']) == 1, event
        assert event['quest_roots'][0]['key'] == 482 and event['quest_roots'][0]['children'] == (483,), event
        diary = state.get('current_diary')
        assert diary is not None and len(diary.roots) == 1, diary
        assert diary.roots[0].key == 482 and diary.roots[0].children == (483,), diary.roots
        assert tuple(diary.roots[0].date_words) == tuple(event['clock_snapshot'][:3]), (diary.roots[0], event)
        assert state['current_quests'].pending == (), state['current_quests']
        c054_result['earned_close'] = event
        check_stale_callbacks(callback_refs['first_page'], 'stale-initial-callbacks-after-earned-close')
        click_widget(live_button('Open admitted retained-state Kotar repeat'),
                     'c054-open-retained-state-repeat')
        later(c054_retained_repeat)

    def c054_retained_repeat():
        page = state['dialogue_page']
        assert page['keys'] == [0x3203, 0x321A], page
        assert page['lines'] == ['Не задерживайся здесь. ', 'Да, учитель...'], page
        assert state['dialogue_admission'] == 'retained_repeat', state
        assert not page['state_writes'] and not page['item_commands'], page
        assert not page['deferred_commands'] and not page['close_requested'], page
        owner = state['current_person_owner'].current_owner
        assert owner.count_reference(1019) == 1 and owner.money == 1000, owner
        assert state['current_quests'].notification_count == 0
        c054_result['retained_repeat'] = snapshot('retained-state-repeat-page')
        click_widget(live_button('Quit viewer'), 'c054-visible-quit-acceptance')

    def c054_ablation_begin():
        c054_result['pre_start_gameplay'] = gameplay_snapshot()
        click_widget(live_button('Start admitted Kotar'), 'c054-ablation-start-initial')
        later(c054_ablation_initial)

    def c054_ablation_initial():
        nonlocal ablation_original_receive
        event = assert_initial_page('ablation-initial-page')
        baseline = gameplay_snapshot()
        callback_refs['ablation_initial'] = capture_page_callbacks()
        presentation = ctx['presentation']
        original_receive = presentation.receive
        ablation_original_receive = original_receive
        had_receive_override = 'receive' in vars(presentation)
        old_receive_override = vars(presentation).get('receive')
        calls = []

        def ablated_receive(record, resolve_content):
            import struct
            record_id, phrase, count = struct.unpack_from('<III', record)
            if phrase == 0 and count == 0:
                calls.append({'record_id': record_id, 'phrase': phrase, 'count': count})
                return 'ABLATED_CLEAR_EDGE'
            return original_receive(record, resolve_content)

        def restore_receive():
            if had_receive_override:
                presentation.receive = old_receive_override
            elif 'receive' in vars(presentation):
                del presentation.receive
            if presentation.receive != original_receive:
                raise AssertionError('presentation receive seam was not exactly restored')

        presentation.receive = ablated_receive
        restore_hooks.append(restore_receive)
        c054_result['clear_edge_ablation'] = {'calls': calls, 'baseline': baseline}
        click_dismiss('c054-ablate-dismissal-clear-edge', baseline)
        later(c054_ablation_edge_observed, delay=500)

    def c054_ablation_edge_observed():
        result = c054_result['clear_edge_ablation']
        presentation = ctx['presentation']
        assert len(result['calls']) == 1, result
        assert state.get('dialogue_admission') == 'initial' and state.get('dialogue_page') is not None, state
        assert state['dialogue_page']['keys'] == [0x40A2, 0x3551], state['dialogue_page']
        assert state.get('dialogue_delivery').active and not presentation.closed, presentation
        assert presentation.content is state['dialogue_page'], presentation
        assert gameplay_snapshot() == result['baseline'], (result['baseline'], gameplay_snapshot())
        result['ablation_event'] = snapshot('ablation-clear-edge-kept-live-page')
        result['refused_without_mutation'] = True
        for restore in tuple(restore_hooks):
            restore()
        restore_hooks.clear()
        result['restored'] = presentation.receive == ablation_original_receive
        assert result['restored'], presentation.receive
        click_dismiss('c054-dismissal-after-exact-edge-restore', result['baseline'])
        later(c054_ablation_dismissed)

    def c054_ablation_dismissed():
        nonlocal source_read_patch, source_read_original
        result = c054_result['clear_edge_ablation']
        event = assert_dismissed('restored-edge-dismissal-cleared', result['baseline'])
        result['restored_dismissal'] = event
        c054_result['source_failure_baseline'] = gameplay_snapshot()
        scripts_pak = inspect.getclosurevars(start_command).nonlocals.get('scripts_pak')
        if scripts_pak is None:
            raise AssertionError('start callback lacks exact scripts PAK closure')
        member = r'scripts\dialogs_special\zlato_vars.scr'
        original_bytes = scripts_pak.read(member)
        lines = original_bytes.decode('cp1251').splitlines(keepends=True)
        target = 'L23_IvlisHome_HelpIvlis'
        matching = [line for line in lines
                    if len(line.partition('//')[0].split()) >= 2
                    and line.partition('//')[0].split()[1] == target]
        assert len(matching) == 1, (target, matching)
        altered_text = ''.join(line for line in lines if line != matching[0])
        altered_bytes = altered_text.encode('cp1251')
        input_dir = route_dir / 'inputs'
        assert_writable_target(input_dir, label='C054 project-local source intervention')
        input_dir.mkdir(parents=True, exist_ok=True)
        original_path = input_dir / 'zlato_vars-original.scr'
        altered_path = input_dir / 'zlato_vars-missing-required-int.scr'
        for path in (original_path, altered_path):
            assert_writable_target(path, label='C054 project-local source input')
        original_path.write_bytes(original_bytes)
        altered_path.write_bytes(altered_bytes)
        active = {'once': True}
        source_calls = []
        source_read_original = Pak.read

        def ablated_read(instance, name):
            if instance is scripts_pak and name == member and active['once']:
                active['once'] = False
                payload = altered_path.read_bytes()
                source_calls.append({'member': name, 'sha256': hashlib.sha256(payload).hexdigest(),
                                     'path': altered_path.relative_to(ROOT).as_posix()})
                return payload
            return source_read_original(instance, name)

        def restore_read():
            Pak.read = source_read_original
            if Pak.read is not source_read_original:
                raise AssertionError('Pak.read source intervention was not exactly restored')

        source_read_patch = ablated_read
        Pak.read = source_read_patch
        restore_hooks.append(restore_read)
        c054_result['required_input_intervention'] = {
            'member': member, 'target_declaration': target,
            'original_sha256': hashlib.sha256(original_bytes).hexdigest(),
            'altered_sha256': hashlib.sha256(altered_bytes).hexdigest(),
            'original_copy': original_path.relative_to(ROOT).as_posix(),
            'altered_copy': altered_path.relative_to(ROOT).as_posix(),
            'calls': source_calls}
        click_reentry('c054-fail-required-input-on-reentry', c054_result['source_failure_baseline'])
        later(c054_source_failure_observed, delay=500)

    def c054_source_failure_observed():
        result = c054_result['required_input_intervention']
        assert len(result['calls']) == 1 and Pak.read is source_read_patch, result
        assert state.get('dialogue_error') == 'packaged initial Kotar declarations are incomplete', state
        assert state.get('dialogue_page') is None and state.get('dialogue_index') is None, state
        assert state.get('dialogue_admission') == 'dismissed_initial', state
        assert state.get('dialogue_delivery').active is False, state
        assert ctx['presentation'].closed, ctx['presentation']
        current_gameplay = gameplay_snapshot()
        assert current_gameplay == c054_result['source_failure_baseline'], (
            c054_result['source_failure_baseline'], current_gameplay)
        result['failure_event'] = snapshot('required-source-failure-refused-without-page')
        for restore in tuple(restore_hooks):
            restore()
        restore_hooks.clear()
        assert Pak.read is source_read_original, Pak.read
        result['refused_without_page_or_gameplay_mutation'] = True
        result['restored'] = True
        click_reentry('c054-reenter-after-required-input-restoration', c054_result['source_failure_baseline'])
        later(c054_source_recovery_observed)
    def c054_source_recovery_observed():
        result = c054_result['required_input_intervention']
        event = assert_initial_reentry(
            'required-source-restored-initial-page', c054_result['source_failure_baseline'])
        assert state.get('dialogue_error') is None, state
        result['recovery_event'] = event
        check_stale_callbacks(callback_refs['ablation_initial'], 'stale-callbacks-after-source-recovery')
        c054_result['source_failure_and_recovery'] = True
        click_widget(live_button('Quit viewer'), 'c054-visible-quit-ablation')

    def c054_scene_begin():
        c054_result['pre_start_gameplay'] = gameplay_snapshot()
        click_widget(live_button('Start admitted Kotar'), 'c054-scene-start-initial')
        later(c054_scene_initial)

    def c054_scene_initial():
        event = assert_initial_page('scene-invalidation-initial-page')
        callback_refs['scene'] = capture_page_callbacks()
        c054_result['scene_baseline'] = gameplay_snapshot()
        click_dismiss('c054-scene-dismiss-before-resource-switch', c054_result['scene_baseline'])
        later(c054_scene_dismissed)

    def c054_scene_dismissed():
        assert_dismissed('scene-invalidation-dismissed-before-switch', c054_result['scene_baseline'])
        click_widget(live_button('PORT_ONLY: load'), 'c054-actual-resource-scene-invalidation')
        later(c054_scene_invalidated, delay=500)

    def c054_scene_invalidated():
        if not state.get('scene_changed'):
            raise AssertionError('resource scene invalidation did not set scene_changed')
        travel = state.get('travel_status') or ''
        if 'loaded packaged destination l1_2' not in travel.casefold():
            raise AssertionError('resource scene invalidation did not load expected packaged destination: %r' % travel)
        assert state.get('current_person_owner') is None, state
        assert state.get('game_clock') is None, state
        assert state.get('current_quests') is None and state.get('current_diary') is None, state
        assert state.get('clock_after_id') is None, state
        assert state.get('dialogue_page') is None and ctx['presentation'].closed, state
        check_stale_callbacks(
            callback_refs['scene'], 'scene-invalidation-after-resource-switch')
        c054_result['scene_invalidation'] = {
            'scene_changed': state['scene_changed'], 'travel_status': travel,
            'stale_callbacks_refused': True, 'gameplay_unchanged_after_stale_callbacks': True,
            'presentation_unchanged_after_stale_callbacks': True}
        snapshot('resource-scene-invalidated-stale-callbacks-refused')
        click_widget(live_button('Quit viewer'), 'c054-visible-quit-scene-invalidation')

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
        before_game = gameplay_snapshot()
        c054_result.setdefault('pre_action_snapshots', []).append({
            'label': 'open-journal', 'gameplay_signature': before_game})
        mouse_click(x, y)
        input_events.append({'kind': 'mouse_hud_click', 'action': 'open-journal',
                             'screen_xy': [x, y], 'widget_xy': [widget_x, widget_y],
                             'hud_rect': list(rect), 'target_hwnd': hwnd,
                             'foreground_after': int(
                                 user32.GetForegroundWindow() or 0)})

    def cancel_route_timers():
        for field in ('clock_after_id', 'movement_after_id'):
            after_id = state.get(field)
            if after_id is not None:
                try:
                    root.after_cancel(after_id)
                except tkinter.TclError:
                    pass
                state[field] = None

    def guarded(fn):
        try:
            fn()
        except Exception:
            errors.append(traceback.format_exc())
            cancel_route_timers()
            try:
                root.destroy()
            except tkinter.TclError:
                pass

    def report_callback_exception(exc_type, exc_value, tb):
        errors.append(''.join(traceback.format_exception(
            exc_type, exc_value, tb)))
        cancel_route_timers()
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

    def earned_journal_closed():
        if state.get('quest_window') is not None or state.get('quest_body') is not None:
            raise AssertionError('Journal close did not clear its live window/body')
        send_j('reopen-earned-journal-key')
        later(earned_journal_reopened)

    def earned_journal_reopened():
        text = journal_text()
        if text != expected_text:
            raise AssertionError('reopened Journal text mismatch: %r' % text)
        journal_events.append(journal_capture('journal-earned-reopened-by-j'))
        click_widget(live_button('Close journal'), 'close-earned-journal-after-reopen')
        later(earned_journal_reopened_closed)

    def earned_journal_reopened_closed():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal should be closed before resource handoff')
        begin_scene_handoff()

    def begin_scene_handoff():
        nonlocal stale_clock_button
        if not ctx['presentation'].closed:
            raise AssertionError('ordinary dialogue must close before scene handoff')
        diary = state.get('current_diary')
        clock = state.get('game_clock')
        if diary is None or clock is None:
            raise AssertionError('earned diary and live clock required before handoff')
        roots = [asdict(row) for row in diary.roots]
        if len(roots) != 1 or roots[0]['key'] != 482 or roots[0]['children'] != (483,):
            raise AssertionError('pre-handoff earned diary does not match the accepted root')
        session_handoff_records[active_scale] = {
            'diary_object': diary,
            'diary_roots': roots,
            'clock_object': clock,
            'clock_snapshot': list(clock.snapshot()),
        }
        snapshot('before-resource-scene-handoff')
        stale_clock_button = live_button('Hold calculated clock (PORT_ONLY)')
        click_widget(live_button('PORT_ONLY: load'), 'actual-resource-scene-handoff')
        later(check_resource_handoff, delay=300)

    def old_diary_snapshot():
        retained = session_handoff_records[active_scale]['diary_object']
        return [asdict(row) for row in retained.roots]

    def clock_control_status():
        pending = [root]
        while pending:
            widget = pending.pop()
            try:
                text = str(widget.cget('text'))
                if text.startswith('Calculated clock'):
                    return text
            except (tkinter.TclError, TypeError):
                pass
            try:
                pending.extend(widget.winfo_children())
            except tkinter.TclError:
                pass
        raise AssertionError('calculated-clock status label not found')

    def check_resource_handoff():
        retained = session_handoff_records[active_scale]
        if not state['scene_changed'] or 'destination l1_2' not in state['travel_status'].casefold():
            raise AssertionError('ordinary travel control did not load packaged L1_2 resource scene: %r %r'
                                 % (state['scene_changed'], state['travel_status']))
        if (state.get('game_clock') is not None or state.get('current_quests') is not None
                or state.get('current_diary') is not None):
            raise AssertionError('scene handoff retained an invalidated L1_3 session')
        if state.get('clock_after_id') is not None:
            raise AssertionError('invalidated session clock timer did not stop')
        if old_diary_snapshot() != retained['diary_roots']:
            raise AssertionError('scene handoff mutated retained immutable diary records')
        if list(retained['clock_object'].snapshot()) != retained['clock_snapshot']:
            raise AssertionError('scene handoff mutated the retained immutable clock value')
        status = clock_control_status()
        button_text = str(stale_clock_button.cget('text'))
        button_state = str(stale_clock_button.cget('state'))
        if ('unavailable' not in status or button_text != 'Calculated clock unavailable'
                or button_state != 'disabled'):
            raise AssertionError('stale clock controls did not refuse outside L1_3: %r'
                                 % (status, button_text, button_state))
        scene_handoff_results[active_scale] = {
            'scene_changed': state['scene_changed'],
            'travel_status': state['travel_status'],
            'invalidated_clock_is_none': state.get('game_clock') is None,
            'invalidated_quests_are_none': state.get('current_quests') is None,
            'invalidated_diary_is_none': state.get('current_diary') is None,
            'clock_timer_stopped': state.get('clock_after_id') is None,
            'stale_status_text': status,
            'stale_button_text': button_text,
            'stale_button_state': button_state,
            'pre_handoff_diary_roots': retained['diary_roots'],
            'post_handoff_diary_roots': old_diary_snapshot(),
            'retained_diary_unchanged': True,
            'retained_clock_snapshot': retained['clock_snapshot'],
            'retained_clock_unchanged': True,
        }
        snapshot('resource-scene-invalidated-controls-unavailable')
        click_widget(stale_clock_button, 'physical-click-disabled-stale-clock-control')
        later(verify_stale_control_refusal, delay=200)

    def verify_stale_control_refusal():
        retained = session_handoff_records[active_scale]
        if (state.get('game_clock') is not None or state.get('current_diary') is not None
                or state.get('current_quests') is not None
                or state.get('clock_after_id') is not None):
            raise AssertionError('disabled stale-control click recreated the invalidated session')
        if str(stale_clock_button.cget('state')) != 'disabled':
            raise AssertionError('stale clock button became enabled after physical input')
        if 'unavailable' not in clock_control_status():
            raise AssertionError('stale clock status stopped refusing the missing session')
        if old_diary_snapshot() != retained['diary_roots']:
            raise AssertionError('stale-control click mutated prior earned diary records')
        scene_handoff_results[active_scale].update({
            'physical_stale_control_click_recorded': True,
            'clock_still_none_after_click': state.get('game_clock') is None,
            'clock_timer_still_stopped_after_click': state.get('clock_after_id') is None,
            'diary_still_invalidated_after_click': state.get('current_diary') is None,
            'old_records_unchanged_after_click': True,
        })
        snapshot('stale-clock-control-click-refused')
        click_widget(live_button('Quit viewer'), 'visible-quit-after-resource-handoff')

    def recovery_begin():
        retained = session_handoff_records[active_scale]
        clock = state.get('game_clock')
        diary = state.get('current_diary')
        quests = state.get('current_quests')
        if (clock is None or not clock.active or diary is None or quests is None
                or state['scene_changed']):
            raise AssertionError('ordinary fresh L1_3 initialization did not recover a live session')
        if clock is retained['clock_object']:
            raise AssertionError('fresh L1_3 session reused the invalidated clock object')
        roots = [asdict(row) for row in diary.roots]
        if roots:
            raise AssertionError('fresh session unexpectedly carried prior earned diary roots')
        if old_diary_snapshot() != retained['diary_roots']:
            raise AssertionError('fresh recovery mutated prior immutable diary records')
        button = live_button('Hold calculated clock (PORT_ONLY)')
        if str(button.cget('state')) != 'normal':
            raise AssertionError('fresh L1_3 session did not re-enable its ordinary clock control')
        recovery_results[active_scale] = {
            'fresh_l1_3_live_session': True,
            'fresh_clock_active': bool(clock.active),
            'fresh_clock_is_distinct': True,
            'fresh_diary_roots': roots,
            'fresh_session_clock_snapshot': list(clock.snapshot()),
            'fresh_clock_button_state': str(button.cget('state')),
            'old_records_unchanged_after_recovery': True,
            'journal_empty': False,
            'dialogue_choices': [],
            'initial_dialogue_continued': False,
        }
        snapshot('fresh-l1_3-session-after-supported-initialization')
        send_j('open-recovered-empty-journal')
        later(recovery_journal_opened)

    def recovery_journal_opened():
        if journal_text() != 'No registered storyline quests in this session.':
            raise AssertionError('fresh recovery Journal did not start empty')
        recovery_results[active_scale]['journal_empty'] = True
        journal_events.append(journal_capture('recovered-session-empty-journal'))
        click_widget(live_button('Close journal'), 'close-recovered-empty-journal')
        later(recovery_begin_dialogue)

    def recovery_begin_dialogue():
        click_widget(live_button('Start admitted Kotar'), 'start-kotar-after-supported-recovery')
        later(recovery_initial_page)

    def recovery_initial_page():
        page = state['dialogue_page']
        if page['keys'] != [0x40A2, 0x3551]:
            raise AssertionError('fresh L1_3 dialogue admission changed: %r' % page)
        snapshot('recovered-session-initial-kotar-page')
        choose(0x3551, recovery_second_page)

    def recovery_second_page():
        page = state['dialogue_page']
        if page['keys'] != [0x31A7, 0x3AAD, 0x31AD]:
            raise AssertionError('supported first reply did not continue dialogue: %r' % page)
        snapshot('recovered-session-phrase-31a7')
        choose(0x31AD, recovery_third_page)

    def recovery_third_page():
        page = state['dialogue_page']
        if page['keys'] != [0x31B3, 0x31B4, 0x3AAD]:
            raise AssertionError('supported 31AD reply did not continue dialogue: %r' % page)
        snapshot('recovered-session-phrase-31b3')
        choose(0x31B4, recovery_fourth_page)

    def recovery_fourth_page():
        page = state['dialogue_page']
        if page['keys'] != [0x52, 0x31B7, 0x3AAD]:
            raise AssertionError('supported 31B4 continuation did not reach phrase 0x52: %r' % page)
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('recovered L1_3 session clock did not remain active')
        if old_diary_snapshot() != session_handoff_records[active_scale]['diary_roots']:
            raise AssertionError('recovered dialogue mutated prior immutable diary records')
        recovery_results[active_scale]['dialogue_choices'] = [item['choice'] for item in button_events]
        recovery_results[active_scale]['initial_dialogue_continued'] = True
        recovery_results[active_scale]['old_records_unchanged_after_dialogue'] = True
        snapshot('recovered-session-phrase-0052')
        click_widget(live_button('Quit viewer'), 'visible-quit-after-l1-3-recovery')

    def earned_journal_hud_opened():
        text = journal_text()
        if text != expected_text:
            raise AssertionError('mouse-opened Journal text mismatch: %r' % text)
        journal_events.append(journal_capture('journal-earned-opened-by-hud'))
        click_widget(live_button('Close journal'), 'close-earned-journal-after-hud')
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
        click_widget(live_button('Quit viewer'), 'visible-quit')

    def await_closed():
        quests = state.get('current_quests')
        if quests is None:
            raise AssertionError('calculated Kotar quest session disappeared')
        if quests.notification_count:
            root.after(200, lambda: guarded(await_closed))
            return
        event = snapshot('closed-after-settlement-while-held')
        assert event['presentation_closed'] is True, event
        assert event['dialogue_index'] is None, event
        assert event['script_state']['L1_Svetlograd_s1_MainQuest'] == 1.0, event
        assert event['script_state']['L1_Svetlograd_n1_GetWeapon'] == 0.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0 and event['quest_roots'], event
        assert event['clock_active'] is False, event
        diary = state['current_diary']
        matches = [row for row in diary.roots if row.key == 482]
        assert len(matches) == 1, diary
        row = matches[0]
        assert tuple(row.date_words) == tuple(held_clock_snapshot[:3]), (row, held_clock_snapshot)
        assert row.date_words == (1124, 5, 11), row
        assert row.children == (483,), row
        assert quests.pending == (), quests
        click_widget(live_button('Resume calculated clock (PORT_ONLY)'),
                     'resume-after-held-diary-enqueue')
        later(resumed_after_diary)

    def resumed_after_diary():
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('same live session clock did not resume')
        diary = state['current_diary']
        row = next(row for row in diary.roots if row.key == 482)
        if tuple(row.date_words) != tuple(held_clock_snapshot[:3]):
            raise AssertionError('resume changed already-earned diary date')
        snapshot('resumed-clock-diary-date-preserved')
        send_j('open-earned-journal-key')
        later(earned_journal_opened)

    def earned_journal_opened():
        text = journal_text()
        if text != expected_text:
            raise AssertionError('earned Journal text mismatch: %r' % text)
        journal_events.append(journal_capture('journal-earned-opened-by-j'))
        assert journal_events[0]['text'] == 'No registered storyline quests in this session.'
        capture_and_close_journal('journal-earned-opened-by-j')

    def capture_and_close_journal(name):
        close = live_button('Close journal')
        click_widget(close, 'close-' + name)
        later(earned_journal_closed)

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
        nonlocal hold_class, original_hold
        page = state['dialogue_page']
        assert page['keys'] == [0x40A2, 0x3551], page
        baseline = snapshot('initial-page-running')
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('ordinary dialogue did not expose a running session clock')
        hold_class = type(clock)
        original_hold = hold_class.hold_at
        ablation_result['before_snapshot'] = list(clock.snapshot())
        ablation_result['before_after_id'] = state.get('clock_after_id')

        def ablated_hold_at(instance, tick_ms):
            ablation_calls.append({
                'tick_ms': int(tick_ms),
                'snapshot': list(instance.snapshot()),
                'was_active': bool(instance.active),
            })
            return instance

        hold_class.hold_at = ablated_hold_at
        ablation_button = live_button('Hold calculated clock (PORT_ONLY)')
        click_widget(ablation_button, 'ablation-hold-control-stop-edge')
        later(check_ablation_effect, delay=700)

    def check_ablation_effect():
        try:
            clock = state.get('game_clock')
            if len(ablation_calls) != 1:
                raise AssertionError('visible hold input did not invoke exactly one ablated stop edge')
            if clock is None or not clock.active:
                raise AssertionError('ablation unexpectedly stopped or removed the live clock')
            after = tuple(clock.snapshot())
            before = tuple(ablation_result['before_snapshot'])
            if after == before:
                raise AssertionError('ablation did not make the live calendar advance')
            after_id = state.get('clock_after_id')
            if after_id == ablation_result['before_after_id']:
                raise AssertionError('ordinary timer polling did not remain live during ablation')
            ablation_result.update({
                'calendar_advanced': True,
                'after_snapshot': list(after),
                'after_id': after_id,
                'active_during_ablation': True,
                'only_hold_at_call_suppressed': True,
            })
            snapshot('clock-running-after-stop-edge-ablation')
        finally:
            hold_class.hold_at = original_hold
            ablation_result['exact_hold_at_restored'] = (hold_class.hold_at is original_hold)
        click_widget(live_button('Hold calculated clock (PORT_ONLY)'),
                     'visible-hold-after-exact-connection-restore')
        later(verify_restored_hold, delay=250)

    def compare_nonclock_state(name, event):
        baseline = events[0]
        fields = ('script_state', 'owner', 'owner_ref1019_count', 'owner_money',
                  'quest_pending', 'quest_roots', 'diary_roots',
                  'delivery_generation', 'delivery_active',
                  'presentation_cached_id', 'presentation_mirror_id',
                  'presentation_closed', 'camera_state')
        changed = {field: (baseline[field], event[field]) for field in fields
                   if baseline[field] != event[field]}
        if changed:
            raise AssertionError('%s changed unrelated state during clock-only control: %r'
                                 % (name, changed))
        ablation_result[name] = {'unchanged_fields': list(fields),
                                 'camera_state': event['camera_state']}

    def verify_restored_hold():
        nonlocal held_clock_snapshot
        clock = state.get('game_clock')
        if clock is None or clock.active:
            raise AssertionError('restored visible hold control did not stop the same session clock')
        held_clock_snapshot = tuple(clock.snapshot())
        event = snapshot('restored-hold-before-dialogue-progression')
        compare_nonclock_state('restored_hold_state_invariants', event)
        root.after(75, lambda: guarded(sample_restored_hold))

    def sample_restored_hold():
        clock = state.get('game_clock')
        if clock is None or clock.active:
            raise AssertionError('restored hold did not persist during existing timer polling')
        restored_hold_poll_receipts.append({
            'host_monotonic_ns': time.monotonic_ns(),
            'clock_last_tick': int(clock.last_tick),
            'after_id': state.get('clock_after_id'),
            'snapshot': list(clock.snapshot()),
        })
        if len(restored_hold_poll_receipts) < 3:
            root.after(75, lambda: guarded(sample_restored_hold))
            return
        ids = [row['after_id'] for row in restored_hold_poll_receipts]
        if len(set(ids)) < 2 or any(row['snapshot'] != list(held_clock_snapshot)
                                    for row in restored_hold_poll_receipts):
            raise AssertionError('restored hold did not preserve calendar while the timer polled')
        click_widget(live_button('Resume calculated clock (PORT_ONLY)'),
                     'resume-for-clock-only-invariant')
        later(verify_clock_only_resume, delay=250)

    def verify_clock_only_resume():
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('visible resume did not restore the same live session clock')
        event = snapshot('resumed-before-dialogue-progression')
        compare_nonclock_state('resume_state_invariants', event)
        click_widget(live_button('Hold calculated clock (PORT_ONLY)'),
                     'rehold-before-ordinary-kotar-progression')
        later(begin_held_poll, delay=250)

    def begin_held_poll():
        nonlocal held_clock_snapshot
        held = state.get('game_clock')
        if held is None or held.active:
            raise AssertionError('restored visible hold did not re-hold before ordinary progression')
        held_clock_snapshot = tuple(held.snapshot())
        snapshot('held-clock-before-progression')
        root.after(75, lambda: guarded(check_held_poll))

    def check_held_poll():
        clock = state.get('game_clock')
        if clock is None or clock.active:
            raise AssertionError('held session clock resumed before diary enqueue')
        held_poll_receipts.append({
            'host_monotonic_ns': time.monotonic_ns(),
            'clock_last_tick': int(clock.last_tick),
            'after_id': state.get('clock_after_id'),
            'snapshot': list(clock.snapshot()),
        })
        if len(held_poll_receipts) < 6:
            root.after(75, lambda: guarded(check_held_poll))
            return
        ids = [row['after_id'] for row in held_poll_receipts]
        if len(set(ids)) < 2:
            raise AssertionError('existing clock timer did not continue polling while held')
        if any(tuple(row['snapshot']) != held_clock_snapshot
               for row in held_poll_receipts):
            raise AssertionError('live held clock words changed before dialogue choices')
        compare_nonclock_state('held_before_dialogue_state_invariants',
                               next(event for event in events
                                    if event['name'] == 'held-clock-before-progression'))
        choose(0x3551, second_page)

    def begin_dialogue():
        if state.get('quest_window') is not None:
            raise AssertionError('empty Journal must be closed before dialogue')
        click_widget(live_button('Start admitted Kotar'), 'start-admitted-kotar')
        later(initial_page)

    def empty_journal_opened():
        text = journal_text()
        assert text == 'No registered storyline quests in this session.', text
        journal_events.append(journal_capture('journal-empty-before-kotar'))
        click_widget(live_button('Close journal'), 'close-empty-journal')
        later(begin_dialogue)

    def begin():
        send_j('open-empty-journal-key')
        later(empty_journal_opened)

    def timeout():
        raise RuntimeError('Iteration1215 C054 route timed out')

    c054_result = {'phase': phase}
    restore_hooks = []
    callback_refs = {}
    ablation_original_receive = None
    source_read_patch = None
    source_read_original = None
    start_nonlocals = inspect.getclosurevars(start_command).nonlocals
    if phase == 'c054_acceptance':
        root.after(800, lambda: guarded(c054_acceptance_begin))
    elif phase == 'c054_ablation':
        root.after(800, lambda: guarded(c054_ablation_begin))
    elif phase == 'c054_scene':
        root.after(800, lambda: guarded(c054_scene_begin))
    else:
        raise AssertionError('unknown C054 real-Tk phase: %r' % phase)
    root.after(60000, lambda: guarded(timeout))
    foreground_restore = {'status': 'not_attempted'}
    foreground_after_identity = None
    foreground_restored = False
    mainloop_returned = False
    try:
        old_mainloop(root, *args, **kwargs)
        mainloop_returned = True
    finally:
        for restore in tuple(restore_hooks):
            try:
                restore()
            except Exception as error:
                errors.append('intervention cleanup: %r' % (error,))
        restore_hooks.clear()
        try:
            mouse_event_up = 0x0004
            user32.mouse_event(mouse_event_up, 0, 0, 0, 0)
            user32.SetCursorPos(cursor_before[0], cursor_before[1])
        except Exception as error:
            errors.append('cursor cleanup: %r' % (error,))
        try:
            if not foreground_before:
                foreground_restore = {
                    'status': 'refused_no_original_foreground_hwnd'}
            elif not isinstance(foreground_identity_before, dict) or \
                    foreground_identity_before.get('status') != 'captured':
                foreground_restore = {
                    'status': 'refused_unverified_prelaunch_owner',
                    'prelaunch_owner_identity': foreground_identity_before}
            else:
                revalidated_owner = capture_foreground_identity(
                    user32, foreground_before)
                if not same_foreground_identity(
                        foreground_identity_before, revalidated_owner):
                    foreground_restore = {
                        'status': 'refused_owner_identity_changed',
                        'prelaunch_owner_identity': foreground_identity_before,
                        'revalidated_owner_identity': revalidated_owner}
                else:
                    restore_api_result = bool(
                        user32.SetForegroundWindow(foreground_before))
                    foreground_restore = {
                        'status': 'restore_requested',
                        'prelaunch_owner_identity': foreground_identity_before,
                        'revalidated_owner_identity': revalidated_owner,
                        'set_foreground_window_return': restore_api_result}
        except Exception as error:
            errors.append('foreground cleanup: %r' % (error,))
            foreground_restore = {
                'status': 'restore_error', 'error': repr(error),
                'prelaunch_owner_identity': foreground_identity_before}

    cursor_after = cursor_position()
    foreground_after = int(user32.GetForegroundWindow() or 0)
    foreground_after_identity = capture_foreground_identity(
        user32, foreground_after)
    foreground_restored = (
        bool(foreground_before)
        and foreground_after == foreground_before
        and same_foreground_identity(
            foreground_identity_before, foreground_after_identity))
    foreground_restore.update({
        'post_restore_foreground_hwnd': foreground_after,
        'post_restore_owner_identity': foreground_after_identity,
        'foreground_restored': foreground_restored})
    try:
        root_exists = bool(root.winfo_exists())
    except tkinter.TclError:
        root_exists = False
    result = {
        'route': active_route,
        'session_phase': phase,
        'requested_scale': active_scale,
        'events': events,
        'journal_events': journal_events,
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
        'foreground_before_identity': foreground_identity_before,
        'foreground_after_identity': foreground_after_identity,
        'foreground_restore': foreground_restore,
        'foreground_restored': foreground_restored,
        'held_clock_snapshot': (None if held_clock_snapshot is None else
                                list(held_clock_snapshot)),
        'held_poll_receipts': held_poll_receipts,
        'restored_hold_poll_receipts': restored_hold_poll_receipts,
        'ablation_calls': ablation_calls,
        'clock_action_receipts': clock_action_receipts,
        'ablation_result': ablation_result,
        'scene_handoff_result': scene_handoff_results.get(active_scale),
        'recovery_result': recovery_results.get(active_scale),
        'target_process_identity': target_process_identity,
        'c054_result': c054_result,
    }
    route_evidence[active_route] = result
    result['started_utc'] = session_started_utc
    result['ended_utc'] = datetime.now(timezone.utc).isoformat()
    session_path = OUT / (active_route + '-manifest.json')
    session_path.write_text(json.dumps({
        'schema': 1, 'iteration': 1217, 'cycle': 'RE-C055 r1/G6',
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

restore_user32 = ctypes.WinDLL('user32', use_last_error=True)
restore_user32.GetForegroundWindow.restype = ctypes.c_void_p
restore_user32.GetWindowThreadProcessId.argtypes = (
    wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
restore_user32.GetWindowThreadProcessId.restype = wintypes.DWORD
foreground_return_hwnd = 0
tkinter.Button.__init__ = capture_button
tkinter.Tk.mainloop = mainloop
DareAudioBackend.__init__ = capture_audio_backend
try:
    for active_scale in (1, 2):
        for session_phase, suffix in (
                ('c054_acceptance', 'viewer-scale%d'),
                ('c054_ablation', 'ablation-scale%d'),
                ('c054_scene', 'scene-invalidation-scale%d')):
            active_route = suffix % active_scale
            # Widget handles belong to one Tk interpreter. Retire references to the
            # destroyed prior route before inspecting this route's live controls.
            buttons.clear()
            button_commands.clear()
            foreground_return_hwnd = int(restore_user32.GetForegroundWindow() or 0)
            foreground_return_identity = capture_foreground_identity(
                restore_user32, foreground_return_hwnd)
            input_play.main([
                '--play', 'l1_3', '--scale', str(active_scale),
                '--output', str(OUT / (active_route + '-render'))])
            current = route_evidence[active_route]
            if (not current['clean_exit'] or not current['mainloop_returned']
                    or not current['root_destroyed_after_return']
                    or not current['cursor_restored']
                    or not current['foreground_restored']):
                raise AssertionError('C054 Tk route did not satisfy clean exit: %r' % current)
            assert current['target_process_identity']['pid'] == current['target_process_identity']['window_pid']
            assert current['input_events'], (active_route, current)
            assert all(row['target_pid'] == current['target_process_identity']['pid']
                       and row['target_hwnd'] == current['target_process_identity']['hwnd']
                       for row in current['input_events'] if row['kind'] == 'mouse_click'), current['input_events']
            first = next(event for event in current['events']
                         if 'initial-page' in event['name'] or event['name'] == 'initial-kotar-before-dismissal')
            realized = tuple(first['display_size'])
            source_size = tuple(first['source_frame_size'])
            reference_size = tuple(first['reference_size'])
            expected_size = fit_render_size(
                source_size, reference_size, render_scale=active_scale)
            assert realized == expected_size, (
                active_route, source_size, reference_size, realized, expected_size)
            current['realized_canvas_size'] = realized
            current['realized_scale'] = active_scale
            current['reference_size'] = reference_size
            backend = audio_backends.get(active_route)
            if backend is None:
                raise AssertionError('%s has no actual configured audio backend' % active_route)
            deadline = time.monotonic() + 5
            processes = list(getattr(backend, '_processes', ()))
            while time.monotonic() < deadline and len(backend.results) < len(processes):
                time.sleep(0.05)
            current['audio_workers'] = [
                {'pid': process.pid, 'returncode': process.poll()}
                for process in processes]
            current['audio_worker_results'] = list(backend.results)
            if any(row['returncode'] is None for row in current['audio_workers']):
                raise AssertionError('audio worker remains live after viewer teardown: %r' % current['audio_workers'])
            receipt_path = OUT / (active_route + '-postrun.json')
            assert_writable_target(receipt_path, label='C054 route receipt')
            receipt_path.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding='utf-8')
finally:
    DareAudioBackend.__init__ = old_audio_backend_init
    tkinter.Button.__init__ = old_button_init
    tkinter.Tk.mainloop = old_mainloop

for route, run in route_evidence.items():
    if run['session_phase'] != 'handoff':
        continue
    assert run['clean_exit'] and run['mainloop_returned'], (route, run)
    assert run['root_destroyed_after_return'], (route, run)
    assert run['cursor_restored'] and run['foreground_restored'], (route, run)
    assert run['requested_scale'] in (1, 2), (route, run)
    first = next(event for event in run['events']
                 if event['name'] == 'initial-page-running')
    realized = tuple(first['display_size'])
    source_size = tuple(first['source_frame_size'])
    reference_size = tuple(first['reference_size'])
    expected_size = fit_render_size(
        source_size, reference_size, render_scale=run['requested_scale'])
    assert realized == expected_size, (
        route, source_size, reference_size, realized, expected_size)
    run['realized_canvas_size'] = realized
    run['realized_scale'] = run['requested_scale']
    run['reference_size'] = reference_size
    assert run['journal_events'][0]['text'] == (
        'No registered storyline quests in this session.'), (route, run)
    earned = [row for row in run['journal_events'] if row['text'] == expected_text]
    assert len(earned) == 2, (route, run['journal_events'])
    assert all(row['text'].rstrip() == native_visible_text for row in earned), earned
    settled = [event for event in run['events']
               if event['name'] == 'closed-after-settlement-while-held']
    assert len(settled) == 1, (route, run['events'])
    roots = settled[0]['diary_roots']
    assert len(roots) == 1 and roots[0]['key'] == 482, roots
    assert roots[0]['date_words'] == tuple(run['held_clock_snapshot'][:3]), roots[0]
    assert run['held_clock_snapshot'][:3] == [1124, 5, 11], run['held_clock_snapshot']
    assert len(run['held_poll_receipts']) >= 6, run['held_poll_receipts']
    assert len({row['after_id'] for row in run['held_poll_receipts']}) >= 2, run['held_poll_receipts']
    assert all(row['snapshot'] == run['held_clock_snapshot']
               for row in run['held_poll_receipts']), run['held_poll_receipts']
    assert any(event['name'] == 'resumed-clock-diary-date-preserved'
               and event['clock_active'] is True
               and event['diary_roots'][0]['date_words'] == roots[0]['date_words']
               for event in run['events']), run['events']
    assert roots[0]['children'] == (483,), roots[0]
    assert settled[0]['quest_pending'] == 0, settled[0]
    assert [choice['choice'] for choice in run['choices']] == [
        '0x3551', '0x31ad', '0x31b4', '0x3aad', '0x3583'], run
    assert any(event['kind'] == 'keyboard_sendinput'
               and event['action'] == 'open-earned-journal-key'
               for event in run['input_events']), run
    assert any(event['kind'] == 'keyboard_sendinput'
               and event['action'] == 'reopen-earned-journal-key'
               for event in run['input_events']), run

for route, run in route_evidence.items():
    if run['session_phase'] != 'handoff':
        continue
    assert run['ablation_result']['calendar_advanced'] is True, (route, run)
    assert run['ablation_result']['active_during_ablation'] is True, (route, run)
    assert run['ablation_result']['exact_hold_at_restored'] is True, (route, run)
    assert len(run['ablation_calls']) == 1, (route, run)
    assert len(run['restored_hold_poll_receipts']) >= 3, (route, run)
    assert run['ablation_result']['restored_hold_state_invariants']['unchanged_fields'], (route, run)
    assert run['ablation_result']['resume_state_invariants']['unchanged_fields'], (route, run)

for scale in ((1, 2) if any(run['session_phase'] == 'handoff' for run in route_evidence.values()) else ()):
    handoff = scene_handoff_results[scale]
    recovery = recovery_results[scale]
    assert handoff['invalidated_clock_is_none'] and handoff['clock_timer_stopped'], handoff
    assert handoff['invalidated_diary_is_none'] and handoff['invalidated_quests_are_none'], handoff
    assert handoff['stale_button_state'] == 'disabled', handoff
    assert handoff['physical_stale_control_click_recorded'] and handoff['clock_still_none_after_click'], handoff
    assert handoff['retained_diary_unchanged'] and handoff['old_records_unchanged_after_click'], handoff
    assert recovery['fresh_l1_3_live_session'] and recovery['fresh_clock_is_distinct'], recovery
    assert recovery['fresh_diary_roots'] == [] and recovery['journal_empty'], recovery
    assert recovery['initial_dialogue_continued'] and recovery['old_records_unchanged_after_dialogue'], recovery
    recovery_route = route_evidence['recovery-scale%d' % scale]
    initial = next(event for event in recovery_route['events']
                   if event['name'] == 'fresh-l1_3-session-after-supported-initialization')
    recovery_route['realized_canvas_size'] = initial['display_size']
    recovery_route['realized_scale'] = 1024 // initial['display_size'][0]
    assert [item['choice'] for item in recovery_route['choices']] == ['0x3551', '0x31ad', '0x31b4'], recovery_route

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
    'iteration': 1217,
    'cycle': 'RE-C055 r1/G6',
    'scene': 'l1_3',
    'mode': 'PORT_ONLY_REAL_TK_C055_FITTED_DIALOGUE_MATRIX',
    'attempt': 1,
    'started_utc': run_started_utc,
    'ended_utc': datetime.now(timezone.utc).isoformat(),
    'status': 'pass',
    'errors': [],
    'scope': ('Two-scale actual-pointer C055 fitted dialogue readability through the reused C054 route, '
              'including initial, branching, farewell and retained-repeat pages, dismissal/re-entry, '
              'earned close, clear-edge ablation/restoration, required-source refusal/recovery, '
              'resource-scene invalidation, callback safety, HWND/PID-bound inputs and identity-bound '
              'original foreground restoration; clean viewer exit; PORT_ONLY, not native gameplay.'),
    'reused_route_scenario': 'C054 six-route actual-Tk acceptance, ablation and scene-invalidation matrix',
    'runs': route_evidence,
    'causal_ablation': True,
    'same_session_restore_and_retry': True,
    'clock_only_state_invariants': True,
    'scene_handoff': scene_handoff_results,
    'fresh_l1_3_recovery': recovery_results,
    'prior_attempts': [],
    'expected_visible_entry': expected_text,
    'native_visible_entry': native_visible_text,
    'independent_oracle': oracle,
    'source_hashes': {
        name: sha256(ROOT / name) for name in (
            'replay/input_play.py', 'replay/quest_registration.py',
            'replay/game_clock.py', 'replay/cs_dialogue.py',
            'replay/dialogue_entry.py', 'replay/ui_panel.py',
            'replay/dialogue_delivery.py', 'replay/interaction.py',
            'replay/pak_reader.py', 'automation/goldenctl.py')},
    'harness_sha256': sha256(Path(__file__)),
    'copied_from_harness': 'runs/iteration1215-c054-foreground-process-identity/attempt1/viewer_verify.py',
    'copied_from_harness_sha256': sha256(
        ROOT / 'runs' / 'iteration1215-c054-foreground-process-identity' /
        'attempt1' / 'viewer_verify.py'),
    'retained_builder_sha256_not_executed': sha256(OUT / 'build_harness.py'),
    'builder_executed': False,
    'assertions': {
        'both_scales': True,
        'two_same_session_dismissal_reentries': True,
        'initial_dismissal_did_not_mutate_gameplay_state': True,
        'later_reply_and_earned_diary_close_preserved': True,
        'retained_repeat_semantics_preserved': True,
        'clear_edge_ablation_restored_same_session': True,
        'required_source_failure_refused_then_recovered': True,
        'scene_changed_and_stale_callbacks_refused': True,
        'pre_input_hwnd_pid_bound_actual_pointer_actions': True,
        'original_foreground_identity_bound_restore': True,
        'mainloop_return_root_destroyed_cursor_foreground_restored': True,
        'original_foreground_process_identity_revalidated': True,
        'audio_workers_terminated_after_viewer_exit': True,
        'native_game_or_dxwnd_launched': False,
    },
}
manifest['runs'] = route_evidence
manifest['c055_reused_c054_route_results'] = {
    key: value.get('c054_result', {}) for key, value in route_evidence.items()}
manifest_path = OUT / 'manifest.json'
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                          encoding='utf-8')
print(json.dumps({'manifest': manifest_path.relative_to(ROOT).as_posix(),
                  'status': manifest['status'],
                  'routes': {key: {
                      'choices': value['choices'],
                      'journal_events': value['journal_events'],
                      'input_events': value['input_events'],
                      'errors': value['errors'],
                      'cursor_restored': value['cursor_restored'],
                      'foreground_restored': value['foreground_restored'],
                      'foreground_restore': value['foreground_restore'],
                      'realized_canvas_size': value['realized_canvas_size']}
                      for key, value in route_evidence.items()},
                  'expected_visible_entry': expected_text,
                  'independent_oracle': oracle,
                  'c055_assertions': manifest['assertions']},
                 ensure_ascii=False, indent=2))
