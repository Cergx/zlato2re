"""Actual CLI checkpoint writer and distinct fresh-reader acceptance for Iter1299."""
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.host_paths import assert_writable_target
from replay.dialogue_entry import zemfira_target_marker


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def sha256(payload):
    return hashlib.sha256(payload).hexdigest()


def json_records(output, label, trailing_period=False):
    records = []
    for line in output.splitlines():
        if label not in line:
            continue
        payload = line.split(label, 1)[1]
        if trailing_period:
            require(payload.endswith('.'), 'missing period after %s JSON' % label)
            payload = payload[:-1]
        records.append(json.loads(payload))
    return records


def inspect_records(output):
    override_rows = []
    roster_rows = []
    delivery_rows = []
    for line in output.splitlines():
        if 'Session overrides: ' in line:
            payload = line.split('Session overrides: ', 1)[1]
            require(payload.endswith('.'), 'malformed session override inspection')
            override_rows.append(ast.literal_eval(payload[:-1]))
        if 'Admitted party roster: ' in line:
            roster_rows.append(line.split('Admitted party roster: ', 1)[1].split(
                ' (companion count ', 1)[0])
        if 'Delivery: ' in line:
            match = re.fullmatch(
                r'Delivery: active=(True|False) generation=(\d+); '
                r'presentation closed=(True|False) cached_id=(None|\d+) '
                r'mirror_id=(None|\d+)\.', line)
            require(match is not None, 'malformed delivery inspection: %s' % line)
            delivery_rows.append({
                'active': match.group(1) == 'True',
                'generation': int(match.group(2)),
                'presentation_closed': match.group(3) == 'True',
                'cached_id': None if match.group(4) == 'None' else int(match.group(4)),
                'mirror_id': None if match.group(5) == 'None' else int(match.group(5)),
            })
    return {
        'movement': json_records(output, 'Movement (read-only): ', True),
        'marker': json_records(
            output, 'Target marker (PORT_ONLY; derived from current camera): ', True),
        'policy': json_records(output, 'Stored policy/readback: ', True),
        'page': json_records(output, 'Current page payload: '),
        'overrides': override_rows,
        'roster': roster_rows,
        'delivery': delivery_rows,
    }


def persist_streams(attempt_dir, label, text):
    path = attempt_dir / (label + '.txt')
    path.write_text(text, encoding='utf-8', newline='')
    return str(path)


def run_cli(label, arguments, commands, attempt_dir):
    argv = [sys.executable, '-B', '-m', 'replay.zemfira_terminal', *arguments]
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    child = subprocess.Popen(
        argv, cwd=str(ROOT), env=environment,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding='utf-8')
    timed_out = False
    try:
        stdout, stderr = child.communicate(commands, timeout=180)
    except subprocess.TimeoutExpired:
        child.kill()
        stdout, stderr = child.communicate()
        timed_out = True
    streams = {
        'stdin': persist_streams(attempt_dir, label + '.stdin', commands),
        'stdout': persist_streams(attempt_dir, label + '.stdout', stdout),
        'stderr': persist_streams(attempt_dir, label + '.stderr', stderr),
    }
    return {
        'label': label,
        'argv': argv,
        'stdin': commands,
        'stdin_sha256': sha256(commands.encode('utf-8')),
        'stdout_sha256': sha256(stdout.encode('utf-8')),
        'stderr_sha256': sha256(stderr.encode('utf-8')),
        'stdout_bytes': len(stdout.encode('utf-8')),
        'stderr_bytes': len(stderr.encode('utf-8')),
        'returncode': child.returncode,
        'pid': child.pid,
        'cwd': str(ROOT),
        'environment_overrides': {'PYTHONIOENCODING': 'utf-8'},
        'timed_out': timed_out,
        'streams': streams,
        '_stdout': stdout,
        '_stderr': stderr,
    }


def public_process(process):
    return {key: value for key, value in process.items()
            if not key.startswith('_')}


