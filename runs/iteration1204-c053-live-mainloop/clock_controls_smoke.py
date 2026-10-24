from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
import hashlib
import inspect
import json
import sys
import time
import tkinter
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]
from automation.host_paths import immutable_input_roots, is_within, resolve_host_path
from replay import input_play

parser = argparse.ArgumentParser()
parser.add_argument('--scale', type=int, choices=(1, 2), required=True)
parser.add_argument('--output', required=True)
ARGS = parser.parse_args()
PROJECT = Path(resolve_host_path('project_root')).resolve()
OUT = Path(ARGS.output).resolve()
if not is_within(OUT, PROJECT):
    raise RuntimeError('smoke output escaped project_root')
for key, protected in immutable_input_roots().items():
    if is_within(OUT, protected):
        raise RuntimeError('smoke output overlaps immutable input %s' % key)
OUT.mkdir(parents=True, exist_ok=False)
class DESKTOP_POINT(ctypes.Structure):
    _fields_ = [('x', wintypes.LONG), ('y', wintypes.LONG)]


desktop_user32 = ctypes.WinDLL('user32', use_last_error=True)
desktop_user32.GetCursorPos.argtypes = (ctypes.POINTER(DESKTOP_POINT),)
desktop_user32.GetCursorPos.restype = wintypes.BOOL
desktop_user32.GetForegroundWindow.restype = wintypes.HWND
desktop_user32.GetWindowThreadProcessId.argtypes = (
    wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
desktop_cursor = DESKTOP_POINT()
if not desktop_user32.GetCursorPos(ctypes.byref(desktop_cursor)):
    raise ctypes.WinError(ctypes.get_last_error())
DESKTOP_CURSOR = (int(desktop_cursor.x), int(desktop_cursor.y))
DESKTOP_FOREGROUND = int(desktop_user32.GetForegroundWindow() or 0)
DESKTOP_FOREGROUND_PID = wintypes.DWORD()
if DESKTOP_FOREGROUND:
    desktop_user32.GetWindowThreadProcessId(
        DESKTOP_FOREGROUND, ctypes.byref(DESKTOP_FOREGROUND_PID))
DESKTOP_FOREGROUND_PID = DESKTOP_FOREGROUND_PID.value

buttons = []
button_commands = []
clock_command_receipts = []
clock_poll_receipts = []
old_button_init = tkinter.Button.__init__
old_mainloop = tkinter.Tk.mainloop
old_after = tkinter.Misc.after
clock_callbacks = 0
outcome = {'errors': [], 'events': [], 'checks': {}, 'cleanup': {}}


def capture_button(self, *args, **kwargs):
    command = kwargs.get('command')
    if getattr(command, '__name__', '') == 'toggle_calculated_clock':
        original = command

        def tracked_clock_command():
            tick_before_ns = time.monotonic_ns()
            result = original()
            tick_after_ns = time.monotonic_ns()
            state = inspect.getclosurevars(original).nonlocals['state']
            clock = state['game_clock']
            clock_command_receipts.append({
                'tick_before_ns': tick_before_ns,
                'tick_after_ns': tick_after_ns,
                'active': clock.active if clock is not None else None,
                'last_tick': clock.last_tick if clock is not None else None,
                'snapshot': list(clock.snapshot()) if clock is not None else None,
            })
            return result

        tracked_clock_command.__name__ = 'toggle_calculated_clock'
        kwargs = dict(kwargs)
        kwargs['command'] = tracked_clock_command
        command = original
    old_button_init(self, *args, **kwargs)
    buttons.append(self)
    button_commands.append((self, command))


def tracked_after(self, ms, func=None, *args):
    if callable(func) and getattr(func, '__name__', '') == 'clock_tick':
        def count_clock_callback(*callback_args):
            global clock_callbacks
            tick_ns = time.monotonic_ns()
            clock_callbacks += 1
            result = func(*callback_args)
            state = inspect.getclosurevars(func).nonlocals['state']
            clock = state['game_clock']
            clock_poll_receipts.append({
                'tick_ns': tick_ns,
                'active': clock.active if clock is not None else None,
                'snapshot': list(clock.snapshot()) if clock is not None else None,
            })
            return result
        return old_after(self, ms, count_clock_callback, *args)
    return old_after(self, ms, func, *args)


def visible_button(prefix):
    for button in reversed(buttons):
        try:
            if (button.winfo_exists() and button.winfo_viewable()
                    and str(button.cget('text')).startswith(prefix)):
                return button
        except tkinter.TclError:
            continue
    raise AssertionError('visible button not found: %s' % prefix)


def visible_clock_label(root):
    pending = list(root.winfo_children())
    while pending:
        widget = pending.pop()
        pending.extend(widget.winfo_children())
        if isinstance(widget, tkinter.Label):
            try:
                text = str(widget.cget('text'))
                if text.startswith('Calculated clock (PORT_ONLY):'):
                    return widget
            except tkinter.TclError:
                pass
    raise AssertionError('calculated clock status label is not visible')


def controlled_mainloop(root, *args, **kwargs):
    import ctypes
    from ctypes import wintypes
    from PIL import ImageGrab

    class POINT(ctypes.Structure):
        _fields_ = [('x', wintypes.LONG), ('y', wintypes.LONG)]

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    user32.SetCursorPos.argtypes = (wintypes.INT, wintypes.INT)
    user32.SetCursorPos.restype = wintypes.BOOL
    user32.GetCursorPos.argtypes = (ctypes.POINTER(POINT),)
    user32.GetCursorPos.restype = wintypes.BOOL
    user32.WindowFromPoint.argtypes = (POINT,)
    user32.WindowFromPoint.restype = wintypes.HWND
    user32.GetAncestor.argtypes = (wintypes.HWND, wintypes.UINT)
    user32.GetAncestor.restype = wintypes.HWND
    user32.ShowWindow.argtypes = (wintypes.HWND, wintypes.INT)
    user32.ShowWindow.restype = wintypes.BOOL
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.SetForegroundWindow.argtypes = (wintypes.HWND,)
    user32.SetForegroundWindow.restype = wintypes.BOOL
    user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND,
                                                ctypes.POINTER(wintypes.DWORD))
    user32.mouse_event.argtypes = (wintypes.DWORD, wintypes.DWORD,
                                   wintypes.DWORD, wintypes.DWORD,
                                   ctypes.c_size_t)
    user32.mouse_event.restype = None

    cursor_before = POINT(*DESKTOP_CURSOR)
    foreground_before = DESKTOP_FOREGROUND
    foreground_pid = wintypes.DWORD(DESKTOP_FOREGROUND_PID)
    root.geometry('+40+40')
    errors = []
    root.report_callback_exception = lambda *exc: errors.append(
        ''.join(traceback.format_exception(*exc)))
    destroy_state = {'destroyed': False}
    root.bind('<Destroy>', lambda event: destroy_state.__setitem__('destroyed', True), add='+')
    root_hwnd = None
    pointer_target_ready = False
    live_state = None
    held_words = None
    first_callbacks = 0
    second_words = None
    second_callbacks = 0

    def root_alive():
        try:
            return bool(root.winfo_exists())
        except tkinter.TclError:
            return False

    def fail(error):
        outcome['failure'] = ''.join(traceback.format_exception(error))
        if root_alive():
            root.destroy()

    def schedule(delay_ms, callback):
        def guarded():
            try:
                callback()
            except BaseException as exc:
                fail(exc)
        root.after(delay_ms, guarded)

    def click_async(button, label, callback=None):
        if not button.winfo_exists() or not button.winfo_viewable():
            raise AssertionError('%s control is not viewable' % label)
        if button.cget('state') != 'normal':
            raise AssertionError('%s control is not enabled' % label)
        command_count = len(clock_command_receipts)
        button.update_idletasks()
        x = button.winfo_rootx() + button.winfo_width() // 2
        y = button.winfo_rooty() + button.winfo_height() // 2
        user32.SetCursorPos(x - 60, y - 36)
        for _ in range(6):
            user32.mouse_event(0x0001, 10, 6, 0, 0)
        if not user32.SetCursorPos(x, y):
            raise ctypes.WinError(ctypes.get_last_error())
        target = int(user32.WindowFromPoint(POINT(x, y)) or 0)
        target_root = int(user32.GetAncestor(target, 2) or target)
        if target_root != root_hwnd:
            raise AssertionError(
                '%s pointer target %x is not viewer root %x'
                % (label, target_root, root_hwnd))
        outcome['events'].append({
            'action': label, 'screen_xy': [x, y],
            'input': 'Win32 mouse move/down-hold/up',
            'target_hwnd': target, 'target_root_hwnd': target_root,
            'target_verified_utc': datetime.now(timezone.utc).isoformat(),
        })

        def press():
            user32.mouse_event(0x0002, 0, 0, 0, 0)
            schedule(350, release)

        def release():
            user32.mouse_event(0x0004, 0, 0, 0, 0)
            if callback is not None:
                def complete():
                    if len(clock_command_receipts) != command_count + 1:
                        raise AssertionError(
                            '%s did not produce one clock command receipt' % label)
                    callback()
                schedule(150, complete)

        schedule(250, press)

    def screenshot(path):
        ImageGrab.grab(bbox=(root.winfo_rootx(), root.winfo_rooty(),
                             root.winfo_rootx() + root.winfo_width(),
                             root.winfo_rooty() + root.winfo_height())).save(path)

    try:
        root.update_idletasks()
        root.update()
        root_hwnd = int(user32.GetAncestor(root.winfo_id(), 2) or root.winfo_id())
        root.attributes('-topmost', True)
        root.lift()
        root.focus_force()
        user32.ShowWindow(root_hwnd, 9)
        root.update()
        foreground_result = bool(user32.SetForegroundWindow(root_hwnd))
        time.sleep(0.2)
        foreground_now = int(user32.GetForegroundWindow() or 0)
        root_visible = bool(root.winfo_viewable())
        outcome['activation'] = {
            'root_hwnd': root_hwnd, 'foreground_hwnd': foreground_now,
            'foreground_before_hwnd': foreground_before,
            'foreground_before_pid': foreground_pid.value,
            'foreground_request_accepted': foreground_result,
            'root_viewable': root_visible, 'topmost_temporary': True,
            'input_target_verification': 'WindowFromPoint+GA_ROOT before each click',
        }
        if not root_visible:
            raise AssertionError('viewer top level is not viewable')
        pointer_target_ready = True

        toggle, command = next(
            (button, command) for button, command in reversed(button_commands)
            if getattr(command, '__name__', '') == 'toggle_calculated_clock')
        live_state = inspect.getclosurevars(command).nonlocals['state']
        label = visible_clock_label(root)
        checkpoint = next((button for button in buttons
                           if button.winfo_exists() and
                           'Checkpoint waits for a drained closed Kotar session'
                           in str(button.cget('text'))), None)
        if checkpoint is None:
            raise AssertionError('ordinary Kotar checkpoint control is absent')
        click_receipts = []
        toggle.bind('<Button-1>',
                    lambda event: click_receipts.append(
                        {'x': event.x, 'y': event.y, 'time': event.time}), add='+')

        def phase_running():
            nonlocal held_words, first_callbacks
            clock = live_state['game_clock']
            if clock is None or not clock.active:
                raise AssertionError('ordinary L1_3 session clock is not running')
            before = tuple(clock.snapshot())
            screenshot(OUT / 'running.png')
            first_callbacks = clock_callbacks

            def held():
                nonlocal held_words, first_callbacks
                clock = live_state['game_clock']
                if clock is None or clock.active:
                    raise AssertionError('real hold click did not stop the live clock')
                held_words = tuple(clock.snapshot())
                action = clock_command_receipts[-1]
                if action['active'] is not False or tuple(action['snapshot']) != held_words:
                    raise AssertionError('hold action receipt disagrees with current clock')
                if held_words == before:
                    raise AssertionError('running clock did not advance before hold')
                if checkpoint.cget('state') != 'disabled':
                    raise AssertionError('checkpoint became enabled while held')
                first_callbacks = clock_callbacks
                screenshot(OUT / 'held.png')

                def after_held():
                    nonlocal first_callbacks
                    if live_state['game_clock'] is None or tuple(
                            live_state['game_clock'].snapshot()) != held_words:
                        raise AssertionError('current held session calendar changed')
                    if clock_callbacks - first_callbacks < 2:
                        raise AssertionError('existing clock poll did not run while held')
                    if 'held' not in str(label.cget('text')):
                        raise AssertionError('visible status did not report held state')

                    def resumed():
                        action = clock_command_receipts[-1]
                        current = live_state['game_clock']
                        if (current is None or not current.active
                                or tuple(action['snapshot']) != held_words
                                or action['tick_after_ns'] < action['tick_before_ns']):
                            raise AssertionError('resume command did not preserve held boundary')
                        schedule(180, after_resume)

                    click_async(toggle, 'resume-1', resumed)

                schedule(240, after_held)

            click_async(toggle, 'hold-1', held)

        def after_resume():
            nonlocal second_words, second_callbacks
            clock = live_state['game_clock']
            if clock is None or not clock.active or tuple(clock.snapshot()) == held_words:
                raise AssertionError('clock did not advance after resume')
            if 'running' not in str(label.cget('text')):
                raise AssertionError('visible status did not report running state')

            def second_held():
                nonlocal second_words, second_callbacks
                clock = live_state['game_clock']
                if clock is None or clock.active:
                    raise AssertionError('second hold did not stop the current clock')
                second_words = tuple(clock.snapshot())
                second_callbacks = clock_callbacks

                def after_second_hold():
                    if live_state['game_clock'] is None or tuple(
                            live_state['game_clock'].snapshot()) != second_words:
                        raise AssertionError('second held live session calendar changed')
                    if clock_callbacks - second_callbacks < 2:
                        raise AssertionError('timer polling stopped during second hold')

                    def second_resumed():
                        action = clock_command_receipts[-1]
                        clock = live_state['game_clock']
                        if (clock is None or not clock.active
                                or tuple(action['snapshot']) != second_words
                                or action['tick_after_ns'] < action['tick_before_ns']):
                            raise AssertionError('second resume command lost boundary state')
                        actions = clock_command_receipts
                        if len(actions) != 4:
                            raise AssertionError('expected four hold/resume receipts')
                        held_intervals_ns = [
                            actions[1]['tick_before_ns'] - actions[0]['tick_after_ns'],
                            actions[3]['tick_before_ns'] - actions[2]['tick_after_ns'],
                        ]
                        running_interval_ns = (
                            actions[2]['tick_before_ns'] - actions[1]['tick_after_ns'])
                        held_poll_counts = [
                            sum(actions[i]['tick_after_ns'] <= poll['tick_ns']
                                <= actions[i + 1]['tick_before_ns']
                                for poll in clock_poll_receipts)
                            for i in (0, 2)
                        ]
                        if any(value <= 0 for value in held_intervals_ns + [running_interval_ns]):
                            raise AssertionError('monotonic action intervals are invalid')
                        if any(count < 2 for count in held_poll_counts):
                            raise AssertionError('held polling receipts are incomplete')
                        outcome['checks'] = {
                            'scale': ARGS.scale,
                            'first_running_advanced_before_hold': True,
                            'first_held_live_state_frozen': True,
                            'first_held_timer_callbacks': held_poll_counts[0],
                            'first_resume_boundary_preserved': True,
                            'resumed_clock_advanced': True,
                            'second_held_live_state_frozen': True,
                            'second_held_timer_callbacks': held_poll_counts[1],
                            'second_resume_boundary_preserved': True,
                            'held_interval_ns': held_intervals_ns,
                            'running_interval_ns': running_interval_ns,
                            'button1_receipts': len(click_receipts),
                            'final_clock_status': str(label.cget('text')),
                        }
                        if len(click_receipts) < 4:
                            raise AssertionError('Tk Button-1 receipts missing')
                        click_async(visible_button('Quit viewer'), 'quit')

                    click_async(toggle, 'resume-2', second_resumed)

                screenshot(OUT / 'held-second.png')
                schedule(240, after_second_hold)

            click_async(toggle, 'hold-2', second_held)

        schedule(200, phase_running)
        old_mainloop(root, *args, **kwargs)
        outcome['cleanup']['original_mainloop_returned'] = True
    except BaseException as exc:
        outcome['failure'] = ''.join(traceback.format_exception(exc))
    finally:
        try:
            if root_alive():
                root.attributes('-topmost', False)
                root.destroy()
        except BaseException as exc:
            outcome['cleanup']['tk_error'] = repr(exc)
        try:
            user32.SetCursorPos(int(cursor_before.x), int(cursor_before.y))
            restore_accepted = False
            if foreground_before:
                restore_accepted = bool(user32.SetForegroundWindow(foreground_before))
                time.sleep(0.15)
            outcome['cleanup']['foreground_restore_request_accepted'] = restore_accepted
            outcome['cleanup']['root_destroyed'] = not root_alive()
            outcome['cleanup']['destroy_event_seen'] = destroy_state['destroyed']
            foreground_after = int(user32.GetForegroundWindow() or 0)
            outcome['cleanup']['foreground_after_hwnd'] = foreground_after
            outcome['cleanup']['foreground_restored'] = foreground_after == foreground_before
            cursor_after = POINT()
            user32.GetCursorPos(ctypes.byref(cursor_after))
            outcome['cleanup']['cursor_restored'] = (
                int(cursor_after.x), int(cursor_after.y)) == (
                    int(cursor_before.x), int(cursor_before.y))
        except BaseException as exc:
            outcome['cleanup']['restore_error'] = repr(exc)
        outcome['cleanup']['callback_errors'] = errors
        outcome['cleanup']['tk_callback_exceptions'] = errors
    return None


