"""RE-C669: earned save inside L1_2_1, fresh resume, resave and resume."""
import copy
import json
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

    def test_return_to_priest_restart_and_tamper_battery(self):
        tmpdir = tempfile.mkdtemp(prefix='journey-interior-neg-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        moved_rel = (base / 'interior-moved.sav.json').as_posix()
        sentinel_rel = (base / 'sentinel.sav.json').as_posix()
        resave_rel = (base / 'held-resaved.sav.json').as_posix()
        sentinel = b'SENTINEL-3010'
        try:
            writer = _run_child(
                WALK_ARGS,
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-go tg_exit_L1_2.scr',
                 'exit-go tg_exit_L1_2_1.scr',
                 'walk 1 0 5',
                 'save ' + moved_rel,
                 'quit'])
            self.assertEqual(writer.returncode, 0, writer.stderr[-2000:])
            self.assertTrue((ROOT / moved_rel).exists())
            doc = json.loads((ROOT / moved_rel).read_text(encoding='utf-8'))
            self.assertEqual(doc['schema'], 36)

            # Leg 4: resumed interior -> exit to town (active-mask hit,
            # town landing source 1218,616) -> priest 5224/568 ->
            # restart returns to the fresh l1_3 origin.
            ret = _run_child(
                ['--walk', '--resume-checkpoint', moved_rel],
                ['exit-go tg_exit_L1_2.scr',
                 'go L0.P741_priest1',
                 'open', 'choose 1',
                 'inventory', 'diary',
                 'restart', 'inspect',
                 'quit'])
            rout = ret.stdout
            self.assertEqual(ret.returncode, 0, ret.stderr[-2000:])
            self.assertIn(b'mask=hit', rout)
            self.assertIn(b'source=1218,616', rout)
            self.assertIn(b'Page 5224 (L0.P741_priest1)', rout)
            self.assertIn(b'Choice 1 -> reply 568.', rout)
            self.assertIn(b'kind=18 reference=812 amount=1000', rout)
            self.assertIn(b'root key=482', rout)
            self.assertIn(b'Walker: x=3354 y=643 cell=279,71', rout)
            self.assertIn(b'nearest=L1_3.P1_Kotar@284,68', rout)

            # Leg 5 tamper battery on copies of the interior document.
            def refused_resume(name, mutate, argv=None):
                tampered = copy.deepcopy(doc)
                mutate(tampered)
                rel = (base / ('tamper-%s.sav.json' % name)).as_posix()
                (ROOT / rel).write_text(
                    json.dumps(tampered, sort_keys=True, ensure_ascii=False),
                    encoding='utf-8')
                proc = _run_child(
                    argv or ['--walk', '--resume-checkpoint', rel],
                    ['map', 'quit'])
                self.assertEqual(proc.returncode, 2,
                                 (name, proc.stdout[-300:],
                                  proc.stderr[-300:]))
                self.assertNotIn(b'Walker:', proc.stdout)

            refused_resume(
                'entry', lambda d: d['identity']['entry_point'].__setitem__(
                    'name', 'Bogus'))
            refused_resume(
                'target', lambda d: d['identity'].__setitem__(
                    'target', [65, 76]))
            refused_resume(
                'committed', lambda d: d['committed'].__setitem__(
                    'Kotar_povtor', 0.0))
            refused_resume(
                'owner-money', lambda d: [
                    i.__setitem__('amount', i['amount'] + 1)
                    for i in d['owner']['items']
                    if i['item_reference'] == 812])
            # Blocked but on-lattice destination cell (79,67).
            refused_resume(
                'blocked', lambda d: (
                    d['walker'].__setitem__('x', 954),
                    d['walker'].__setitem__('y', 607)))

            def false_origin(d):
                d['origin']['start'] = [3366, 643]
                d['walker']['start'] = [3366, 643]
                d['walker']['x'] += 12
            false_rel = (base / 'tamper-false-origin.sav.json').as_posix()
            forged = copy.deepcopy(doc)
            false_origin(forged)
            (ROOT / false_rel).write_text(
                json.dumps(forged, sort_keys=True, ensure_ascii=False),
                encoding='utf-8')
            proc = _run_child(
                ['--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--resume-checkpoint', false_rel],
                ['map', 'quit'])
            self.assertEqual(proc.returncode, 2, proc.stderr[-400:])
            self.assertNotIn(b'Walker:', proc.stdout)

            # Held late refusal (blocked doc) -> good load -> resave;
            # open-page save refuses without overwriting the sentinel;
            # the offered 568 is still answered afterwards.
            blocked_rel = (base / 'tamper-blocked.sav.json').as_posix()
            (ROOT / sentinel_rel).write_bytes(sentinel)
            held = _run_child(
                ['--walk', '--resume-checkpoint', moved_rel],
                ['load ' + blocked_rel,
                 'load ' + moved_rel,
                 'save ' + resave_rel,
                 'exit-go tg_exit_L1_2.scr',
                 'go L0.P741_priest1',
                 'open',
                 'save ' + sentinel_rel,
                 'choose 1',
                 'quit'])
            hout = held.stdout
            self.assertEqual(held.returncode, 0, held.stderr[-2000:])
            self.assertEqual(hout.count(b'blocked or outside'), 1)
            self.assertEqual(hout.count(b'Resumed committed'), 1)
            self.assertTrue((ROOT / resave_rel).exists())
            self.assertEqual(
                hout.count(b'cannot save while a page is open'), 1)
            self.assertEqual((ROOT / sentinel_rel).read_bytes(), sentinel)
            self.assertIn(b'Choice 1 -> reply 568.', hout)

            # Unearned route: no farewell dialogue -> interior save
            # refuses for lack of the earned owner, no file written.
            unearned_rel = (base / 'unearned.sav.json').as_posix()
            unearned = _run_child(
                WALK_ARGS,
                ['exit-go tg_exit_L1_2.scr',
                 'exit-go tg_exit_L1_2_1.scr',
                 'save ' + unearned_rel,
                 'quit'])
            self.assertEqual(unearned.returncode, 0,
                             unearned.stderr[-2000:])
            self.assertIn(b'no earned calculated Hero owner', unearned.stdout)
            self.assertFalse((ROOT / unearned_rel).exists())
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_origin_binding_trio_binding_held_positions(self):
        tmpdir = tempfile.mkdtemp(prefix='journey-interior-r2-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        land_rel = (base / 'interior-land.sav.json').as_posix()
        moved_rel = (base / 'interior-moved.sav.json').as_posix()
        town_rel = (base / 'town.sav.json').as_posix()
        try:
            writer = _run_child(
                WALK_ARGS,
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-go tg_exit_L1_2.scr',
                 'save ' + town_rel,
                 'exit-go tg_exit_L1_2_1.scr',
                 'save ' + land_rel,
                 'walk 1 0 5',
                 'save ' + moved_rel,
                 'quit'])
            self.assertEqual(writer.returncode, 0, writer.stderr[-2000:])
            doc = json.loads((ROOT / moved_rel).read_text(encoding='utf-8'))
            self.assertEqual(doc['schema'], 36)
            mx = doc['walker']['x']
            my = doc['walker']['y']
            land = json.loads((ROOT / land_rel).read_text(encoding='utf-8'))
            lx = land['walker']['x']
            ly = land['walker']['y']
            self.assertNotEqual((mx, my), (lx, ly))

            def write_copy(name, mutate, source):
                forged = copy.deepcopy(source)
                mutate(forged)
                rel = (base / ('%s.sav.json' % name)).as_posix()
                (ROOT / rel).write_text(
                    json.dumps(forged, sort_keys=True, ensure_ascii=False),
                    encoding='utf-8')
                return rel

            def refused(name, path, argv=None):
                proc = _run_child(
                    argv or ['--walk', '--resume-checkpoint', path],
                    ['map', 'quit'])
                self.assertEqual(proc.returncode, 2,
                                 (name, proc.stdout[-300:],
                                  proc.stderr[-300:]))
                self.assertNotIn(b'Walker:', proc.stdout)
                return proc

            # Coordinated false start: only the two starts shift (+12x),
            # XY unchanged on the shifted lattice. The declared fresh
            # start binds independently of the document.
            def false_start(d):
                d['origin']['start'] = [3366, 643]
                d['walker']['start'] = [3366, 643]
            proc = refused('false-start',
                           write_copy('false-start', false_start, doc))
            self.assertIn(b'restart origin', proc.stderr)
            # The genuine document still resumes and restart is intact.
            good = _run_child(
                ['--walk', '--resume-checkpoint', moved_rel],
                ['restart', 'inspect', 'quit'])
            self.assertEqual(good.returncode, 0, good.stderr[-1000:])
            self.assertIn(b'Walker: x=3354 y=643', good.stdout)

            # Cross-trio relabels refuse both ways; genuine town resumes.
            def to_town(d):
                d['schema'] = 16
                d['profile'] = (
                    'calculated-placed-journey-walk-closed-progress-v1')
                d['walker']['level'] = 'l1_2'
                d['walker']['target'] = [309, 51]

            def to_interior(d):
                d['schema'] = 36
                d['profile'] = (
                    'calculated-placed-journey-interior-walk-closed-progress-v1')
                d['walker']['level'] = 'l1_2_1'
                d['walker']['target'] = [64, 76]
            proc = refused('cross-town', write_copy('cross-town', to_town, doc))
            self.assertIn(b'identity destination', proc.stderr)
            town_doc = json.loads((ROOT / town_rel).read_text(encoding='utf-8'))
            self.assertEqual(town_doc['schema'], 16)
            proc = refused('cross-interior',
                           write_copy('cross-interior', to_interior, town_doc))
            self.assertIn(b'identity destination', proc.stderr)
            town_ok = _run_child(
                ['--walk', '--resume-checkpoint', town_rel],
                ['map', 'quit'])
            self.assertEqual(town_ok.returncode, 0, town_ok.stderr[-1000:])
            self.assertIn(b'x=3714 y=463', town_ok.stdout)

            # Held loads across two DIFFERENT valid interior positions.
            held = _run_child(
                ['--walk', '--resume-checkpoint', moved_rel],
                ['map', 'load ' + land_rel, 'map',
                 'load ' + moved_rel, 'map', 'quit'])
            hout = held.stdout
            self.assertEqual(held.returncode, 0, held.stderr[-2000:])
            self.assertEqual(hout.count(b'Resumed committed'), 2)
            self.assertIn(b'center=%d,%d' % (lx, ly), hout)
            self.assertEqual(
                hout.count(b'center=%d,%d' % (mx, my)), 2)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
