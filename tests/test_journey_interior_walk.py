"""RE-C669: earned save inside L1_2_1, fresh resume, resave and resume."""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

WALK_ARGS = ['--walk', '--level', 'l1_3', '--x', '284', '--y', '68']


def _run_child(argv, script_lines, timeout=600):
    script = ('\n'.join(script_lines) + '\n').encode('utf-8')
    return subprocess.run(
        [sys.executable, '-B', '-m', 'replay.placed_terminal'] + argv,
        input=script, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=str(ROOT), timeout=timeout)


class JourneyInteriorWalkTest(unittest.TestCase):
    def test_interior_save_resume_resave(self):
        tmpdir = tempfile.mkdtemp(prefix='journey-interior-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        land_rel = (base / 'interior-land.sav.json').as_posix()
        moved_rel = (base / 'interior-moved.sav.json').as_posix()
        again_rel = (base / 'interior-resaved.sav.json').as_posix()
        try:
            writer = _run_child(
                WALK_ARGS,
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-go tg_exit_L1_2.scr',
                 'exit-go tg_exit_L1_2_1.scr',
                 'save ' + land_rel,
                 'walk 1 0 5',
                 'save ' + moved_rel,
                 'quit'])
            wout = writer.stdout
            self.assertEqual(writer.returncode, 0, writer.stderr[-2000:])
            self.assertEqual(wout.count(b'Saved'), 2)
            landings = re.findall(
                rb'Walker: x=(\d+) y=(\d+) cell=98,64', wout)
            self.assertEqual(len(landings), 1, wout[-1500:])
            moved = re.findall(
                rb'Walker batch:.*Walker: x=(\d+) y=(\d+)', wout)
            self.assertEqual(len(moved), 1, wout[-1500:])
            mx, my = moved[0]
            self.assertNotEqual((mx, my), landings[0])

            def check_resume(path, tag):
                reader = _run_child(
                    ['--walk', '--resume-checkpoint', path],
                    ['inspect', 'map', 'inventory', 'quest-requests',
                     'diary', 'quit'])
                out = reader.stdout
                self.assertEqual(reader.returncode, 0,
                                 (tag, reader.stderr[-1000:]))
                self.assertIn(b'"level": "l1_2_1"', out)
                self.assertIn(b'Walker: x=' + mx + b' y=' + my, out)
                self.assertIn(b'Map: level=l1_2_1 center=' + mx + b',' + my,
                              out)
                self.assertIn(b'kind=18 reference=812 amount=1000', out)
                self.assertIn(b'kind=25 reference=1019 amount=1', out)
                self.assertIn(b'L1_Svetlograd_s1_MainQuest', out)
                self.assertIn(b'road_1', out)
                self.assertIn(b'root key=482', out)
                self.assertNotIn(b'Refused', out)
                return reader

            check_resume(moved_rel, 'moved')
            # Resave from a resumed interior session, resume the copy.
            resaver = _run_child(
                ['--walk', '--resume-checkpoint', moved_rel],
                ['save ' + again_rel, 'quit'])
            self.assertEqual(resaver.returncode, 0,
                             resaver.stderr[-1000:])
            self.assertTrue((ROOT / again_rel).exists())
            check_resume(again_rel, 'resaved')
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
