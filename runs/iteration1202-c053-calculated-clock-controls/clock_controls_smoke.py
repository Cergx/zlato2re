from __future__ import annotations

import argparse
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

buttons = []
button_commands = []
clock_command_receipts = []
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
            result = original()
            state = inspect.getclosurevars(original).nonlocals['state']
            clock = state['game_clock']
            clock_command_receipts.append({
                'active': clock.active if clock is not None else None,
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
            clock_callbacks += 1
            return func(*callback_args)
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
    user32.mouse_event.argtypes = (wintypes.DWORD, wintypes.DWORD,
                                   wintypes.DWORD, wintypes.DWORD,
                                   ctypes.c_size_t)
    user32.mouse_event.restype = None

    cursor_before = POINT()
    if not user32.GetCursorPos(ctypes.byref(cursor_before)):
        raise ctypes.WinError(ctypes.get_last_error())
    foreground_before = int(user32.GetForegroundWindow() or 0)
    root.geometry('+40+40')
    errors = []
    root.report_callback_exception = lambda *exc: errors.append(
        ''.join(traceback.format_exception(*exc)))
    destroy_state = {'destroyed': False}
    root.bind('<Destroy>', lambda event: destroy_state.__setitem__('destroyed', True), add='+')

    root_hwnd = None
    def root_alive():
        try:
            return bool(root.winfo_exists())
        except tkinter.TclError:
            return False

    def pump(seconds):
        until = time.monotonic() + seconds
        while time.monotonic() < until and root_alive():
            root.update()
            time.sleep(0.01)
        if root_alive():
            root.update()


    def pointer_click(button, label):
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
            time.sleep(0.02)
        if not user32.SetCursorPos(x, y):
            raise ctypes.WinError(ctypes.get_last_error())
        target = int(user32.WindowFromPoint(POINT(x, y)) or 0)
        target_root = int(user32.GetAncestor(target, 2) or target)
        if target_root != root_hwnd:
            raise AssertionError(
                '%s pointer target %x is not viewer root %x'
                % (label, target_root, root_hwnd))
        time.sleep(0.25)
        user32.mouse_event(0x0002, 0, 0, 0, 0)
        time.sleep(0.35)
        user32.mouse_event(0x0004, 0, 0, 0, 0)
        outcome['events'].append({'action': label, 'screen_xy': [x, y],
                                  'input': 'Win32 mouse move/down-hold/up',
                                  'target_hwnd': target,
                                  'target_root_hwnd': target_root})
        pump(0.15)
        return clock_command_receipts[command_count:]

    pointer_target_ready = False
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
        closure = inspect.getclosurevars(command).nonlocals
        state = closure['state']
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

        if state['game_clock'] is None or not state['game_clock'].active:
            raise AssertionError('ordinary L1_3 session clock is not running')
        before_running = state['game_clock'].snapshot()
        pump(0.18)
        first_advance = state['game_clock'].snapshot()
        if first_advance == before_running:
            raise AssertionError('live clock did not advance before hold')
        ImageGrab.grab(bbox=(root.winfo_rootx(), root.winfo_rooty(),
                             root.winfo_rootx() + root.winfo_width(),
                             root.winfo_rooty() + root.winfo_height())).save(
                                 OUT / 'running.png')

        callbacks_before_hold = clock_callbacks
        hold_receipt = pointer_click(toggle, 'hold-1')
        if len(hold_receipt) != 1 or hold_receipt[0]['active'] is not False:
            raise AssertionError('real hold click did not invoke hold action')
        held_clock = state['game_clock']
        held_words = tuple(hold_receipt[0]['snapshot'])
        if held_clock.active or held_clock.snapshot() != held_words:
            raise AssertionError('held state disagrees with action-boundary receipt')
        if checkpoint.cget('state') != 'disabled':
            raise AssertionError('checkpoint became enabled while clock held')
        ImageGrab.grab(bbox=(root.winfo_rootx(), root.winfo_rooty(),
                             root.winfo_rootx() + root.winfo_width(),
                             root.winfo_rooty() + root.winfo_height())).save(
                                 OUT / 'held.png')
        pump(0.24)
        callbacks_while_held = clock_callbacks - callbacks_before_hold
        if callbacks_while_held < 2:
            raise AssertionError('existing 50ms timer did not continue polling while held')
        if state['game_clock'] is not held_clock:
            raise AssertionError('held polling replaced the same clock object')
        if state['game_clock'].snapshot() != held_words:
            raise AssertionError('calendar changed during held polling')
        if 'held' not in str(label.cget('text')):
            raise AssertionError('visible status did not report held state')

        resume_receipt = pointer_click(toggle, 'resume-1')
        if (len(resume_receipt) != 1 or resume_receipt[0]['active'] is not True
                or tuple(resume_receipt[0]['snapshot']) != held_words):
            raise AssertionError('resume did not rebase without an action-time date jump')
        pump(0.18)
        if state['game_clock'].snapshot() == held_words:
            raise AssertionError('clock did not advance after resume')
        if 'running' not in str(label.cget('text')):
            raise AssertionError('visible status did not report running state')

        second_hold_receipt = pointer_click(toggle, 'hold-2')
        if len(second_hold_receipt) != 1 or second_hold_receipt[0]['active'] is not False:
            raise AssertionError('second hold did not invoke hold action')
        second_hold = state['game_clock']
        second_words = tuple(second_hold_receipt[0]['snapshot'])
        if second_hold.active or second_hold.snapshot() != second_words:
            raise AssertionError('second held state mismatches boundary receipt')
        pump(0.16)
        if second_hold.snapshot() != second_words:
            raise AssertionError('second held interval changed calendar words')
        second_resume_receipt = pointer_click(toggle, 'resume-2')
        if (len(second_resume_receipt) != 1
                or second_resume_receipt[0]['active'] is not True):
            raise AssertionError('second resume did not reactivate clock')

        outcome['checks'] = {
            'scale': ARGS.scale,
            'running_advanced_before_hold': True,
            'first_hold_click_receipt_count': len(click_receipts),
            'live_clock_timer_callbacks_while_held': callbacks_while_held,
            'same_clock_object_while_held': True,
            'calendar_words_unchanged_during_hold': True,
            'held_status_visible': True,
            'checkpoint_disabled_while_held': True,
            'resume_rebased_without_date_jump': True,
            'clock_advanced_after_resume': True,
            'second_hold_resume_cycle': True,
            'clock_status_after_resume': str(label.cget('text')),
            'first_hold_snapshot': held_words,
            'post_resume_snapshot': state['game_clock'].snapshot(),
            'tk_callback_exceptions': errors,
        }
        if len(click_receipts) < 4:
            raise AssertionError('real Tk Button-1 receipts missing for clock actions')
    except BaseException as exc:
        outcome['failure'] = ''.join(traceback.format_exception(exc))
    finally:
        try:
            if root_alive():
                if pointer_target_ready:
                    try:
                        pointer_click(visible_button('Quit viewer'), 'quit')
                    except BaseException:
                        pass
                if root_alive():
                    root.attributes('-topmost', False)
                    root.destroy()
            pump(0.1)
        except BaseException as exc:
            outcome['cleanup']['tk_error'] = repr(exc)
            try:
                if root_alive():
                    root.destroy()
            except BaseException:
                pass
        try:
            user32.SetCursorPos(int(cursor_before.x), int(cursor_before.y))
            if foreground_before:
                user32.SetForegroundWindow(foreground_before)
            outcome['cleanup']['root_destroyed'] = not root_alive()
            outcome['cleanup']['destroy_event_seen'] = destroy_state['destroyed']
            outcome['cleanup']['foreground_restored'] = (
                int(user32.GetForegroundWindow() or 0) == foreground_before)
            cursor_after = POINT()
            user32.GetCursorPos(ctypes.byref(cursor_after))
            outcome['cleanup']['cursor_restored'] = (
                int(cursor_after.x), int(cursor_after.y)) == (
                    int(cursor_before.x), int(cursor_before.y))
        except BaseException as exc:
            outcome['cleanup']['restore_error'] = repr(exc)
        outcome['cleanup']['callback_errors'] = errors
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
if (not outcome.get('cleanup', {}).get('root_destroyed')
        or not outcome.get('cleanup', {}).get('cursor_restored')
        or not outcome.get('cleanup', {}).get('foreground_restored')
        or outcome.get('cleanup', {}).get('callback_errors')):
    raise SystemExit('Tk consumer cleanup gate failed: %r' % outcome['cleanup'])
print(json.dumps(outcome, ensure_ascii=False, indent=2))
