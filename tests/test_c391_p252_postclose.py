"""C391: ordinary CLI execution of P252 page14532 reply13113 (PORT_ONLY)."""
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
from tests.test_tk_journey_panel import _acquisition  # noqa: E402

PAID = ('runs/c255-acq-20261121T000948Z-13404-338000/'
        'c342-shots/c342-paid2.journey')
MEMBER = 'scripts\\dialogs\\scen1\\l10_2_1.p252_canceler.d252.age.cs'
SHA = 'bfad9ce061d32537a9f2728acfaed96e5c685a4f1e131abf1c8d31c1d0afe934'
PRELUDE = ['travel l10_2 tg_exit_L10_2.scr',
           'exit-select tg_exit_L10_2_1.scr 426 472',
           'go L10_2_1.P252_Canceler', 'open', 'choose 2', 'open']


def sha(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def states(stdout):
    found = []
    for line in stdout.splitlines():
        text = line.strip()
        if '{' in text and text.endswith('}') and '{' + '"identity"' in text:
            found.append(json.loads(text[text.index('{'):]))
    return found


class TestC391PostCloseReply(unittest.TestCase):
    def test_c391_13113_wrong_offer_and_first_consequence(self):
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        payload = scripts.read(MEMBER)
        self.assertEqual(hashlib.sha256(payload).hexdigest(), SHA)
        nodes = read_cs(payload)['nodes']
        self.assertEqual([i for i, node in enumerate(nodes)
                          if node.f64 == 14532.0], [208, 1140])
        self.assertEqual([i for i, node in enumerate(nodes)
                          if node.f64 == 13113.0], [230, 1148])

        commands = PRELUDE + ['inspect', 'choose 99', 'inspect', 'choose 1',
                              'inspect', 'quit']
        proc = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', os.path.join(ROOT, PAID)],
            cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True)
        stdout, stderr = proc.communicate('\n'.join(commands) + '\n',
                                          timeout=300)
        self.assertEqual(proc.returncode, 0, stderr)
        self.assertIn('Page 14532 (L10_2_1.P252_Canceler)', stdout)
        self.assertIn('Refused: choose 99 is outside the current page (1..1); '
                      'state unchanged.', stdout)
        self.assertIn('Choice 1 -> reply 13113.', stdout)
        self.assertIn('Closed without a page (closed_without_page); '
                      'the shared delivery is retired.', stdout)

        before, after_refusal, after = states(stdout)
        self.assertEqual(len(states(stdout)), 3)
        self.assertEqual(before, after_refusal)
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

        out_dir = os.path.join(_acquisition(), 'c391-p252-postclose')
        os.makedirs(out_dir, exist_ok=True)
        for label, text in (('stdout', stdout), ('stderr', stderr)):
            with open(os.path.join(out_dir, label + '.log'), 'w',
                      encoding='utf-8', newline='') as stream:
                stream.write(text)
        manifest = {
            'pid': proc.pid,
            'argv': ['-m', 'replay.placed_terminal', '--walk',
                     '--resume-checkpoint', PAID],
            'commands': commands,
            'states': {'before': before, 'after_refusal': after_refusal,
                       'after_reply': after},
            'streams': {name: hashlib.sha256(text.encode('utf-8')).hexdigest()
                        for name, text in (('stdout', stdout),
                                           ('stderr', stderr))},
            'member_sha256': SHA,
            'paid_sha256': sha(os.path.join(ROOT, PAID)),
        }
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
