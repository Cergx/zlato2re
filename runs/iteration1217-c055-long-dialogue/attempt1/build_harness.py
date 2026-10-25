from __future__ import annotations

import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from automation.host_paths import assert_writable_target, resolve_host_path

ROOT = resolve_host_path('project_root', must_exist=True).resolve()
OUT = Path(__file__).resolve().parent
assert_writable_target(OUT, label='C054 Iteration1215 attempt1 output')
OUT.mkdir(parents=True, exist_ok=True)
BASE = ROOT / 'runs' / 'iteration1214-c054-dialogue-dismissal-acceptance' / 'attempt5' / 'viewer_verify.py'
PIN_BASE = ROOT / 'runs' / 'iteration1214-c054-dialogue-dismissal-acceptance' / 'attempt5' / 'pin_sources.py'
assert BASE.is_file(), BASE
assert PIN_BASE.is_file(), PIN_BASE
for filename in ('viewer_verify.py', 'pin_sources.py', 'manifest.json', 'pre-run-pins.json'):
    if (OUT / filename).exists():
        raise FileExistsError(OUT / filename)


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise AssertionError('%s anchor count=%d' % (label, count))
    return text.replace(old, new, 1)


source = BASE.read_text(encoding='utf-8')
source = replace_once(source, 'import copy\n',
                      'import copy\nimport ctypes\nfrom ctypes import wintypes\n',
                      'Win32 original foreground identity APIs')
source = replace_once(
    source,
    "restore_user32.GetForegroundWindow.restype = ctypes.c_void_p\n",
    "restore_user32.GetForegroundWindow.restype = ctypes.c_void_p\n"
    "restore_user32.GetWindowThreadProcessId.argtypes = (\n"
    "    wintypes.HWND, ctypes.POINTER(wintypes.DWORD))\n"
    "restore_user32.GetWindowThreadProcessId.restype = wintypes.DWORD\n",
    'configure 64-bit HWND owner lookup before any viewer launch')
source = replace_once(
    source,
    "restore_user32.GetForegroundWindow.restype = ctypes.c_void_p\n",
    "restore_user32.GetForegroundWindow.restype = ctypes.c_void_p\n"
    "restore_user32.GetWindowThreadProcessId.argtypes = (\n"
    "    wintypes.HWND, ctypes.POINTER(wintypes.DWORD))\n"
    "restore_user32.GetWindowThreadProcessId.restype = wintypes.DWORD\n",
    'configure 64-bit HWND owner lookup before any viewer launch')
source = replace_once(
    source,
    'from replay import input_play  # noqa: E402\n',
    'from automation.goldenctl import process_rows  # noqa: E402\nfrom replay import input_play  # noqa: E402\n',
    'reuse the host process identity inventory')
source = replace_once(source, 'active_scale = None\n',
                      'active_scale = None\nforeground_return_identity = None\n',
                      'route original owner identity state')
source = replace_once(
    source,
    'def capture_button(self, *args, **kwargs):\n',
    '''def capture_foreground_identity(user32, hwnd):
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
''',
    'capturing foreground window owner identity through goldenctl')
source = replace_once(
    source,
    '    foreground_before = int(foreground_return_hwnd or 0)\n',
    '    foreground_before = int(foreground_return_hwnd or 0)\n'
    '    foreground_identity_before = copy.deepcopy(foreground_return_identity)\n',
    'recording pre-launch foreground process identity in route')
source = replace_once(
    source,
    '    mainloop_returned = False\n',
    "    foreground_restore = {'status': 'not_attempted'}\n"
    '    foreground_after_identity = None\n'
    '    foreground_restored = False\n'
    '    mainloop_returned = False\n',
    'foreground restore receipt defaults')
source = replace_once(
    source,
    '''        try:
            if foreground_before and user32.GetForegroundWindow():
                user32.SetForegroundWindow(foreground_before)
        except Exception as error:
            errors.append('foreground cleanup: %r' % (error,))

    cursor_after = cursor_position()
    foreground_after = int(user32.GetForegroundWindow() or 0)
''',
    '''        try:
            if not foreground_before:
                foreground_restore = {
                    'status': 'refused_no_original_foreground_hwnd'}
            elif not isinstance(foreground_identity_before, dict) or \\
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
''',
    'identity-bound restore with immediate owner revalidation and post-check')