def main():
    invocation_cwd = Path.cwd().resolve()
    require(invocation_cwd != ROOT, 'run acceptance from a foreign working directory')
    attempt_number = 1
    while (RUN / ('attempt%d' % attempt_number)).exists():
        attempt_number += 1
    attempt_dir = RUN / ('attempt%d' % attempt_number)
    assert_writable_target(attempt_dir, label='Iter1299 attempt output')
    attempt_dir.mkdir(parents=True, exist_ok=False)
    checkpoint = attempt_dir / 'settled-boundary.json'
    assert_writable_target(checkpoint, label='Iter1299 checkpoint output')

    report = {
        'iteration': 1299,
        'cycle_id': 'RE-C073',
        'attempt': attempt_number,
        'status': 'RUNNING',
        'root': str(ROOT),
        'invocation_cwd': str(invocation_cwd),
        'foreign_empty_cwd': None,
        'processes': [],
        'checks': {},
        'limits': [
            'Checkpoint format/profile and save/load codec remain unchanged.',
            'This is calculated PORT_ONLY continuity, not a native save or whole-world restore.',
            'The CLI does not expose entry_count; the focused session test checks that local counter reset separately.',
        ],
    }
    foreign_cwd = None
    foreign_tmp = None
    try:
        foreign_tmp = tempfile.TemporaryDirectory(
            prefix='zlato2re-iter1299-cwd-', dir=str(invocation_cwd))
        foreign_cwd = Path(foreign_tmp.name)
        os.chdir(foreign_cwd)
        require(list(foreign_cwd.iterdir()) == [],
                'dedicated foreign working directory was not empty at start')

        writer_input = '\n'.join((
            '3', '1', '1', 'walk 514 331', 'pan -20 0',
            'inspect', 'save', 'inspect', 'quit')) + '\n'
        writer = run_cli(
            'writer', ['--checkpoint-path', str(checkpoint)],
            writer_input, attempt_dir)
        report['processes'].append(public_process(writer))
        require(writer['returncode'] == 0 and not writer['timed_out'],
                'writer CLI failed: %s' % writer['_stderr'])
        require(writer['_stderr'] == '', 'writer wrote stderr')
        writer_output = writer['_stdout']
        require(writer_output.count('Saved ') == 1
                and 'Saved ' in writer_output,
                'ordinary save command did not publish exactly one checkpoint')
        require('Walk intermediate state (PORT_ONLY): ' in writer_output
                and 'Walk settled arrival (PORT_ONLY): ' in writer_output,
                'writer did not expose genuine intermediate and settled walk states')
        writer_rows = inspect_records(writer_output)
        require(len(writer_rows['movement']) == 2
                and len(writer_rows['marker']) == 2
                and len(writer_rows['policy']) == 2
                and len(writer_rows['page']) == 2
                and len(writer_rows['overrides']) == 2
                and len(writer_rows['roster']) == 2
                and len(writer_rows['delivery']) == 2,
                'writer did not retain both pre/post-save inspection records')
        for key in ('movement', 'marker', 'policy', 'page', 'overrides',
                    'roster', 'delivery'):
            require(writer_rows[key][0] == writer_rows[key][1],
                    'save or inspection changed writer %s state' % key)
        applied_writer = [int(value, 16) for value in re.findall(
            r'Applied generated reply 0x([0-9A-F]+)', writer_output)]
        require(applied_writer == [4391, 4443, 568],
                'writer did not reach the supported source-568 close: %r'
                % applied_writer)
        require(writer_rows['movement'][0]['current_cell'] == [57, 69]
                and writer_rows['movement'][0]['camera'] == [156, 294]
                and writer_rows['movement'][0]['moving'] is False
                and writer_rows['movement'][0]['turning'] is False,
                'writer did not save the observed settled cell/camera boundary')
        require(writer_rows['page'][0] is None
                and writer_rows['overrides'][0] == {}
                and writer_rows['roster'][0] == 'L2_1.P143_Zemfira',
                'writer boundary was not the supported one-member authored return')
        require(writer_rows['policy'][0]['policy_code'] == 1
                and writer_rows['policy'][0]['state_flag'] is None,
                'writer did not retain the represented code-1/absent-flag order')

        save_match = re.search(
            r'Saved (\d+)-byte calculated RL_5 session to (.+) '
            r'\(PORT_ONLY; not a native save\)\.', writer_output)
        require(save_match is not None, 'writer save output did not name the artifact')
        require(os.path.normcase(os.path.abspath(save_match.group(2)))
                == os.path.normcase(str(checkpoint.resolve())),
                'writer saved to an unexpected checkpoint path')
        require(checkpoint.is_file(), 'writer checkpoint file is missing')
        checkpoint_bytes = checkpoint.read_bytes()
        checkpoint_digest = sha256(checkpoint_bytes)
        document = json.loads(checkpoint_bytes.decode('utf-8'))
        require(len(checkpoint_bytes) == int(save_match.group(1)),
                'reported checkpoint length differs from the file')
        require(document.get('format') == 'zlato2re-port-rl5-checkpoint'
                and document.get('profile') == 'calculated-rl5-settled-session-v2'
                and document.get('scene') == 'RL_5',
                'writer did not preserve the configured RL_5 schema/profile')
        writer_movement = writer_rows['movement'][0]
        for output_key, document_key in (
                ('camera', 'camera'), ('world_position', 'world_position'),
                ('float_world', 'float_world'), ('current_cell', 'cell'),
                ('heading', 'heading'),
                ('camera_follow_enabled', 'camera_follow_enabled')):
            require(writer_movement[output_key] == document[document_key],
                    'saved %s differs from writer inspection' % document_key)
        require(document['party_members'] == [writer_rows['roster'][0]]
                and document['session_overrides'] == writer_rows['overrides'][0]
                and document['policies'] == {
                    'L2_1.P143_Zemfira': 1}
                and document['policy_flags'] == {},
                'checkpoint roster/overrides/policy differ from writer readout')

        old_point = tuple(writer_rows['marker'][0]['screen_point'])
        restored_camera = tuple(document['camera'])
        new_camera = (restored_camera[0] + 20, restored_camera[1])
        new_point = tuple(zemfira_target_marker(new_camera)['screen_point'])
        require(old_point != new_point,
                'planned camera change did not move the camera-derived target')
        reader_input = '\n'.join((
            'inspect', 'inspect', 'pan 20 0', 'inspect',
            'talk %d %d' % old_point, 'inspect',
            'talk %d %d' % new_point, 'inspect',
            '3', 'inspect', '1', 'inspect', '1', 'inspect', 'quit')) + '\n'
        reader = run_cli(
            'reader', ['--resume-checkpoint', str(checkpoint)],
            reader_input, attempt_dir)
        report['processes'].append(public_process(reader))
        require(reader['returncode'] == 0 and not reader['timed_out'],
                'fresh reader CLI failed: %s' % reader['_stderr'])
        require(reader['_stderr'] == '', 'fresh reader wrote stderr')
        reader_output = reader['_stdout']
        require('Checkpoint resumed at a fresh closed boundary' in reader_output,
                'reader did not resume at the published boundary')
        require(reader['pid'] != writer['pid'],
                'writer and fresh reader did not have distinct OS process IDs')
        reader_rows = inspect_records(reader_output)
        for key in ('movement', 'marker', 'policy', 'page', 'overrides',
                    'roster', 'delivery'):
            require(len(reader_rows[key]) == 8,
                    'reader exposed %d %s inspections, expected 8'
                    % (len(reader_rows[key]), key))
        require(reader_rows['movement'][0] == reader_rows['movement'][1]
                and reader_rows['marker'][0] == reader_rows['marker'][1]
                and reader_rows['policy'][0] == reader_rows['policy'][1]
                and reader_rows['page'][0] == reader_rows['page'][1]
                and reader_rows['overrides'][0] == reader_rows['overrides'][1]
                and reader_rows['roster'][0] == reader_rows['roster'][1]
                and reader_rows['delivery'][0] == reader_rows['delivery'][1],
                'repeated restored-boundary inspection changed read-only state')
        restored_readout = reader_rows['movement'][0]
        for output_key, document_key in (
                ('camera', 'camera'), ('world_position', 'world_position'),
                ('float_world', 'float_world'), ('current_cell', 'cell'),
                ('heading', 'heading'),
                ('camera_follow_enabled', 'camera_follow_enabled')):
            require(restored_readout[output_key] == document[document_key],
                    'fresh reader %s differs from checkpoint bytes' % document_key)
        require(restored_readout['tick_clock'] is None
                and restored_readout['driver_clock_ms'] == 0
                and restored_readout['route'] == []
                and restored_readout['route_index'] == 0
                and restored_readout['route_retry'] == 0
                and restored_readout['moving'] is False
                and restored_readout['turning'] is False
                and reader_output.count(
                    'Movement diagnostic (not gameplay state): none.') == 8,
                'fresh reader inherited process-local movement counters/diagnostics')
        require(reader_rows['marker'][0] == writer_rows['marker'][0]
                and reader_rows['marker'][0]['screen_point'] == list(old_point),
                'restored marker was not derived from the saved camera')
        require(reader_rows['delivery'][0] == {
                    'active': False, 'generation': 0,
                    'presentation_closed': True,
                    'cached_id': None, 'mirror_id': None},
                'fresh reader inherited writer dialogue-delivery counters')

        after_pan = reader_rows['movement'][2]
        require(after_pan['camera'] == list(new_camera)
                and reader_rows['marker'][2]['screen_point'] == list(new_point),
                'reader camera pan did not update the restored marker')
        require('Refused: point misses the current target marker; state unchanged.'
                in reader_output,
                'stale restored marker did not refuse unchanged')
        for key in ('movement', 'marker', 'policy', 'page', 'overrides',
                    'roster', 'delivery'):
            require(reader_rows[key][3] == reader_rows[key][2],
                    'stale-target refusal changed inspected %s' % key)
        require(reader_rows['page'][4]['keys'] == [886, 892, 6645, 4391]
                and reader_rows['page'][5]['keys'] == [4394, 4443, 4462, 4502]
                and reader_rows['page'][6]['keys'] == [9741, 568]
                and reader_rows['page'][7] is None,
                'fresh reader current target did not traverse the expected source pages')
        require([int(value, 16) for value in re.findall(
                    r'Applied generated reply 0x([0-9A-F]+)', reader_output)]
                == [4391, 4443, 568],
                'reader source reply keys differ from the supported route')
        require(reader_rows['marker'][4] == reader_rows['marker'][3]
                and reader_rows['movement'][4] == reader_rows['movement'][3],
                'current talk changed movement or the read-only target marker')
        require(checkpoint.read_bytes() == checkpoint_bytes
                and sha256(checkpoint.read_bytes()) == checkpoint_digest,
                'fresh reader changed the saved checkpoint bytes')

        foreign_after = list(foreign_cwd.iterdir())
        require(foreign_after == [],
                'foreign working directory received files: %r' % foreign_after)
        report['foreign_empty_cwd'] = {
            'path': str(foreign_cwd),
            'empty_after_run': True,
            'removed_after_run': False,
        }
        report['status'] = 'PASS_CROSS_PROCESS_FRESH_RESTORE_CAMERA_TARGET'
        report['checkpoint'] = {
            'path': str(checkpoint),
            'size': len(checkpoint_bytes),
            'sha256': checkpoint_digest,
            'unchanged_after_fresh_reader': True,
            'document': document,
        }
        report['writer_inspections'] = writer_rows
        report['reader_inspections'] = reader_rows
        report['source_reply_keys'] = {
            'writer_decimal': applied_writer,
            'reader_decimal': [4391, 4443, 568],
        }
        report['target_points'] = {
            'saved_camera': list(restored_camera),
            'restored_marker': list(old_point),
            'reader_camera_after_pan': list(new_camera),
            'reader_current_marker': list(new_point),
        }
        report['process_ids_distinct'] = True
        report['cwd_independent'] = invocation_cwd != ROOT
        report['checks'] = {
            'writer_and_reader_are_distinct_successful_cli_processes': (
                writer['returncode'] == 0 and reader['returncode'] == 0
                and writer['pid'] != reader['pid']
                and writer['_stderr'] == '' and reader['_stderr'] == ''),
            'writer_reached_settled_source_568_boundary': (
                applied_writer == [4391, 4443, 568]
                and writer_rows['movement'][0]['current_cell'] == [57, 69]
                and writer_rows['movement'][0]['moving'] is False
                and writer_rows['movement'][0]['turning'] is False),
            'writer_saved_schema2_bytes_matching_live_represented_state': (
                document['schema'] == 2
                and document['format'] == 'zlato2re-port-rl5-checkpoint'
                and document['profile'] == 'calculated-rl5-settled-session-v2'
                and document['camera'] == writer_movement['camera']
                and document['world_position'] == writer_movement['world_position']
                and document['float_world'] == writer_movement['float_world']
                and document['cell'] == writer_movement['current_cell']
                and document['session_overrides'] == writer_rows['overrides'][0]),
            'writer_save_and_repeated_inspection_are_read_only': (
                all(writer_rows[key][0] == writer_rows[key][1]
                    for key in ('movement', 'marker', 'policy', 'page',
                                'overrides', 'roster', 'delivery'))),
            'fresh_reader_restored_checkpoint_values': all(
                reader_rows['movement'][0][output_key] == document[document_key]
                for output_key, document_key in (
                    ('camera', 'camera'), ('world_position', 'world_position'),
                    ('float_world', 'float_world'), ('current_cell', 'cell'),
                    ('heading', 'heading'),
                    ('camera_follow_enabled', 'camera_follow_enabled'))),
            'fresh_reader_process_local_movement_and_delivery_counters_reset': (
                restored_readout['tick_clock'] is None
                and restored_readout['driver_clock_ms'] == 0
                and restored_readout['route'] == []
                and restored_readout['route_index'] == 0
                and restored_readout['route_retry'] == 0
                and reader_rows['delivery'][0]['generation'] == 0),
            'restored_marker_matches_saved_camera': (
                reader_rows['marker'][0] == writer_rows['marker'][0]
                and reader_rows['marker'][0]['screen_point'] == list(old_point)),
            'reader_pan_changes_camera_and_current_marker': (
                after_pan['camera'] == list(new_camera)
                and reader_rows['marker'][2]['screen_point'] == list(new_point)),
            'stale_target_refusal_preserves_observed_snapshot': (
                'Refused: point misses the current target marker; state unchanged.'
                in reader_output
                and all(reader_rows[key][3] == reader_rows[key][2]
                        for key in ('movement', 'marker', 'policy', 'page',
                                    'overrides', 'roster', 'delivery'))),
            'current_target_and_source_replies_reach_expected_pages': (
                [reader_rows['page'][index]['keys'] if reader_rows['page'][index]
                 else None for index in (4, 5, 6, 7)]
                == [[886, 892, 6645, 4391],
                    [4394, 4443, 4462, 4502], [9741, 568], None]
                and [int(value, 16) for value in re.findall(
                    r'Applied generated reply 0x([0-9A-F]+)', reader_output)]
                == [4391, 4443, 568]),
            'reader_inspection_does_not_mutate_boundary_state': (
                all(reader_rows[key][0] == reader_rows[key][1]
                    for key in ('movement', 'marker', 'policy', 'page',
                                'overrides', 'roster', 'delivery'))),
            'reader_did_not_change_checkpoint_bytes': (
                checkpoint.read_bytes() == checkpoint_bytes
                and sha256(checkpoint.read_bytes()) == checkpoint_digest),
            'foreign_working_directory_remained_empty': foreign_after == [],
        }
        require(all(report['checks'].values()),
                'acceptance check summary contains a failed assertion')
    except Exception as error:
        report['status'] = 'FAIL'
        report['error'] = '%s: %s' % (type(error).__name__, error)
        report['traceback'] = traceback.format_exc()
    finally:
        if foreign_cwd is not None:
            try:
                empty_after_run = list(foreign_cwd.iterdir()) == []
                os.chdir(invocation_cwd)
                if foreign_tmp is not None:
                    foreign_tmp.cleanup()
                removed_after_run = not foreign_cwd.exists()
                report['foreign_empty_cwd'] = {
                    'path': str(foreign_cwd),
                    'empty_after_run': empty_after_run,
                    'removed_after_run': removed_after_run,
                }
                if not (empty_after_run and removed_after_run):
                    report['status'] = 'FAIL'
                    report['error'] = (
                        'foreign working directory cleanup was incomplete')
            except Exception as error:
                report['foreign_empty_cwd'] = {
                    'path': str(foreign_cwd),
                    'cleanup_error': '%s: %s' % (type(error).__name__, error),
                }
                report['status'] = 'FAIL'
        output = attempt_dir / 'acceptance.json'
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n',
                          encoding='utf-8', newline='')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report['status'] != 'PASS_CROSS_PROCESS_FRESH_RESTORE_CAMERA_TARGET':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
