"""C371: bounded native L1_3 save admission and named refusals (PORT_ONLY)."""
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import save_reader  # noqa: E402
from kotar_terminal import (_NATIVE_L1_3_VARIABLES,  # noqa: E402
                            read_native_l1_3_state)

FIXTURE = os.path.join(ROOT, 'fixtures', 'native-saves',
                       '2005-post-close.sav')
DIGEST = ('297f9fd8087ca0c5a7eac9ee1018b15b07d1ee9b4c2220888fc940ec'
          '19d8d784')


class TestNativeL13Admission(unittest.TestCase):
    def setUp(self):
        self.output_dir = os.path.join(ROOT, 'runs', 'iteration2310-c371')
        os.makedirs(self.output_dir, exist_ok=True)
        self.temp = tempfile.mkdtemp(dir=self.output_dir)

    def _write(self, name, raw):
        path = os.path.join(self.temp, name)
        with open(path, 'wb') as handle:
            handle.write(raw)
        return path

    def test_valid_fixture_and_refusals_then_valid_retry(self):
        state = read_native_l1_3_state(FIXTURE, expected_sha256=DIGEST)
        self.assertEqual(state['sha256'], DIGEST)
        self.assertEqual(state['area_key'], 'l1_3')
        self.assertEqual(state['phase'], 'closed_initial')
        self.assertTrue(state['repeat_supported'])
        self.assertEqual(state['script_state']['Kotar_povtor'], 1.0)
        self.assertEqual([item.amount for item in state['wallet'].items],
                         [1000, 1])
        self.assertEqual(len(state['omitted']), 6)

        with open(FIXTURE, 'rb') as handle:
            fixture_bytes = handle.read()
        truncated = self._write('truncated.sav', fixture_bytes[:256])
        with self.assertRaises(ValueError):
            read_native_l1_3_state(truncated)

        foreign = self._write('foreign.sav', fixture_bytes)
        with self.assertRaisesRegex(ValueError, 'SHA256'):
            read_native_l1_3_state(foreign, expected_sha256='0' * 64)

        _magic, world = save_reader.load_world(fixture_bytes)
        _count, rows = save_reader.load_vars(world)
        reduced = [row for row in rows
                   if row[0] != _NATIVE_L1_3_VARIABLES[2]]
        with mock.patch.object(save_reader, 'load_vars',
                               return_value=(len(reduced), reduced)):
            with self.assertRaisesRegex(ValueError, 'L23_IvlisHome_HelpIvlis'):
                read_native_l1_3_state(FIXTURE, expected_sha256=DIGEST)

        retry = read_native_l1_3_state(FIXTURE, expected_sha256=DIGEST)
        self.assertEqual(retry, state)


    def test_distinct_process_plays_authored_repeat_without_wallet_drift(self):
        import subprocess

        with open(FIXTURE, 'rb') as handle:
            before = handle.read()
        result = subprocess.run(
            [sys.executable, '-m', 'replay.kotar_terminal',
             '--play-native-save', FIXTURE],
            cwd=ROOT,
            input='inspect\nrepeat\ninspect\nquit\n',
            capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = result.stdout
        self.assertNotIn('Refused:', output)
        self.assertIn('published as PORT_ONLY partial session', output)
        self.assertIn('Restored settled phase: closed_initial.', output)
        self.assertIn('reply 0x321A', output)
        self.assertIn('Item reference 1019 count: 1', output)
        with open(FIXTURE, 'rb') as handle:
            self.assertEqual(handle.read(), before)


if __name__ == '__main__':
    unittest.main()