source = replace_once(
    source,
    "        'foreground_before': foreground_before,\n"
    "        'foreground_after': foreground_after,\n"
    "        'foreground_restored': (not foreground_before\n"
    "                                or foreground_after == foreground_before),\n",
    "        'foreground_before': foreground_before,\n"
    "        'foreground_after': foreground_after,\n"
    "        'foreground_before_identity': foreground_identity_before,\n"
    "        'foreground_after_identity': foreground_after_identity,\n"
    "        'foreground_restore': foreground_restore,\n"
    "        'foreground_restored': foreground_restored,\n",
    'recording complete original foreground identity lifecycle')
source = replace_once(
    source,
    "    'schema': 1, 'iteration': 1214, 'cycle': 'RE-C054 r2/G1',\n",
    "    'schema': 1, 'iteration': 1215, 'cycle': 'RE-C054 r3/G1',\n",
    'fresh route manifest iteration identity')
source = replace_once(source, 'Iteration1214 C054 route timed out',
                      'Iteration1215 C054 route timed out',
                      'fresh timeout identification')
source = replace_once(
    source,
    '            foreground_return_hwnd = int(restore_user32.GetForegroundWindow() or 0)\n',
    '            foreground_return_hwnd = int(restore_user32.GetForegroundWindow() or 0)\n'
    '            foreground_return_identity = capture_foreground_identity(\n'
    '                restore_user32, foreground_return_hwnd)\n',
    'capture original foreground identity before viewer construction')
source = replace_once(source, "    'iteration': 1214,\n",
                      "    'iteration': 1215,\n", 'top-level manifest iteration')
source = replace_once(source, "    'cycle': 'RE-C054 r2/G1',\n",
                      "    'cycle': 'RE-C054 r3/G1',\n", 'top-level manifest cycle')
source = replace_once(source, "    'attempt': 5,\n",
                      "    'attempt': 1,\n", 'fresh attempt metadata')
source = replace_once(
    source,
    "    'scope': ('Two-scale actual-pointer C054 initial-page dismissal/re-entry, later reply and earned close, '\n"
    "              'clear-edge ablation/restoration, required-source refusal/recovery, resource-scene invalidation, '\n"
    "              'callback safety, HWND/PID-bound inputs and clean viewer exit; PORT_ONLY, not native gameplay.'),\n",
    "    'scope': ('Two-scale actual-pointer C054 initial-page dismissal/re-entry, later reply and earned close, '\n"
    "              'clear-edge ablation/restoration, required-source refusal/recovery, resource-scene invalidation, '\n"
    "              'callback safety, HWND/PID-bound inputs and identity-bound original foreground restoration; '\n"
    "              'clean viewer exit; PORT_ONLY, not native gameplay.'),\n",
    'record identity-bound scope without overstating native behavior')
# Replace the original scope tail now split by the first substitution.
source = replace_once(
    source,
    "        'pre_input_hwnd_pid_and_pointer_receipts': True,\n",
    "        'pre_input_hwnd_pid_and_pointer_receipts': True,\n"
    "        'original_foreground_owner_identity_captured_revalidated_and_postchecked': True,\n",
    'record identity acceptance assertion')
source = replace_once(
    source,
    "        'pre_input_hwnd_pid_bound_actual_pointer_actions': True,\n",
    "        'pre_input_hwnd_pid_bound_actual_pointer_actions': True,\n"
    "        'original_foreground_identity_bound_restore': True,\n",
    'record identity route assertion')
source = replace_once(
    source,
    "            'replay/pak_reader.py')},\n",
    "            'replay/pak_reader.py', 'automation/goldenctl.py')},\n",
    'pin host process identity helper in manifest')
