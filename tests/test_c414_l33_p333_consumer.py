"""C414: real schema28 Save, held/fresh restore and deliberate continuation."""
import hashlib
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = [sys.executable, '-m', 'replay.placed_terminal']
OUT = os.path.join(ROOT, 'runs', 'iteration2456-c414')
CHECKPOINT = os.path.join(OUT, 'closed.json')
PRODUCE = ('travel l3_3 tg_exit_L3_3.scr\n'
           'go L3_1.P333_Shantagist1\nopen\nchoose 2\nchoose 1\n'
           'save %s\nquit\n' % CHECKPOINT)


def run(argv, commands, timeout=120):
    return subprocess.run(BASE + argv, cwd=ROOT, text=True, input=commands,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout)


class TestC414L33P333Consumer(unittest.TestCase):
    def test_save_held_fresh_and_deliberate_continuation(self):
        os.makedirs(OUT, exist_ok=True)
        if os.path.exists(CHECKPOINT):
            os.remove(CHECKPOINT)
        producer = run(['--level', 'l3_1', '--area-key', 'L3_1', '--walk'],
                       PRODUCE)
        self.assertEqual(producer.returncode, 0, producer.stderr)
        self.assertTrue(os.path.exists(CHECKPOINT))
        with open(CHECKPOINT, 'rb') as stream:
            saved = stream.read()
        self.assertEqual(json.loads(saved)['schema'], 28)
        digest = hashlib.sha256(saved).hexdigest()
        held = run(['--resume-checkpoint', CHECKPOINT, '--walk'],
                   'inspect\nload %s\ninspect\nquit\n' % CHECKPOINT)
        fresh = run(['--resume-checkpoint', CHECKPOINT, '--walk'],
                    'inspect\nopen\nchoose 1\nquit\n')
        for child in (held, fresh):
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertIn('"page": null', child.stdout)
            self.assertIn('L3_3_e_L3_1', child.stdout)
        with open(CHECKPOINT, 'rb') as stream:
            self.assertEqual(stream.read(), saved)
        self.assertIn('Page 4648', fresh.stdout)
        self.assertIn('Choice 1 -> reply 4649.', fresh.stdout)
        self.assertIn('set-tribes-relation', fresh.stdout)
        manifest = {
            'checkpoint': CHECKPOINT, 'sha256': digest,
            'producer_argv': ['--level', 'l3_1', '--area-key', 'L3_1',
                              '--walk'],
            'producer_pid': re.search(r'pid=(\d+)', producer.stdout).group(1),
            'held_pid': re.search(r'pid=(\d+)', held.stdout).group(1),
            'fresh_pid': re.search(r'pid=(\d+)', fresh.stdout).group(1),
            'commands': {'producer': PRODUCE, 'held': 'inspect/load/inspect',
                         'fresh': 'inspect/open/choose1'},
            'streams': {'producer': producer.stdout, 'held': held.stdout,
                        'fresh': fresh.stdout},
            'claim': 'PORT_ONLY schema28 Save/held/fresh deliberate continuation',
        }
        with open(os.path.join(OUT, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
