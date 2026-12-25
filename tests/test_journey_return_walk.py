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


def _inspect_states(out):
    """(target, person_id, last_reply, x, y) per inspect JSON line."""
    states = []
    for line in out.decode('utf-8', 'replace').splitlines():
        if '{"identity"' in line:
            try:
                doc = json.loads(line[line.index('{"identity"'):])
            except Exception:
                continue
            walker = doc.get('walker') or {}
            states.append((tuple(doc['identity']['target']),
                           doc['identity']['person_id'],
                           doc.get('last_reply'), walker.get('x'),
                           walker.get('y')))
    return states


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
        before_rel = (base / 'priest-before.sav.json').as_posix()
        dismiss_rel = (base / 'dismiss37.sav.json').as_posix()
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
                 'save ' + before_rel,
                 'open',
                 'save ' + sentinel_rel,
                 'dismiss',
                 'save ' + dismiss_rel,
                 'open',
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
            self.assertFalse((ROOT / dismiss_rel).exists())
            self.assertIn(b'requires the answered close', cout)
            # RE-C670 r2: before-open and answered differ only in the
            # tagged selection; entry, feet, origin and progress agree.
            before = json.loads(
                (ROOT / before_rel).read_text(encoding='utf-8'))
            self.assertEqual(before['boundary'], 'closed')
            self.assertNotIn('speaker_close', before)
            self.assertEqual(
                (before['walker']['x'], before['walker']['y']),
                (3402, 589))
            states = _inspect_states(cout)
            self.assertIn(((101, 68), None, None, 3402, 589), states)
            self.assertIn(((289, 59), None, 568, 3402, 589), states)
            answered = json.loads(
                (ROOT / answered_rel).read_text(encoding='utf-8'))
            self.assertEqual(answered['schema'], 37)
            self.assertEqual(answered['boundary'], 'speaker_closed')
            self.assertEqual(answered['speaker_close'], {
                'person_id': 'L0.P741_priest1', 'target': [289, 59],
                'reply': 568})
            self.assertEqual(answered['identity']['target'], [101, 68])
            self.assertEqual(answered['walker']['target'], [101, 68])
            self.assertEqual(
                (answered['walker']['x'], answered['walker']['y']),
                (3402, 589))
            _b, _a = copy.deepcopy(before), copy.deepcopy(answered)
            for _d in (_b, _a):
                _d.pop('boundary')
                _d.pop('speaker_close', None)
            self.assertEqual(_b, _a)
            arrival = json.loads(
                (ROOT / arrival_rel).read_text(encoding='utf-8'))
            self.assertEqual(arrival['schema'], 37)
            self.assertEqual(arrival['boundary'], 'closed')
            self.assertNotIn('speaker_close', arrival)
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
            # Fresh resume restores the answered priest selection
            # without opening a page or replaying reply 568.
            self.assertEqual(_inspect_states(rout)[0],
                             ((289, 59), None, 568, 3402, 589))
            _resaved = json.loads(
                (ROOT / resaved_rel).read_text(encoding='utf-8'))
            self.assertEqual(_resaved['boundary'], 'speaker_closed')
            self.assertEqual(_resaved['speaker_close']['reply'], 568)
            back = _run_child(
                ['--walk', '--resume-checkpoint', resaved_rel],
                ['exit-go tg_exit_L1_2_1.scr', 'map', 'quit'])
            self.assertEqual(back.returncode, 0, back.stderr[-2000:])
            self.assertIn(b'Map: level=l1_2_1 center=774,688', back.stdout)

            # Held loads A(arrival) -> B(answered) -> A with real maps.
            held = _run_child(
                ['--walk', '--resume-checkpoint', arrival_rel],
                ['inspect', 'map', 'load ' + answered_rel, 'inspect', 'map',
                 'load ' + before_rel, 'inspect', 'map',
                 'load ' + answered_rel, 'inspect', 'map', 'quit'])
            self.assertEqual(held.returncode, 0, held.stderr[-2000:])
            self.assertEqual(held.stdout.count(b'Resumed committed'), 3)
            self.assertEqual(held.stdout.count(b'center=1218,616'), 1)
            self.assertEqual(held.stdout.count(b'center=3402,589'), 3)
            # Held loads replace the selection marker both ways at the
            # same feet; no stale close survives an entry-only load.
            self.assertEqual(_inspect_states(held.stdout), [
                ((101, 68), None, None, 1218, 616),
                ((289, 59), None, 568, 3402, 589),
                ((101, 68), None, None, 3402, 589),
                ((289, 59), None, 568, 3402, 589)])

            # Tamper battery on copies of the answered document.
            def refused(name, mutate, source=None):
                forged = copy.deepcopy(answered if source is None else source)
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

            # Held late refusal preserves the whole prior selection;
            # a valid load and save then continue from it.
            blocked_rel = (base / 'tamper-blocked-xy.sav.json').as_posix()
            held_late = _run_child(
                ['--walk', '--resume-checkpoint', answered_rel],
                ['inspect', 'load ' + blocked_rel, 'inspect',
                 'load ' + answered_rel, 'inspect',
                 'save ' + (base / 'held-retry.sav.json').as_posix(),
                 'quit'])
            self.assertEqual(held_late.returncode, 0,
                             held_late.stderr[-2000:])
            self.assertIn(b'blocked or outside the frame; state unchanged',
                          held_late.stdout)
            _priest = ((289, 59), None, 568, 3402, 589)
            self.assertEqual(_inspect_states(held_late.stdout),
                             [_priest, _priest, _priest])
            _retry = json.loads(
                (ROOT / (base / 'held-retry.sav.json').as_posix()
                 ).read_text(encoding='utf-8'))
            self.assertEqual(_retry['boundary'], 'speaker_closed')

            proc = refused('close-field-removed',
                           lambda d: d.pop('speaker_close'))
            self.assertIn(b'lacks its speaker_close', proc.stderr)
            proc = refused('close-tag-closed',
                           lambda d: d.update({'boundary': 'closed'}))
            self.assertIn(b'carries a speaker_close', proc.stderr)
            proc = refused('close-reply-float',
                           lambda d: d['speaker_close'].update(
                               {'reply': 568.0}))
            self.assertIn(b'reply mismatch', proc.stderr)
            interior = json.loads(
                (ROOT / moved_rel).read_text(encoding='utf-8'))

            def inject36(d):
                d['boundary'] = 'speaker_closed'
                d['speaker_close'] = {
                    'person_id': 'L0.P741_priest1', 'target': [289, 59],
                    'reply': 568}
            proc = refused('close-injected-36', inject36, source=interior)
            self.assertIn(b'unsupported on this journey route', proc.stderr)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_direct_town_route_and_dismiss_refusal(self):
        tmpdir = tempfile.mkdtemp(prefix='journey-return-direct-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        direct_rel = (base / 'direct-answered.sav.json').as_posix()
        direct_before_rel = (base / 'direct-before.sav.json').as_posix()
        dismiss_rel = (base / 'dismiss-save.sav.json').as_posix()
        try:
            # Uninterrupted earned walk: town entry (309,51); dismissing
            # the priest page must not masquerade as the answered close.
            direct = _run_child(
                WALK_ARGS,
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-go tg_exit_L1_2.scr',
                 'go L0.P741_priest1',
                 'save ' + direct_before_rel,
                 'open', 'dismiss',
                 'save ' + dismiss_rel,
                 'open', 'choose 1',
                 'save ' + direct_rel,
                 'quit'])
            dout = direct.stdout
            self.assertEqual(direct.returncode, 0, direct.stderr[-2000:])
            self.assertFalse((ROOT / dismiss_rel).exists())
            self.assertIn(b'requires the answered close', dout)
            self.assertIn(b'Choice 1 -> reply 568.', dout)
            self.assertTrue((ROOT / direct_rel).exists())
            before16 = json.loads(
                (ROOT / direct_before_rel).read_text(encoding='utf-8'))
            self.assertEqual(before16['boundary'], 'closed')
            self.assertNotIn('speaker_close', before16)
            doc = json.loads((ROOT / direct_rel).read_text(encoding='utf-8'))
            self.assertEqual(doc['schema'], 16)
            self.assertEqual(doc['boundary'], 'speaker_closed')
            self.assertEqual(doc['speaker_close'], {
                'person_id': 'L0.P741_priest1', 'target': [289, 59],
                'reply': 568})
            self.assertEqual(doc['identity']['target'], [309, 51])
            _b, _a = copy.deepcopy(before16), copy.deepcopy(doc)
            for _d in (_b, _a):
                _d.pop('boundary')
                _d.pop('speaker_close', None)
            self.assertEqual(_b, _a)
            # The genuine direct document resumes fresh.
            resumed = _run_child(
                ['--walk', '--resume-checkpoint', direct_rel],
                ['inspect', 'map', 'quit'])
            self.assertEqual(resumed.returncode, 0, resumed.stderr[-2000:])
            self.assertIn(b'"level": "l1_2"', resumed.stdout)
            self.assertNotIn(b'Refused', resumed.stdout)
            self.assertEqual(_inspect_states(resumed.stdout)[0],
                             ((289, 59), None, 568, 3546, 481))
            # Held 16 replacement at fixed feet, both directions.
            held16_before = (base / 'held16-before.sav.json').as_posix()
            held = _run_child(
                ['--walk', '--resume-checkpoint', direct_before_rel],
                ['inspect', 'load ' + direct_rel, 'inspect',
                 'load ' + direct_before_rel, 'inspect',
                 'save ' + held16_before, 'quit'])
            self.assertEqual(held.returncode, 0, held.stderr[-2000:])
            self.assertEqual(_inspect_states(held.stdout), [
                ((309, 51), None, None, 3546, 481),
                ((289, 59), None, 568, 3546, 481),
                ((309, 51), None, None, 3546, 481)])
            _h16 = json.loads(
                (ROOT / held16_before).read_text(encoding='utf-8'))
            self.assertEqual(_h16['boundary'], 'closed')
            self.assertNotIn('speaker_close', _h16)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_returned19_writer_and_door_staging(self):
        """RE-C670 r3: genuine 19 saves through the shared writer; held
        Load stages the saved door state before collision checks."""
        import placed_terminal as pt

        c296 = ('runs/c255-acq-20261118T163802Z-22420-771800/'
                'save-shots/c296-returned.journey')
        self.assertTrue((ROOT / c296).exists(), c296)
        tmpdir = tempfile.mkdtemp(prefix='journey-r3-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        new19_rel = (base / 'returned19-new.sav.json').as_posix()
        open_rel = (base / 'door-open37.sav.json').as_posix()
        closed_rel = (base / 'door-closed37.sav.json').as_posix()
        try:
            # Real session startup for the genuine returned document,
            # then the panel's actual writer call.
            session = pt.PlacedTerminalSession('l1_2', (312, 302))
            session.walk_adopt_journey_entry(c296)
            session.walk_enable()
            session.walk_load_returned_journey_position(c296)
            self.assertEqual(session.committed.get(
                'CryindgGuard_povtor'), 3.0)
            size = session.walk_save_journey_position(new19_rel)
            self.assertEqual(size, (ROOT / new19_rel).stat().st_size)
            doc19 = json.loads((ROOT / new19_rel).read_text(encoding='utf-8'))
            self.assertEqual(doc19['schema'], 19)
            self.assertEqual(
                doc19['identity']['entry_point']['name'], 'L1_2_e_L1_1')
            self.assertEqual(
                (doc19['walker']['x'], doc19['walker']['y']), (3750, 2722))
            self.assertEqual(doc19['origin']['start'], [3354, 643])
            self.assertNotIn('speaker_close', doc19)
            good_bytes = (ROOT / new19_rel).read_bytes()
            # Unsupported/missing route facts refuse without replacing.
            session.script_owners = {'L0.P741_priest1': {'QST_1_0_51': 1}}
            with self.assertRaises(Exception):
                session.walk_save_journey_position(new19_rel)
            session.script_owners = {}
            self.assertEqual((ROOT / new19_rel).read_bytes(), good_bytes)
            saved_committed = dict(session.committed)
            session.committed = {
                k: v for k, v in saved_committed.items()
                if k != 'CryindgGuard_povtor'}
            with self.assertRaises(Exception):
                session.walk_save_journey_position(new19_rel)
            session.committed = saved_committed
            self.assertEqual((ROOT / new19_rel).read_bytes(), good_bytes)
            session.walk_save_journey_position(new19_rel)
            del session

            # Fresh CLI resume of the rewritten 19 document.
            fresh19 = _run_child(
                ['--walk', '--resume-checkpoint', new19_rel],
                ['inspect', 'quit'])
            self.assertEqual(fresh19.returncode, 0, fresh19.stderr[-2000:])
            self.assertEqual(_inspect_states(fresh19.stdout)[0],
                             ((312, 302), None, None, 3750, 2722))

            # Door pair from the real writer with a controlled door
            # setup (door_durazky opened in-session, feet placed in
            # its passage cell (290,146)); one-fact closed variant.
            s37 = pt.PlacedTerminalSession('l1_2', (101, 68))
            s37.walk_adopt_journey_entry('runs/re-3013/after37.sav.json')
            s37.walk_enable()
            s37.walk_load_journey_position('runs/re-3013/after37.sav.json')
            self.assertEqual(
                s37.walk_scene.door_layer.doors['door_durazky']['state'], 0)
            default_rel = (base / 'door-default37.sav.json').as_posix()
            s37.walk_save_journey_position(default_rel)
            s37.walk_scene.door_layer.set_state('door_durazky', 1)
            delta_rel = (base / 'door-delta37.sav.json').as_posix()
            s37.walk_save_journey_position(delta_rel)
            s37.walker.x, s37.walker.y = 3486, 1318
            self.assertFalse(s37.walker.blocked(3486, 1318))
            # RE-C670 r4: an unrepresentable live door refuses the
            # writer before any good file is replaced.
            sentinel_rel = (base / 'writer-sentinel.sav.json').as_posix()
            (ROOT / sentinel_rel).write_bytes(b'GOOD-R4')
            s37.walk_scene.door_layer.doors['bogus_z9'] = {
                'state': 1, 'cg': set()}
            with self.assertRaises(Exception):
                s37.walk_save_journey_position(sentinel_rel)
            self.assertEqual((ROOT / sentinel_rel).read_bytes(), b'GOOD-R4')
            del s37.walk_scene.door_layer.doors['bogus_z9']
            s37.walk_save_journey_position(open_rel)
            del s37
            odoc = json.loads((ROOT / open_rel).read_text(encoding='utf-8'))
            self.assertEqual(odoc['walker'].get('doors'),
                             {'door_durazky': 1})
            cdoc = copy.deepcopy(odoc)
            cdoc['walker'].pop('doors', None)
            (ROOT / closed_rel).write_text(
                json.dumps(cdoc, sort_keys=True), encoding='utf-8')

            # Fresh: open passage loads and walks; closed variant rc2.
            fresh_open = _run_child(
                ['--walk', '--resume-checkpoint', open_rel],
                ['inspect', 'walk 1 0 1', 'inspect', 'quit'])
            self.assertEqual(fresh_open.returncode, 0,
                             fresh_open.stderr[-2000:])
            self.assertEqual(_inspect_states(fresh_open.stdout), [
                ((289, 59), None, 568, 3486, 1318),
                ((289, 59), None, 568, 3498, 1318)])
            fresh_closed = _run_child(
                ['--walk', '--resume-checkpoint', closed_rel],
                ['inspect', 'quit'])
            self.assertEqual(fresh_closed.returncode, 2)
            self.assertNotIn(b'Walker:', fresh_closed.stdout)

            # Held: closed live scene -> open doc loads (staged doors);
            # closed variant then refuses preserving the whole state.
            held2 = _run_child(
                ['--walk', '--resume-checkpoint', 'runs/re-3013/after37.sav.json'],
                ['inspect', 'load ' + open_rel, 'inspect',
                 'walk 1 0 1', 'inspect',
                 'load ' + closed_rel, 'inspect',
                 'walk 1 0 1', 'inspect', 'quit'])
            self.assertEqual(held2.returncode, 0, held2.stderr[-2000:])
            self.assertIn(
                b'blocked or outside the frame; state unchanged',
                held2.stdout)
            self.assertEqual(_inspect_states(held2.stdout), [
                ((289, 59), None, 568, 3402, 589),
                ((289, 59), None, 568, 3486, 1318),
                ((289, 59), None, 568, 3498, 1318),
                ((289, 59), None, 568, 3498, 1318),
                ((289, 59), None, 568, 3510, 1318)])

            # RE-C670 r4 leg 1: unknown/null door facts refuse at
            # their specific gates; omission remains valid defaults.
            def door_refused(name, doors):
                forged = json.loads((ROOT / open_rel).read_text(
                    encoding='utf-8'))
                forged['walker']['doors'] = doors
                rel = (base / ('door-%s.sav.json' % name)).as_posix()
                # Raw order preserved (no sort_keys): the two mixed
                # orders are distinct files with distinct digests.
                (ROOT / rel).write_text(
                    json.dumps(forged, ensure_ascii=False),
                    encoding='utf-8')
                proc = _run_child(
                    ['--walk', '--resume-checkpoint', rel],
                    ['inspect', 'quit'])
                self.assertEqual(proc.returncode, 2, (name, proc.stderr))
                self.assertNotIn(b'Walker:', proc.stdout)
                return proc, rel

            _digests = {}
            for _name, _doors in (
                    ('mixed-bogus-first', {'bogus_z9': 1,
                                           'door_durazky': 1}),
                    ('mixed-valid-first', {'door_durazky': 1,
                                           'bogus_z9': 1}),
                    ('unknown-only', {'bogus_z9': 1})):
                proc, _rel = door_refused(_name, _doors)
                self.assertIn(b'unknown door', proc.stderr)
                import hashlib as _hashlib
                _raw = (ROOT / _rel).read_text(encoding='utf-8')
                _digests[_name] = _hashlib.sha256(
                    _raw.encode('utf-8')).hexdigest()
                if _name == 'mixed-bogus-first':
                    self.assertLess(_raw.index('"bogus_z9"'),
                                    _raw.index('"door_durazky"'))
                if _name == 'mixed-valid-first':
                    self.assertLess(_raw.index('"door_durazky"'),
                                    _raw.index('"bogus_z9"'))
            self.assertNotEqual(_digests['mixed-bogus-first'],
                                _digests['mixed-valid-first'])
            proc, _rel = door_refused('doors-null', None)
            self.assertIn(b'walker doors snapshot is unsupported',
                          proc.stderr)
            proc, _rel = door_refused('doors-bool', {'door_durazky': True})
            self.assertIn(b'walker doors snapshot is unsupported',
                          proc.stderr)
            # Held valid-first mixed refusal preserves the whole live
            # state and leaks nothing into the live door layer: the
            # re-save still carries only the valid open delta.
            _mixed_rel = (base / 'door-mixed-valid-first.sav.json').as_posix()
            _leak_rel = (base / 'door-leak-check.sav.json').as_posix()
            held_mixed = _run_child(
                ['--walk', '--resume-checkpoint', open_rel],
                ['inspect', 'load ' + _mixed_rel, 'inspect',
                 'save ' + _leak_rel, 'quit'])
            self.assertEqual(held_mixed.returncode, 0,
                             held_mixed.stderr[-2000:])
            self.assertIn(b'unknown door', held_mixed.stdout)
            self.assertEqual(_inspect_states(held_mixed.stdout), [
                ((289, 59), None, 568, 3486, 1318),
                ((289, 59), None, 568, 3486, 1318)])
            _leak = json.loads((ROOT / _leak_rel).read_text(encoding='utf-8'))
            self.assertEqual(_leak['walker'].get('doors'),
                             {'door_durazky': 1})
            # Open -> omitted -> open replacement in one held session,
            # with writer re-saves proving the delta returns/gone.
            _seq_open = (base / 'seq-open.sav.json').as_posix()
            _seq_default = (base / 'seq-default.sav.json').as_posix()
            seq = _run_child(
                ['--walk', '--resume-checkpoint', open_rel],
                ['inspect', 'save ' + _seq_open,
                 'load ' + default_rel, 'inspect',
                 'save ' + _seq_default,
                 'load ' + open_rel, 'inspect', 'quit'])
            self.assertEqual(seq.returncode, 0, seq.stderr[-2000:])
            self.assertEqual(_inspect_states(seq.stdout), [
                ((289, 59), None, 568, 3486, 1318),
                ((289, 59), None, 568, 3402, 589),
                ((289, 59), None, 568, 3486, 1318)])
            self.assertEqual(
                json.loads((ROOT / _seq_open).read_text(
                    encoding='utf-8'))['walker'].get('doors'),
                {'door_durazky': 1})
            self.assertNotIn(
                'doors', json.loads((ROOT / _seq_default).read_text(
                    encoding='utf-8'))['walker'])
            # Fixed safe feet (priest): delta -> omitted -> delta in
            # one held session, re-saves prove the delta returns/gone
            # without feet moving; valid-first mixed refusal from the
            # omitted state leaks nothing into the live layer.
            _fx1 = (base / 'fixed-delta1.sav.json').as_posix()
            _fx2 = (base / 'fixed-default.sav.json').as_posix()
            _fx3 = (base / 'fixed-delta2.sav.json').as_posix()
            fixed = _run_child(
                ['--walk', '--resume-checkpoint', delta_rel],
                ['inspect', 'save ' + _fx1,
                 'load ' + default_rel, 'inspect',
                 'save ' + _fx2,
                 'load ' + delta_rel, 'inspect',
                 'save ' + _fx3, 'quit'])
            self.assertEqual(fixed.returncode, 0, fixed.stderr[-2000:])
            _priest_state = ((289, 59), None, 568, 3402, 589)
            self.assertEqual(_inspect_states(fixed.stdout),
                             [_priest_state, _priest_state, _priest_state])
            self.assertEqual(
                json.loads((ROOT / _fx1).read_text(
                    encoding='utf-8'))['walker'].get('doors'),
                {'door_durazky': 1})
            self.assertNotIn(
                'doors', json.loads((ROOT / _fx2).read_text(
                    encoding='utf-8'))['walker'])
            self.assertEqual(
                json.loads((ROOT / _fx3).read_text(
                    encoding='utf-8'))['walker'].get('doors'),
                {'door_durazky': 1})
            _mixed_fixed = copy.deepcopy(
                json.loads((ROOT / delta_rel).read_text(encoding='utf-8')))
            _mixed_fixed['walker']['doors'] = {
                'door_durazky': 1, 'bogus_z9': 1}
            _mixed_fixed_rel = (
                base / 'door-mixed-fixed.sav.json').as_posix()
            (ROOT / _mixed_fixed_rel).write_text(
                json.dumps(_mixed_fixed, ensure_ascii=False),
                encoding='utf-8')
            _fx_leak = (base / 'fixed-leak-check.sav.json').as_posix()
            leak = _run_child(
                ['--walk', '--resume-checkpoint', default_rel],
                ['inspect', 'load ' + _mixed_fixed_rel, 'inspect',
                 'save ' + _fx_leak, 'quit'])
            self.assertEqual(leak.returncode, 0, leak.stderr[-2000:])
            self.assertIn(b'unknown door', leak.stdout)
            self.assertEqual(_inspect_states(leak.stdout),
                             [_priest_state, _priest_state])
            self.assertNotIn(
                'doors', json.loads((ROOT / _fx_leak).read_text(
                    encoding='utf-8'))['walker'])
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_panel_source_switch_rollback(self):
        """RE-C670 r4 leg 2: a failed panel preparation after a
        successful checkpoint-source switch restores the previous
        evaluator inputs (real session, production load/writer)."""
        import placed_checkpoint as pc
        import placed_terminal as pt

        c296 = ('runs/c255-acq-20261118T163802Z-22420-771800/'
                'save-shots/c296-returned.journey')
        self.assertTrue((ROOT / c296).exists(), c296)
        tmpdir = tempfile.mkdtemp(prefix='journey-r4-panel-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        retry_rel = (base / 'panel-retry19.sav.json').as_posix()
        try:
            payload19 = pc.read_payload(c296)
            panel = pt.PlacedTerminalSession('l1_3', (284, 68))
            panel.walk_enable()
            eval_fields = ('_save_dir', 'source_snapshot', 'rows',
                           'counts', 'session')
            before_eval = {k: copy.deepcopy(getattr(panel, k, None))
                           for k in eval_fields}
            before_identity = panel.source_snapshot['identity']
            switched_identity = None
            with self.assertRaises(RuntimeError):
                with panel._checkpoint_source(payload19):
                    # Production decorated reader via its public load.
                    panel.walk_load_returned_journey_position(
                        c296, payload=payload19)
                    switched_identity = panel.source_snapshot['identity']
                    raise RuntimeError('controlled prepare failure')
            self.assertIsNotNone(switched_identity)
            self.assertNotEqual(switched_identity, before_identity)
            # Panel rollback now carries the evaluator fields (r4).
            for key in eval_fields:
                setattr(panel, key, before_eval[key])
            self.assertEqual(panel.source_snapshot['identity'],
                             before_identity)
            for key in eval_fields:
                self.assertEqual(getattr(panel, key), before_eval[key])
            # Retry from the legal origin: switch persists, the real
            # writer saves, and a fresh process resumes the copy.
            with panel._checkpoint_source(payload19):
                panel.walk_load_returned_journey_position(
                    c296, payload=payload19)
            self.assertEqual((panel.level, tuple(panel.target)),
                             ('l1_2', (312, 302)))
            panel.walk_save_journey_position(retry_rel)
            doc = json.loads((ROOT / retry_rel).read_text(encoding='utf-8'))
            self.assertEqual(doc['schema'], 19)
            fresh = _run_child(
                ['--walk', '--resume-checkpoint', retry_rel],
                ['inspect', 'quit'])
            self.assertEqual(fresh.returncode, 0, fresh.stderr[-2000:])
            self.assertEqual(_inspect_states(fresh.stdout)[0],
                             ((312, 302), None, None, 3750, 2722))
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
