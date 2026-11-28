"""C388 r1: ordinary CLI execution of P253 page16082 successor (PORT_ONLY)."""
import hashlib
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.host_paths import resolve_host_path  # noqa: E402
from cs_reader import read_cs  # noqa: E402
from pak_reader import Pak  # noqa: E402

PAID = ('runs/c255-acq-20261121T000948Z-13404-338000/'
        'c342-shots/c342-paid2.journey')
MEMBER = ('scripts\\dialogs\\scen1\\'
          'l10_2_1.p253_kings_guard1.d253.age.cs')
PRELUDE = ['travel l10_2 tg_exit_L10_2.scr',
           'exit-select tg_exit_L10_2_1.scr 426 472',
           'go L10_2_1.P253_Kings_Guard1', 'open', 'choose 1']


def sha(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def run_child(out_dir, name, commands):
    proc = subprocess.Popen(
        [sys.executable, '-m', 'replay.placed_terminal', '--walk',
         '--resume-checkpoint', os.path.join(ROOT, PAID)],
        cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True)
    stdout, stderr = proc.communicate('\n'.join(commands) + '\n', timeout=300)
    for label, text in (('stdout', stdout), ('stderr', stderr)):
        with open(os.path.join(out_dir, name + '.' + label + '.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(text)
    return {'pid': proc.pid, 'returncode': proc.returncode,
            'stdout': stdout, 'stderr': stderr}


def states(stdout):
    found = []
    for line in stdout.splitlines():
        text = line.strip()
        if '{' in text and text.endswith('}'):
            payload = text[text.index('{'):]
            if payload.startswith('{"identity"'):
                found.append(json.loads(payload))
    return found


class TestC388P253Successor(unittest.TestCase):
    def test_c388_16082_successor_and_wrong_offer_refusal(self):
        out_dir = os.path.join(_acquisition(), 'c388-p253')
        os.makedirs(out_dir, exist_ok=True)
        paid_path = os.path.join(ROOT, PAID)
        self.assertEqual(sha(paid_path),
                         '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8'
                         'dd483ba2cb47192d')

        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        nodes = read_cs(scripts.read(MEMBER))['nodes']
        values = [node.f64 for node in nodes if node.f64 is not None]
        for needle in (16079.0, 16080.0, 16082.0, 16085.0, 16087.0):
            self.assertIn(needle, values)
        self.assertTrue(any(node.s == b'king_guard_povtor'
                            for node in nodes))
        self.assertTrue(any(node.f64 == 83886081.0 and
                            any(nodes[index].f64 == 1.0
                                for index in node.dwords)
                            for node in nodes))

        provenance = [os.path.abspath(__file__), paid_path,
                      os.path.join(ROOT, 'replay', 'placed_terminal.py'),
                      os.path.join(ROOT, 'replay', 'placed_session.py')]
        before_hashes = [sha(path) for path in provenance]
        commands = PRELUDE + ['inspect', 'choose 2', 'inspect',
                              'owners', 'quest-requests', 'quit']
        child = run_child(out_dir, 'successor', commands)
        self.assertEqual(child['returncode'], 0, child['stderr'])
        self.assertIn('Page 16082 (L10_2_1.P253_Kings_Guard1)',
                      child['stdout'])
        self.assertIn('Replies: 16085, 16087', child['stdout'])
        self.assertIn('Choice 2 -> reply 16087.', child['stdout'])
        self.assertIn('Closed the conversation; committed '
                      'king_guard_povtor=1.', child['stdout'])
        pair = states(child['stdout'])
        self.assertEqual(len(pair), 2)
        before, after = pair
        self.assertEqual(before['committed_overrides'], {
            'L12_Colonel_povtor': 2.0, 'L13_female1_povtor': 1.0,
            'hero_has_propusk_to_king': 0.0})
        expected = dict(before['committed_overrides'])
        expected['king_guard_povtor'] = 1.0
        self.assertEqual(after['committed_overrides'], expected)
        for key in ('checkpoint_identity', 'walker',
                    'current_owner', 'quest_requests', 'script_owners',
                    'party', 'party_result', 'calculated_diary',
                    'calculated_diary_rows'):
            self.assertEqual(after[key], before[key], key)
        expected_identity = dict(before['identity'])
        expected_identity['person_id'] = None
        self.assertEqual(after['identity'], expected_identity)

        wrong_commands = PRELUDE + ['inspect', 'choose 99', 'inspect', 'quit']
        wrong = run_child(out_dir, 'wrong-offer', wrong_commands)
        self.assertEqual(wrong['returncode'], 0, wrong['stderr'])
        self.assertIn('Refused: choose 99 is outside the current page (1..2); '
                      'state unchanged.', wrong['stdout'])
        wrong_pair = states(wrong['stdout'])
        self.assertEqual(len(wrong_pair), 2)
        self.assertEqual(wrong_pair[0], wrong_pair[1])

        after_hashes = [sha(path) for path in provenance]
        self.assertEqual(before_hashes, after_hashes)
        manifest = {
            'child': {'pid': child['pid'], 'argv': [
                '-m', 'replay.placed_terminal', '--walk',
                '--resume-checkpoint', PAID], 'commands': commands,
                'stdout_sha256': hashlib.sha256(
                    child['stdout'].encode('utf-8')).hexdigest(),
                'stderr_sha256': hashlib.sha256(
                    child['stderr'].encode('utf-8')).hexdigest()},
            'wrong_offer': {'pid': wrong['pid'], 'commands': wrong_commands,
                            'stdout_sha256': hashlib.sha256(
                                wrong['stdout'].encode('utf-8')).hexdigest(),
                            'stderr_sha256': hashlib.sha256(
                                wrong['stderr'].encode('utf-8')).hexdigest()},
            'packaged': {'member': MEMBER,
                         'sha256': hashlib.sha256(
                             scripts.read(MEMBER)).hexdigest(),
                         'nodes': len(nodes)},
            'pre_post_sha256': {
                path: {'pre': left, 'post': right}
                for path, left, right in zip(provenance, before_hashes,
                                             after_hashes)},
        }
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)

    def test_c388_16085_page16091_and_1012_close(self):
        out_dir = os.path.join(_acquisition(), 'c388-p253')
        os.makedirs(out_dir, exist_ok=True)
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        nodes = read_cs(scripts.read(MEMBER))['nodes']
        values = [node.f64 for node in nodes if node.f64 is not None]
        for needle in (16085.0, 16091.0, 1012.0):
            self.assertIn(needle, values)

        commands = PRELUDE + ['choose 1', 'inspect', 'choose 1',
                              'inspect', 'quit']
        child = run_child(out_dir, '16091-consequence', commands)
        self.assertEqual(child['returncode'], 0, child['stderr'])
        self.assertIn('Choice 1 -> reply 16085.', child['stdout'])
        self.assertIn('Page 16091 (L10_2_1.P253_Kings_Guard1)',
                      child['stdout'])
        self.assertIn('Replies: 1012', child['stdout'])
        self.assertIn('Choice 1 -> reply 1012.', child['stdout'])
        self.assertIn('Closed without a page (closed_without_page); '
                      'the shared delivery is retired.', child['stdout'])
        pair = states(child['stdout'])
        self.assertEqual(len(pair), 2)
        before, after = pair
        self.assertEqual(after['committed_overrides'],
                         before['committed_overrides'])
        for key in ('checkpoint_identity', 'walker', 'current_owner',
                    'quest_requests', 'script_owners', 'party',
                    'party_result', 'calculated_diary',
                    'calculated_diary_rows'):
            self.assertEqual(after[key], before[key], key)
        expected_identity = dict(before['identity'])
        expected_identity['person_id'] = None
        self.assertEqual(after['identity'], expected_identity)
        manifest = {'pid': child['pid'], 'commands': commands,
                    'stdout_sha256': hashlib.sha256(
                        child['stdout'].encode('utf-8')).hexdigest(),
                    'stderr_sha256': hashlib.sha256(
                        child['stderr'].encode('utf-8')).hexdigest(),
                    'states': {'before': before, 'after': after},
                    'packaged_nodes': len(nodes)}
        with open(os.path.join(out_dir, '16091-consequence.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


def _acquisition():
    from tests.test_tk_journey_panel import _acquisition as acquire
    return acquire()


if __name__ == '__main__':
    unittest.main()