tkinter.Button.__init__ = capture_button
tkinter.Misc.after = tracked_after
tkinter.Tk.mainloop = controlled_mainloop
try:
    input_play.main(['--play', '--scale', str(ARGS.scale),
                     '--output', str(OUT / 'viewer'), 'l1_3'])
finally:
    tkinter.Button.__init__ = old_button_init
    tkinter.Misc.after = old_after
    tkinter.Tk.mainloop = old_mainloop
outcome['clock_command_receipts'] = clock_command_receipts
outcome['clock_poll_receipts'] = clock_poll_receipts
outcome.update({
    'recorded_utc': datetime.now(timezone.utc).isoformat(),
    'harness_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'source_sha256': {
        'replay/input_play.py': hashlib.sha256(
            (ROOT / 'replay' / 'input_play.py').read_bytes()).hexdigest(),
        'replay/game_clock.py': hashlib.sha256(
            (ROOT / 'replay' / 'game_clock.py').read_bytes()).hexdigest(),
    },
})
(OUT / 'result.json').write_text(json.dumps(outcome, ensure_ascii=False,
                                             indent=2) + '\n', encoding='utf-8')
if outcome.get('failure'):
    raise SystemExit(outcome['failure'])
if (not outcome.get('cleanup', {}).get('original_mainloop_returned')
        or not outcome.get('cleanup', {}).get('root_destroyed')
        or not outcome.get('cleanup', {}).get('destroy_event_seen')
        or not outcome.get('cleanup', {}).get('cursor_restored')
        or not outcome.get('cleanup', {}).get('foreground_restored')
        or outcome.get('cleanup', {}).get('callback_errors')):
    raise SystemExit('Tk consumer cleanup gate failed: %r' % outcome['cleanup'])
print(json.dumps(outcome, ensure_ascii=False, indent=2))
