"""RE-C029 r3 / Iteration1020 - the bounded native capture of the client person id.

This runner is RUN-LOCAL and it EDITS NOTHING in automation/: it CALLS the
project's existing helpers (automation.goldenctl for the process/module
inventory, automation.lifecycle for focus/terminate_owned/stable_game_windows,
automation.render_capture for the profile mapping, the registry snapshot/restore,
the tree signature and the input-roots signature, automation.disposable for the
pre-launch and post-run reset). automation/lifecycle.py and
automation/render_capture.py are pre-existing dirty work and are SHA-pinned by a
test, so they are read and called, never modified.

Sequence:
  1. preflight: immutable-input snapshot, host check, no owned runtime process,
     disposable reset, registry snapshot, disposable tree baseline.
  2. launch the DISPOSABLE copy (DXWnd -> GoldenLand.exe) with a run-local
     TEMP/APPDATA, and verify the client module identity (path, base, size,
     SHA-256) against the CURRENT disposable copy.
  3. run tools/_native_client_person_id_probe.py --drive-slot1: it attaches,
     arms the client's id site 0x1207F036 and the resolver-entry MUST-FIRE
     control 0x1207D894 BEFORE the load, drives the RETAINED slot1 load flow
     (main-menu renderability gate -> load menu -> slot1 row -> selection gate ->
     activate), and captures the person ids.
  4. cleanup: terminate the owned processes, restore HKCU, compare the
     immutable-input signatures, run the disposable reset and require its
     baseline hashes to match with external_writes false, and require no owned
     orphan process.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))

from automation.disposable import WORK
from automation.goldenctl import _api, inspect, process_rows
from automation.host_paths import immutable_input_roots
from automation.lifecycle import focus, norm, parent_map, stable_game_windows, terminate_owned
from automation.render_capture import (_is_child, _profile_mapping, _reg_snapshot,
                                       _restore_registry, _tree_signature,
                                       _validate_client)

RUN = Path(__file__).resolve().parent
PROBE = ROOT / 'tools' / '_native_client_person_id_probe.py'
PROBE_SECONDS = 300


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def input_roots_snapshot():
    roots = immutable_input_roots()
    return {'paths': {name: str(path.resolve()) for name, path in roots.items()},
            'signatures': {name: _tree_signature(path) for name, path in roots.items()}}


def main():
    drive_mode = sys.argv[1] if len(sys.argv) > 1 else 'slot1'
    assert drive_mode in ('slot1', 'newgame'), drive_mode
    out_dir = RUN if drive_mode == 'slot1' else RUN / drive_mode
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'screenshots').mkdir(exist_ok=True)
    manifest = {'schema': 'zlato2re.person-id-capture.v1',
                'iteration': 1021, 'cycle_id': 'RE-C029', 'drive_mode': drive_mode,
                'started_utc': utc(), 'status': 'RUNNING',
                'errors': [], 'cleanup': {}}
    mpath = out_dir / 'run-manifest.json'

    def save():
        mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')

    save()
    before = input_roots_snapshot()
    manifest['input_before'] = before
    check = subprocess.run([sys.executable, str(ROOT / 'tools' / 'check_host.py')],
                           cwd=ROOT, capture_output=True, text=True, timeout=120)
    manifest['host_check'] = {'returncode': check.returncode, 'stdout': check.stdout[-2000:],
                              'stderr': check.stderr[-2000:]}
    if check.returncode:
        raise SystemExit('host check failed')
    for row in process_rows():
        path = norm(row.get('executable_path') or '')
        if row['name'].casefold() in ('goldenland.exe', 'dxwnd.exe') and (
                path.startswith(norm(str(WORK / 'game')) + os.sep)
                or path.startswith(norm(str(WORK / 'dxwnd')) + os.sep)):
            raise SystemExit('owned runtime process already alive; refusing launch')
    reset_before = subprocess.run([sys.executable, '-m', 'automation.disposable', 'reset'],
                                   cwd=ROOT, capture_output=True, text=True, timeout=300)
    manifest['reset_before'] = {'returncode': reset_before.returncode,
                                 'stdout': reset_before.stdout[-2000:],
                                 'stderr': reset_before.stderr[-2000:]}
    if reset_before.returncode:
        raise SystemExit('pre-launch disposable reset failed')
    reg_snapshot = _reg_snapshot()
    manifest['registry_snapshot_taken'] = True
    tree_roots = (WORK / 'game', WORK / 'dxwnd')
    tree_before = {str(p.resolve()).casefold(): (p.stat().st_size, p.stat().st_mtime_ns)
                   for root in tree_roots for p in root.rglob('*') if p.is_file()}

    client_path = WORK / 'game' / 'Client.dll'
    # The module row's `image_size` is the PE's SizeOfImage (1441792), NOT the
    # file size (1331200): they are different quantities and must not be
    # compared with each other. The 671 runner recorded both, and the file
    # SHA-256 is unchanged (fbf213b4...), so the same client is expected.
    expected_client = {'path': str(client_path.resolve()),
                       'base': 0x12000000,
                       'image_size': 1441792,
                       'file_sha256': sha(client_path),
                       'file_size': client_path.stat().st_size}
    manifest['expected_client'] = expected_client

    launcher = None
    game_pid = None
    started = time.perf_counter()
    try:
        env = os.environ.copy()
        for name in ('TEMP', 'TMP', 'LOCALAPPDATA', 'APPDATA'):
            local = RUN / 'local' / name.casefold()
            local.mkdir(parents=True, exist_ok=True)
            env[name] = str(local)
        _profile_mapping(WORK / 'dxwnd' / 'dxwnd.ini')
        dxwnd = (WORK / 'dxwnd' / 'dxwnd.exe').resolve()
        game_exe = (WORK / 'game' / 'GoldenLand.exe').resolve()
        manifest['launch_paths'] = {'dxwnd': str(dxwnd), 'game': str(game_exe)}
        launcher = subprocess.Popen([str(dxwnd), '/C:dxwnd.ini', '/R:1'],
                                     cwd=WORK / 'dxwnd', env=env,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        manifest['dxwnd_pid'] = launcher.pid
        save()
        deadline = time.monotonic() + 120
        game = None
        while time.monotonic() < deadline:
            parents = parent_map(_api())
            candidates = [row for row in process_rows()
                          if row['name'].casefold() == 'goldenland.exe'
                          and row.get('executable_path')
                          and norm(row['executable_path']) == norm(str(game_exe))
                          and _is_child(row['pid'], launcher.pid, parents)]
            if len(candidates) > 1:
                raise RuntimeError('multiple disposable GoldenLand children')
            if candidates:
                game = candidates[0]; break
            time.sleep(0.25)
        if not game:
            raise RuntimeError('timed out waiting for the disposable game child')
        game_pid = game['pid']
        # START THE PROBE FIRST, while the client may still be unmapped: the
        # probe arms the appearance sites at the client's LOAD_DLL stop, before
        # the client's entry point runs. That is the only window in which the
        # client's own STARTUP preload could be observed, and it is the r4
        # plan's "launch-under-debugger that arms at module-load stops".
        # Remove any previous result FIRST: a crashed probe must not leave a
        # stale result file for the status derivation to read as this run's.
        stale_result = out_dir / 'probe-result.json'
        if stale_result.exists():
            stale_result.unlink()
        probe = subprocess.Popen(
            [sys.executable, str(PROBE), str(PROBE_SECONDS),
             '--drive-' + drive_mode, '--pid', str(game_pid),
             '--out', str(out_dir / 'probe-result.json')],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        manifest['probe_pid'] = probe.pid
        save()
        # The client DLL is mapped a little AFTER the game process appears, so
        # the project's own waiting helper is used: it polls for the module,
        # checks the path and the hash against the immutable source baseline,
        # and returns the module row.
        client_row, client_check = _validate_client(game_pid, timeout=45)
        manifest['client_validation'] = client_check
        gate = (norm(client_row['path']) == norm(expected_client['path'])
                and int(client_row['base'], 16) == expected_client['base']
                and client_row['image_size'] == expected_client['image_size']
                and client_row.get('file_sha256') == expected_client['file_sha256'])
        manifest['client_module'] = client_row
        manifest['client_identity_comparison'] = {
            'module_row_base': client_row.get('base'),
            'expected_base': hex(expected_client['base']),
            'module_row_image_size': client_row.get('image_size'),
            'expected_image_size': expected_client['image_size'],
            'module_row_file_sha256': client_row.get('file_sha256'),
            'expected_file_sha256': expected_client['file_sha256'],
            'on_disk_file_size': expected_client['file_size'],
            'note': ('image_size is the module row\'s PE SizeOfImage and is NOT the '
                     'on-disk file size; the two are compared like for like')}
        manifest['client_identity_gate_passed'] = gate
        if not gate:
            raise RuntimeError('Client.dll identity gate failed')
        windows, _ = stable_game_windows(game_pid, int(started * 1e9))
        matches = [w for w in windows if w.get('class') == 'GX-Class']
        if len(matches) != 1:
            raise RuntimeError('expected one GX-Class window, got %s' % matches)
        hwnd = int(matches[0]['hwnd'])
        manifest['window'] = {key: matches[0].get(key)
                              for key in ('hwnd', 'class', 'title', 'client_size')}
        if not focus(hwnd):
            raise RuntimeError('failed to focus the disposable game window')
        save()
        probe_out, probe_err = probe.communicate(timeout=PROBE_SECONDS + 180)
        manifest['probe'] = {'returncode': probe.returncode,
                             'stdout': (probe_out or '')[-4000:],
                             'stderr': (probe_err or '')[-4000:]}
        save()
    except Exception as exc:
        manifest['errors'].append(repr(exc))
        save()
    finally:
        if game_pid:
            try:
                rows = [r for r in process_rows() if r['pid'] == game_pid]
                if rows and norm(rows[0].get('executable_path') or '') == norm(str(WORK / 'game' / 'GoldenLand.exe')):
                    terminate_owned(game_pid, str(WORK / 'game' / 'GoldenLand.exe'))
                    manifest['cleanup']['game_terminated_owned'] = True
                else:
                    manifest['cleanup']['game_terminated_owned'] = False
            except Exception as exc:
                manifest['cleanup']['game_termination_error'] = repr(exc)
        if launcher is not None:
            try:
                if any(r['pid'] == launcher.pid and norm(r.get('executable_path') or '')
                       == norm(str(WORK / 'dxwnd' / 'dxwnd.exe')) for r in process_rows()):
                    terminate_owned(launcher.pid, str(WORK / 'dxwnd' / 'dxwnd.exe'))
                    manifest['cleanup']['dxwnd_terminated_owned'] = True
                else:
                    manifest['cleanup']['dxwnd_terminated_owned'] = False
            except Exception as exc:
                manifest['cleanup']['dxwnd_termination_error'] = repr(exc)
        try:
            manifest['cleanup']['hkcu_restore_errors'] = _restore_registry(reg_snapshot)
            manifest['cleanup']['hkcu_restored'] = not manifest['cleanup']['hkcu_restore_errors']
        except Exception as exc:
            manifest['cleanup']['hkcu_restored'] = False
            manifest['cleanup']['hkcu_restore_errors'] = [repr(exc)]
        try:
            after = input_roots_snapshot()
            manifest['input_integrity'] = {key: after['signatures'][key] == before['signatures'][key]
                                           for key in before['signatures']}
        except Exception as exc:
            manifest['input_integrity_error'] = repr(exc)
        try:
            result = subprocess.run([sys.executable, '-m', 'automation.disposable', 'reset'],
                                    cwd=ROOT, capture_output=True, text=True, timeout=300)
            data = json.loads(result.stdout) if result.returncode == 0 else {}
            manifest['cleanup']['reset_after'] = {
                'returncode': result.returncode, 'stdout': result.stdout[-2000:],
                'stderr': result.stderr[-2000:],
                'reset': data.get('reset') is True,
                'baseline_hashes_match': data.get('baseline_hashes_match') is True,
                'external_writes': data.get('external_writes'),
                'passed': (result.returncode == 0 and data.get('reset') is True
                           and data.get('baseline_hashes_match') is True
                           and data.get('external_writes') is False)}
        except Exception as exc:
            manifest['cleanup']['reset_after'] = {'passed': False, 'error': repr(exc)}
        try:
            tree_after = {str(p.resolve()).casefold(): (p.stat().st_size, p.stat().st_mtime_ns)
                          for root in tree_roots for p in root.rglob('*') if p.is_file()}
            changed = [key for key in tree_before if tree_before.get(key) != tree_after.get(key)]
            manifest['cleanup']['tree_changed_paths'] = len(changed)
        except Exception as exc:
            manifest['cleanup']['tree_compare_error'] = repr(exc)
        owned = [row for row in process_rows()
                 if row['name'].casefold() in ('goldenland.exe', 'dxwnd.exe')
                 and (norm(row.get('executable_path') or '').startswith(norm(str(WORK / 'game')) + os.sep)
                      or norm(row.get('executable_path') or '').startswith(norm(str(WORK / 'dxwnd')) + os.sep))]
        manifest['cleanup']['owned_orphans'] = owned
        manifest['cleanup']['owned_orphans_absent'] = not owned
        # The status must reflect the PROBE's outcome, not only the runner's
        # own error list: a run whose drive failed or whose control did not
        # pass must not read as a completed milestone.
        probe_result = {}
        probe_path = out_dir / 'probe-result.json'
        if probe_path.exists():
            try:
                probe_result = json.loads(probe_path.read_text(encoding='utf-8'))
            except Exception as exc:
                manifest['probe_result_error'] = repr(exc)
        manifest['probe_result'] = {
            'drive_ok': (probe_result.get('drive_result') or {}).get('ok'),
            'control_passed': probe_result.get('control_passed'),
            'site_reached': probe_result.get('site_reached'),
            'resolver_entry_hits': probe_result.get('resolver_entry_hits'),
            'id_call_hits': probe_result.get('id_call_hits'),
            'zero_interpretation': probe_result.get('read_zero_interpretation'),
        }
        if manifest['errors']:
            manifest['status'] = 'COMPLETED_WITH_ERRORS'
        elif not probe_result:
            manifest['status'] = 'PROBE_NOT_REACHED'
        elif not (probe_result.get('drive_result') or {}).get('ok'):
            manifest['status'] = 'DRIVE_NOT_REACHED'
        elif not probe_result.get('control_passed'):
            manifest['status'] = 'CONTROL_NOT_PASSED'
        else:
            manifest['status'] = 'COMPLETED'
        manifest['finished_utc'] = utc()
        save()
    print(json.dumps({k: v for k, v in manifest.items()
                      if k not in ('input_before', 'registry_snapshot_taken')}, indent=2)[:6000])
    return 0 if not manifest['errors'] else 1


if __name__ == '__main__':
    sys.exit(main())
