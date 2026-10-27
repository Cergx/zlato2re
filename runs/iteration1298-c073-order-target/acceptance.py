"""Actual stdin/stdout consumer acceptance for the C073 order/target route."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
RUN_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from replay.dialogue_entry import zemfira_target_hit, zemfira_target_marker
from replay.zemfira_terminal import ZemfiraTerminalSession


def talk_at(session):
    x, y = zemfira_target_marker(session.movement.camera)['screen_point']
    return 'talk %d %d' % (x, y)


def records(output, label, trailing_period=False):
    result = []
    for line in output.splitlines():
        if label not in line:
            continue
        payload = line.split(label, 1)[1]
        if trailing_period:
            if not payload.endswith('.'):
                raise AssertionError('missing period after %s JSON' % label)
            payload = payload[:-1]
        result.append(json.loads(payload))
    return result


def build_route_probe():
    session = ZemfiraTerminalSession()
    stream = io.StringIO()
    for row in (3, 1, 1):
        session._choose(row, stream)
    first_talk = talk_at(session)
    session._talk(first_talk, stream)
    if session.snapshot()['page_keys'] != (886, 892, 6645, 4391):
        raise AssertionError('initial supported close did not open page886')

    session._choose(3, stream)  # authored reply4391 -> phrase4394
    if session.snapshot()['page_keys'] != (4394, 4443, 4462, 4502):
        raise AssertionError('reply4391 did not open page4394')
    session._choose(1, stream)  # offered reply4443 -> phrase9741/568
    if session.snapshot()['page_keys'] != (9741, 568):
        raise AssertionError('reply4443 did not open page9741/568')
    session._choose(1, stream)  # reply568 closes at the supported boundary
    if session.snapshot()['page_keys'] != ():
        raise AssertionError('reply568 did not close the page')

    session._walk('walk 514 331', stream)
    if (session.snapshot()['movement']['current_cell'] != (57, 69)
            or session.movement.moving or session.movement.turning):
        raise AssertionError('first walk did not settle at [57,69]')
    stale_point = tuple(zemfira_target_marker(
        session.movement.camera)['screen_point'])
    session._camera_command('pan -20 0', stream)
    current_point = tuple(zemfira_target_marker(
        session.movement.camera)['screen_point'])
    if zemfira_target_hit(stale_point[0], stale_point[1],
                          session.movement.camera):
        raise AssertionError('pre-pan point still hits after pan')
    first_current_talk = 'talk %d %d' % current_point
    before_stale = session.snapshot()
    session._talk('talk %d %d' % stale_point, stream)
    if session.snapshot() != before_stale:
        raise AssertionError('stale probe point changed the supported snapshot')
    session._talk(first_current_talk, stream)
    if (session.snapshot()['page_keys'] != (886, 892, 6645, 4391)
            or session.snapshot()['policy_state']['policy_code'] != 1
            or tuple(session.hero_party_members or ())
            != ('L2_1.P143_Zemfira',)):
        raise AssertionError('current marker did not restore page886/code1/member')

    session._choose(2, stream)  # 6645 -> page899/900
    if session.snapshot()['page_keys'] != (899, 900):
        raise AssertionError('reply6645 did not open page899/900')
    session._choose(1, stream)  # 900 removes member and writes repeat4
    if (session.snapshot()['page_keys'] != ()
            or tuple(session.hero_party_members or ())
            or session.snapshot()['session_state']
            != {'L23_zevfira_povtor': 4.0}):
        raise AssertionError('reply900 did not close/remove/write repeat4')
    second_talk = talk_at(session)
    session._talk(second_talk, stream)
    if (session.snapshot()['page_keys'] != (15090, 15088)
            or tuple(session.hero_party_members or ())
            != ('L2_1.P143_Zemfira',)
            or session.snapshot()['session_state'] != {
                'L23_zevfira_povtor': 4.0, 'HeroHasParty': 2.0}):
        raise AssertionError('party-repeat target did not add the member once')

    session._dismiss(stream)
    session._camera_command('follow on', stream)
    session._walk('walk 538 340', stream)
    if (session.snapshot()['movement']['current_cell'] != (59, 72)
            or not session.movement.camera_follow_enabled
            or session.movement.moving or session.movement.turning):
        raise AssertionError('follow walk did not settle at [59,72]')
    final_point = tuple(zemfira_target_marker(
        session.movement.camera)['screen_point'])
    final_talk = 'talk %d %d' % final_point
    session._talk(final_talk, stream)
    if (session.snapshot()['page_keys'] != (15090, 15088)
            or tuple(session.hero_party_members or ())
            != ('L2_1.P143_Zemfira',)):
        raise AssertionError('post-follow current target did not enter once')

    return {
        'first_talk': first_talk,
        'stale_talk': 'talk %d %d' % stale_point,
        'current_talk': first_current_talk,
        'second_talk': second_talk,
        'final_talk': final_talk,
        'stale_point': list(stale_point),
        'current_point': list(current_point),
        'final_point': list(final_point),
    }


def main():
    route = build_route_probe()
    attempt_numbers = []
    for name in os.listdir(RUN_DIR):
        match = re.fullmatch(r'attempt(\d+)', name)
        if match and os.path.isdir(os.path.join(RUN_DIR, name)):
            attempt_numbers.append(int(match.group(1)))
    attempt_number = max(attempt_numbers, default=0) + 1
    attempt_dir = os.path.join(RUN_DIR, 'attempt%d' % attempt_number)
    os.makedirs(attempt_dir)

    commands = [
        '3', '1', '1', route['first_talk'], 'inspect',
        '3', 'inspect', '1', 'inspect', '1', 'inspect',
        'walk 514 331', 'inspect', 'pan -20 0', 'inspect',
        route['stale_talk'], 'inspect', route['current_talk'], 'inspect',
        '2', 'inspect', '1', 'inspect', route['second_talk'], 'inspect',
        'dismiss', 'inspect', 'follow on', 'walk 538 340', 'inspect',
        route['final_talk'], 'inspect', 'quit',
    ]
    input_text = '\n'.join(commands) + '\n'
    environment = os.environ.copy()
    environment['PYTHONIOENCODING'] = 'utf-8'
    argv = [sys.executable, '-B', '-m', 'replay.zemfira_terminal']
    process = subprocess.Popen(
        argv, cwd=ROOT, env=environment, stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        encoding='utf-8')
    process_id = process.pid
    try:
        stdout, stderr = process.communicate(input_text, timeout=120)
    except subprocess.TimeoutExpired:
        process.kill()
        stdout, stderr = process.communicate()
        with open(os.path.join(attempt_dir, 'stdout.txt'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(stdout)
        with open(os.path.join(attempt_dir, 'stderr.txt'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(stderr)
        raise

    for name, value in (('stdin.txt', input_text),
                        ('stdout.txt', stdout), ('stderr.txt', stderr)):
        with open(os.path.join(attempt_dir, name), 'w', encoding='utf-8',
                  newline='') as stream:
            stream.write(value)

    page_payloads = records(stdout, 'Current page payload: ')
    movement = records(stdout, 'Movement (read-only): ', trailing_period=True)
    marker = records(
        stdout, 'Target marker (PORT_ONLY; derived from current camera): ',
        trailing_period=True)
    policy = records(stdout, 'Stored policy/readback: ', trailing_period=True)
    roster = [line.split('Admitted party roster: ', 1)[1].split(
        ' (companion count ', 1)[0]
        for line in stdout.splitlines()
        if 'Admitted party roster: ' in line]
    intermediate = records(stdout, 'Walk intermediate state (PORT_ONLY): ')
    arrivals = records(stdout, 'Walk settled arrival (PORT_ONLY): ')
    applied = [int(value, 16) for value in re.findall(
        r'Applied generated reply 0x([0-9A-F]+)', stdout)]

    expected_pages = [
        [886, 892, 6645, 4391], [4394, 4443, 4462, 4502], [9741, 568],
        None, None, None, None, [886, 892, 6645, 4391], [899, 900],
        None, [15090, 15088], None, None, [15090, 15088],
    ]
    expected_cells = ([[73, 81]] * 4 + [[57, 69]] * 8 + [[59, 72]] * 2)
    expected_cameras = ([[176, 294]] * 5 + [[156, 294]] * 7
                        + [[176, 336]] * 2)
    expected_markers = ([[598, 502]] * 5 + [[618, 502]] * 7
                        + [[598, 460]] * 2)
    expected_follow = ([False] * 12 + [True, True])
    expected_roster = (['L2_1.P143_Zemfira'] * 9 + ['empty']
                       + ['L2_1.P143_Zemfira'] * 4)
    checks = {
        'exit_zero': process.returncode == 0,
        'stderr_empty': stderr == '',
        'reply_sequence': applied == [4391, 4443, 568, 4391,
                                     4443, 568, 6645, 900],
        'source_page_keys': [page.get('keys') if page else None
                             for page in page_payloads] == expected_pages,
        'settled_cells': [row.get('current_cell') for row in movement]
                         == expected_cells,
        'cameras': [row.get('camera') for row in movement] == expected_cameras,
        'follow_mode': [row.get('camera_follow_enabled') for row in movement]
                       == expected_follow,
        'current_marker_points': [row.get('screen_point') for row in marker]
                                 == expected_markers,
        'roster_no_duplicate_addback': roster == expected_roster,
        'order_retained_without_fabricated_flag': (
            len(policy) == 14
            and all(row.get('policy_code') == 1 for row in policy)
            and all(row.get('readback', {}).get('readback') == 'POLICY_SET'
                    and row.get('readback', {}).get('decision_supported')
                    is False
                    and row.get('state_flag') is None
                    for row in policy)
            and [row.get('active_in_roster') for row in policy]
            == [True] * 9 + [False] + [True] * 4),
        'two_walks_have_intermediate_and_settled_records': (
            len(intermediate) == 2 and len(arrivals) == 2
            and [row.get('current_cell') for row in arrivals]
            == [[57, 69], [59, 72]]),
        'stale_point_refused_unchanged': (
            'Refused: point misses the current target marker; state unchanged.'
            in stdout and all(len(rows) == 14 for rows in (
                page_payloads, movement, marker, policy, roster))
            and movement[5] == movement[6]
            and page_payloads[5] == page_payloads[6]
            and policy[5] == policy[6] and marker[5] == marker[6]
            and roster[5] == roster[6]),
        'repeat_override_and_party_flag': (
            "Session overrides: {'L23_zevfira_povtor': 4.0}." in stdout
            and "Session overrides: {'HeroHasParty': 2.0, "
            "'L23_zevfira_povtor': 4.0}." in stdout),
        'all_records_present': all(len(rows) == 14 for rows in (
            page_payloads, movement, marker, policy, roster)),
    }
    report = {
        'iteration': 1298,
        'cycle_id': 'RE-C073',
        'attempt': attempt_number,
        'status': 'PASS_FULL_ORDER_WALK_STALE_CURRENT_PARTY_FOLLOW_TARGET'
                  if all(checks.values()) else 'FAIL',
        'root': ROOT,
        'cwd_independent': os.getcwd() != ROOT,
        'argv': argv,
        'process_id': process_id,
        'exit_code': process.returncode,
        'stdin_sha256': hashlib.sha256(input_text.encode('utf-8')).hexdigest(),
        'stdout_sha256': hashlib.sha256(stdout.encode('utf-8')).hexdigest(),
        'stderr_sha256': hashlib.sha256(stderr.encode('utf-8')).hexdigest(),
        'input_lines': commands,
        'route_points': route,
        'checks': checks,
        'source_reply_keys': applied,
        'source_page_keys': [page.get('keys') if page else None
                             for page in page_payloads],
        'movement_cells': [row.get('current_cell') for row in movement],
        'cameras': [row.get('camera') for row in movement],
        'marker_points': [row.get('screen_point') for row in marker],
        'policy_codes': [row.get('policy_code') for row in policy],
        'party_roster': roster,
        'walk_intermediate_count': len(intermediate),
        'walk_settled_count': len(arrivals),
        'artifacts': {
            'stdin': os.path.join(attempt_dir, 'stdin.txt'),
            'stdout': os.path.join(attempt_dir, 'stdout.txt'),
            'stderr': os.path.join(attempt_dir, 'stderr.txt'),
        },
        'limits': [
            'The marker is the fixed captured PORT_ONLY position transformed by the current camera, not live pose/proximity/actor identity.',
            'Movement, camera, order, party and dialogue effects are calculated PORT_ONLY, not native runtime parity.',
            'This is the step2 consumer route only; fresh-reader, fault-retry, guarded-loader and final finite pin gates remain open.'
        ],
    }
    with open(os.path.join(attempt_dir, 'acceptance.json'), 'w',
              encoding='utf-8', newline='') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
