"""C415: schema28 held Load past the generic gate, Restart and retry."""
import hashlib
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = [sys.executable, '-m', 'replay.placed_terminal']
OUT = os.path.join(ROOT, 'runs', 'iteration2457-c415')
CHECKPOINT = os.path.join(ROOT, 'runs', 'iteration2456-c414', 'closed.json')


def run(argv, commands, timeout=120):
    return subprocess.run(BASE + argv, cwd=ROOT, text=True, input=commands,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout)


class TestC415HeldLoadRepair(unittest.TestCase):
    def test_held_load_restart_and_malformed_retry(self):
        os.makedirs(OUT, exist_ok=True)
        with open(CHECKPOINT, 'rb') as stream:
            original = stream.read()
        digest = hashlib.sha256(original).hexdigest()
        document = json.loads(original)
        document['committed']['shantazhist_povtor'] = 2.0
        bad_path = os.path.join(OUT, 'malformed.json')
        with open(bad_path, 'w', encoding='utf-8') as stream:
            json.dump(document, stream, sort_keys=True)
        commands = (
            'walk 1 0 1\nstatus\n'
            'load %s\nstatus\n'
            'load %s\nstatus\n'
            'restart\nstatus\nquit\n' % (bad_path, CHECKPOINT))
        child = run(['--resume-checkpoint', CHECKPOINT, '--walk'], commands)
        self.assertEqual(child.returncode, 0, child.stderr)
        _wx, _wy = document['walker']['x'], document['walker']['y']
        self.assertIn('x=%d y=%d' % (_wx + 12, _wy), child.stdout)
        self.assertIn('schema28 committed state must be the exact closed P333 delta', child.stdout)
        self.assertIn('x=%d y=%d' % (_wx, _wy), child.stdout)
        self.assertIn('Restarted at the declared outside walk start',
                      child.stdout)
        self.assertIn('x=2208 y=576', child.stdout)
        with open(CHECKPOINT, 'rb') as stream:
            self.assertEqual(stream.read(), original)
        manifest = {
            'argv': ['--resume-checkpoint', CHECKPOINT, '--walk'],
            'pid': re.search(r'pid=(\d+)', child.stdout).group(1),
            'checkpoint_sha256': digest, 'commands': commands,
            'stdout': child.stdout, 'stderr': child.stderr,
            'claim': 'PORT_ONLY schema28 held Load/Restart refusal/retry',
        }
        with open(os.path.join(OUT, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
