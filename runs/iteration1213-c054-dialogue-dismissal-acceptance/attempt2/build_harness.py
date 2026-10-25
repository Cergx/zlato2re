from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from automation.host_paths import assert_writable_target, resolve_host_path

ROOT = resolve_host_path('project_root', must_exist=True).resolve()
OUT = Path(__file__).resolve().parent
assert_writable_target(OUT, label='C054 Iteration1213 attempt2 output')
BASE = ROOT / 'runs' / 'iteration1213-c054-dialogue-dismissal-acceptance' / 'viewer_verify.py'
assert BASE.is_file(), BASE
source = BASE.read_text(encoding='utf-8')


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise AssertionError('%s anchor count=%d' % (label, count))
    return text.replace(old, new, 1)


old_callbacks = """    def capture_page_callbacks():
        captured = {}
        for label, button in (
                ('dismiss', live_button('Dismiss unanswered initial Kotar page')),
                ('reply', live_choice(0x3551)),
                ('start', live_button('Start admitted Kotar'))):
            index = next(i for i, candidate in enumerate(buttons) if candidate is button)
            command = button_commands[index]
            if not callable(command):
                raise AssertionError('missing %s command closure' % label)
            captured[label] = command
        return captured
"""
new_callbacks = """    def capture_page_callbacks():
        captured = {'start': start_command}
        if not callable(start_command):
            raise AssertionError('missing original start command closure')
        for label, button in (
                ('dismiss', live_button('Dismiss unanswered initial Kotar page')),
                ('reply', live_choice(0x3551))):
            index = next(i for i, candidate in enumerate(buttons) if candidate is button)
            command = button_commands[index]
            if not callable(command):
                raise AssertionError('missing %s command closure' % label)
            captured[label] = command
        return captured
"""
source = replace_once(source, old_callbacks, new_callbacks,
                      'capture original start closure before its widget is destroyed')

old_failure_handlers = """    def guarded(fn):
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
"""
new_failure_handlers = """    def cancel_route_timers():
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
"""
source = replace_once(source, old_failure_handlers, new_failure_handlers,
                      'cancel app after callbacks on exceptional harness exit')

source = replace_once(
    source,
    """    'attempt': 1,
""",
    """    'attempt': 2,
""",
    'distinct runtime attempt metadata')
source = replace_once(
    source,
    """    'base_harness': 'runs/iteration1212-c054-dialogue-dismissal-acceptance/viewer_verify.py',
    'base_harness_sha256': sha256(ROOT / 'runs' / 'iteration1212-c054-dialogue-dismissal-acceptance' /
                                   'viewer_verify.py'),
""",
    """    'base_harness': 'runs/iteration1213-c054-dialogue-dismissal-acceptance/viewer_verify.py',
    'base_harness_sha256': sha256(ROOT / 'runs' / 'iteration1213-c054-dialogue-dismissal-acceptance' /
                                   'viewer_verify.py'),
""",
    'attempt1 harness provenance')

harness_path = OUT / 'viewer_verify.py'
assert_writable_target(harness_path, label='C054 Iteration1213 attempt2 Tk harness')
harness_path.write_text(source, encoding='utf-8', newline='\n')
compile(source, str(harness_path), 'exec')
print({'harness': harness_path.relative_to(ROOT).as_posix(),
       'sha256': hashlib.sha256(harness_path.read_bytes()).hexdigest(),
       'bytes': harness_path.stat().st_size,
       'base': BASE.relative_to(ROOT).as_posix(),
       'base_sha256': hashlib.sha256(BASE.read_bytes()).hexdigest()})