source = replace_once(
    source,
    "    'base_harness': 'runs/iteration1214-c054-dialogue-dismissal-acceptance/attempt4/viewer_verify.py',\n"
    "    'base_harness_sha256': sha256(ROOT / 'runs' / 'iteration1214-c054-dialogue-dismissal-acceptance' /\n"
    "                                   'attempt4' / 'viewer_verify.py'),\n",
    "    'base_harness': 'runs/iteration1214-c054-dialogue-dismissal-acceptance/attempt5/viewer_verify.py',\n"
    "    'base_harness_sha256': sha256(ROOT / 'runs' / 'iteration1214-c054-dialogue-dismissal-acceptance' /\n"
    "                                   'attempt5' / 'viewer_verify.py'),\n",
    'record attempt5 as exact harness base')

# Patch the scope and claim text independently so the manifest cannot imply native behavior.
source = replace_once(
    source,
    "        'cursor_and_foreground_restored': True,\n",
    "        'cursor_and_foreground_restored': True,\n"
    "        'original_foreground_process_identity_revalidated': True,\n",
    'assert identity-bound foreground result')
source = replace_once(
    source,
    "        'mainloop_return_root_destroyed_cursor_foreground_restored': True,\n",
    "        'mainloop_return_root_destroyed_cursor_foreground_restored': True,\n"
    "        'original_foreground_process_identity_revalidated': True,\n",
    'assert route identity-bound foreground result')
source = replace_once(
    source,
    "                      'foreground_restored': value['foreground_restored'],\n",
    "                      'foreground_restored': value['foreground_restored'],\n"
    "                      'foreground_restore': value['foreground_restore'],\n",
    'print foreground identity evidence')

harness_path = OUT / 'viewer_verify.py'
assert_writable_target(harness_path, label='C054 Iteration1215 attempt1 Tk harness')
harness_path.write_text(source, encoding='utf-8', newline='\n')
compile(source, str(harness_path), 'exec')

pin_source = PIN_BASE.read_text(encoding='utf-8')
pin_source = replace_once(
    pin_source,
    "BASE_HARNESS = PROJECT / 'runs' / 'iteration1214-c054-dialogue-dismissal-acceptance' / 'attempt4' / 'viewer_verify.py'\n",
    "BASE_HARNESS = PROJECT / 'runs' / 'iteration1214-c054-dialogue-dismissal-acceptance' / 'attempt5' / 'viewer_verify.py'\n",
    'pin the actual retained attempt5 base harness')
pin_source = replace_once(pin_source, "    'replay/travel.py',\n",
                          "    'replay/travel.py', 'automation/goldenctl.py',\n",
                          'pin existing process identity implementation')
pin_source = replace_once(
    pin_source,
    "        'builder_sha256': digest_path(OUT / 'build_harness.py'),\n",
    "        'builder_sha256': digest_path(OUT / 'build_harness.py'),\n"
    "        'pin_script_sha256': digest_path(OUT / 'pin_sources.py'),\n",
    'pin the execution-time pin script')
pin_source = replace_once(
    pin_source,
    "    compared = ('source_hashes', 'archive_hashes', 'member_hashes',\n"
    "                'builder_sha256', 'harness_sha256', 'base_harness_sha256')\n",
    "    compared = ('source_hashes', 'archive_hashes', 'member_hashes',\n"
    "                'builder_sha256', 'pin_script_sha256', 'harness_sha256',\n"
    "                'base_harness_sha256')\n",
    'compare pin script before and after')
pin_source = pin_source.replace('C054 Iteration1214 attempt5',
                                'C054 Iteration1215 attempt1')
pin_path = OUT / 'pin_sources.py'
assert_writable_target(pin_path, label='C054 Iteration1215 attempt1 pin script')
pin_path.write_text(pin_source, encoding='utf-8', newline='\n')
compile(pin_source, str(pin_path), 'exec')
print({'harness': harness_path.relative_to(ROOT).as_posix(),
       'harness_sha256': hashlib.sha256(harness_path.read_bytes()).hexdigest(),
       'pin_script': pin_path.relative_to(ROOT).as_posix(),
       'base_harness': BASE.relative_to(ROOT).as_posix(),
       'base_harness_sha256': hashlib.sha256(BASE.read_bytes()).hexdigest(),
       'iteration': 1215, 'cycle': 'RE-C054 r3/G1', 'attempt': 1})
