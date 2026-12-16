"""C389 r1: bind the authored pass producer and its first missing route (PORT_ONLY)."""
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
P252 = ('scripts\\dialogs\\scen1\\'
        'l10_2_1.p252_canceler.d252.age.cs')
D551 = ('scripts\\dialogs\\l13_1_nap\\l13_female1.age.cs')


def sha(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


class TestC389PassProducer(unittest.TestCase):
    def test_c389_p252_pass_writer_and_ordinary_reachability(self):
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        p252 = read_cs(scripts.read(P252))['nodes']
        d551 = read_cs(scripts.read(D551))['nodes']
        writers = [node for node in p252
                   if node.f64 == 83886081.0 and
                   any(p252[index].s == b'QST_1_0_78'
                       for index in node.dwords)]
        self.assertTrue(writers)
        def target(value):
            return value[1] if isinstance(value, tuple) else value

        guards = [node for node in p252
                  if node.tag == 50 and 16 in node.dword and 20 in node.dword
                  and p252[target(node.dword[16])].s ==
                  b'L06_MarvCapital_s1_GetAmulet'
                  and p252[target(node.dword[20])].f64 == 40.0]
        self.assertEqual(len(guards), 2)
        self.assertFalse(any(node.s and (b'QST_1_0_78' in node.s or
                                         b'propusk' in node.s.lower())
                             for node in d551))
        items = Pak(os.path.join(data, 'items.pak'))
        item = items.read('items\\data\\1041.itm')
        self.assertIn(b'QST_1_0_78', item)
        inv = scripts.read('scripts\\inventory\\q78.inv')
        self.assertIn(b'item "QST_1_0_78" 1 100 1 1 1', inv)

        commands = ['go L10_2_1.P252_Canceler',
                    'travel l10_2 tg_exit_L10_2.scr',
                    'exit-select tg_exit_L10_2_1.scr 426 472',
                    'go L10_2_1.P252_Canceler', 'open', 'choose 2', 'open',
                    'inspect', 'quit']
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', os.path.join(ROOT, PAID)],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("Refused: speaker 'L10_2_1.P252_Canceler' is not "
                      'present in the current level', run.stdout)
        self.assertIn('L10_2_1 entry=L10_2_1_e_L10_2', run.stdout)
        self.assertIn("Arrived: speaker=L10_2_1.P252_Canceler "
                      'source=1830,2740 endpoint=3210,364 steps=474',  # native 8-dir
                      run.stdout)
        self.assertIn('Page 14529 (L10_2_1.P252_Canceler)', run.stdout)
        self.assertIn('Replies: 14530, 12933', run.stdout)
        self.assertIn('Closed the conversation; committed '
                      'Sekretarsha_povtor=1.', run.stdout)
        self.assertIn('Page 14532 (L10_2_1.P252_Canceler)', run.stdout)
        self.assertIn('Replies: 13113', run.stdout)
        self.assertNotIn('QST_1_0_78', run.stdout)
        out_dir = os.path.join(_acquisition(), 'c389-pass-producer')
        os.makedirs(out_dir, exist_ok=True)
        for label, text in (('stdout', run.stdout), ('stderr', run.stderr)):
            with open(os.path.join(out_dir, label + '.log'), 'w',
                      encoding='utf-8', newline='') as stream:
                stream.write(text)
        branch_commands = ['travel l10_2 tg_exit_L10_2.scr',
                           'exit-select tg_exit_L10_2_1.scr 426 472',
                           'go L10_2_1.P252_Canceler', 'open', 'choose 1',
                           'choose 1', 'open', 'quit']
        branch = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', os.path.join(ROOT, PAID)],
            cwd=ROOT, input='\n'.join(branch_commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(branch.returncode, 0, branch.stderr)
        self.assertIn('Page 14531 (L10_2_1.P252_Canceler)', branch.stdout)
        self.assertIn('Closed without a page (closed_without_page); '
                      'the shared delivery is retired.', branch.stdout)
        self.assertIn('Page 14532 (L10_2_1.P252_Canceler)', branch.stdout)
        self.assertNotIn('QST_1_0_78', branch.stdout)
        manifest = {
            'commands': commands,
            'branch_commands': branch_commands,
            'branch_stdout_sha256': hashlib.sha256(
                branch.stdout.encode('utf-8')).hexdigest(),
            'packaged': {
                P252: hashlib.sha256(scripts.read(P252)).hexdigest(),
                D551: hashlib.sha256(scripts.read(D551)).hexdigest(),
                'items\\data\\1041.itm': hashlib.sha256(item).hexdigest(),
                'scripts\\inventory\\q78.inv':
                    hashlib.sha256(inv).hexdigest(),
                'p252_writer_nodes': [index for index, node
                                      in enumerate(p252) if node in writers]},
            'paid_sha256': sha(os.path.join(ROOT, PAID)),
            'streams': {label: hashlib.sha256(text.encode('utf-8')).hexdigest()
                        for label, text in (('stdout', run.stdout),
                                            ('stderr', run.stderr))},
            'status': 'pass_writer_bound; P252 reached by ordinary movement; '
                      'page 14529 emitted; no pass earned yet',
        }
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
