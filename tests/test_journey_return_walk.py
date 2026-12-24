"""RE-C670: save back in town after answering the priest, without trading."""
import copy
import json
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


class JourneyReturnWalkTest(unittest.TestCase):
    def test_return_arrival_answered_and_tamper_battery(self):
        tmpdir = tempfile.mkdtemp(prefix='journey-return-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        moved_rel = (base / 'interior-moved.sav.json').as_posix()
        arrival_rel = (base / 'town-arrival.sav.json').as_posix()
        answered_rel = (base / 'priest-answered.sav.json').as_posix()
        resaved_rel = (base / 'answered-resaved.sav.json').as_posix()
        sentinel_rel = (base / 'sentinel.sav.json').as_posix()
        sentinel = b'SENTINEL-C670'
        try:
            # Earn the reward, enter the interior, save the moved point.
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

            # Chain: resumed interior -> town arrival save -> priest ->
            # open-page sentinel refusal -> answer 568 -> answered save.
            (ROOT / sentinel_rel).write_bytes(sentinel)
            chain = _run_child(
                ['--walk', '--resume-checkpoint', moved_rel],
                ['exit-go tg_exit_L1_2.scr',
                 'inspect', 'map',
                 'save ' + arrival_rel,
                 'go L0.P741_priest1',
                 'inspect',
                 'open',
                 'save ' + sentinel_rel,
                 'choose 1',
                 'inspect',
                 'save ' + answered_rel,
                 'quit'])
            cout = chain.stdout
            self.assertEqual(chain.returncode, 0, chain.stderr[-2000:])
            self.assertIn(b'mask=hit', cout)
            self.assertIn(b'Walker: x=1218 y=616 cell=101,68', cout)
            self.assertIn(b'source=1218,616', cout)
            self.assertEqual(
                cout.count(b'cannot save while a page is open'), 1)
            self.assertEqual((ROOT / sentinel_rel).read_bytes(), sentinel)
            self.assertIn(b'Choice 1 -> reply 568.', cout)
            self.assertTrue((ROOT / arrival_rel).exists())
            self.assertTrue((ROOT / answered_rel).exists())
            answered = json.loads(
                (ROOT / answered_rel).read_text(encoding='utf-8'))
            self.assertEqual(answered['schema'], 37)
            self.assertEqual(answered['identity']['target'], [101, 68])
            self.assertEqual(
                (answered['walker']['x'], answered['walker']['y']),
                (3402, 589))
            arrival = json.loads(
                (ROOT / arrival_rel).read_text(encoding='utf-8'))
            self.assertEqual(arrival['schema'], 37)
            self.assertEqual(
                (arrival['walker']['x'], arrival['walker']['y']),
                (1218, 616))

            # Resume arrival alone and reach the priest from it.
            from_arrival = _run_child(
                ['--walk', '--resume-checkpoint', arrival_rel],
                ['inspect', 'map', 'go L0.P741_priest1',
                 'open', 'choose 1', 'inventory', 'diary', 'quit'])
            self.assertEqual(from_arrival.returncode, 0,
                             from_arrival.stderr[-2000:])
            self.assertIn(b'Page 5224 (L0.P741_priest1)', from_arrival.stdout)
            self.assertIn(b'kind=18 reference=812 amount=1000',
                          from_arrival.stdout)
            self.assertIn(b'root key=482', from_arrival.stdout)

            # Resume answered alone: no page replayed, reward intact;
            # resave and resume the copy back into the interior.
            resumed = _run_child(
                ['--walk', '--resume-checkpoint', answered_rel],
                ['inspect', 'map', 'inventory', 'quest-requests', 'diary',
                 'save ' + resaved_rel, 'quit'])
            rout = resumed.stdout
            self.assertEqual(resumed.returncode, 0, resumed.stderr[-2000:])
            self.assertNotIn(b'Page 5224', rout)
            self.assertIn(b'center=3402,589', rout)
            self.assertIn(b'kind=18 reference=812 amount=1000', rout)
            self.assertIn(b'kind=25 reference=1019 amount=1', rout)
            self.assertIn(b'root key=482', rout)
            back = _run_child(
                ['--walk', '--resume-checkpoint', resaved_rel],
                ['exit-go tg_exit_L1_2_1.scr', 'map', 'quit'])
            self.assertEqual(back.returncode, 0, back.stderr[-2000:])
            self.assertIn(b'Map: level=l1_2_1 center=774,688', back.stdout)

            # Held loads A(arrival) -> B(answered) -> A with real maps.
            held = _run_child(
                ['--walk', '--resume-checkpoint', arrival_rel],
                ['map', 'load ' + answered_rel, 'map',
                 'load ' + arrival_rel, 'map', 'quit'])
            self.assertEqual(held.returncode, 0, held.stderr[-2000:])
            self.assertEqual(held.stdout.count(b'Resumed committed'), 2)
            self.assertEqual(held.stdout.count(b'center=1218,616'), 2)
            self.assertEqual(held.stdout.count(b'center=3402,589'), 1)

            # Tamper battery on copies of the answered document.
            def refused(name, mutate):
                forged = copy.deepcopy(answered)
                mutate(forged)
                rel = (base / ('tamper-%s.sav.json' % name)).as_posix()
                (ROOT / rel).write_text(
                    json.dumps(forged, sort_keys=True, ensure_ascii=False),
                    encoding='utf-8')
                proc = _run_child(
                    ['--walk', '--resume-checkpoint', rel],
                    ['map', 'quit'])
                self.assertEqual(proc.returncode, 2,
                                 (name, proc.stdout[-300:],
                                  proc.stderr[-300:]))
                self.assertNotIn(b'Walker:', proc.stdout)
                return proc

            def to_town(d):
                d['schema'] = 16
                d['profile'] = (
                    'calculated-placed-journey-walk-closed-progress-v1')
                d['walker']['target'] = [309, 51]
            proc = refused('cross-town', to_town)
            self.assertIn(b'identity destination', proc.stderr)

            def false_start(d):
                d['origin']['start'] = [3366, 643]
                d['walker']['start'] = [3366, 643]
            proc = refused('false-start', false_start)
            self.assertIn(b'restart origin', proc.stderr)

            def blocked(d):
                d['walker']['x'] = 3306
                d['walker']['y'] = 499
            refused('blocked-xy', blocked)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_direct_town_route_and_dismiss_refusal(self):
        tmpdir = tempfile.mkdtemp(prefix='journey-return-direct-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        direct_rel = (base / 'direct-answered.sav.json').as_posix()
        dismiss_rel = (base / 'dismiss-save.sav.json').as_posix()
        try:
            # Uninterrupted earned walk: town entry (309,51); dismissing
            # the priest page must not masquerade as the answered close.
            direct = _run_child(
                WALK_ARGS,
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-go tg_exit_L1_2.scr',
                 'go L0.P741_priest1',
                 'open', 'dismiss',
                 'save ' + dismiss_rel,
                 'open', 'choose 1',
                 'save ' + direct_rel,
                 'quit'])
            dout = direct.stdout
            self.assertEqual(direct.returncode, 0, direct.stderr[-2000:])
            self.assertFalse((ROOT / dismiss_rel).exists())
            self.assertIn(b'nearest is L0.P741_priest1', dout)
            self.assertIn(b'Choice 1 -> reply 568.', dout)
            self.assertTrue((ROOT / direct_rel).exists())
            doc = json.loads((ROOT / direct_rel).read_text(encoding='utf-8'))
            self.assertEqual(doc['schema'], 16)
            self.assertEqual(doc['identity']['target'], [309, 51])
            # The genuine direct document resumes fresh.
            resumed = _run_child(
                ['--walk', '--resume-checkpoint', direct_rel],
                ['inspect', 'map', 'quit'])
            self.assertEqual(resumed.returncode, 0, resumed.stderr[-2000:])
            self.assertIn(b'"level": "l1_2"', resumed.stdout)
            self.assertNotIn(b'Refused', resumed.stdout)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
