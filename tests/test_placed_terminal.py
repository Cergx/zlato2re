"""The ordinary placed terminal: authored page, committed write, refusals, reentry."""
import contextlib
import glob
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

import placed_checkpoint  # noqa: E402
import placed_session  # noqa: E402
from party import HeroParty  # noqa: E402
from placed_session import PlacedSessionRefused  # noqa: E402
from placed_terminal import PlacedTerminalSession  # noqa: E402
import placed_terminal  # noqa: E402


def _session():
    return PlacedTerminalSession()


def _run(session, script):
    out = io.StringIO()
    code = session.run(stdin=io.StringIO(script), stdout=out)
    return code, out.getvalue()


def _c354_paid_fixture():
    """Generate the paid P543 input through ordinary play when absent."""
    import hashlib
    path = 'runs/iteration2245-c354/lifecycle/paid.json'
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO(
            '7629\ndismiss\ntravel L10_2\nspeaker 158 283\n'
            '7742\n7744\ndismiss\nsave %s\nquit\n' % path), stdout=out)
        if code != 0:
            raise AssertionError(out.getvalue())
    with open(path, 'rb') as stream:
        got = hashlib.sha256(stream.read()).hexdigest()
    if got != 'b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9':
        raise AssertionError('unexpected paid fixture hash %s' % got)
    return path


def _c361_earned_fixture(base):
    """The c361 child production (debt-earned checkpoint + result),
    generated once per code digest and copied into the caller's temp
    dir. The digest covers the child and the replay modules it drives,
    so any relevant change regenerates; the pinned checkpoint sha256
    is re-asserted on every use, exactly as the consuming tests do.
    """
    import hashlib
    import shutil
    import subprocess

    digest = hashlib.sha256()
    # Hash every replay module plus the child: the production drives
    # most of the replay package indirectly, and a narrow list would
    # let an unlisted parser/renderer change silently reuse stale
    # fixture bytes.
    child = os.path.join(ROOT, 'tests', 'c361_debt_panel_child.py')
    with open(child, 'rb') as stream:
        digest.update(stream.read())
    for path in sorted(glob.glob(os.path.join(ROOT, 'replay', '*.py'))):
        with open(path, 'rb') as stream:
            digest.update(stream.read())
    cache_dir = os.path.join(ROOT, 'runs', 'tmp-c361-fixture',
                             digest.hexdigest())
    saved = os.path.join(cache_dir, 'debt-earned.json')
    result = os.path.join(cache_dir, 'debt-result.json')
    if not (os.path.exists(saved) and os.path.exists(result)):
        os.makedirs(cache_dir, exist_ok=True)
        child = subprocess.run(
            [sys.executable, os.path.join('tests', 'c361_debt_panel_child.py'),
             ROOT, saved, result],
            cwd=ROOT, capture_output=True, text=True, timeout=300)
        if child.returncode != 0:
            raise AssertionError(child.stderr)
    with open(saved, 'rb') as stream:
        got = hashlib.sha256(stream.read()).hexdigest()
    if got != ('23faf8e098096218d1395f7d745017caca2be221'
               'b6b3ef72085c893396058361'):
        raise AssertionError('unexpected c361 earned fixture hash %s' % got)
    with open(result, 'rb') as stream:
        got_result = hashlib.sha256(stream.read()).hexdigest()
    if got_result != ('8b034f0a6d4f1cf65d30366b3f6675665875c4a69b60a9c65be2'
                      '95865f8d9c34'):
        raise AssertionError(
            'unexpected c361 result fixture hash %s' % got_result)
    saved_copy = os.path.join(base, 'debt-earned.json')
    result_copy = os.path.join(base, 'debt-result.json')
    shutil.copyfile(saved, saved_copy)
    shutil.copyfile(result, result_copy)
    return saved_copy, result_copy


def _transition_snapshot(session):
    """Freeze supported mutable state, not aliases to the live containers."""
    return json.loads(json.dumps({
        'identity': session.identity(), 'entry_point': session.entry_point,
        'view': session.view, 'closed_view': session.closed_view,
        'owner': session._owner_json(), 'committed': session.committed,
        'quest_requests': session.quest_requests,
        'party': session.party_json(), 'party_result': session.party_result,
        'policy_state': session.policy_state.stored(),
        'policy_result': session.policy_result,
        'delivery': vars(session.delivery),
        'presentation': vars(session.presentation),
        'published': session.published, 'last_reply': session.last_reply,
        'last_clear_header': (None if session.last_clear_header is None
                              else session.last_clear_header.hex()),
        'resumed': session.resumed, 'checkpoint_path': session.checkpoint_path,
    }))


def _json_inputs(inputs):
    """The session inputs in JSON shape; person sets become sorted names."""
    shaped = {}
    for name, value in inputs.items():
        if isinstance(value, dict):
            shaped[name] = {
                key: (sorted(item) if isinstance(item, (set, frozenset)) else item)
                for key, item in value.items()}
        elif isinstance(value, (set, frozenset)):
            shaped[name] = sorted(value)
        else:
            shaped[name] = value
    return json.loads(json.dumps(shaped, default=repr))


def _whole_transition_snapshot(session):
    """Freeze transition state and the live inputs used by the evaluator."""
    snapshot = _transition_snapshot(session)
    snapshot['script_owners'] = {person: dict(rows)
                                 for person, rows in session.script_owners.items()}
    snapshot['session_inputs'] = _json_inputs(session.session)
    snapshot['session_values'] = session.session_values()
    snapshot['invocation_identity'] = session.invocation_identity
    snapshot['level'] = session.level
    snapshot['target'] = session.target
    snapshot['area_key'] = session.area_key
    snapshot['seed'] = session.seed
    snapshot['allow_journey'] = session.allow_journey
    snapshot['save_rows'] = session.rows
    snapshot['save_counts'] = session.counts
    snapshot['live_item_counts'] = dict(session._live_item_counts())
    return json.loads(json.dumps(snapshot))


def _raw_ally_page(phrase_key):
    """The raw evaluated-page shape for ONE authored ally order.

    API shape only, not a packaged page and no native claim: `phrase_key` None
    is a page that ends the conversation, any other key publishes that page.
    The single `RS_ALLY_CMD` targets the admitted companion and asks for the
    native zero-order case (`CMD_ALLY_DO_NOT_FIGHT`), whose decision is the
    bounded native-backed FLEE branch. Every other effect family is absent, so
    the ally-only effects-presence predicate in `open_placed_dialogue` is
    exactly what decides whether the no-page shape becomes a `placed_close`.
    """
    from cs_dialogue import RS_ALLY_CMD

    return {'phrase_key': phrase_key,
            'reply_keys': (),
            'selectable_keys': (),
            'lines': (),
            'policy_commands': ({'command_id': RS_ALLY_CMD,
                                 'person': 'L2_1.P143_Zemfira',
                                 'policy': 'CMD_ALLY_DO_NOT_FIGHT'},)}


class PlacedTerminalTest(unittest.TestCase):
    def test_walk_mode_is_opt_in_proximity_gated_and_restart_is_page_free(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as td:
            checkpoint = os.path.join(td, 'walk-a.json')
            steps = '\n'.join(['walk 1 0'] * 4)
            away = '\n'.join(['walk -1 0'] * 7)
            back = '\n'.join(['walk 1 0'] * 7)
            script = (
                'open\n'
                'speaker L10.P540_Turbernian_Commander\n'
                + steps + '\nopen\nchoose 2\nchoose 1\nchoose 1\n'
                'inventory\nitem 0 532\ndismiss\nsave %s\n'
                % checkpoint + away + '\nsave %s\nload %s\n'
                % (checkpoint, checkpoint) + back + '\nopen\ndismiss\n'
                'load %s\nopen\ndismiss\nrestart\ninspect\nquit\n' % checkpoint)
            code, text = _run(session, script)
        self.assertEqual(code, 0)
        self.assertIn('nearest=none', text)
        self.assertIn('no packaged speaker within 6 cells', text)
        self.assertIn('remote speaker selection is disabled', text)
        self.assertIn('nearest=L10.P540_Turbernian_Commander@210,125 distance=6',
                      text)
        self.assertIn('Page 7807', text)
        self.assertIn('reference=812 amount=1000', text)
        self.assertIn('reference=532 amount=1', text)
        self.assertIn('Saved ', text)
        self.assertIn('save requires the l10_1 commander, the journey P552 end, or the closed Zemfira companion boundary within reach', text)
        self.assertIn('load requires the l10_1 commander within reach', text)
        self.assertIn('Restarted at the declared outside walk start; no page',
                      text)
        self.assertIsNone(session.view)
        self.assertEqual(session.walker.x, session.walk_start[0])
        self.assertIn('"page": null', text)

    def test_walk_travel_stages_destination_and_restart_restores_origin(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        before = (session.level, session.target, session.walker.x, session.walker.y)
        with self.assertRaises(PlacedSessionRefused):
            session.walk_travel('L10_5', 'tg_exit_L10_2.scr')
        self.assertEqual((session.level, session.target, session.walker.x,
                          session.walker.y), before)
        entry = session.walk_travel('L10_2', 'tg_exit_L10_2.scr')
        self.assertEqual(entry['name'], 'L10_2_e_L10_1')
        self.assertEqual(session.level, 'l10_2')
        self.assertEqual((session.walker.x, session.walker.y),
                         (26 * 12 + 6, 277 * 9 + 4))
        self.assertIsNone(session.view)
        status = session.walk_restart()
        self.assertIn('nearest=none', status)
        self.assertEqual(session.level, 'l10_1')
        self.assertEqual((session.walker.x, session.walker.y),
                         (session.walk_start[0], session.walk_start[1]))
        self.assertIsNone(session.view)

    def test_walk_status_reports_ambiguous_nearest_and_open_refuses(self):
        # Native admission blocks the old blind eastward walk (building
        # cells on the entry row); route to an ambiguous-nearest cell
        # through the native planner instead.
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        session.walk_travel('L10_2', 'tg_exit_L10_2.scr')
        from dialogue_entry import DialogueEntryError
        from placed_dialogue import nearest_placed_person
        from sef_text import level_inhabitants
        rows = level_inhabitants(session.levels, session.level)

        def ambiguous(x, y):
            try:
                nearest_placed_person(rows, (x // 12, y // 9), 6)
            except DialogueEntryError:
                return True
            return False

        plan = session._walk_plan_goal(ambiguous, 'ambiguous', None)
        session._walk_consume(plan, 'ambiguous', io.StringIO())
        self.assertIn('nearest=ambiguous', session.walk_status())
        with self.assertRaises(Exception):
            session.walk_open()

    def test_walk_mode_supports_l2_2_1_zemfira_anchor(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.walk_enable()
        self.assertIn('nearest=none', session.walk_status())
        for _ in range(4):
            session.walk_step(1, 0)
        self.assertIn('nearest=L2_1.P143_Zemfira@110,63 distance=6',
                      session.walk_status())
        view = session.walk_open()
        self.assertEqual(view['person_id'], 'L2_1.P143_Zemfira')

    def test_walk_save_load_companion_current_and_removed_states(self):
        writer = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        writer.walk_enable()
        for _ in range(4):
            writer.walk_step(1, 0)
        writer.walk_open()
        writer.choose(4391)
        writer.choose(4462)
        writer.choose(568)
        self.assertEqual(writer.policy_state.stored(),
                         {'policies': {'L2_1.P143_Zemfira': 0},
                          'flags': {'L2_1.P143_Zemfira': 1}})
        self.assertIsNotNone(writer.walk_require_save_context())
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as td:
            a = os.path.join(td, 'companion-current.json')
            b = os.path.join(td, 'companion-removed.json')
            saved = writer.save(a)
            self.assertEqual(saved['profile'], 'companion')
            writer.walk_open()
            self.assertEqual(writer.choose(6645)['phrase_key'], 899)
            writer.choose(900)
            self.assertEqual(writer.party.members, ())
            self.assertEqual(writer.party_result, 3.0)
            self.assertEqual(writer.committed, {'L23_zevfira_povtor': 4.0})
            self.assertIsNotNone(writer.walk_require_save_context())
            saved_b = writer.save(b)
            self.assertEqual(saved_b['profile'], 'companion')
            self.assertNotEqual(open(a, 'rb').read(), open(b, 'rb').read())

            loader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            loader.walk_enable()
            for _ in range(4):
                loader.walk_step(1, 0)
            code, text = _run(loader, 'load "%s"\nparty\nstatus\nquit\n' % a)
            self.assertEqual(code, 0)
            self.assertNotIn('Refused', text)
            self.assertIn('Resumed committed: none.', text)
            self.assertEqual(loader.party.members, ('L2_1.P143_Zemfira',))
            self.assertEqual(loader.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertIsNone(loader.view)
            self.assertEqual((loader.walker.x, loader.walker.y), (1248, 567))
            self.assertIn('nearest=L2_1.P143_Zemfira@110,63 distance=6', text)

            self.assertIsNotNone(loader.walk_companion_context())
            self.assertEqual(loader.resume(b), {'L23_zevfira_povtor': 4.0})
            self.assertEqual(loader.party.members, ())
            self.assertEqual(loader.party_result, 3.0)
            self.assertEqual(loader.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertIsNone(loader.view)

    def test_walk_map_is_fixed_13x13_and_read_only_on_open_page(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.walk_enable()
        body = session.walk_map()
        lines = body.splitlines()
        self.assertIn('Map: level=l2_2_1 center=1200,567 step=12 x=columns y=rows PORT_ONLY',
                      lines[0])
        self.assertEqual(len(lines[1:14]), 13)
        self.assertTrue(all(len(row) == 13 for row in lines[1:14]))
        self.assertEqual(lines[1 + 6][6], '@')
        self.assertEqual(session.walker.x, 1200)
        self.assertEqual(session.walker.y, 567)
        # Each displayed glyph is the live Player.blocked sample.
        for j in range(-6, 7):
            row = lines[1 + j + 6]
            for i in range(-6, 7):
                if i == 0 and j == 0:
                    continue
                expected = '#' if session.walker.blocked(
                    1200 + i * 12, 567 + j * 9) else '.'
                self.assertEqual(row[i + 6], expected)
        self.assertEqual(body, session.walk_map())
        # Open-page map is allowed and does not close or mutate the page.
        for _ in range(4):
            session.walk_step(1, 0)
        open_body = session.walk_map()
        view = session.walk_open()
        page_key = view['phrase_key']
        self.assertEqual(session.walk_map(), open_body)
        self.assertEqual(session.view['phrase_key'], page_key)
        code, text = _run(session, 'map extra\nmap\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('map takes no arguments', text)
        self.assertIn('Map: level=l2_2_1', text)
        outside = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        code, text = _run(outside, 'map\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('map is available only with --walk', text)

    def test_walk_position_owner_checkpoint_restores_exact_xy_after_load(self):
        import shutil
        import tempfile
        tmp = tempfile.mkdtemp(dir=os.path.join(ROOT, 'runs'))
        try:
            a = os.path.join(tmp, 'A.json')
            b = os.path.join(tmp, 'B.json')
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            session.walk_enable()
            code, text = _run(
                session,
                'walk 1 0 4\nopen\nchoose 2\nchoose 1\nchoose 1\ndismiss\n'
                'save "%s"\nwalk 0 1\nstatus\nsave "%s"\n'
                'load "%s"\nstatus\nload "%s"\nstatus\nquit\n' % (a, b, a, b))
            self.assertEqual(code, 0)
            for path in (a, b):
                self.assertIn('Saved %d bytes to %s' % (os.path.getsize(path), path), text)
            self.assertIn('x=2448 y=1125 cell=204,125', text)
            self.assertIn('x=2448 y=1134 cell=204,126', text)
            self.assertEqual((session.walker.x, session.walker.y), (2448, 1134))
            self.assertIsNotNone(session.hero_owner)
            self.assertIsNone(session.view)
            # The new positional profile is explicit: a non-walk consumer refuses it.
            outside = PlacedTerminalSession(level='l10_1', target=(210, 125))
            code, text = _run(outside, 'load "%s"\nquit\n' % a)
            self.assertEqual(code, 0)
            self.assertIn('walker-position profile requires --walk', text)
            self.assertEqual((outside.walker.x if getattr(outside, 'walker', None) else None), None)
            # A checkpoint-only launch adopts the strict saved level/target.
            output = io.StringIO()
            with patch('sys.stdin', io.StringIO('status\nquit\n')), \
                    contextlib.redirect_stdout(output):
                code = placed_terminal.main(['--walk', '--resume-checkpoint', a])
            self.assertEqual(code, 0)
            self.assertIn('level=l10_1 target=[210, 125]', output.getvalue())
            self.assertIn('x=2448 y=1125', output.getvalue())
        finally:
            shutil.rmtree(tmp)

    def test_walk_companion_checkpoint_info_is_saved_read_only(self):
        import shutil
        import tempfile
        tmp = tempfile.mkdtemp(dir=os.path.join(ROOT, 'runs'))
        try:
            a = os.path.join(tmp, 'A.json')
            b = os.path.join(tmp, 'B.json')
            session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            session.walk_enable()
            code, text = _run(
                session,
                'walk 1 0 4\nopen\nchoose 3\nchoose 1\nchoose 1\n'
                'save "%s"\nwalk 0 1\ncheckpoint-info\ncheckpoint-info\n'
                'open\nchoose 2\nchoose 1\nsave "%s"\ncheckpoint-info\n'
                'load "%s"\ncheckpoint-info\ncheckpoint-info "%s"\n' % (a, b, a, b))
            self.assertEqual(code, 0)
            self.assertGreaterEqual(text.count('saved walker (SAVED, NOT LIVE):'), 3)
            self.assertIn('xy=1248,567 step=12', text)
            self.assertIn('xy=1248,576 step=12', text)
            self.assertIn('saved party members (document order): []', text)
            self.assertIn('saved party result: 3.0', text)
            self.assertIn('saved owner data: absent', text)
            self.assertIn('L23_zevfira_povtor=4', text)
            self.assertIn('saved party members (document order): []', text)
            
            self.assertEqual((session.walker.x, session.walker.y), (1248, 567))
            self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
            self.assertTrue(session.resumed)
            # No-current, open-page and non-walk refuse without body/state changes.
            empty = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            empty.walk_enable()
            code, text = _run(empty, 'walk 1 0 4\ncheckpoint-info\n')
            self.assertIn('no current checkpoint path', text)
            empty.checkpoint_path = b
            view = empty.walk_open(); key = view['phrase_key']
            code, text = _run(empty, 'checkpoint-info\n')
            self.assertIn('page is open', text)
            self.assertEqual(empty.view['phrase_key'], key)
            outside = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            outside.checkpoint_path = b
            code, text = _run(outside, 'dismiss\ncheckpoint-info\n')
            self.assertIn('requires --walk for inspection', text)
        finally:
            shutil.rmtree(tmp)

    def test_walk_go_consumes_shared_plan_and_refuses_without_movement(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        body = session.walk_route('L10.P540_Turbernian_Commander')
        code, text = _run(session, 'go L10.P540_Turbernian_Commander\n'
                                  'go L10.P540_Turbernian_Commander\nstatus\n')
        self.assertEqual(code, 0)
        self.assertIn('Arrived: speaker=L10.P540_Turbernian_Commander '
                      'source=2400,1125 endpoint=2448,1125 steps=4', text)
        self.assertIn('source=2448,1125 endpoint=2448,1125 steps=0', text)
        self.assertIn('x=2448 y=1125 cell=204,125', text)
        self.assertEqual((session.walker.x, session.walker.y, session.view), (2448, 1125, None))
        self.assertIn('walk 1 0 4', body)
        before = (session.walker.x, session.walker.y, session.view)
        code, text = _run(session, 'go L10.Nope\ngo\ngo L10.P540_Turbernian_Commander extra\n')
        self.assertEqual(code, 0)
        self.assertIn('is not present in the current level', text)
        self.assertIn('use go <speaker-id>', text)
        self.assertEqual((session.walker.x, session.walker.y, session.view), before)
        view = session.walk_open()
        key = view['phrase_key']
        code, text = _run(session, 'go L10.P540_Turbernian_Commander\n')
        self.assertEqual(code, 0)
        self.assertIn('cannot route while a page is open', text)
        self.assertEqual(session.view['phrase_key'], key)
        outside = PlacedTerminalSession(level='l10_1', target=(210, 125))
        code, text = _run(outside, 'go L10.P540_Turbernian_Commander\n')
        self.assertEqual(code, 0)
        self.assertIn('go is available only with --walk', text)

    def test_walk_companion_position_checkpoint_restores_xy_roster_and_orders(self):
        import shutil
        import tempfile
        tmp = tempfile.mkdtemp(dir=os.path.join(ROOT, 'runs'))
        try:
            a = os.path.join(tmp, 'A.json')
            b = os.path.join(tmp, 'B.json')
            session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            session.walk_enable()
            code, text = _run(
                session,
                'walk 1 0 4\nopen\nchoose 3\nchoose 1\nchoose 1\n'
                'save "%s"\nwalk 0 1\nopen\nchoose 2\nchoose 1\n'
                'save "%s"\nload "%s"\nstatus\nparty\n'
                'load "%s"\nstatus\nparty\n' % (a, b, a, b))
            self.assertEqual(code, 0)
            self.assertIn('Resumed committed: none.', text)
            self.assertIn('Resumed committed: L23_zevfira_povtor=4.', text)
            self.assertIn('x=1248 y=567', text)
            self.assertIn('x=1248 y=576', text)
            self.assertIn('policy L2_1.P143_Zemfira: code=1', text)
            self.assertIn('members: (none)', text)
            self.assertIn('last authored result: 3.0', text)
            for path in (a, b):
                self.assertIn('Saved %d bytes to %s' % (os.path.getsize(path), path), text)
            self.assertEqual((session.walker.x, session.walker.y), (1248, 576))
            self.assertEqual(session.party.members, ())
            self.assertEqual(session.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 1}, 'flags': {}})
            # A checkpoint-only launch adopts level/target and restores B page-free.
            output = io.StringIO()
            with patch('sys.stdin', io.StringIO('status\nparty\nquit\n')), \
                    contextlib.redirect_stdout(output):
                code = placed_terminal.main(['--walk', '--resume-checkpoint', b])
            self.assertEqual(code, 0)
            self.assertIn('x=1248 y=576', output.getvalue())
            self.assertIn('members: (none)', output.getvalue())
            # Non-walk consumers refuse the positional profile.
            outside = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            outside.checkpoint_path = b
            code, text = _run(outside, 'dismiss\nload "%s"\nquit\n' % b)
            self.assertEqual(code, 0)
            self.assertIn('walker companion profile requires --walk', text)
            # Explicit matching context works; mismatching context refuses.
            output = io.StringIO()
            with patch('sys.stdin', io.StringIO('status\nquit\n')), \
                    contextlib.redirect_stdout(output):
                code = placed_terminal.main(
                    ['--walk', '--level', 'l2_2_1', '--x', '110', '--y', '63',
                     '--resume-checkpoint', b])
            self.assertEqual(code, 0)
            self.assertIn('x=1248 y=576', output.getvalue())
            output = io.StringIO()
            with patch('sys.stdin', io.StringIO('quit\n')), \
                    contextlib.redirect_stdout(output), \
                    contextlib.redirect_stderr(output):
                code = placed_terminal.main(
                    ['--walk', '--level', 'l10_1', '--x', '210', '--y', '125',
                     '--resume-checkpoint', b])
            self.assertEqual(code, 2)
            self.assertIn('refused resume', output.getvalue())
            # Off-lattice and blocked positional documents refuse without install.
            bad = json.loads(pathlib.Path(b).read_bytes())
            bad['walker']['x'] = 1249
            bad_path = os.path.join(tmp, 'off-lattice.json')
            with open(bad_path, 'w', encoding='utf-8') as stream:
                json.dump(bad, stream)
            loader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            loader.walk_enable()
            loader.walk_step(1, 0); loader.walk_step(1, 0)
            loader.walk_step(1, 0); loader.walk_step(1, 0)
            before = (loader.walker.x, loader.walker.y, loader.party.members)
            code, text = _run(loader, 'load "%s"\nstatus\nquit\n' % bad_path)
            self.assertEqual(code, 0)
            self.assertIn('off the 12px lattice', text)
            self.assertEqual((loader.walker.x, loader.walker.y, loader.party.members), before)
            blocked = dict(bad, walker=dict(bad['walker'], x=0, y=0))
            blocked_path = os.path.join(tmp, 'blocked.json')
            with open(blocked_path, 'w', encoding='utf-8') as stream:
                json.dump(blocked, stream)
            code, text = _run(loader, 'load "%s"\nstatus\nquit\n' % blocked_path)
            self.assertEqual(code, 0)
            self.assertIn('blocked or outside the frame', text)
            self.assertEqual((loader.walker.x, loader.walker.y), before[:2])
        finally:
            shutil.rmtree(tmp)

    def test_walk_l1_3_fresh_start_uses_the_native_packaged_entry(self):
        """New-game entrance 0 puts Kotar in immediate opening reach."""
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        self.assertEqual((session.walker.x, session.walker.y), (3354, 643))
        self.assertIn('Walker: x=3354 y=643 cell=279,71 blocked=False',
                      session.walk_status())
        self.assertEqual(session.walk_plan('L1_3.P1_Kotar')['steps'], 0)
        code, text = _run(session, 'open\nchoose 1\nchoose 2\ninspect\n')
        self.assertEqual(code, 0)
        self.assertIn('Page 16546 (L1_3.P1_Kotar)', text)
        self.assertIn('choose 1=13649', text)
        self.assertIn('Page 12711 (L1_3.P1_Kotar)', text)
        self.assertIn('choose 1=15021', text)
        self.assertIn('choose 2=12717', text)
        self.assertIn('Page 12723 (L1_3.P1_Kotar)', text)
        self.assertIn('choose 1=12724', text)
        self.assertIn('"last_reply": 12717', text)
        self.assertFalse(session.resumed)

    def test_walk_l1_3_reply1_branch_opens_the_farewell_page(self):
        """The first continuation reply reaches the authored farewell page."""
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        code, text = _run(session, 'open\nchoose 1\nchoose 1\ninspect\n')
        self.assertEqual(code, 0)
        self.assertIn('Page 16546 (L1_3.P1_Kotar)', text)
        self.assertIn('Page 12711 (L1_3.P1_Kotar)', text)
        self.assertIn('Page 15151 (L1_3.P1_Kotar)', text)
        self.assertIn('choose 1=13699', text)
        self.assertIn('"last_reply": 15021', text)
        self.assertIn('Какой ты нетерпеливый', text)

    def test_walk_l1_3_farewell_close_commits_reward_and_quest_requests(self):
        """The native farewell close rewards the bracelet and advances the quest."""
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.open()
        session.choose(13649)
        session.choose(15021)
        closed = session.choose(13699)
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertIsNone(session.view)
        self.assertEqual(session.last_reply, 13699)
        self.assertEqual(session.committed['L1_Svetlograd_s1_MainQuest'], 1.0)
        self.assertEqual(len(session.quest_requests), 2)
        self.assertEqual(
            [[item.kind, item.item_reference, item.amount]
             for item in session.hero_owner.current_owner.items],
            [[18, 812, 1000], [25, 1019, 1]])

    def test_walk_l1_3_post_close_reentry_refuses_without_a_page(self):
        """After the farewell close the authored graph has no second dialogue page."""
        from cs_dialogue import NoDialoguePage

        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.open()
        session.choose(13649)
        session.choose(15021)
        session.choose(13699)
        self.assertEqual(session.committed['L1_Svetlograd_s1_MainQuest'], 1.0)
        with self.assertRaises(NoDialoguePage):
            session.open()
        self.assertIsNone(session.view)

    def test_walk_l10_2_uses_the_packaged_admission_producer(self):
        """l10_2 starts at the packaged l10_1 entry, not a manual anchor."""
        session = PlacedTerminalSession(level='l10_2', target=(247, 129))
        session.walk_enable()
        self.assertEqual((session.walker.x, session.walker.y), (318, 2497))
        plan = session.walk_plan('L10.P552_Debtor')
        self.assertEqual(plan['source'], (318, 2497))
        self.assertEqual(plan['packaged'], (247, 129))
        self.assertEqual(plan['steps'], 234)  # native 8-dir (was 375 cardinal)
        code, text = _run(session, 'go L10.P552_Debtor\nopen\n'
                                  'choose 1\ninspect\n')
        self.assertEqual(code, 0)
        self.assertIn('Page 1620 (L10.P552_Debtor)', text)
        self.assertIn('choose 1=3285', text)
        self.assertIn('closed_without_page', text)
        self.assertIn('"last_reply": 3285', text)
        self.assertIsNone(session.view)
        self.assertEqual(session.committed, {})
        self.assertFalse(session.resumed)

    def test_walk_packaged_admission_fault_preserves_no_fallback_and_retries(self):
        """A producer fault must not fall back to a manual anchor."""
        import walk_admission
        original = walk_admission.producer_rows
        calls = {'n': 0}

        def flaky(levels, scripts):
            calls['n'] += 1
            if calls['n'] == 1:
                raise ValueError('injected packaged-admission fault')
            return original(levels, scripts)

        walk_admission.producer_rows = flaky
        try:
            session = PlacedTerminalSession(level='l10_2', target=(247, 129))
            with self.assertRaisesRegex(ValueError, 'injected packaged-admission'):
                session.walk_enable()
            self.assertFalse(getattr(session, 'walk_mode', False))
            self.assertFalse(hasattr(session, 'walker'))
            session.walk_enable()
            self.assertTrue(session.walk_mode)
            self.assertEqual((session.walker.x, session.walker.y), (318, 2497))
            self.assertEqual(session.walk_plan('L10.P552_Debtor')['steps'], 234)  # native 8-dir
        finally:
            walk_admission.producer_rows = original

    def test_walk_go_chunks_runs_and_reports_a_blocked_step_as_partial(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        plan = {'level': 'l10_1', 'source': (2400, 1125),
                'speaker': 'X', 'packaged': (210, 125),
                'endpoint': (2400 + 300 * 12, 1125), 'steps': 300,
                'runs': [[1, 0, 300]]}
        calls = []
        with patch.object(session, 'walk_plan', return_value=plan), \
                patch.object(session, 'walk_run',
                             side_effect=lambda dx, dy, n: (calls.append(n), setattr(session.walker, 'x', session.walker.x + n * 12), 'Walker batch')[2]):
            out = io.StringIO()
            session.walk_go('X', out)
        self.assertEqual(calls, [256, 44])
        self.assertIn('Arrived:', out.getvalue())
        calls.clear()
        blocked_plan = dict(plan, steps=1, runs=[[1, 0, 1]], endpoint=(2412, 1125))
        with patch.object(session, 'walk_plan', return_value=blocked_plan), \
                patch.object(session, 'walk_run', side_effect=placed_session.PlacedSessionRefused('step is blocked')):
            out = io.StringIO()
            session.walk_go('X', out)
        self.assertIn('Go stopped: speaker=X requested_steps=1 moved_steps=0', out.getvalue())
        self.assertNotIn('Arrived:', out.getvalue())

    def test_walk_checkpoint_info_is_saved_read_only_and_positional(self):
        import shutil
        import tempfile
        tmp = tempfile.mkdtemp(dir=os.path.join(ROOT, 'runs'))
        try:
            a = os.path.join(tmp, 'A.json')
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            session.walk_enable()
            code, text = _run(
                session,
                'walk 1 0 4\nopen\nchoose 2\nchoose 1\nchoose 1\ndismiss\n'
                'save "%s"\nwalk 0 1\ncheckpoint-info\ncheckpoint-info\n'
                'status\n' % a)
            self.assertEqual(code, 0)
            self.assertGreaterEqual(text.count('saved walker (SAVED, NOT LIVE):'), 2)
            self.assertIn('xy=2448,1125 step=12', text)
            self.assertNotIn('xy=2448,1134 step=12', text)
            self.assertIn('x=2448 y=1134', text)
            self.assertEqual(session.checkpoint_path, os.path.abspath(a))
            self.assertFalse(session.resumed)
            self.assertEqual((session.walker.x, session.walker.y), (2448, 1134))
            code, text = _run(session, 'load "%s"\ncheckpoint-info\nquit\n' % a)
            self.assertEqual(code, 0)
            self.assertIn('Resumed committed:', text)
            self.assertIn('xy=2448,1125 step=12', text)
            self.assertEqual((session.walker.x, session.walker.y), (2448, 1125))
            # Non-walk consumers refuse positional inspection, not silently ignore it.
            outside = PlacedTerminalSession(level='l10_1', target=(210, 125))
            outside.checkpoint_path = a
            code, text = _run(outside, 'dismiss\ncheckpoint-info\nquit\n')
            self.assertEqual(code, 0)
            self.assertIn('walker-position profile requires --walk', text)
        finally:
            shutil.rmtree(tmp)

    def test_walk_route_plans_exact_speaker_as_executable_cardinal_commands(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        before = (session.walker.x, session.walker.y, session.view)
        body = session.walk_route('L10.P540_Turbernian_Commander')
        self.assertEqual(before, (session.walker.x, session.walker.y, session.view))
        self.assertEqual(body, session.walk_route('L10.P540_Turbernian_Commander'))
        lines = body.splitlines()
        self.assertIn('level=l10_1 source=2400,1125', lines[0])
        self.assertIn('speaker=L10.P540_Turbernian_Commander packaged=210,125', lines[0])
        self.assertIn('endpoint=2448,1125 steps=4 native admission, port cardinal planner', lines[0])
        self.assertEqual(lines[1:], ['walk 1 0 4'])
        for line in lines[1:]:
            _, dx, dy, count = line.split()
            session.walk_run(int(dx), int(dy), int(count))
        self.assertEqual((session.walker.x, session.walker.y), (2448, 1125))
        self.assertIn('nearest=L10.P540_Turbernian_Commander@210,125 distance=6',
                      session.walk_status())
        # At an unambiguous goal the explicit result is zero steps.
        zero = session.walk_route('L10.P540_Turbernian_Commander')
        self.assertIn('steps=0', zero.splitlines()[0])
        self.assertEqual(zero.splitlines()[1:], [])
        # Open-page and non-walk requests refuse before planning.
        view = session.walk_open()
        page_key = view['phrase_key']
        code, text = _run(session, 'route L10.P540_Turbernian_Commander\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('cannot route while a page is open', text)
        self.assertEqual(session.view['phrase_key'], page_key)
        outside = PlacedTerminalSession(level='l10_1', target=(210, 125))
        code, text = _run(outside, 'route L10.P540_Turbernian_Commander\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('route is available only with --walk', text)
        arg_session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        arg_session.walk_enable()
        code, text = _run(arg_session, 'route L10.P540_Turbernian_Commander extra\n'
                                      'route L10.Nope\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('use route <speaker-id>', text)
        self.assertIn('is not present in the current level', text)

    def test_walk_route_and_go_by_coordinates(self):
        # Coordinate forms plan to the unique packaged speaker at the
        # cell; rendering is byte-compatible with the id form apart
        # from the speaker label. Ambiguous-id speakers (P711) are
        # covered end-to-end in the generation walk loop test.
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        by_id = session.walk_route('L10.P540_Turbernian_Commander')
        by_cell = session.walk_route_at(210, 125)
        self.assertEqual(by_cell.splitlines()[1:], by_id.splitlines()[1:])
        self.assertIn('speaker=L10.P540_Turbernian_Commander@210,125 '
                      'packaged=210,125', by_cell.splitlines()[0])
        self.assertIn('native admission, port cardinal planner',
                      by_cell.splitlines()[0])
        self.assertEqual((session.walker.x, session.walker.y),
                         (2400, 1125))
        code, text = _run(session, 'route 210 125\ngo 210 125\n'
                                  'route 9999 9999\ngo 9999 9999\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Arrived: speaker='
                      'L10.P540_Turbernian_Commander@210,125', text)
        self.assertEqual(text.count('no packaged speaker at 9999,9999'), 2)

    def test_walk_optional_count_runs_bounded_same_player_steps(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.walk_enable()
        code, text = _run(session, 'walk 1 0 4\nstatus\nwalk 0 0\nwalk 1 0 0\nwalk 1 0 257\nwalk 1 0 1 2\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('completed=4 requested=4', text)
        self.assertIn('cell=104,63', text)
        self.assertIn('walk count must be between 1 and 256', text)
        self.assertIn('walk dx/dy must be -1,0,1 and nonzero', text)
        self.assertIn('use walk <dx> <dy> [count] with count 1..256', text)
        self.assertEqual((session.walker.x, session.walker.y), (1248, 567))
        self.assertEqual(session.walker.scene, session.walk_scene)

        single = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        single.walk_enable()
        for _ in range(4):
            single.walk_step(1, 0)
        self.assertEqual((single.walker.x, single.walker.y), (1248, 567))

        session.walker.x, session.walker.y = 0, 0
        code, text = _run(session, 'walk 1 0 256\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('stopped=blocked', text)
        self.assertNotIn('state unchanged', text)

    def test_walk_travel_stages_l2_forward_and_accepts_center_landing(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.walk_enable()
        for _ in range(4):
            session.walk_step(1, 0)
        session.walk_open()
        self.assertEqual(session.select_ordinal('3')['phrase_key'], 4394)
        self.assertEqual(session.select_ordinal('2')['phrase_key'], 4512)
        session.select_ordinal('1')
        self.assertEqual(session.policy_state.stored(),
                         {'policies': {'L2_1.P143_Zemfira': 0},
                          'flags': {'L2_1.P143_Zemfira': 1}})
        edge = session.walk_travel('L2_1', 'tg_exit_L2_1.scr')
        self.assertEqual((edge['name'], edge['x'], edge['y'],
                          edge['direction'], session.level),
                         ('L2_1_e_L2_2_1', 49, 83, 5, 'l2_1'))
        self.assertEqual((session.walker.x, session.walker.y), (594, 751))
        self.assertIsNone(session.party)
        self.assertEqual(session.policy_state.stored(),
                         {'policies': {'L2_1.P143_Zemfira': 0},
                          'flags': {'L2_1.P143_Zemfira': 1}})
        reverse = session.walk_travel('L2_2_1', 'tg_exit_L2_2_1.scr')
        self.assertEqual((reverse['name'], reverse['x'], reverse['y'],
                          session.level), ('L2_2_1_e_L2_1', 32, 94, 'l2_2_1'))
        self.assertEqual((session.walker.x, session.walker.y), (390, 850))
        self.assertIsNone(session.view)
        self.assertEqual(session.policy_state.stored(),
                         {'policies': {'L2_1.P143_Zemfira': 0},
                          'flags': {'L2_1.P143_Zemfira': 1}})

    def test_walk_save_load_journey_restores_entry_scene_and_owner(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        for _ in range(4):
            session.walk_step(1, 0)
        session.walk_open()
        for key in (7629, 7634, 7637):
            self.assertEqual(session.select_ordinal(
                str(session.view['reply_keys'].index(key) + 1))['kind']
                in ('placed_dialogue', 'placed_close'), True)
        session.dismiss()
        session.walk_open()
        for key in (7628, 7632):
            session.select_ordinal(str(session.view['reply_keys'].index(key) + 1))
        self.assertEqual(session.committed, {'L12_Colonel_povtor': 1.0})
        session.walk_travel('L10_2', 'tg_exit_L10_2.scr')
        session.walker.x, session.walker.y = 2892, 1221
        view = session.walk_open()
        self.assertEqual(view['phrase_key'], 1620)
        session.select_ordinal(str(view['reply_keys'].index(3285) + 1))
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as td:
            path = os.path.join(td, 'journey-A.json')
            session.walk_require_save_context()
            saved = session.save(path)
            self.assertEqual(saved['profile'], 'journey')
            self.assertGreater(saved['bytes'], 0)
            session.walker.x, session.walker.y = 318, 2497
            with self.assertRaisesRegex(PlacedSessionRefused, 'P552 end'):
                session.walk_require_save_context()
            session.walker.x, session.walker.y = 2892, 1221
            session.resume(path)
            session.walk_resume_layout()
            self.assertEqual((session.level, session.walker.x, session.walker.y),
                             ('l10_2', 318, 2497))
            self.assertIsNone(session.view)
            self.assertIsNone(session.closed_view)
            self.assertIsNone(session.last_reply)
            self.assertIsNone(session.published)
            self.assertIsNone(session.presentation.cached_id)
            self.assertIsNone(session.presentation.mirror_id)
            self.assertEqual(session.committed, {'L12_Colonel_povtor': 1.0})
            self.assertEqual(
                [(item.item_reference, item.amount)
                 for item in session.hero_owner.current_owner.items],
                [(812, 1000), (532, 1)])
            # Real geometry preparation followed by failure must leave a
            # DIFFERENT live level/owner/scalar untouched and stage nothing.
            live = PlacedTerminalSession(level='l10_1', target=(210, 125))
            live.walk_enable()
            real_prepare = live.prepare_walk_geometry
            def fail(identity):
                real_prepare(identity)
                raise PlacedSessionRefused('simulated geometry failure')
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'simulated geometry failure'):
                live.resume(path, preparation=fail)
            self.assertEqual((live.level, live.committed, live.hero_owner),
                             ('l10_1', {}, None))
            self.assertIsNone(getattr(live, '_prepared_walk_geometry', None))
            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            reader.resume(path)
            reader.adopt_resumed_invocation()
            reader.walk_enable()
            self.assertEqual((reader.level, reader.walker.x, reader.walker.y),
                             ('l10_2', 318, 2497))
            self.assertEqual(reader.walk_start, (318, 2497))

    def test_walk_mode_owner_only_load_does_not_require_a_journey_entry(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.walk_enable()
        for _ in range(4):
            session.walk_step(1, 0)
        session.walk_open()
        for key in (7629, 7634, 7637):
            session.select_ordinal(str(session.view['reply_keys'].index(key) + 1))
        session.dismiss()
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as td:
            path = os.path.join(td, 'owner-schema3.json')
            saved = session.save(path)
            self.assertEqual(saved['profile'], 'owner')
            loader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            loader.walk_enable()
            for _ in range(4):
                loader.walk_step(1, 0)
            out = io.StringIO()
            code = loader.run(
                stdin=io.StringIO('load "%s"\ninventory\nquit\n' % path),
                stdout=out)
            text = out.getvalue()
            self.assertEqual(code, 0)
            self.assertNotIn('Refused', text)
            self.assertIn('Resumed committed: none.', text)
            self.assertIn('812', text)
            self.assertEqual((loader.walker.x, loader.walker.y), (2448, 1125))
            self.assertEqual(loader.level, 'l10_1')
            self.assertIsNone(loader.entry_point)
            self.assertEqual(
                [(row.item_reference, row.amount)
                 for row in loader.hero_owner.current_owner.items],
                [(812, 1000), (532, 1)])

    def test_the_authored_page_opens_and_shows_its_lines(self):
        session = _session()
        code, text = _run(session, 'quit\n')
        self.assertEqual(code, 0)
        self.assertIn('Page 10082', text)
        self.assertIn('Меня ждет суд', text)          # authored phrase
        self.assertIn('1. Какой суд?', text)          # authored reply text
        self.assertIn('Replies: 10086, 568', text)
        self.assertIn('seed=12345', text)
        self.assertIn('PORT_ONLY', text)

    def test_the_close_commits_the_write_once_and_inspect_shows_it(self):
        session = _session()
        code, text = _run(session, '568\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('committed soul_povtor=2', text)
        self.assertEqual(session.committed, {'soul_povtor': 2.0})
        self.assertIn('"committed_overrides": {"soul_povtor": 2.0}', text)
        self.assertIsNone(session.view)

    def test_reentry_uses_the_committed_overrides_from_the_source(self):
        session = _session()
        _run(session, '568\nquit\n')
        code, text = _run(session, 'open\ninspect\nquit\n')
        self.assertEqual(code, 0)
        # The carried override changes the packaged page: 10090, not 10082.
        self.assertIn('Page 10090', text)
        self.assertIn('Replies: 568', text)
        self.assertEqual(session.committed, {'soul_povtor': 2.0})

    def test_inspect_exposes_the_shared_delivery_retirement(self):
        """A finished page retires the delivery; a new page re-activates it."""
        session = _session()
        code, text = _run(
            session, 'inspect\n568\ninspect\nopen\ninspect\ndismiss\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('"delivery": {"generation": 1, "active": true}', text)
        self.assertIn('"delivery": {"generation": 2, "active": false}', text)
        self.assertIn('"delivery": {"generation": 3, "active": true}', text)
        self.assertIn('"delivery": {"generation": 4, "active": false}', text)

    def test_dismiss_after_the_carried_reentry_keeps_the_overrides(self):
        session = _session()
        code, text = _run(session, '568\nopen\ndismiss\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Page 10090', text)          # re-entry from the override
        self.assertIn('Dismissed; the page is closed.', text)
        # The dismissal is not a close, and the committed override survives it.
        self.assertEqual(session.committed, {'soul_povtor': 2.0})
        self.assertIsNone(session.closed_view)
        self.assertIn('"closed_kind": null', text)
        self.assertIn('"committed_overrides": {"soul_povtor": 2.0}', text)

    def test_malformed_and_unoffered_commands_refuse_and_keep_the_snapshot(self):
        session = _session()
        before = dict(session.committed)
        code, text = _run(session, 'abc\n999\n-1\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('unknown command or reply key', text)
        self.assertIn('reply 999 is not offered', text)
        self.assertIn('outside the supported unsigned 32-bit range', text)
        self.assertEqual(session.committed, before)
        self.assertEqual(session.view['phrase_key'], 10082)
        self.assertIn('"page": 10082', text)

    def test_dismiss_clears_the_page_and_open_reopens(self):
        session = _session()
        code, text = _run(session, 'dismiss\nopen\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Dismissed; the page is closed.', text)
        self.assertEqual(text.count('Page 10082'), 2)

    def test_actions_outside_their_state_are_named(self):
        session = _session()
        # A fresh session has no page until `open()` runs.
        with self.assertRaises(PlacedSessionRefused):
            session.choose(568)
        session.open()
        session.dismiss()
        with self.assertRaises(PlacedSessionRefused):
            session.choose(568)

    def test_a_missing_required_source_refuses_before_any_page(self):
        """No person at the selected target refuses instead of inventing a page."""
        session = PlacedTerminalSession(level='no_such_level')
        out = io.StringIO()
        code = session.run(stdin=io.StringIO('inspect\nquit\n'), stdout=out)
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn('Refused: expected one person at (103, 122) in '
                      'no_such_level, found 0', text)
        self.assertNotIn('Page ', text)
        self.assertIsNone(session.view)
        self.assertEqual(session.committed, {})
        self.assertIn('"page": null', text)

    def test_a_missing_required_dialogue_source_refuses_before_any_page(self):
        """The target resolves, but the packaged dialogue member is absent.

        That is a missing REQUIRED SOURCE, not a target-resolution failure: the
        level still names the person, while the scripts pak handed in does not
        carry the member the person's key maps to.
        """
        from pak_reader import Pak
        from host_data import pak_data_dir
        import os

        # sdb.pak is a real pak that does NOT contain scripts\dialogs\*.
        wrong_scripts = Pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        session = PlacedTerminalSession(scripts_pak=wrong_scripts)
        out = io.StringIO()
        code = session.run(stdin=io.StringIO('inspect\nquit\n'), stdout=out)
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn('authored dialogue member is not packaged', text)
        self.assertNotIn('Page ', text)
        self.assertIsNone(session.view)
        self.assertIn('"page": null', text)

    def test_quit_retires_the_shared_delivery_and_keeps_the_clear_header(self):
        session = _session()
        code, text = _run(session, 'quit\n')
        self.assertEqual(code, 0)
        self.assertTrue(session.delivery.active is False)
        self.assertIsNotNone(session.last_clear_header)
        self.assertEqual(len(session.last_clear_header), 12)   # three words
        # The transcript has no inspect line here: read the state directly.
        self.assertFalse(session.delivery.active)

    def test_the_effectless_end_is_named_and_retired(self):
        session = _session()
        session.open()
        result = session.choose(10086)          # page 10133 carrying the write
        self.assertEqual(result['phrase_key'], 10133)
        end = session.choose(568)               # no page, no effects
        self.assertEqual(end['kind'], 'closed_without_page')
        self.assertIsNone(session.view)
        self.assertFalse(session.delivery.active)
        self.assertIsNotNone(session.last_clear_header)

    def test_retirement_clears_presentation_before_reentry(self):
        session = _session()
        session.open()
        self.assertFalse(session.presentation.closed)
        session.dismiss()
        self.assertTrue(session.presentation.closed)
        self.assertFalse(session.delivery.active)
        self.assertEqual(session.presentation.cached_id, session.delivery.generation)
        self.assertEqual(session.presentation.mirror_id, session.delivery.generation)
        self.assertEqual(session.open()['phrase_key'], 10082)
        session.choose(10086)
        session.choose(568)
        self.assertTrue(session.presentation.closed)
        self.assertFalse(session.delivery.active)
        self.assertEqual(session.presentation.cached_id, session.delivery.generation)
        self.assertEqual(session.presentation.mirror_id, session.delivery.generation)

    def test_retirement_refusal_keeps_the_exact_transition_retryable(self):
        from interaction import DialoguePresentation

        requests = [
            {'command_id': 0x07000002, 'reference': 'L10_money',
             'stage_reference': 'hvarung'},
            {'command_id': 0x07000001, 'reference': 'L10_money',
             'stage_reference': 'L10_money_1'},
        ]
        cases = [
            ('owner', 'l10_1', (210, 125), (7629, 'dismiss', 'open', 7628),
             7632, {'L12_Colonel_povtor': 1.0}, [], 'placed_close', 7644),
            ('effectless', 'l93_4', (103, 122), (10086,), 568,
             {'soul_povtor': 2.0}, [], 'closed_without_page', 10090),
            ('requests', 'l10_1_4', (29, 40), (8004, 8008, 9732), 9734,
             {'L11_Turbern_Capital_n3_GetMoney': 1.0}, requests,
             'placed_close', 5175),
            ('dismiss', 'l10_1', (210, 125), (7629,), None, {}, [], None, 7807),
        ]
        for name, level, target, prefix, key, committed, diagnostics, kind, page in cases:
            with self.subTest(name=name):
                session = PlacedTerminalSession(level=level, target=target)
                session.open()
                for command in prefix:
                    if isinstance(command, int):
                        session.choose(command)
                    else:
                        getattr(session, command)()
                before = _transition_snapshot(session)
                handles = {field: getattr(session, field) for field in (
                    'view', 'closed_view', 'hero_owner', 'committed',
                    'quest_requests', 'delivery', 'presentation', 'published')}
                action = session.dismiss if key is None else lambda: session.choose(key)
                with patch.object(DialoguePresentation, 'receive',
                                  return_value='REJECTED_CLEAR'):
                    with self.assertRaises(PlacedSessionRefused):
                        action()
                    self.assertEqual(_transition_snapshot(session), before)
                    for field, original in handles.items():
                        self.assertIs(getattr(session, field), original, field)
                action()  # same action after restoring the exact clear receiver
                self.assertIsNone(session.view)
                self.assertIsNone(session.published)
                self.assertFalse(session.delivery.active)
                self.assertTrue(session.presentation.closed)
                self.assertEqual(session.delivery.generation,
                                 (before['delivery']['generation'] + 1) & 0xffffffff)
                self.assertEqual(session.presentation.cached_id, session.delivery.generation)
                self.assertEqual(session.presentation.mirror_id, session.delivery.generation)
                self.assertIs(session.hero_owner, handles['hero_owner'])
                self.assertEqual(session.committed, committed)
                self.assertEqual(session.quest_requests, diagnostics)
                self.assertEqual((session.closed_view or {}).get('kind'), kind)
                if key is not None:
                    closed = _transition_snapshot(session)
                    with self.assertRaises(PlacedSessionRefused):
                        session.choose(key)
                    self.assertEqual(_transition_snapshot(session), closed)
                self.assertEqual(session.open()['phrase_key'], page)
                self.assertEqual(session.quest_requests, diagnostics)

    def test_unpublished_opening_end_waits_for_an_accepted_clear(self):
        """Synthetic initial graph ends supplement the real reply-close routes."""
        from interaction import DialoguePresentation

        candidates = [None, {
            'kind': 'placed_close', 'state_writes': [('opening_test', 1.0)],
            'deferred_commands': [{'command_id': 0x07000002,
                                   'reference': 'test', 'stage_reference': 'test'}],
        }]
        for candidate in candidates:
            with self.subTest(candidate=candidate):
                session = _session()
                before = _transition_snapshot(session)
                with patch.object(session, '_evaluate', return_value=candidate):
                    with patch.object(DialoguePresentation, 'receive',
                                      return_value='REJECTED_CLEAR'):
                        with self.assertRaises(PlacedSessionRefused):
                            session.open()
                        self.assertEqual(_transition_snapshot(session), before)
                    result = session.open()
                self.assertEqual(result['kind'], 'placed_close' if candidate
                                 else 'closed_without_page')
                self.assertIsNone(session.view)
                self.assertFalse(session.delivery.active)
                self.assertTrue(session.presentation.closed)
                self.assertEqual(session.committed,
                                 {'opening_test': 1.0} if candidate else {})
                self.assertEqual(session.quest_requests,
                                 candidate['deferred_commands'] if candidate else [])

    def test_eof_closes_the_session_without_error(self):
        session = _session()
        code, text = _run(session, '')
        self.assertEqual(code, 0)
        self.assertIn('EOF', text)

    def test_a_publication_fault_is_a_named_refusal_and_the_state_is_unchanged(self):
        import placed_dialogue

        real = placed_dialogue.present_placed_dialogue
        calls = {'n': 0}

        def flaky(presentation, delivery, view):
            calls['n'] += 1
            if calls['n'] == 1:
                raise RuntimeError('injected publication-edge failure')
            return real(presentation, delivery, view)

        session = PlacedTerminalSession(publish=flaky)
        out = io.StringIO()
        code = session.run(stdin=io.StringIO('quit\n'), stdout=out)
        self.assertEqual(code, 0)
        self.assertIn('Refused: publication failed: injected publication-edge '
                      'failure', out.getvalue())
        self.assertIsNone(session.view)
        self.assertEqual(session.committed, {})

    def test_the_fault_keeps_an_identical_snapshot_and_retries_the_exact_command(self):
        """Strict order: fault -> identical snapshot -> restore -> same command.

        The r2 review rejected the earlier probe because the retry preceded the
        restoration, used a different session/command, and recorded post-retry
        values instead of the immediate snapshot. This pins the required order.
        """
        import placed_dialogue

        real = placed_dialogue.present_placed_dialogue
        armed = {'on': False}

        def flaky(presentation, delivery, view):
            if armed['on']:
                armed['on'] = False
                raise RuntimeError('injected publication-edge failure')
            return real(presentation, delivery, view)

        session = PlacedTerminalSession(publish=flaky)
        session.open()

        def snapshot():
            return {'page': None if session.view is None else session.view['phrase_key'],
                    'committed': dict(session.committed),
                    'published': session.published,
                    'generation': session.delivery.generation,
                    'active': session.delivery.active,
                    'presentation_cached_id': session.presentation.cached_id}

        before = snapshot()
        armed['on'] = True
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.choose(10086)
        self.assertIn('publication failed', str(caught.exception))
        self.assertEqual(snapshot(), before)        # immediate, unchanged
        session.publish = real
        self.assertIs(session.publish,
                      placed_dialogue.present_placed_dialogue)
        result = session.choose(10086)              # the SAME command
        self.assertEqual(result['phrase_key'], 10133)
        self.assertEqual(session.committed, {'soul_povtor': 2.0})
        self.assertEqual(result['reply_keys'], [568])

    def test_the_exact_command_succeeds_after_restoring_the_real_callable(self):
        import placed_dialogue

        real = placed_dialogue.present_placed_dialogue
        calls = {'n': 0}

        def once(presentation, delivery, view):
            calls['n'] += 1
            if calls['n'] == 2:                 # the reply's publication
                raise RuntimeError('injected publication-edge failure')
            return real(presentation, delivery, view)

        session = PlacedTerminalSession(publish=once)
        out = io.StringIO()
        code = session.run(stdin=io.StringIO('10086\n10086\ninspect\nquit\n'),
                           stdout=out)
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn('injected publication-edge failure', text)
        # The SAME command, retried without duplication.
        self.assertEqual(session.view['phrase_key'], 10133)
        self.assertEqual(session.committed, {'soul_povtor': 2.0})
        self.assertEqual(calls['n'], 3)
        session.publish = real                   # restore the exact callable
        self.assertTrue(session.publish is placed_dialogue.present_placed_dialogue)

    def test_journey_profile_roundtrips_the_destination_and_refuses_other_consumers(self):
        from placed_session import PlacedSession

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'journey.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.checkpoint_path = path
            _run(writer, '7629\ndismiss\nopen\n7628\n7632\ntravel L10_2\n'
                         'speaker 247 129\n3285\nsave\nquit\n')
            self.assertEqual(writer.level, 'l10_2')
            self.assertEqual(tuple(writer.target), (247, 129))
            self.assertEqual(writer.entry_point['name'], 'L10_2_e_L10_1')
            with open(path, encoding='utf-8') as stream:
                document = json.load(stream)
            self.assertEqual(document['schema'], 5)
            self.assertEqual(document['profile'],
                             'calculated-placed-hero-journey-closed-progress-v1')
            self.assertEqual(document['identity']['level'], 'l10_2')
            self.assertEqual(document['identity']['target'], [247, 129])
            self.assertEqual(document['identity']['entry_point']['name'],
                             'L10_2_e_L10_1')
            self.assertEqual(document['committed'], {'L12_Colonel_povtor': 1.0})
            fresh = PlacedTerminalSession(level='l10_1', target=(210, 125))
            self.assertEqual(fresh.resume(path), {'L12_Colonel_povtor': 1.0})
            self.assertEqual(fresh.level, 'l10_2')
            self.assertEqual(tuple(fresh.target), (247, 129))
            self.assertEqual(fresh.entry_point['name'], 'L10_2_e_L10_1')
            self.assertEqual([row.item_reference for row in
                              fresh.hero_owner.current_owner.items], [812, 532])
            code, text = _run(fresh, 'inspect\nquit\n')
            self.assertEqual(code, 0)
            self.assertIn('"page": 1620', text)
            self.assertIn('"level": "l10_2"', text)
            # The graphical l10_1 session opts out: it must not re-place its
            # displayed scene/target from a journey document.
            gui = PlacedSession(level='l10_1', target=(210, 125))
            before = _transition_snapshot(gui)
            with self.assertRaises(PlacedSessionRefused) as caught:
                gui.resume(path)
            self.assertIn('cannot load a travel-aware journey checkpoint',
                          str(caught.exception))
            self.assertEqual(_transition_snapshot(gui), before)
            self.assertEqual(gui.level, 'l10_1')

    def test_restart_returns_to_the_invocation_identity_and_keeps_the_checkpoint(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'journey.json')
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            session.checkpoint_path = path
            _run(session, '7629\ndismiss\ntravel L10_2\nspeaker 158 283\n7742\n'
                          'dismiss\nsave\nquit\n')
            with open(path, 'rb') as stream:
                saved = stream.read()
            self.assertEqual(session.level, 'l10_2')
            self.assertEqual([(item.item_reference, item.amount) for item in
                              session.hero_owner.current_owner.items],
                             [(812, 995), (532, 1)])
            view = session.restart()
            self.assertEqual(session.level, 'l10_1')
            self.assertEqual(tuple(session.target), (210, 125))
            self.assertIsNone(session.entry_point)
            self.assertFalse(session.resumed)
            self.assertEqual(session.committed, {})
            self.assertEqual(session.script_owners, {})
            self.assertIsNone(session.hero_owner)
            self.assertEqual(view['phrase_key'], 7807)
            self.assertEqual(session.checkpoint_path, path)
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), saved)
            # A fresh opening is earned from scratch, not accumulated.
            session.dismiss()
            session.open()
            session.choose(7629)
            self.assertEqual([(item.item_reference, item.amount) for item in
                              session.hero_owner.current_owner.items],
                             [(812, 1000), (532, 1)])
            self.assertEqual(session.script_owners, {})

    def test_restart_refuses_while_a_page_is_open(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        before = _transition_snapshot(session)
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.restart()
        self.assertIn('cannot restart while a page is open', str(caught.exception))
        self.assertEqual(_transition_snapshot(session), before)

    def test_restart_after_resume_uses_the_invocation_not_the_resumed_level(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'journey.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.checkpoint_path = path
            _run(writer, '7629\ndismiss\ntravel L10_2\nspeaker 158 283\n7742\n'
                         'dismiss\nsave\nquit\n')
            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            reader.resume(path)
            self.assertEqual(reader.level, 'l10_2')
            reader.restart()
            self.assertEqual(reader.level, 'l10_1')
            self.assertEqual(tuple(reader.target), (210, 125))
            self.assertIsNone(reader.entry_point)
            self.assertFalse(reader.resumed)

    def test_restart_publication_fault_keeps_the_live_pair_and_retries(self):
        import placed_dialogue

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        real = placed_dialogue.present_placed_dialogue
        calls = {'n': 0}

        def fail_once(presentation, delivery, view):
            calls['n'] += 1
            if calls['n'] == 1:
                raise RuntimeError('injected restart publication failure')
            return real(presentation, delivery, view)

        session.open()
        session.choose(7629)
        session.dismiss()
        before = _transition_snapshot(session)
        session.publish = fail_once
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.restart()
        self.assertIn('publication failed: injected restart publication failure',
                      str(caught.exception))
        self.assertEqual(_transition_snapshot(session), before)
        self.assertEqual(session.level, 'l10_1')
        self.assertIsNotNone(session.hero_owner)
        # The SAME still-running session retries the identical restart.
        session.publish = real
        session.restart()
        self.assertIsNone(session.hero_owner)
        self.assertEqual(session.view['phrase_key'], 7807)
        self.assertEqual(session.committed, {})

    def test_a_paired_script_owner_move_roundtrips_through_the_journey_profile(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'journey.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.checkpoint_path = path
            _run(writer, '7629\ndismiss\ntravel L10_2\nspeaker 158 283\n'
                         '7742\ndismiss\nsave\nquit\n')
            self.assertEqual([(item.item_reference, item.amount) for item in
                              writer.hero_owner.current_owner.items],
                             [(812, 995), (532, 1)])
            self.assertEqual(writer.script_owners,
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0}})
            with open(path, encoding='utf-8') as stream:
                document = json.load(stream)
            self.assertEqual(document['schema'], 5)
            self.assertEqual(document['script_owners'],
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
            fresh = PlacedTerminalSession(level='l10_1', target=(210, 125))
            fresh.resume(path)
            self.assertEqual([(item.item_reference, item.amount) for item in
                              fresh.hero_owner.current_owner.items],
                             [(812, 995), (532, 1)])
            self.assertEqual(fresh.script_owners, writer.script_owners)
            self.assertEqual(fresh.open()['phrase_key'], 7741)
            # A document cannot invent a script-owner item: the name must be
            # packaged, and the refusal keeps every live field and the bytes.
            document['script_owners'] = {'L10.P543_Anarchists_Agent':
                                         {'NOT_A_PACKAGED_ITEM': 5}}
            with open(path, 'w', encoding='utf-8') as stream:
                json.dump(document, stream, sort_keys=True)
            tampered = PlacedTerminalSession(level='l10_1', target=(210, 125))
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
                tampered.resume(path)
            self.assertIn('is not packaged', str(caught.exception))
            self.assertIsNone(tampered.hero_owner)
            self.assertEqual(tampered.script_owners, {})

    def test_scalar_return_profile_roundtrips_the_returned_p55_without_owner(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'scalar-return.json')
            writer = PlacedTerminalSession(level='l2_1', target=(233, 155))
            writer.checkpoint_path = path
            writer.open()
            writer.dismiss()
            writer.travel_to('L2_2_1', 'tg_exit_L2_2_1.scr')
            writer.select_speaker_by_id('L2_2.P72_Alfey')
            writer.choose(13763)
            writer.choose(13766)
            writer.travel_to('L2_1', 'tg_exit_L2_1.scr')
            writer.select_speaker_by_id('L2_1.P55_Korchma_Trader1')
            closed = writer.choose(4293)
            self.assertEqual(closed['kind'], 'placed_close')
            self.assertEqual(writer.committed, {'L23_alfey_povtor': 3.0})
            self.assertIsNone(writer.hero_owner)
            self.assertIsNone(writer.party)
            self.assertIsNotNone(writer.trade_preview)
            result = writer.save()
            self.assertEqual(result['profile'], 'scalar_return')
            saved = open(path, 'rb').read()
            with open(path, encoding='utf-8') as stream:
                document = json.load(stream)
            self.assertEqual(document['schema'], 10)
            self.assertEqual(document['profile'],
                             'calculated-placed-scalar-return-closed-progress-v1')
            self.assertEqual(document['committed'], {'L23_alfey_povtor': 3.0})
            self.assertEqual(document['identity']['entry_point']['name'],
                             'L2_1_e_L2_2_1')
            self.assertIsNone(document['owner'])
            self.assertIsNone(document['party'])
            self.assertIsNone(document['party_result'])
            self.assertIsNone(document['policy_result'])
            self.assertEqual(document['orders'], [])
            self.assertEqual(document['quest_requests'], [])
            self.assertEqual(document['script_owners'], {})
            for absent in ('view', 'closed_view', 'trade_preview', 'last_reply',
                           'presentation', 'delivery'):
                self.assertNotIn(absent, document)

            fresh = PlacedTerminalSession(level='l2_1', target=(233, 155))
            committed = fresh.resume(path)
            self.assertEqual(committed, {'L23_alfey_povtor': 3.0})
            self.assertEqual(fresh.level, 'l2_1')
            self.assertEqual(tuple(fresh.target), (233, 155))
            self.assertEqual(fresh.entry_point['name'], 'L2_1_e_L2_2_1')
            self.assertIsNone(fresh.hero_owner)
            self.assertIsNone(fresh.party)
            self.assertIsNone(fresh.closed_view)
            self.assertIsNone(fresh.trade_preview)
            self.assertTrue(fresh.resumed)
            self.assertEqual(open(path, 'rb').read(), saved)
            page = fresh.open()
            self.assertEqual(page['phrase_key'], 11654)
            fresh.choose(4293)
            self.assertEqual(fresh.committed, {'L23_alfey_povtor': 3.0})
            self.assertIsNotNone(fresh.trade_preview)

    def test_scalar_return_profile_refuses_near_miss_and_tampered_documents(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'scalar-return.json')
            writer = PlacedTerminalSession(level='l2_1', target=(233, 155))
            writer.checkpoint_path = path
            writer.open()
            writer.dismiss()
            writer.travel_to('L2_2_1', 'tg_exit_L2_2_1.scr')
            writer.select_speaker_by_id('L2_2.P72_Alfey')
            writer.choose(13763)
            writer.choose(13766)
            writer.travel_to('L2_1', 'tg_exit_L2_1.scr')
            writer.select_speaker_by_id('L2_1.P55_Korchma_Trader1')
            writer.choose(4293)
            writer.committed['extra_scalar'] = 1.0
            with self.assertRaises(PlacedSessionRefused):
                writer.save()
            self.assertFalse(os.path.exists(path))
            writer.committed = {'L23_alfey_povtor': 3.0}
            writer.save()
            saved_bytes = open(path, 'rb').read()
            writer.committed['extra_scalar'] = 1.0
            with self.assertRaises(PlacedSessionRefused):
                writer.save()
            self.assertEqual(open(path, 'rb').read(), saved_bytes)
            writer.committed = {'L23_alfey_povtor': 3.0}
            with open(path, encoding='utf-8') as stream:
                saved_document = json.load(stream)
            for field, value in (
                    ('owner', {}),
                    ('party', []),
                    ('party_result', 0.0),
                    ('policy_result', 0.0),
                    ('orders', [{'person': 'x', 'policy_code': 1,
                                 'state_flag': None}]),
                    ('quest_requests', [{'command_id': 1}]),
                    ('script_owners', {'x': {'item': 1}})):
                document = dict(saved_document)
                document[field] = value
                with open(path, 'w', encoding='utf-8') as stream:
                    json.dump(document, stream, sort_keys=True)
                reader = PlacedTerminalSession(level='l2_1', target=(233, 155))
                with self.assertRaises(PlacedSessionRefused) as caught:
                    reader.resume(path)
                self.assertIn('scalar-return', str(caught.exception))
                self.assertEqual(reader.committed, {})
                self.assertIsNone(reader.entry_point)
                self.assertFalse(reader.resumed)
            document = dict(saved_document)
            document['committed'] = {'L23_alfey_povtor': 4.0}
            with open(path, 'w', encoding='utf-8') as stream:
                json.dump(document, stream, sort_keys=True)
            with self.assertRaises(PlacedSessionRefused):
                PlacedTerminalSession(level='l2_1', target=(233, 155)).resume(path)

    def test_production_main_implicit_resume_binds_invocation_but_explicit_does_not(self):
        import io
        import sys
        from placed_terminal import main

        def run_main(argv, script):
            old_in, old_out, old_err = sys.stdin, sys.stdout, sys.stderr
            sys.stdin = io.StringIO(script)
            out, err = io.StringIO(), io.StringIO()
            sys.stdout, sys.stderr = out, err
            try:
                code = main(argv)
            finally:
                sys.stdin, sys.stdout, sys.stderr = old_in, old_out, old_err
            return code, out.getvalue(), err.getvalue()

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'implicit-resume.json')
            writer = PlacedTerminalSession(level='l2_1', target=(233, 155))
            writer.checkpoint_path = path
            writer.open()
            writer.dismiss()
            writer.travel_to('L2_2_1', 'tg_exit_L2_2_1.scr')
            writer.select_speaker_by_id('L2_2.P72_Alfey')
            writer.choose(13763)
            writer.choose(13766)
            writer.travel_to('L2_1', 'tg_exit_L2_1.scr')
            writer.select_speaker_by_id('L2_1.P55_Korchma_Trader1')
            writer.choose(4293)
            writer.save()
            saved = open(path, 'rb').read()

            code, text, err = run_main(
                ['--resume-checkpoint', path],
                'choose 1\nrestart\ndismiss\nload %s\nopen\nchoose 1\nquit\n' % path)
            self.assertEqual(code, 0)
            self.assertEqual(err, '')
            self.assertIn('Restarted at l2_1 (233, 155)', text)
            self.assertIn('Page 11654 (L2_1.P55_Korchma_Trader1)', text)
            self.assertIn('Resumed committed: L23_alfey_povtor=3', text)
            self.assertNotIn('Restarted at l93_4', text)

            code, text, err = run_main(
                ['--level', 'l93_4', '--x', '103', '--y', '122',
                 '--resume-checkpoint', path],
                'choose 1\nrestart\ndismiss\nload %s\nopen\nchoose 1\n'
                'restart\nquit\n' % path)
            self.assertEqual(code, 0)
            self.assertEqual(err, '')
            self.assertEqual(text.count('Restarted at l93_4 (103, 122)'), 2)
            self.assertNotIn('Restarted at l2_1', text)
            self.assertIn('Resumed committed: L23_alfey_povtor=3', text)

            code, text, err = run_main(
                ['--level', 'l2_1', '--resume-checkpoint', path],
                'choose 1\nrestart\nquit\n')
            self.assertEqual(code, 0)
            self.assertIn('expected one person at (103, 122) in l2_1', text)
            self.assertNotIn('Restarted at l2_1 (233, 155)', text)

            code, text, err = run_main([], 'dismiss\nrestart\nquit\n')
            self.assertEqual(code, 0)
            self.assertIn('Restarted at l93_4 (103, 122)', text)
            self.assertNotIn('Restarted at l2_1', text)

            missing = os.path.join(directory, 'missing.json')
            code, text, err = run_main(['--resume-checkpoint', missing], '')
            self.assertEqual(code, 2)
            self.assertIn('refused resume', err)
            self.assertNotIn('Admission:', text)
            self.assertNotIn('Page ', text)
            self.assertFalse(os.path.exists(missing))
            self.assertEqual(open(path, 'rb').read(), saved)

    def test_joint_scalar_order_return_profile_roundtrips_and_changes_order(self):
        from party import AllyPolicyState

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'joint-return.json')
            writer = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            writer.checkpoint_path = path
            writer.open()
            writer.choose(4391)
            writer.choose(4462)
            writer.choose(568)
            writer.select_speaker_by_id('L2_2.P72_Alfey')
            writer.choose(13763)
            writer.choose(13766)
            writer.travel_to('L2_1', 'tg_exit_L2_1.scr')
            writer.select_speaker_by_id('L2_1.P55_Korchma_Trader1')
            writer.choose(4293)
            writer.travel_to('L2_2_1', 'tg_exit_L2_2_1.scr')
            writer.select_speaker_by_id('L2_1.P143_Zemfira')
            writer.dismiss()
            saved = writer.save()
            self.assertEqual(saved['profile'], 'joint_return')
            document_bytes = open(path, 'rb').read()
            document = json.loads(document_bytes.decode('utf-8'))
            self.assertEqual(document['schema'], 11)
            self.assertEqual(document['profile'],
                             'calculated-placed-joint-scalar-order-return-v1')
            self.assertEqual(document['committed'], {'L23_alfey_povtor': 3.0})
            self.assertEqual(document['party'], ['L2_1.P143_Zemfira'])
            self.assertEqual(document['orders'], [{
                'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                'state_flag': 1}])
            self.assertIsNone(document['owner'])
            self.assertIsNone(document['party_result'])
            self.assertIsNone(document['policy_result'])
            self.assertEqual(document['script_owners'], {})
            self.assertEqual(document['quest_requests'], [])

            fresh = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            self.assertEqual(fresh.resume(path), {'L23_alfey_povtor': 3.0})
            self.assertEqual(fresh.committed, {'L23_alfey_povtor': 3.0})
            self.assertEqual(fresh.party.members, ('L2_1.P143_Zemfira',))
            self.assertEqual(fresh.policy_state.stored(), {
                'policies': {'L2_1.P143_Zemfira': 0},
                'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertIsNone(fresh.party_result)
            self.assertIsNone(fresh.policy_result)
            self.assertEqual(fresh.entry_point['name'], 'L2_2_1_e_L2_1')
            self.assertTrue(fresh.resumed)
            self.assertEqual(open(path, 'rb').read(), document_bytes)
            self.assertEqual(fresh.open()['phrase_key'], 886)
            self.assertEqual(fresh.choose(4391)['phrase_key'], 4394)
            self.assertEqual(fresh.choose(4443)['phrase_key'], 9741)
            self.assertEqual(fresh.committed, {'L23_alfey_povtor': 3.0})
            self.assertEqual(fresh.policy_state.stored(), {
                'policies': {'L2_1.P143_Zemfira': 1},
                'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertEqual(fresh.choose(568)['kind'], 'closed_without_page')
            self.assertEqual(open(path, 'rb').read(), document_bytes)

            path_b = os.path.join(directory, 'joint-return-code1.json')
            writer.policy_state = AllyPolicyState(
                {'L2_1.P143_Zemfira': 1}, {'L2_1.P143_Zemfira': 1})
            writer.checkpoint_path = path_b
            saved_b = writer.save()
            self.assertEqual(saved_b['profile'], 'joint_return')
            document_b = json.loads(open(path_b, encoding='utf-8').read())
            self.assertEqual(document_b['orders'], [{
                'person': 'L2_1.P143_Zemfira', 'policy_code': 1,
                'state_flag': 1}])
            self.assertNotEqual(open(path, 'rb').read(),
                                open(path_b, 'rb').read())
            reader_b = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            self.assertEqual(reader_b.resume(path_b),
                             {'L23_alfey_povtor': 3.0})
            self.assertEqual(reader_b.policy_state.stored(), {
                'policies': {'L2_1.P143_Zemfira': 1},
                'flags': {'L2_1.P143_Zemfira': 1}})
            writer.checkpoint_path = path
            writer.policy_state = AllyPolicyState(
                {'L2_1.P143_Zemfira': 0}, {'L2_1.P143_Zemfira': 1})

            for field, value in (
                    ('owner', {}),
                    ('party', []),
                    ('orders', [{'person': 'L2_1.P143_Zemfira',
                                 'policy_code': 2, 'state_flag': 1}]),
                    ('party_result', 0.0),
                    ('policy_result', 0.0)):
                tampered = dict(document)
                tampered[field] = value
                with open(path, 'w', encoding='utf-8') as stream:
                    json.dump(tampered, stream, sort_keys=True)
                reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
                with self.assertRaises(PlacedSessionRefused) as caught:
                    reader.resume(path)
                self.assertIn('joint scalar/order', str(caught.exception))
                self.assertEqual(reader.committed, {})
                self.assertIsNone(reader.entry_point)
            with open(path, 'wb') as stream:
                stream.write(document_bytes)

    def test_journey_identity_must_match_the_reconstructed_packaged_route(self):
        import placed_checkpoint

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'journey.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.checkpoint_path = path
            _run(writer, '7629\ndismiss\nopen\n7628\n7632\ntravel L10_2\n'
                         'speaker 247 129\n3285\nsave\nquit\n')
            with open(path, encoding='utf-8') as stream:
                document = json.load(stream)
            for rename, mutate, message in (
                    ('entry name', lambda d: d['identity']['entry_point'].update(
                        name='L10_2_e_NOPE'),
                     'travel entry does not match the packaged edge'),
                    ('target', lambda d: d['identity'].update(target=[1, 1]),
                     'expected one person at (1, 1) in l10_2')):
                payload = json.loads(json.dumps(document))
                mutate(payload)
                tampered = os.path.join(directory, 'tampered-%s.json' % rename.replace(' ', '-'))
                with open(tampered, 'w', encoding='utf-8') as stream:
                    json.dump(payload, stream)
                fresh = PlacedTerminalSession(level='l10_1', target=(210, 125))
                before = _transition_snapshot(fresh)
                with self.assertRaises((PlacedSessionRefused,
                                        placed_checkpoint.PlacedCheckpointError)) as caught:
                    fresh.resume(tampered)
                self.assertIn(message, str(caught.exception))
                self.assertEqual(_transition_snapshot(fresh), before)
                self.assertEqual(fresh.level, 'l10_1')
                self.assertIsNone(fresh.hero_owner)

    def test_journey_source_refusal_keeps_the_pair_and_retries_the_same_load(self):
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'journey.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.checkpoint_path = path
            _run(writer, '7629\ndismiss\nopen\n7628\n7632\ntravel L10_2\n'
                         'speaker 247 129\n3285\nsave\nquit\n')
            with open(path, 'rb') as stream:
                saved = stream.read()
            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            before = _transition_snapshot(reader)
            real = reader.journey_owner_resource_blobs

            def missing(identity):
                raise OSError('injected missing journey source')

            reader.journey_owner_resource_blobs = missing
            with self.assertRaises(PlacedSessionRefused) as caught:
                reader.resume(path)
            self.assertIn('journey source refused', str(caught.exception))
            self.assertEqual(_transition_snapshot(reader), before)
            self.assertEqual(reader.level, 'l10_1')
            self.assertIsNone(reader.hero_owner)
            del reader.journey_owner_resource_blobs      # restore the bound method
            self.assertEqual(reader.resume(path), {'L12_Colonel_povtor': 1.0})
            self.assertEqual(reader.level, 'l10_2')
            self.assertEqual(tuple(reader.target), (247, 129))
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), saved)
            self.assertTrue(callable(real))

    def test_a_resumed_document_is_the_default_save_path(self):
        """A reader adopts the resumed path, so its explicit Save rewrites it."""
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'journey.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.checkpoint_path = path
            _run(writer, '7629\ndismiss\nopen\n7628\n7632\ntravel L10_2\n'
                         'speaker 247 129\n3285\nsave\nquit\n')
            with open(path, 'rb') as stream:
                before = stream.read()
            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            reader.resume(path)
            self.assertEqual(reader.checkpoint_path, path)
            code, text = _run(reader, 'dismiss\ntravel L10_1\nspeaker 210 125\n7645\n'
                                      'dismiss\nsave\ninspect\nquit\n')
            self.assertEqual(code, 0)
            self.assertEqual(reader.checkpoint_path, path)
            self.assertEqual(reader.level, 'l10_1')
            self.assertEqual(reader.committed, {'L12_Colonel_povtor': 2.0})
            with open(path, 'rb') as stream:
                after = stream.read()
            self.assertNotEqual(after, before)      # the SAME document was rewritten
            document = json.loads(after.decode('utf-8'))
            self.assertEqual(document['identity']['level'], 'l10_1')
            self.assertEqual(document['identity']['target'], [210, 125])
            self.assertEqual(document['identity']['entry_point']['name'],
                             'L10_1_e_L10_2')
            self.assertEqual(document['committed'], {'L12_Colonel_povtor': 2.0})
            self.assertIn('(committed: L12_Colonel_povtor=2)', text)
            self.assertEqual(reader.checkpoint_path, path)

    def test_l10_1_4_quest_enable_requests_commit_once(self):
        session = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
        code = session.run(stdin=io.StringIO('8004\n8008\n9732\n9734\ninspect\nquit\n'),
                           stdout=io.StringIO())
        self.assertEqual(code, 0)
        self.assertEqual(session.committed,
                         {'L11_Turbern_Capital_n3_GetMoney': 1.0})
        self.assertEqual(session.quest_requests, [
            {'command_id': 0x07000002, 'reference': 'L10_money',
             'stage_reference': 'hvarung'},
            {'command_id': 0x07000001, 'reference': 'L10_money',
             'stage_reference': 'L10_money_1'},
        ])
        self.assertEqual(session.last_reply, 9734)

    def test_l10_1_4_quest_reentry_shows_authored_followup_once(self):
        session = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
        code = session.run(stdin=io.StringIO(
            '8004\n8008\n9732\n9734\nopen\ninspect\nquit\n'),
            stdout=io.StringIO())
        self.assertEqual(code, 0)
        self.assertEqual(session.view['phrase_key'], 5175)
        self.assertEqual(list(session.view['reply_keys']), [8036])
        self.assertEqual(session.committed,
                         {'L11_Turbern_Capital_n3_GetMoney': 1.0})
        self.assertEqual(len(session.quest_requests), 2)

    def test_non_p551_session_refuses_live_quest_requests(self):
        session = PlacedTerminalSession(level='l93_4', target=(103, 122))
        session.quest_requests = [
            {'command_id': 0x07000002, 'reference': 'L10_money',
             'stage_reference': 'hvarung'},
            {'command_id': 0x07000001, 'reference': 'L10_money',
             'stage_reference': 'L10_money_1'},
        ]
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.save('runs/iteration1711-c158-quest/refused.json')
        self.assertIn('does not represent committed quest/stage requests',
                      str(caught.exception))

    def test_l10_1_4_p551_checkpoint_info_is_saved_not_live(self):
        import shutil
        import uuid

        base = os.path.join(ROOT, 'runs', 'tmp-p551-info', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path_a = os.path.join(base, 'a.json')
        path_b = os.path.join(base, 'b.json')
        try:
            fresh = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            fresh.save(path_a)
            earned = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            earned.run(stdin=io.StringIO('8004\n8008\n9732\n9734\n'),
                       stdout=io.StringIO())
            earned.save(path_b)
            with open(path_a, 'rb') as stream:
                bytes_a = stream.read()
            with open(path_b, 'rb') as stream:
                bytes_b = stream.read()

            earned.checkpoint_path = path_a
            before = _whole_transition_snapshot(earned)
            stream = io.StringIO()
            earned.print_checkpoint_info(stream)
            text = stream.getvalue()
            self.assertIn('schema: 9; profile: %s'
                          % placed_checkpoint.P551_REQUEST_PROFILE, text)
            self.assertIn('saved requests (stored order, NOT executed):', text)
            self.assertIn('    (none)', text)
            self.assertIn('live progress is unchanged', text)
            self.assertEqual(_whole_transition_snapshot(earned), before)
            self.assertEqual(earned.committed,
                             {'L11_Turbern_Capital_n3_GetMoney': 1.0})
            self.assertEqual(len(earned.quest_requests), 2)
            self.assertEqual(earned.checkpoint_path, path_a)
            with open(path_a, 'rb') as stream:
                self.assertEqual(stream.read(), bytes_a)

            fresh.checkpoint_path = path_b
            before = _whole_transition_snapshot(fresh)
            stream = io.StringIO()
            fresh.print_checkpoint_info(stream)
            text = stream.getvalue()
            self.assertIn('[1] command_id=0x07000002 name=RS_QuestEnable '
                          'reference=L10_money stage_reference=hvarung', text)
            self.assertIn('[2] command_id=0x07000001 name=RS_StageEnable '
                          'reference=L10_money stage_reference=L10_money_1', text)
            self.assertIn('L11_Turbern_Capital_n3_GetMoney=1', text)
            self.assertEqual(_whole_transition_snapshot(fresh), before)
            self.assertEqual(fresh.committed, {})
            self.assertEqual(fresh.quest_requests, [])
            self.assertEqual(fresh.checkpoint_path, path_b)
            with open(path_b, 'rb') as stream:
                self.assertEqual(stream.read(), bytes_b)

            earned.open()
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'while a page is open'):
                earned.print_checkpoint_info(io.StringIO())
            earned.dismiss()
            fresh.checkpoint_path = os.path.join(base, 'missing.json')
            with self.assertRaises(OSError):
                fresh.print_checkpoint_info(io.StringIO())
            corrupt = os.path.join(base, 'corrupt.json')
            with open(corrupt, 'wb') as stream:
                stream.write(b'not-a-checkpoint')
            fresh.checkpoint_path = corrupt
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                fresh.print_checkpoint_info(io.StringIO())
            foreign = os.path.join(base, 'foreign.json')
            with open(path_b, encoding='utf-8') as stream:
                document = json.load(stream)
            document['profile'] = 'another-profile'
            with open(foreign, 'w', encoding='utf-8') as stream:
                json.dump(document, stream)
            fresh.checkpoint_path = foreign
            with self.assertRaisesRegex(placed_checkpoint.PlacedCheckpointError,
                                        'profile .* is not supported'):
                fresh.print_checkpoint_info(io.StringIO())
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_l10_1_4_p551_request_checkpoint_roundtrips_the_two_closed_states(self):
        import shutil
        import uuid

        base = os.path.join(ROOT, 'runs', 'tmp-terminal-p551', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path_a = os.path.join(base, 'a.json')
        path_b = os.path.join(base, 'b.json')
        try:
            a = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            saved_a = a.save(path_a)
            self.assertEqual(saved_a['profile'], 'p551')
            with open(path_a, encoding='utf-8') as stream:
                document = json.load(stream)
            self.assertEqual(document['schema'],
                             placed_checkpoint.P551_REQUEST_SCHEMA)
            self.assertEqual(document['profile'],
                             placed_checkpoint.P551_REQUEST_PROFILE)
            self.assertEqual(document['committed'], {})
            self.assertEqual(document['requests'], [])
            self.assertNotIn('owner', document)
            self.assertNotIn('sav', document)
            reader_a = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            self.assertEqual(reader_a.resume(path_a), {})
            self.assertEqual(reader_a.quest_requests, [])
            page_a = reader_a.open()
            self.assertEqual(page_a['phrase_key'], 16931)
            self.assertEqual(list(page_a['reply_keys']), [8004, 8006])
            reader_a.dismiss()

            b = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            b.run(stdin=io.StringIO('8004\n8008\n9732\n9734\n'),
                  stdout=io.StringIO())
            saved_b = b.save(path_b)
            self.assertEqual(saved_b['profile'], 'p551')
            with open(path_b, encoding='utf-8') as stream:
                document = json.load(stream)
            self.assertEqual(document['committed'],
                             {'L11_Turbern_Capital_n3_GetMoney': 1.0})
            self.assertEqual(document['requests'],
                             list(placed_checkpoint.P551_REQUESTS))
            reader_b = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            self.assertEqual(reader_b.resume(path_b),
                             {'L11_Turbern_Capital_n3_GetMoney': 1.0})
            self.assertEqual(reader_b.quest_requests,
                             list(placed_checkpoint.P551_REQUESTS))
            page_b = reader_b.open()
            self.assertEqual(page_b['phrase_key'], 5175)
            self.assertEqual(list(page_b['reply_keys']), [8036])
            self.assertEqual(reader_b.choose(8036)['kind'],
                             'closed_without_page')
            self.assertEqual(reader_b.committed,
                             {'L11_Turbern_Capital_n3_GetMoney': 1.0})
            self.assertEqual(len(reader_b.quest_requests), 2)

            self.assertIsNotNone(b.closed_view)
            self.assertEqual(b.resume(path_a), {})
            self.assertIsNone(b.closed_view)
            self.assertIsNone(b.last_reply)
            self.assertIsNone(b.published)
            self.assertIsNone(b.last_clear_header)
            self.assertTrue(b.presentation.closed)
            self.assertFalse(b.delivery.active)
            self.assertEqual(b.quest_requests, [])
            self.assertEqual(b.resume(path_b),
                             {'L11_Turbern_Capital_n3_GetMoney': 1.0})
            self.assertEqual(len(b.quest_requests), 2)

            with open(path_b, 'rb') as stream:
                before_restart = stream.read()
            self.assertEqual(b.restart()['phrase_key'], 16931)
            self.assertEqual(b.committed, {})
            self.assertEqual(b.quest_requests, [])
            self.assertEqual(b.checkpoint_path, path_b)
            with open(path_b, 'rb') as stream:
                self.assertEqual(stream.read(), before_restart)
            b.dismiss()
            self.assertEqual(b.resume(path_b),
                             {'L11_Turbern_Capital_n3_GetMoney': 1.0})
            self.assertEqual(b.quest_requests,
                             list(placed_checkpoint.P551_REQUESTS))
            self.assertEqual(b.open()['phrase_key'], 5175)
            b.dismiss()

            # An ordinary load replaces a different live A/B state both ways.
            self.assertEqual(reader_b.resume(path_a), {})
            self.assertEqual(reader_b.quest_requests, [])
            self.assertEqual(reader_b.open()['phrase_key'], 16931)
            reader_b.dismiss()
            self.assertEqual(reader_a.resume(path_b),
                             {'L11_Turbern_Capital_n3_GetMoney': 1.0})
            self.assertEqual(reader_a.quest_requests,
                             list(placed_checkpoint.P551_REQUESTS))
            self.assertEqual(reader_a.open()['phrase_key'], 5175)
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_p551_request_checkpoint_resumes_in_a_fresh_process(self):
        import hashlib
        import shutil
        import subprocess
        import uuid

        base = os.path.join(ROOT, 'runs', 'tmp-terminal-p551-cli',
                            uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path_a = os.path.join(base, 'a.json')
        path_b = os.path.join(base, 'b.json')
        try:
            PlacedTerminalSession(level='l10_1_4', target=(29, 40)).save(path_a)
            b = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            b.run(stdin=io.StringIO('8004\n8008\n9732\n9734\n'),
                  stdout=io.StringIO())
            b.save(path_b)
            with open(path_b, 'rb') as stream:
                before_b = hashlib.sha256(stream.read()).hexdigest()
            env = {**os.environ,
                   'PYTHONPATH': os.path.join(ROOT, 'replay'),
                   'PYTHONIOENCODING': 'utf-8'}
            args = [sys.executable, '-m', 'replay.placed_terminal',
                    '--level', 'l10_1_4', '--x', '29', '--y', '40']
            earned = subprocess.run(
                args + ['--resume-checkpoint', path_b],
                cwd=ROOT, env=env, capture_output=True, text=True,
                encoding='utf-8', errors='replace',
                input='quest-requests\n8036\nquest-requests\nquit\n')
            self.assertEqual(earned.returncode, 0, earned.stderr)
            text = earned.stdout
            self.assertIn('Page 5175', text)
            self.assertEqual(text.count(
                'name=RS_QuestEnable reference=L10_money stage_reference=hvarung'), 2)
            self.assertEqual(text.count(
                'name=RS_StageEnable reference=L10_money '
                'stage_reference=L10_money_1'), 2)
            self.assertIn('Closed without a page (closed_without_page); the '
                          'shared delivery is retired.', text)
            self.assertNotIn('Refused:', text)
            fresh = subprocess.run(
                args + ['--resume-checkpoint', path_a],
                cwd=ROOT, env=env, capture_output=True, text=True,
                encoding='utf-8', errors='replace',
                input='quest-requests\nquit\n')
            self.assertEqual(fresh.returncode, 0, fresh.stderr)
            self.assertIn('Page 16931', fresh.stdout)
            self.assertIn('no authored quest/stage requests are carried',
                          fresh.stdout)
            self.assertNotIn('RS_QuestEnable', fresh.stdout)
            self.assertNotIn('RS_StageEnable', fresh.stdout)
            with open(path_b, 'rb') as stream:
                self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                                 before_b)
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_p551_request_checkpoint_refuses_non_authored_shapes(self):
        session = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
        identity = session.identity()
        blobs = session.p551_resource_blobs()
        values = session.session_values()
        digest = session.evaluation_digest()
        committed = {'L11_Turbern_Capital_n3_GetMoney': 1.0}
        requests = list(placed_checkpoint.P551_REQUESTS)
        payload = placed_checkpoint.encode_p551_request_checkpoint(
            identity, committed, requests, blobs, values, digest)
        document = json.loads(payload.decode('utf-8'))
        decoded = placed_checkpoint.decode_p551_request_checkpoint(
            payload, identity, blobs, values, digest)
        self.assertEqual(decoded, (committed, requests))

        def changed(mutate):
            candidate = json.loads(json.dumps(document))
            mutate(candidate)
            return json.dumps(candidate).encode('utf-8')

        cases = {
            'schema': changed(lambda d: d.update(schema=8)),
            'profile': changed(lambda d: d.update(profile='another-profile')),
            'boundary': changed(lambda d: d.update(boundary='open')),
            'identity': changed(lambda d: d['identity'].update(target=[30, 40])),
            'session': changed(lambda d: d['session'].update(seed=12346)),
            'evaluation': changed(lambda d: d.update(
                evaluation_sha256='0' * 64)),
            'resource': changed(lambda d: d.update(resource_sha256='0' * 64)),
            'committed': changed(lambda d: d.update(
                committed={'L11_Turbern_Capital_n3_GetMoney': 2.0})),
            'bool-committed': changed(lambda d: d.update(
                committed={'L11_Turbern_Capital_n3_GetMoney': True})),
            'pair': changed(lambda d: d['requests'][0].update(
                reference='L10_money_2')),
            'order': changed(lambda d: d.update(requests=requests[::-1])),
            'single': changed(lambda d: d.update(requests=requests[:1])),
            'extra': changed(lambda d: d['requests'].append(dict(requests[1]))),
            'missing-arg': changed(lambda d: d['requests'][0].pop(
                'stage_reference')),
            'extra-arg': changed(lambda d: d['requests'][0].update(extra='x')),
            'bool-id': changed(lambda d: d['requests'][0].update(command_id=True)),
            'no-requests': changed(lambda d: d.update(requests=[])),
            'no-committed': changed(lambda d: d.update(committed={})),
            'unknown-field': changed(lambda d: d.update(extra='x')),
            'request-object': changed(lambda d: d.update(requests='x')),
        }
        for name, candidate in cases.items():
            with self.subTest(name=name):
                with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                    placed_checkpoint.decode_p551_request_checkpoint(
                        candidate, identity, blobs, values, digest)

    def test_p551_request_checkpoint_refuses_wrong_context_active_and_faults(self):
        import shutil
        import uuid

        base = os.path.join(ROOT, 'runs', 'tmp-terminal-p551-refusal',
                            uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path_a = os.path.join(base, 'a.json')
        path_b = os.path.join(base, 'b.json')
        path_guardian = os.path.join(base, 'guardian.json')
        path_target = os.path.join(base, 'existing.json')
        try:
            a = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            a.save(path_a)
            b = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
            b.run(stdin=io.StringIO('8004\n8008\n9732\n9734\n'),
                  stdout=io.StringIO())
            b.save(path_b)

            b.open()
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'while a page is open'):
                b.save(path_target)
            b.dismiss()
            a.open()
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'while a page is open'):
                a.resume(path_b)
            a.dismiss()

            other = PlacedTerminalSession(level='l10_1', target=(210, 125))
            with self.assertRaisesRegex(
                    PlacedSessionRefused,
                    'describes the l10_1_4 P551 request state'):
                other.resume(path_b)
            wrong_target = PlacedTerminalSession(level='l10_1_4',
                                                 target=(30, 40))
            with self.assertRaises(PlacedSessionRefused):
                wrong_target.resume(path_b)

            with open(path_b, encoding='utf-8') as stream:
                bad_document = json.load(stream)
            bad_document['requests'] = bad_document['requests'][:1]
            path_bad = os.path.join(base, 'bad.json')
            with open(path_bad, 'w', encoding='utf-8') as stream:
                json.dump(bad_document, stream)
            before_bad = (dict(b.committed), json.loads(json.dumps(
                b.quest_requests)), b.checkpoint_path, b.resumed)
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                b.resume(path_bad)
            self.assertEqual(
                (dict(b.committed), json.loads(json.dumps(b.quest_requests)),
                 b.checkpoint_path, b.resumed), before_bad)

            with open(path_b, encoding='utf-8') as stream:
                bool_document = json.load(stream)
            bool_document['committed'] = {
                'L11_Turbern_Capital_n3_GetMoney': True}
            path_bool = os.path.join(base, 'bool.json')
            with open(path_bool, 'w', encoding='utf-8') as stream:
                json.dump(bool_document, stream)
            before_bool = (dict(b.committed), json.loads(json.dumps(
                b.quest_requests)), b.checkpoint_path, b.resumed)
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                b.resume(path_bool)
            self.assertEqual(
                (dict(b.committed), json.loads(json.dumps(b.quest_requests)),
                 b.checkpoint_path, b.resumed), before_bool)
            b.committed = {'L11_Turbern_Capital_n3_GetMoney': True}
            with open(path_target, 'wb') as stream:
                stream.write(b'previous-bytes')
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                b.save(path_target)
            with open(path_target, 'rb') as stream:
                self.assertEqual(stream.read(), b'previous-bytes')
            self.assertEqual(b.checkpoint_path, path_b)
            b.committed = {'L11_Turbern_Capital_n3_GetMoney': 1.0}

            unrepresented = PlacedTerminalSession(level='l10_1_4',
                                                  target=(29, 40))
            unrepresented.hero_owner = object()
            with self.assertRaisesRegex(PlacedSessionRefused, 'Hero owner'):
                unrepresented.save(path_target)
            unrepresented.hero_owner = None
            unrepresented.party = HeroParty(('L2_1.P143_Zemfira',))
            with self.assertRaisesRegex(PlacedSessionRefused, 'party roster'):
                unrepresented.save(path_target)
            unrepresented.party = HeroParty(())
            unrepresented.party_result = 1.0
            with self.assertRaisesRegex(PlacedSessionRefused, 'party result'):
                unrepresented.save(path_target)
            unrepresented.party_result = None
            unrepresented.policy_result = 1.0
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'ally policy result'):
                unrepresented.save(path_target)
            unrepresented.policy_result = None
            from party import AllyPolicyState
            unrepresented.policy_state = AllyPolicyState(
                {'L2_1.P143_Zemfira': 1}, {})
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'stored ally orders'):
                unrepresented.save(path_target)

            guardian = PlacedTerminalSession(level='l93_4', target=(103, 122))
            guardian.save(path_guardian)
            guardian.quest_requests = list(placed_checkpoint.P551_REQUESTS)
            with self.assertRaisesRegex(
                    PlacedSessionRefused,
                    'live quest/stage requests are not representable'):
                guardian.resume(path_guardian)

            with open(path_target, 'wb') as stream:
                stream.write(b'previous-bytes')
            b.checkpoint_path = path_b
            with patch.object(placed_checkpoint.os, 'replace',
                              side_effect=OSError('injected replace failure')):
                with self.assertRaises(OSError):
                    b.save(path_target)
            with open(path_target, 'rb') as stream:
                self.assertEqual(stream.read(), b'previous-bytes')
            self.assertEqual(b.checkpoint_path, path_b)

            b.quest_requests = list(placed_checkpoint.P551_REQUESTS[:1])
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                b.save(path_target)
            with open(path_target, 'rb') as stream:
                self.assertEqual(stream.read(), b'previous-bytes')
            self.assertEqual(b.checkpoint_path, path_b)
            self.assertEqual(
                sorted(name for name in os.listdir(base)
                       if name.startswith('.placed-checkpoint-')), [])
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_live_owner_counts_feed_the_evaluator_after_the_grant(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        self.assertEqual(session._live_item_counts()['MON_1_0_1'], 64846)
        session.open()
        self.assertNotIn('SWR_1_02_1', session._live_item_counts())
        session.choose(7629)
        counts = session._live_item_counts()
        self.assertEqual(counts['MON_1_0_1'], 1000)
        self.assertEqual(counts['SWR_1_02_1'], 1)
        session.dismiss()
        self.assertEqual(session._live_item_counts()['SWR_1_02_1'], 1)
        self.assertEqual(session._evaluate({})['phrase_key'], 7807)





    def test_tk_import_refuses_terminal_in_isolated_child(self):
        import subprocess

        code = """
import sys
import placed_session
assert 'input_play' not in sys.modules
assert 'tkinter' not in sys.modules
import tkinter
import placed_terminal
assert placed_terminal.main([]) == 2
try:
    placed_terminal.PlacedTerminalSession()
except ValueError:
    pass
else:
    raise AssertionError('constructor accepted imported Tk')
"""
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT,
                                env={**os.environ, 'PYTHONPATH': os.path.join(ROOT, 'replay')},
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_cross_level_travel_retains_owner_and_returns_to_commander(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\ndismiss\n')
        before = session.hero_owner.current_owner
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'owner-checkpoint.json')
            session.checkpoint_path = path
            code, text = _run(
                session,
                'dismiss\nsave\nopen\n7628\n7632\nexits\ntravel L10_2\ninspect\nspeakers\n'
                'speaker 247 129\ntravel L10_1\n3285\nsave\nload ' + path +
                '\ninventory\nitem 0 532\ntravel L10_1\n'
                'speaker 210 125\ndismiss\ninspect\nsave\nquit\n')
            self.assertEqual(code, 0)
            self.assertIn('Exits from l10_1', text)
            self.assertIn('travel L10_2 tg_exit_L10_2.scr', text)
            self.assertIn('entry=L10_2_e_L10_1 x=', text)
            self.assertIn('Travelled to l10_2 entry=L10_2_e_L10_1', text)
            self.assertIn('Page 1620', text)
            self.assertIn('Чего?', text)
            self.assertIn('cannot travel while a page is open', text)
            # The destination Save now uses the travel-aware journey profile; the
            # earlier l10_1 Save still prints no overrides.
            self.assertEqual(text.count('(committed: L12_Colonel_povtor=1)'), 2)
            self.assertIn('(committed: none)', text)
            self.assertIn('kind=0 reference=532 amount=1', text)
            self.assertIn('Travelled to l10_1 entry=L10_1_e_L10_2', text)
            # The restored override selects the authored 7644 page, not 7807.
            self.assertIn('Page 7644', text)
            self.assertIn('"entry_point": {"name": "L10_2_e_L10_1"', text)
            self.assertIn('"entry_point": {"name": "L10_1_e_L10_2"', text)
            self.assertTrue(os.path.exists(path))
            self.assertEqual(session.hero_owner.current_owner, before)
            fresh = PlacedTerminalSession(level='l10_1', target=(210, 125))
            fresh.resume(path)
            code2, text2 = _run(fresh, 'inventory\nitem 0 532\ninspect\nquit\n')
            self.assertEqual(code2, 0)
            self.assertIn('kind=0 reference=532 amount=1', text2)
            self.assertIn('"last_reply": null', text2)
            self.assertEqual(fresh.hero_owner.current_owner, before)

    def test_inventory_publishes_the_live_carried_total(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        # No owner yet: explicitly unavailable, never a zero total.
        code, text = _run(session, 'inventory\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Inventory unavailable: no earned or restored Hero owner', text)
        self.assertNotIn('carried total: 0', text)
        # The authored commander reward earns the money and the sword together.
        code, text = _run(session, '7629\n')
        self.assertEqual(code, 0)
        code, text = _run(session, 'inventory\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('kind=18 reference=812 amount=1000', text)
        self.assertIn('kind=0 reference=532 amount=1', text)
        # 812 resolves to zero native units, 532 to twenty: the total is 20.
        self.assertIn('carried total: 20 native units (2 kg) from 2 owned record(s)',
                      text)
        # Repeating the read changes nothing.
        code, again = _run(session, 'inventory\nquit\n')
        self.assertEqual(code, 0)
        self.assertEqual(again, text)

    def test_the_carried_total_follows_the_actual_amounts(self):
        import dataclasses

        from replay.placed_session import HeroParty  # noqa: F401  (import parity)

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        owner = session.hero_owner.current_owner
        original_binding = session.hero_owner
        # Rebuild the SAME owner type with a three-unit sword: the total must
        # follow the amount rather than any constant or saved count.
        widened = dataclasses.replace(
            owner,
            items=tuple(dataclasses.replace(row, amount=3)
                        if row.item_reference == 532 else row
                        for row in owner.items))
        session.hero_owner = type(original_binding)('Hero', widened)
        try:
            code, text = _run(session, 'inventory\nquit\n')
            self.assertEqual(code, 0)
            self.assertIn('carried total: 60 native units (6 kg)', text)
        finally:
            session.hero_owner = original_binding
        code, text = _run(session, 'inventory\nquit\n')
        self.assertIn('carried total: 20 native units (2 kg)', text)

    def test_a_missing_weight_source_publishes_no_partial_inventory(self):
        import item_catalog

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        real = item_catalog.resolve_item_weight

        def fail(items_pak, template_id):
            raise item_catalog.ItemTemplateError('injected missing weight source')

        item_catalog.resolve_item_weight = fail
        try:
            code, text = _run(session, 'inventory\nquit\n')
        finally:
            item_catalog.resolve_item_weight = real
        self.assertEqual(code, 0)
        self.assertIn('Refused: inventory source read failed', text)
        # Nothing of the readout is published: no header, no rows, no total.
        # The help banner legitimately mentions the feature, so the needle is
        # the readout line itself, not the phrase.
        self.assertNotIn('Inventory: Hero', text)
        self.assertNotIn('carried total: ', text)
        code, text = _run(session, 'inventory\nquit\n')
        self.assertIn('carried total: 20 native units (2 kg)', text)

    def test_inventory_publishes_each_records_own_units(self):
        """The total is auditable: every record shows its own share."""
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.run(stdin=io.StringIO('7629\ndismiss\ninventory\nquit\n'),
                    stdout=io.StringIO())
        code, text = _run(session, 'inventory\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('carried total: 20 native units (2 kg) from 2 owned record(s)', text)
        self.assertIn('contribution: kind=18 reference=812 amount=1000 units=0', text)
        self.assertIn('contribution: kind=0 reference=532 amount=1 units=20', text)
        shares = [int(line.rsplit('units=', 1)[1])
                  for line in text.splitlines() if 'contribution:' in line]
        self.assertEqual(sum(shares), 20)

    def test_a_money_only_live_owner_publishes_a_legitimate_zero_total(self):
        """Zero is a real measurement, not the absent-owner case.

        The fresh Hero producer yields exactly the money, whose packaged weight
        resolves to zero native units, so the readout must say 0 rather than
        decline or invent a number.
        """
        import inventory
        from host_data import pak_data_dir
        from pak_reader import Pak

        directory = pak_data_dir()
        items = Pak(os.path.join(directory, 'items.pak'))
        sdb = Pak(os.path.join(directory, 'sdb.pak'))
        scripts = Pak(os.path.join(directory, 'scripts.pak'))
        owner = inventory.initialize_fresh_hero_inventory(
            scripts, sdb, items, world_level=0, rng_seed=1)
        self.assertEqual([(row.item_reference, row.amount) for row in owner.items],
                         [(812, 1000)])
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.hero_owner = inventory.ScriptPersonOwnerBinding('Hero', owner)
        code, text = _run(session, 'inventory\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('kind=18 reference=812 amount=1000', text)
        self.assertIn('carried total: 0 native units (0 kg) from 1 owned record(s)', text)
        # The same aggregate reports the native panel's 0.1 kg once the
        # one-unit bracelet is carried.
        import dataclasses
        granted = dataclasses.replace(
            owner, items=owner.items + (inventory.CurrentItem(0x19, 1019, 1, 0x28, 1),))
        session.hero_owner = inventory.ScriptPersonOwnerBinding('Hero', granted)
        code, text = _run(session, 'inventory\nquit\n')
        self.assertIn('carried total: 1 native units (0.1 kg) from 2 owned record(s)', text)

    def test_item_detail_publishes_no_fragment_when_the_weight_source_fails(self):
        import item_catalog

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        real = item_catalog.resolve_item_weight

        def fail(items_pak, template_id):
            raise item_catalog.ItemTemplateError('injected missing weight source')

        item_catalog.resolve_item_weight = fail
        try:
            code, text = _run(session, 'item 0 532\nquit\n')
        finally:
            item_catalog.resolve_item_weight = real
        self.assertEqual(code, 0)
        self.assertIn('Refused: item detail source read failed', text)
        # Not one line of the detail may be published before the source resolves.
        self.assertNotIn('Item: kind=0 reference=532', text)
        self.assertNotIn('technical_name: SWR_1_02_1', text)
        # The banner echoes argv, and a test id can contain the bare token;
        # the readout line carries a colon, so that is the precise needle.
        self.assertNotIn('packaged_weight:', text)
        code, text = _run(session, 'item 0 532\nquit\n')
        self.assertIn('packaged_weight: 20 native units (2 kg) per unit, 1 units carried',
                      text)

    def test_item_detail_shows_the_packaged_weight(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        code, text = _run(session, 'item 0 532\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('packaged_weight: 20 native units (2 kg) per unit, 1 units carried',
                      text)
        self.assertIn('items\\data\\532.itm', text)

    def test_travel_refusals_keep_the_current_level_target_and_owner(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        before = session.hero_owner.current_owner
        code, text = _run(
            session,
            'travel L10_2\ndismiss\ntravel\ntravel NOPE\n'
            'travel l10_1\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('cannot travel while a page is open', text)
        self.assertIn('use travel <target-level> [<script-name>]; state unchanged.', text)
        self.assertIn('no packaged outgoing edge from l10_1 to NOPE', text)
        self.assertEqual(session.level, 'l10_1')
        self.assertEqual(tuple(session.target), (210, 125))
        self.assertEqual(session.hero_owner.current_owner, before)

    def test_travel_source_fault_keeps_the_entry_and_retries_the_same_command(self):
        import placed_session

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\ndismiss\ntravel L10_2\n')
        self.assertEqual(session.level, 'l10_2')
        self.assertEqual(session.entry_point['name'], 'L10_2_e_L10_1')
        before = _transition_snapshot(session)
        with patch.object(placed_session, 'destination_entry_point',
                          side_effect=ValueError('injected travel source failure')):
            with self.assertRaises(ValueError):
                session.travel_to('L10_1')
        self.assertEqual(_transition_snapshot(session), before)
        self.assertEqual(session.level, 'l10_2')
        self.assertEqual(tuple(session.target), (26, 277))
        self.assertEqual(session.entry_point['name'], 'L10_2_e_L10_1')
        entry = session.travel_to('L10_1')      # the SAME command
        self.assertEqual(session.level, 'l10_1')
        self.assertEqual(entry['name'], 'L10_1_e_L10_2')
        self.assertEqual(tuple(session.target), (223, 66))

    def test_reader_fault_keeps_owner_and_path_and_retries_the_same_load(self):
        import placed_checkpoint

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'owner-checkpoint.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.checkpoint_path = path
            _run(writer, '7629\ndismiss\nopen\n7628\n7632\ndismiss\nsave\nquit\n')
            with open(path, 'rb') as stream:
                saved = stream.read()
            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            reader.resume(path)
            before = _transition_snapshot(reader)
            # `resume` reads the bounded payload once and dispatches by the
            # document profile, so the real read edge is `read_payload`.
            with patch.object(placed_checkpoint, 'read_payload',
                              side_effect=ValueError('injected reader failure')):
                with self.assertRaises(ValueError):
                    reader.resume(path)
            self.assertEqual(_transition_snapshot(reader), before)
            self.assertEqual(reader.checkpoint_path, path)
            self.assertEqual(reader.committed, {'L12_Colonel_povtor': 1.0})
            self.assertTrue(reader.resumed)
            reader.resume(path)                 # the SAME load
            self.assertTrue(reader.resumed)
            self.assertEqual(reader.committed, {'L12_Colonel_povtor': 1.0})
            self.assertEqual([row.item_reference for row in
                              reader.hero_owner.current_owner.items], [812, 532])
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), saved)

    def test_speaker_handoff_retains_earned_owner_and_returns_to_commander(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\ndismiss\n')
        before = session.hero_owner.current_owner
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'owner-checkpoint.json')
            session.checkpoint_path = path
            code, text = _run(
                session,
                'dismiss\nspeakers\nspeaker 32 52\n8391\ninventory\nitem 0 532\n'
                'inspect\ndismiss\nsave\nspeaker 210 125\ndismiss\n'
                'inspect\nsave\nquit\n')
            self.assertEqual(code, 0)
            self.assertIn('Speakers in l10_1', text)
            self.assertIn('x=32 y=52 person=L10.P548_Suburb_Starosta', text)
            self.assertIn('Page 7817', text)
            self.assertIn('Page 1601', text)
            self.assertIn('kind=0 reference=532 amount=1', text)
            self.assertIn('Item: kind=0 reference=532 amount=1', text)
            self.assertIn('the progress checkpoint supports only', text)
            self.assertIn('Page 7807', text)
            self.assertTrue(os.path.exists(path))
            self.assertEqual(session.hero_owner.current_owner, before)
            self.assertEqual(tuple(session.target), (210, 125))
            fresh = PlacedTerminalSession(level='l10_1', target=(210, 125))
            fresh.resume(path)
            code2, text2 = _run(fresh, 'inventory\nitem 0 532\ninspect\nquit\n')
            self.assertEqual(code2, 0)
            self.assertIn('kind=0 reference=532 amount=1', text2)
            self.assertIn('"last_reply": null', text2)
            self.assertEqual(fresh.hero_owner.current_owner, before)

    def test_speaker_selection_refuses_active_malformed_and_absent_transactionally(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        before = session.hero_owner.current_owner
        target_before = tuple(session.target)
        code, text = _run(
            session,
            'speaker 32 52\ninspect\ndismiss\n'
            'speaker 999999 999999\nspeaker x y\nspeaker 32\nspeaker 1 2 3\n'
            'inspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('cannot select a speaker while a page is open', text)
        self.assertIn('speaker target refused', text)
        self.assertIn('no packaged speaker with person id 32', text)
        self.assertIn('use speaker <person-id> or speaker <x> <y>; state unchanged.', text)
        self.assertEqual(tuple(session.target), target_before)
        self.assertEqual(session.hero_owner.current_owner, before)
        self.assertIsNone(session.view)

    def test_speaker_publication_fault_restores_old_target_and_same_command_retries(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\ndismiss\n')
        before = session.hero_owner.current_owner
        original_publish = session.publish

        def failing_publish(*args, **kwargs):
            raise RuntimeError('speaker publication edge')

        session.publish = failing_publish
        code, text = _run(session, 'dismiss\nspeaker 32 52\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('speaker transition refused: publication failed', text)
        self.assertEqual(tuple(session.target), (210, 125))
        self.assertEqual(session.hero_owner.current_owner, before)
        session.publish = original_publish
        code2, text2 = _run(session, 'dismiss\nspeaker 32 52\nquit\n')
        self.assertEqual(code2, 0)
        self.assertIn('Page 7817', text2)
        self.assertEqual(tuple(session.target), (32, 52))

    def test_inventory_is_unavailable_before_an_earned_owner(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        code, text = _run(session, 'inventory\nitem 18 812\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Inventory unavailable: no earned or restored Hero owner',
                      text)
        self.assertIn('configured save counts are not owned records', text)
        self.assertIn('Item unavailable: no earned or restored Hero owner', text)
        self.assertIsNone(session.hero_owner)
        self.assertIn('"current_owner": null', text)

    def test_earned_owner_inventory_and_selected_item_show_packaged_text(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        code, text = _run(
            session,
            '7629\ninventory\nitem 18 812\nitem 0 532\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Inventory: Hero (calculated owner; PORT_ONLY):', text)
        self.assertIn('kind=18 reference=812 amount=1000', text)
        self.assertIn('technical=MON_1_0_1 packaged_name=Деньги', text)
        self.assertIn('kind=0 reference=532 amount=1', text)
        self.assertIn('technical=SWR_1_02_1 packaged_name=Качественный стальной меч',
                      text)
        self.assertIn('Item: kind=18 reference=812 amount=1000', text)
        self.assertIn('packaged_description: Это монеты, принятые для хождения',
                      text)
        self.assertIn('Item: kind=0 reference=532 amount=1', text)
        self.assertIn('packaged_description: Хороший стальной меч.', text)
        self.assertEqual(len(session.hero_owner.current_owner.items), 2)
        self.assertEqual(session.last_reply, 7629)

    def test_inventory_selection_refuses_unowned_and_malformed_read_only(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        before = session.hero_owner.current_owner
        code, text = _run(
            session,
            'item 0 999\nitem 0\nitem x y\nitem 18 812 extra\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('is not owned by the current Hero; state unchanged.', text)
        self.assertIn('use item <kind> <reference>; state unchanged.', text)
        self.assertIn('must be unsigned integers; state unchanged.', text)
        self.assertEqual(session.hero_owner.current_owner, before)
        self.assertEqual(session.committed, {})

    def test_inventory_catalog_fault_is_named_and_preserves_owner(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        before = session.hero_owner.current_owner

        class FaultyCatalog:
            def __init__(self, base):
                self.base = base

            def read(self, member):
                if member == r'sdb\items\lit_names.sdb':
                    raise OSError('catalog member unavailable')
                return self.base.read(member)

        session.sdb = FaultyCatalog(session.sdb)
        code, text = _run(session, 'inventory\nitem 18 812\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('inventory source read failed: catalog member unavailable',
                      text)
        self.assertIn('item detail source read failed: catalog member unavailable',
                      text)
        self.assertEqual(session.hero_owner.current_owner, before)

    def test_inventory_survives_distinct_schema3_resume_without_replay(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\ndismiss\n')
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'owner-checkpoint.json')
            session.save(path)
            fresh = PlacedTerminalSession(level='l10_1', target=(210, 125))
            fresh.resume(path)
            code, text = _run(
                fresh, 'inventory\nitem 0 532\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertTrue(fresh.resumed)
        self.assertIn('kind=0 reference=532 amount=1', text)
        self.assertIn('technical=SWR_1_02_1', text)
        self.assertIn('Item: kind=0 reference=532 amount=1', text)
        self.assertIn('"last_reply": null', text)
        self.assertEqual(fresh.committed, {})
        self.assertEqual(len(fresh.hero_owner.current_owner.items), 2)

    def test_l10_1_item_move_commits_owner_and_inspect_reads_raw_row(self):
        """One packaged placed reply changes the calculated Hero owner once."""
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        code, text = _run(session, '7629\n999\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Page 8390', text)
        self.assertIn('reply 999 is not offered', text)
        self.assertIn('"current_owner"', text)
        self.assertIn('"item_reference": 532', text)
        self.assertIn('"technical_name": "SWR_1_02_1"', text)
        self.assertIn('"amount": 1', text)
        self.assertIn('"kind_u32": 0', text)
        owner = session.hero_owner
        self.assertIsNotNone(owner)
        self.assertEqual(owner.person_name, 'Hero')
        self.assertEqual([(item.kind, item.item_reference, item.amount)
                          for item in owner.current_owner.items],
                         [(0x12, 812, 1000), (0, 532, 1)])
        # The unoffered command did not duplicate the committed move.
        self.assertEqual(len(owner.current_owner.items), 2)

    def test_l10_1_item_owner_publication_fault_rolls_back_and_retries(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()

        def snapshot():
            return {
                'page': None if session.view is None else session.view['phrase_key'],
                'owner': session.hero_owner,
                'committed': dict(session.committed),
                'published': session.published,
                'delivery': (session.delivery.generation, session.delivery.active),
                'presentation': (session.presentation.cached_id,
                                 session.presentation.content),
            }

        before = snapshot()
        real = session.publish

        def fail(presentation, delivery, view):
            raise RuntimeError('injected publication-edge failure')

        session.publish = fail
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.choose(7629)
        self.assertIn('publication failed', str(caught.exception))
        self.assertEqual(snapshot(), before)       # owner/view/delivery unchanged
        session.publish = real
        result = session.choose(7629)               # same reply, same process
        self.assertEqual(result['phrase_key'], 8390)
        self.assertEqual(len(session.hero_owner.current_owner.items), 2)

    def test_l10_1_missing_item_source_refuses_then_restores(self):
        from host_data import pak_data_dir
        from pak_reader import Pak

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        real_items = session.items
        # sdb.pak is a real archive with no items\data member.
        session.items = Pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.choose(7629)
        self.assertIn('item owner preparation refused', str(caught.exception))
        self.assertIsNone(session.hero_owner)
        self.assertEqual(session.view['phrase_key'], 7807)
        self.assertEqual(session.committed, {})
        session.items = real_items or Pak(os.path.join(pak_data_dir(), 'items.pak'))
        result = session.choose(7629)
        self.assertEqual(result['phrase_key'], 8390)
        self.assertEqual(len(session.hero_owner.current_owner.items), 2)

    def test_l10_1_item_owner_checkpoint_roundtrips_into_a_fresh_session(self):
        import shutil
        import uuid

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.choose(7629)
        session.dismiss()
        before = [(item.kind, item.item_reference, item.amount,
                   item.raw_flags, item.stack_limit)
                  for item in session.hero_owner.current_owner.items]
        before_rng = session.hero_owner.current_owner.rng_state_after_fill
        base = os.path.join(ROOT, 'runs', 'tmp-terminal-owner', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path = os.path.join(base, 'owner-checkpoint.json')
        try:
            saved = session.save(path)
            self.assertEqual(saved['profile'], 'owner')
            self.assertTrue(os.path.exists(path))
            with open(path, encoding='utf-8') as stream:
                document = json.load(stream)
            self.assertEqual(document['schema'], placed_checkpoint.OWNER_SCHEMA)
            self.assertEqual(document['profile'], placed_checkpoint.OWNER_PROFILE)
            self.assertEqual(document['owner']['person_name'], 'Hero')
            self.assertNotIn('sav', document)
            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            self.assertEqual(reader.resume(path), {})
            self.assertEqual(
                [(item.kind, item.item_reference, item.amount,
                  item.raw_flags, item.stack_limit)
                 for item in reader.hero_owner.current_owner.items],
                before)
            self.assertEqual(reader.hero_owner.current_owner.rng_state_after_fill,
                             before_rng)
            self.assertEqual(reader.open()['phrase_key'], 7807)
            self.assertEqual(reader.committed, {})
            self.assertEqual(len(reader.hero_owner.current_owner.items), 2)
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_checkpoint_info_reports_the_saved_owner_without_installing(self):
        """The saved document is printed whole; live state and path do not move."""
        import hashlib
        import io
        import json
        import shutil
        import uuid

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.choose(7629)
        session.dismiss()
        session.open()
        session.choose(7628)
        session.choose(7632)
        if session.view is not None:
            session.dismiss()
        base = os.path.join(ROOT, 'runs', 'tmp-checkpoint-info', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path = os.path.join(base, 'owner-checkpoint.json')
        try:
            session.checkpoint_path = path
            saved = session.save(path)
            self.assertEqual(saved['committed'], {'L12_Colonel_povtor': 1.0})
            document = json.load(open(path, encoding='utf-8'))
            payload = open(path, 'rb').read()
            before = _whole_transition_snapshot(session)
            stream = io.StringIO()
            session.print_checkpoint_info(stream)
            text = stream.getvalue()
            self.assertIn('Checkpoint info (SAVED, NOT LIVE) at ', text)
            self.assertIn('  schema: 3; profile: %s; boundary: closed'
                          % placed_checkpoint.OWNER_PROFILE, text)
            self.assertIn('  bytes: %d; sha256: %s'
                          % (len(payload), hashlib.sha256(payload).hexdigest()),
                          text)
            self.assertIn('  saved identity: level=l10_1 target=[210, 125] '
                          'area=RL_5 seed=12345', text)
            self.assertIn('  saved owner: person=Hero world_level=0 ', text)
            for row in document['owner']['items']:
                self.assertIn('reference=%s amount=%s raw_flags=%s '
                              'stack_limit=%s technical_name=%s'
                              % (row['item_reference'], row['amount'],
                                 row['raw_flags'], row['stack_limit'],
                                 row['technical_name']), text)
            self.assertIn('  saved committed (deterministic order):', text)
            self.assertIn('    L12_Colonel_povtor=1', text)
            self.assertIn('SAVED inspection only', text)
            self.assertEqual(_whole_transition_snapshot(session), before)
            self.assertEqual(session.checkpoint_path, path)
            self.assertFalse(session.resumed)
            self.assertEqual(session.committed, {'L12_Colonel_povtor': 1.0})
            # The ordinary command uses the SAME current path and body.
            command_stream = io.StringIO()
            session.run(stdin=io.StringIO('dismiss\ncheckpoint-info\nquit\n'),
                        stdout=command_stream)
            command_text = command_stream.getvalue()
            self.assertIn('Checkpoint info (SAVED, NOT LIVE) at ', command_text)
            self.assertIn('L12_Colonel_povtor=1', command_text)
            # The whole snapshot above proves no live install; the banner
            # contains unrelated negative help text mentioning installed state.
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_checkpoint_info_refuses_bad_context_paths_and_documents(self):
        """Missing/foreign/corrupt/context/argument forms refuse by name."""
        import io
        import json
        import shutil
        import uuid

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.choose(7629)
        session.dismiss()
        session.open()
        session.choose(7628)
        session.choose(7632)
        if session.view is not None:
            session.dismiss()
        base = os.path.join(ROOT, 'runs', 'tmp-checkpoint-info', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path = os.path.join(base, 'owner-checkpoint.json')
        try:
            session.checkpoint_path = path
            session.save(path)
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'no current checkpoint path'):
                PlacedTerminalSession(level='l10_1',
                                      target=(210, 125)).print_checkpoint_info(
                    io.StringIO())
            missing = PlacedTerminalSession(level='l10_1', target=(210, 125))
            missing.checkpoint_path = os.path.join(base, 'missing.json')
            with self.assertRaises(OSError):
                missing.print_checkpoint_info(io.StringIO())
            fresh = PlacedTerminalSession(level='l10_1', target=(210, 125))
            fresh.checkpoint_path = path
            self.assertIsNone(fresh.items)
            self.assertIsNone(fresh.sdb)
            fresh_stream = io.StringIO()
            fresh.print_checkpoint_info(fresh_stream)
            self.assertIn('Checkpoint info (SAVED, NOT LIVE)', fresh_stream.getvalue())
            self.assertIsNone(fresh.items)
            self.assertIsNone(fresh.sdb)
            corrupt = os.path.join(base, 'corrupt.json')
            open(corrupt, 'wb').write(b'not-a-checkpoint')
            session.checkpoint_path = corrupt
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                session.print_checkpoint_info(io.StringIO())
            foreign = os.path.join(base, 'foreign.json')
            document = json.load(open(path, encoding='utf-8'))
            document['profile'] = 'another-profile'
            open(foreign, 'w', encoding='utf-8').write(json.dumps(document))
            session.checkpoint_path = foreign
            with self.assertRaisesRegex(placed_checkpoint.PlacedCheckpointError,
                                        'profile .* is not supported'):
                session.print_checkpoint_info(io.StringIO())
            session.checkpoint_path = path
            session.open()
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'while a page is open'):
                session.print_checkpoint_info(io.StringIO())
            session.dismiss()
            wrong = PlacedTerminalSession(level='l2_1', target=(233, 155))
            wrong.checkpoint_path = path
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'progress checkpoint supports only'):
                wrong.print_checkpoint_info(io.StringIO())
            stream = io.StringIO()
            session.run(stdin=io.StringIO(
                'checkpoint-info extra more\ndismiss\ncheckpoint-info\nquit\n'),
                stdout=stream)
            text = stream.getvalue()
            self.assertIn('Refused: use checkpoint-info [<path>]',
                          text)
            self.assertIn('Checkpoint info (SAVED, NOT LIVE)', text)
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_quest_requests_reports_empty_and_earned_ordered_records(self):
        """The empty body and the actual P551 ordered requests are exact."""
        import io
        session = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
        stream = io.StringIO()
        code = session.run(stdin=io.StringIO(
            'quest-requests\n'
            '8004\n8008\n9732\n9734\n'
            'quest-requests\nquest-requests\nquit\n'), stdout=stream)
        self.assertEqual(code, 0)
        text = stream.getvalue()
        self.assertIn('requests: 0 (empty carried ledger)', text)
        self.assertIn('no authored quest/stage requests are carried', text)
        earned = (
            'Quest requests (PORT_ONLY carried authored requests; NOT a native '
            'Journal, active/completed quest state or a saved checkpoint):\n'
            '  requests: 2 in stored order\n'
            '  [1] command_id=0x07000002 name=RS_QuestEnable reference=L10_money '
            'stage_reference=hvarung\n'
            '  [2] command_id=0x07000001 name=RS_StageEnable reference=L10_money '
            'stage_reference=L10_money_1\n'
            '  read-only carried ledger: no page evaluation, request execution, '
            'deduplication, reordering, admission/path/resumed/page change or '
            'file write.\n')
        self.assertEqual(text.count(earned), 2)
        self.assertEqual(session.committed,
                         {'L11_Turbern_Capital_n3_GetMoney': 1.0})
        self.assertEqual(session.quest_requests, [
            {'command_id': 0x07000002, 'reference': 'L10_money',
             'stage_reference': 'hvarung'},
            {'command_id': 0x07000001, 'reference': 'L10_money',
             'stage_reference': 'L10_money_1'},
        ])

    def test_quest_requests_is_read_only_on_open_and_closed_pages(self):
        """The carried ledger is observable without touching page/session state."""
        import io
        session = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
        session.open()
        before = _whole_transition_snapshot(session)
        stream = io.StringIO()
        session.print_quest_requests(stream)
        self.assertIn('requests: 0 (empty carried ledger)', stream.getvalue())
        self.assertIsNotNone(session.view)
        self.assertEqual(_whole_transition_snapshot(session), before)
        session.choose(8004)
        session.choose(8008)
        session.choose(9732)
        session.choose(9734)
        before = _whole_transition_snapshot(session)
        first = io.StringIO()
        session.print_quest_requests(first)
        second = io.StringIO()
        session.print_quest_requests(second)
        self.assertEqual(first.getvalue(), second.getvalue())
        self.assertEqual(first.getvalue().count('requests: 2 in stored order'), 1)
        self.assertEqual(_whole_transition_snapshot(session), before)

    def test_quest_requests_refuses_malformed_records_and_extra_args(self):
        """Unsupported internal records and an argument form refuse by name."""
        import io
        session = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
        original = list(session.quest_requests)
        cases = [
            [None],
            [{'command_id': 0x07000002, 'reference': 'L10_money'}],
            [{'command_id': 0x07999999, 'reference': 'x'}],
            [{'command_id': 0x07000002, 'reference': 'x',
              'stage_reference': 'y', 'extra': 1}],
            [{'command_id': 0x07000000, 'reference': 'x',
              'stage_reference': 'y'}],
            [{'command_id': 0x07000002, 'reference': '',
              'stage_reference': 'y'}],
        ]
        try:
            for case in cases:
                session.quest_requests = case
                stream = io.StringIO()
                with self.assertRaises(PlacedSessionRefused):
                    session.print_quest_requests(stream)
                self.assertEqual(stream.getvalue(), '')
        finally:
            session.quest_requests = original
        stream = io.StringIO()
        session.run(stdin=io.StringIO('quest-requests extra\nquit\n'),
                    stdout=stream)
        self.assertIn('Refused: use quest-requests with no argument; state '
                      'unchanged.', stream.getvalue())

    def test_l10_1_publication_fault_through_the_stdin_loop(self):
        import placed_dialogue

        real = placed_dialogue.present_placed_dialogue
        calls = {'n': 0}

        def fail_first_reply(presentation, delivery, view):
            calls['n'] += 1
            if calls['n'] == 2:                 # initial open is call 1
                session.publish = real
                raise RuntimeError('injected stdin publication failure')
            return real(presentation, delivery, view)

        session = PlacedTerminalSession(level='l10_1', target=(210, 125),
                                        publish=fail_first_reply)
        code, text = _run(session, '7629\ninspect\n7629\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('injected stdin publication failure', text)
        self.assertIs(session.publish, real)
        self.assertEqual(session.view['phrase_key'], 8390)
        self.assertEqual([[item.kind, item.item_reference, item.amount]
                          for item in session.hero_owner.current_owner.items],
                         [[18, 812, 1000], [0, 532, 1]])

    def test_l10_1_supported_script_owner_move_is_prepared_without_install(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        owner, ledger = session._owners_after_item_commands({
            'item_commands': (
                {'command_id': 0x05000004, 'person': 'Hero',
                 'reference': 'mon_1_0_1', 'amount': 1.0, 'direction': 'in'},
                {'command_id': 0x05000004, 'person': 'Other',
                 'reference': 'SWR_1_02_1', 'amount': 1.0, 'direction': 'in'})})
        # Prepared privately: the live handles are untouched, the Hero row moved
        # by one and the script-person ledger records the authored move.
        self.assertIsNone(session.hero_owner)
        self.assertEqual(session.script_owners, {})
        self.assertEqual([[item.item_reference, item.amount] for item in
                          owner.current_owner.items], [[812, 1001]])
        self.assertEqual(ledger, {'Other': {'SWR_1_02_1': 1.0}})
        with self.assertRaises(PlacedSessionRefused) as caught:
            session._owners_after_item_commands({
                'item_commands': ({'command_id': 0x05000004, 'person': 'Hero',
                                   'reference': 'SWR_1_02_1', 'amount': 1.0,
                                   'direction': 'in'},),
                'party_commands': ({'effect': 'party'},)})
        self.assertIn('mixed item and unsupported', str(caught.exception))
        with self.assertRaises(PlacedSessionRefused) as caught:
            session._owners_after_item_commands({'item_commands': ({
                'command_id': 0x05000004, 'person': 'Other',
                'reference': 'NOT_A_PACKAGED_ITEM', 'amount': 1.0,
                'direction': 'in'},)})
        self.assertIn('is not packaged', str(caught.exception))
        self.assertIsNone(session.hero_owner)
        self.assertEqual(session.script_owners, {})

    def test_owners_resolves_exact_packaged_labels_for_the_executed_ledger(self):
        from item_catalog import packaged_item_description, packaged_item_name

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.script_owners = {
            'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0},
            'Other': {'SWR_1_02_1': 2.0},
        }
        _items, sdb = session._owner_paks()
        before = _whole_transition_snapshot(session)
        out = io.StringIO()
        session.print_owners(out)
        text = out.getvalue()
        self.assertIn('Script owners: packaged non-Hero item moves this run', text)
        money = ('person=L10.P543_Anarchists_Agent item=MON_1_0_1 '
                 'reference=812 amount=5 packaged_name=%s packaged_description=%s '
                 '(calculated executed move; PORT_ONLY)'
                 % (packaged_item_name(sdb, 812),
                    packaged_item_description(sdb, 812)))
        sword = ('person=Other item=SWR_1_02_1 reference=532 amount=2 '
                 'packaged_name=%s packaged_description=%s '
                 '(calculated executed move; PORT_ONLY)'
                 % (packaged_item_name(sdb, 532),
                    packaged_item_description(sdb, 532)))
        self.assertIn(money, text)
        self.assertIn(sword, text)
        self.assertLess(text.index(money), text.index(sword))
        self.assertEqual(_whole_transition_snapshot(session), before)

    def test_owners_empty_ledger_keeps_the_truthful_no_moves_readout(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        code, text = _run(session, 'owners\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Script owners: packaged non-Hero item moves this run', text)
        self.assertIn('(no authored non-Hero moves)', text)
        self.assertNotIn('reference=', text)

    def test_owners_missing_required_table_refuses_without_partial_output(self):
        class MissingTable:
            by_name = {}
            entries = []

            def read(self, member):
                raise KeyError(member)

        session = PlacedTerminalSession(sdb_pak=MissingTable())
        session.script_owners = {'Agent': {'MON_1_0_1': 5.0}}
        code, text = _run(session, 'owners\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Refused: owners source read failed:', text)
        self.assertIn('state unchanged.', text)
        self.assertNotIn('Script owners: packaged', text)
        self.assertEqual(session.script_owners, {'Agent': {'MON_1_0_1': 5.0}})
        self.assertIn('"script_owners"', text)

    def test_owners_unknown_technical_key_refuses_without_partial_output(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.script_owners = {'Agent': {'NOT_A_PACKAGED_ITEM': 1.0}}
        code, text = _run(session, 'owners\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('has no packaged technical reference', text)
        self.assertIn('state unchanged.', text)
        self.assertNotIn('Script owners: packaged', text)
        self.assertEqual(session.script_owners, {'Agent': {'NOT_A_PACKAGED_ITEM': 1.0}})

    def test_owners_absent_localized_fields_are_explicit_not_invented(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.script_owners = {'Agent': {'MON_1_0_1': 5.0}}
        with patch('placed_terminal.packaged_item_name', return_value=None), \
                patch('placed_terminal.packaged_item_description', return_value=None):
            code, text = _run(session, 'owners\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('person=Agent item=MON_1_0_1 reference=812 amount=5 '
                      'packaged_name=unavailable packaged_description=unavailable',
                      text)
        self.assertEqual(session.script_owners, {'Agent': {'MON_1_0_1': 5.0}})

    def test_l10_1_saved_path_with_spaces_loads_the_same_file(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            path = os.path.join(base, 'owner checkpoint with spaces.sav')
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = session.run(stdin=io.StringIO(
                '7629\ndismiss\nsave "%s"\nopen\n7628\n7632\n'
                'load "%s"\ninspect\nquit\n' % (path, path)), stdout=out)
            text = out.getvalue()
            self.assertEqual(code, 0)
            self.assertNotIn('Refused', text)
            self.assertIn('Saved ', text)
            self.assertIn('Resumed committed: none.', text)
            self.assertTrue(os.path.isfile(path))
            self.assertEqual(session.checkpoint_path, path)
            self.assertEqual(session.level, 'l10_1')
            self.assertEqual(session.committed, {})
            self.assertEqual([row.item_reference for row in
                              session.hero_owner.current_owner.items], [812, 532])

            # The same complete pathname is also accepted without outer quotes.
            loader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            code, text = _run(loader, 'dismiss\nload %s\ninspect\nquit\n' % path)
            self.assertEqual(code, 0)
            self.assertNotIn('Refused', text)
            self.assertEqual(loader.checkpoint_path, path)
            self.assertEqual([row.item_reference for row in
                              loader.hero_owner.current_owner.items], [812, 532])

    def test_owner_load_retires_the_discarded_closed_receipt_immediately(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            path = os.path.join(base, 'owner-checkpoint.json')
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = session.run(stdin=io.StringIO(
                '7629\ndismiss\nsave %s\nopen\n7628\n7632\nload %s\ninspect\nquit\n'
                % (path, path)), stdout=out)
            text = out.getvalue()
            self.assertEqual(code, 0)
            self.assertNotIn('Refused', text)
            self.assertEqual(session.committed, {})
            self.assertIsNone(session.closed_view)
            self.assertIsNone(session.last_reply)
            self.assertIsNone(session.last_clear_header)
            self.assertIsNone(session.trade_preview)
            self.assertIsNone(session.presentation.content)
            self.assertTrue(session.presentation.closed)
            self.assertFalse(session.delivery.active)
            self.assertIn('"last_reply": null', text)
            self.assertNotIn('"closed_kind": "placed_close"', text)
            self.assertIn('"closed_kind": null', text)
            self.assertIn('"retired_header": null', text)
            self.assertEqual([row.item_reference for row in
                              session.hero_owner.current_owner.items], [812, 532])

    def test_l10_1_item_bearing_load_missing_checkpoint_refuses_and_session_continues(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.choose(7629)
        session.dismiss()
        code, text = _run(session, 'dismiss\nload no-such-checkpoint\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('No such file', text)
        self.assertIn('"current_owner"', text)
        self.assertEqual([[item.kind, item.item_reference, item.amount]
                          for item in session.hero_owner.current_owner.items],
                         [[18, 812, 1000], [0, 532, 1]])

    def test_l10_1_mixed_effect_refusal_through_the_ordinary_command_loop(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        calls = {'n': 0}
        original_evaluate = session._evaluate

        def mixed_evaluate(overrides):
            calls['n'] += 1
            if calls['n'] >= 2:
                return {'kind': 'placed_dialogue', 'phrase_key': 8390,
                        'reply_keys': [7634],
                        'item_commands': ({'command_id': 0x05000004,
                                           'person': 'Other',
                                           'reference': 'NOT_A_PACKAGED_ITEM',
                                           'amount': 1.0,
                                           'direction': 'in'},)}
            return original_evaluate(overrides)

        session._evaluate = mixed_evaluate
        code, text = _run(session, '7629\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('is not packaged; no partial publication', text)
        self.assertEqual(session.view['phrase_key'], 7807)
        self.assertIsNone(session.hero_owner)
        self.assertEqual(session.committed, {})

    def test_a_second_load_is_refused_while_a_page_is_open(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.resume('no-such-checkpoint.json')
        self.assertIn('cannot load while a page is open', str(caught.exception))
        self.assertEqual(session.view['phrase_key'], 7807)
        self.assertIsNone(session.hero_owner)
        self.assertFalse(session.resumed)

    def test_l10_1_owner_writer_fault_preserves_the_previous_checkpoint(self):
        import shutil
        import uuid

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.choose(7629)
        session.dismiss()
        base = os.path.join(ROOT, 'runs', 'tmp-terminal-owner', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path = os.path.join(base, 'owner-checkpoint.json')
        try:
            session.save(path)
            before = open(path, 'rb').read()
            rows = [(item.kind, item.item_reference, item.amount)
                    for item in session.hero_owner.current_owner.items]
            real = placed_checkpoint.save_owner_checkpoint

            def fail(*args, **kwargs):
                raise OSError('injected owner writer failure')

            placed_checkpoint.save_owner_checkpoint = fail
            try:
                with self.assertRaises(OSError):
                    session.save(path)
            finally:
                placed_checkpoint.save_owner_checkpoint = real
            self.assertEqual(open(path, 'rb').read(), before)
            self.assertEqual([(item.kind, item.item_reference, item.amount)
                              for item in session.hero_owner.current_owner.items],
                             rows)
            self.assertEqual(session.save(path)['profile'], 'owner')
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_l10_1_owner_resume_refuses_foreign_bytes_without_mutation(self):
        import shutil
        import uuid

        writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
        writer.open(); writer.choose(7629); writer.dismiss()
        base = os.path.join(ROOT, 'runs', 'tmp-terminal-owner', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path = os.path.join(base, 'owner-checkpoint.json')
        try:
            writer.save(path)
            with open(path, 'rb') as stream:
                good = stream.read()
            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            reader.open(); reader.choose(7629); reader.dismiss()
            before = [(item.kind, item.item_reference, item.amount)
                      for item in reader.hero_owner.current_owner.items]
            import json
            document = json.loads(good)
            document['profile'] = 'foreign-profile'
            with open(path, 'w', encoding='utf-8') as stream:
                stream.write(json.dumps(document))
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
                reader.resume(path)
            self.assertIn('profile', str(caught.exception))
            self.assertEqual([(item.kind, item.item_reference, item.amount)
                              for item in reader.hero_owner.current_owner.items],
                             before)
            with open(path, 'wb') as stream:
                stream.write(good)
            self.assertEqual(reader.resume(path), {})
            self.assertEqual([(item.kind, item.item_reference, item.amount)
                              for item in reader.hero_owner.current_owner.items],
                             before)
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_l10_1_owner_checkpoint_refuses_a_tampered_template_claim(self):
        import json
        import shutil
        import uuid

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.choose(7629)
        session.dismiss()
        base = os.path.join(ROOT, 'runs', 'tmp-terminal-owner', uuid.uuid4().hex)
        os.makedirs(base, exist_ok=True)
        path = os.path.join(base, 'owner-checkpoint.json')
        try:
            session.save(path)
            document = json.loads(open(path, encoding='utf-8').read())
            document['owner']['items'][1]['raw_flags'] = 0
            with open(path, 'w', encoding='utf-8') as stream:
                stream.write(json.dumps(document))
            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError) as caught:
                reader.resume(path)
            self.assertIn('does not match its packaged template',
                          str(caught.exception))
            self.assertIsNone(reader.hero_owner)
            self.assertEqual(reader.committed, {})
        finally:
            shutil.rmtree(base, ignore_errors=True)


    # -- packaged atlas -----------------------------------------------------
    def test_atlas_prints_packaged_regions_pins_and_truthful_context(self):
        session = _session()
        code, text = _run(session, 'atlas\natlas\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Atlas (packaged sources; PORT_ONLY read-only', text)
        self.assertIn('region names: scripts\\globalmap\\region_names.scr',
                      text)
        self.assertIn('region texts: sdb\\user_interface.sdb', text)
        self.assertIn('level pins: scripts\\globalmap\\pictures.scr locimage',
                      text)
        self.assertIn('Regions: 21 packaged rows', text)
        self.assertIn('name=Светлоградский лес', text)
        self.assertIn('Level pins: ', text)
        self.assertIn('Current level: l93_4', text)
        # l93_4 has no packaged pin: the atlas must say so, never infer one.
        self.assertIn('no exact pin for this level', text)
        self.assertIn('exact case-insensitive identity only', text)

    def test_atlas_marks_only_an_exact_case_insensitive_pin(self):
        import capstone  # noqa: F401  (kept out of the assertion path)
        sys.path.insert(0, os.path.join(ROOT, 'replay'))
        from host_data import pak_data_dir
        from pak_reader import Pak
        import sound_map
        pins = sound_map.load_locimages(
            Pak(os.path.join(pak_data_dir(), 'scripts.pak')))
        self.assertTrue(pins)
        level = pins[0][0]
        session = PlacedTerminalSession(level=level)
        out = io.StringIO()
        session.print_atlas(out)
        text = out.getvalue()
        self.assertIn('exact pin: level=%s' % level, text)
        self.assertNotIn('no exact pin for this level', text)
        upper = PlacedTerminalSession(level=level.upper())
        out = io.StringIO()
        upper.print_atlas(out)
        self.assertIn('exact pin: level=%s' % level, out.getvalue())

    def test_atlas_missing_required_text_table_refuses_without_partial_output(self):
        class MissingTable:
            by_name = {}
            entries = []

            def read(self, member):
                raise KeyError(member)

        session = PlacedTerminalSession(sdb_pak=MissingTable())
        code, text = _run(session, 'atlas\ninspect\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Refused: atlas source read failed:', text)
        self.assertIn('state unchanged.', text)
        self.assertNotIn('Atlas (packaged sources', text)
        self.assertIn('"current_owner": null', text)

    def test_atlas_is_read_only_and_preserves_the_earned_owner(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        owner = session.hero_owner.current_owner
        committed = json.loads(json.dumps(session.committed))
        owners = {person: dict(rows) for person, rows
                  in session.script_owners.items()}
        code, text = _run(session, 'atlas\natlas\n')
        self.assertEqual(code, 0)
        self.assertIn('Current level: l10_1', text)
        self.assertEqual(session.hero_owner.current_owner, owner)
        self.assertEqual(session.committed, committed)
        self.assertEqual(session.script_owners, owners)
        self.assertIsNone(session.checkpoint_path)


    def test_atlas_leaves_the_journey_checkpoint_bytes_identical(self):
        import shutil
        base = tempfile.mkdtemp(prefix='c170-atlas-',
                                dir=os.path.join(ROOT, 'runs'))
        try:
            journey = ('7629\ndismiss\nopen\ndismiss\ntravel L10_2\n'
                       'speaker 158 283\n7742\n7744\ndismiss\ntravel L10_1\n'
                       'speaker 210 125\n7628\n7632\n'
                       'inventory\nitem 0 532\nsave\nquit\n')
            with_atlas = ('atlas\n7629\natlas\ndismiss\natlas\nopen\n'
                          'atlas\ndismiss\ntravel L10_2\natlas\n'
                          'speaker 158 283\natlas\n7742\natlas\n7744\n'
                          'atlas\ndismiss\ntravel L10_1\natlas\n'
                          'speaker 210 125\natlas\n7628\natlas\n7632\n'
                          'inventory\nitem 0 532\natlas\nsave\nquit\n')

            def run(path, script):
                session = PlacedTerminalSession(level='l10_1',
                                                target=(210, 125))
                session.checkpoint_path = path
                out = io.StringIO()
                code = session.run(stdin=io.StringIO(script), stdout=out)
                self.assertEqual(code, 0)
                return session, out.getvalue()

            plain_path = os.path.join(base, 'plain.json')
            atlas_path = os.path.join(base, 'atlas.json')
            plain_session, plain = run(plain_path, journey)
            atlas_session, atlas = run(atlas_path, with_atlas)
            self.assertNotIn('Atlas (packaged sources', plain)
            self.assertEqual(atlas.count('Atlas (packaged sources'), 12)
            self.assertIn('Current level: l10_2', atlas)
            self.assertIn('Current level: l10_1', atlas)
            self.assertNotIn('Refused', atlas)
            with open(plain_path, 'rb') as stream:
                plain_bytes = stream.read()
            with open(atlas_path, 'rb') as stream:
                atlas_bytes = stream.read()
            self.assertEqual(atlas_bytes, plain_bytes)
            self.assertGreater(len(plain_bytes), 0)
            plain_state = _transition_snapshot(plain_session)
            atlas_state = _transition_snapshot(atlas_session)
            plain_state.pop('checkpoint_path', None)
            atlas_state.pop('checkpoint_path', None)
            self.assertEqual(atlas_state, plain_state)
        finally:
            shutil.rmtree(base, ignore_errors=True)


    def test_atlas_leaves_full_live_state_unchanged_around_each_read(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\n')
        session.dismiss()
        # Closed boundary: no other command between snapshot, read, snapshot.
        before = _transition_snapshot(session)
        out = io.StringIO()
        session.print_atlas(out)
        self.assertIn('Current level: l10_1', out.getvalue())
        self.assertEqual(_transition_snapshot(session), before)
        # Checkpoint bytes must also survive an atlas read at the boundary.
        import tempfile
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'a.json')
            session.checkpoint_path = path
            session.save()
            with open(path, 'rb') as stream:
                first = stream.read()
            out = io.StringIO()
            session.print_atlas(out)
            session.save()
            with open(path, 'rb') as stream:
                second = stream.read()
            self.assertEqual(first, second)
            self.assertGreater(len(first), 0)
        # Open page: the read must not disturb the published page either.
        session.open()
        self.assertIsNotNone(session.view)
        before = _transition_snapshot(session)
        out = io.StringIO()
        session.print_atlas(out)
        self.assertEqual(_transition_snapshot(session), before)
        self.assertIsNotNone(session.view)
        self.assertIn('Current level: l10_1', out.getvalue())

    def test_atlas_fault_restores_the_exact_callable_and_retries_then_continues(self):
        from host_data import pak_data_dir
        from pak_reader import Pak

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        # Earn the Hero owner before the fault so recovery must preserve it.
        self.assertEqual(session.run(stdin=io.StringIO('7629\ndismiss\n'),
                                     stdout=io.StringIO()), 0)
        owner = _transition_snapshot(session)['owner']
        self.assertIsNotNone(owner)
        real = session.sdb or Pak(os.path.join(pak_data_dir(), 'sdb.pak'))

        class OneShot:
            """Fails the exact consumed member and never repairs itself."""

            def __init__(self, base):
                self.base = base
                self.fail = True

            @property
            def by_name(self):
                return self.base.by_name

            @property
            def entries(self):
                return self.base.entries

            def __contains__(self, name):
                return name in self.by_name

            def read(self, name):
                if self.fail and name == r'sdb\user_interface.sdb':
                    raise KeyError(name)
                return self.base.read(name)

        wrapper = OneShot(real)
        session.sdb = wrapper
        real_read = real.read
        first = io.StringIO()
        code = session.run(stdin=io.StringIO('atlas\ndismiss\n'), stdout=first)
        self.assertEqual(code, 0)
        self.assertEqual(first.getvalue().count('Refused: atlas source read failed'), 1)
        self.assertNotIn('Atlas (packaged sources', first.getvalue())
        refused = _transition_snapshot(session)
        self.assertEqual(refused['owner'], owner)
        self.assertEqual(refused['committed'], {})
        # Restore the consumed edge to the exact real callable BEFORE the retry.
        session.sdb.read = real_read
        self.assertIs(session.sdb.read, real_read)
        second = io.StringIO()
        code = session.run(stdin=io.StringIO('atlas\n7628\n'), stdout=second)
        text = second.getvalue()
        self.assertEqual(code, 0)
        self.assertEqual(text.count('Atlas (packaged sources'), 1)
        self.assertIn('Page 7631', text)
        self.assertNotIn('Refused: atlas source read failed', text)
        self.assertEqual(_transition_snapshot(session)['owner'], owner)

    def test_atlas_leaves_every_command_boundary_unchanged(self):
        class Tee(io.StringIO):
            """Snapshots the whole supported state at every prompt."""

            def __init__(self, session, marks):
                super().__init__()
                self.session = session
                self.marks = marks

            def write(self, data):
                if data in ('reply> ', 'session> '):
                    self.marks.append(_transition_snapshot(self.session))
                return super().write(data)

        plain_commands = ['7629', 'dismiss', 'travel L10_2', 'speaker 158 283',
                          '7742', 'dismiss']
        atlas_commands = ['7629', 'dismiss', 'atlas', 'travel L10_2',
                          'speaker 158 283', '7742', 'atlas', 'dismiss']

        def drive(commands):
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            marks = []
            out = Tee(session, marks)
            code = session.run(
                stdin=io.StringIO(''.join(c + '\n' for c in commands) + 'quit\n'),
                stdout=out)
            self.assertEqual(code, 0)
            return marks

        plain = drive(plain_commands)
        atlas = drive(atlas_commands)
        kept = [state for index, state in enumerate(atlas)
                if index == 0 or atlas_commands[index - 1] != 'atlas']
        self.assertEqual(kept, plain)
        for index in range(1, len(atlas)):
            if atlas_commands[index - 1] == 'atlas':
                self.assertEqual(atlas[index], atlas[index - 1])

    def test_the_live_roster_follows_the_authored_removal_and_reunion(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        session.select_speaker(110, 63)
        self.assertEqual(session.choose(6645)['phrase_key'], 899)
        closed = session.choose(900)
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertEqual(session.party.members, ())
        self.assertEqual(session.committed, {'L23_zevfira_povtor': 4.0})
        # The reunion page carries the native per-tick add, so the entry
        # publishes the roster and the party flag together.
        entry = session.select_speaker(110, 63)
        self.assertEqual(entry['phrase_key'], 15090)
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        self.assertEqual(session.committed,
                         {'L23_zevfira_povtor': 4.0, 'HeroHasParty': 2.0})
        closed = session.choose(15088)
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        self.assertEqual(session.committed['L23_zevfira_povtor'], 10.0)

    def test_a_source_fault_is_restored_before_the_identical_retry_in_one_loop(self):
        member = r'scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs'
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        real = session.scripts
        real_read = real.read

        class OneShot:
            """Fails the exact member read and never repairs itself."""

            def __init__(self, base):
                self.base = base

            @property
            def by_name(self):
                return self.base.by_name

            @property
            def entries(self):
                return self.base.entries

            def __contains__(self, name):
                return name in self.by_name

            def read(self, name):
                if name == member:
                    raise KeyError(name)
                return self.base.read(name)

        class Watch(io.StringIO):
            refused = False

            def write(self, data):
                if ('could not be read' in data and 'state unchanged' in data):
                    self.refused = True
                return super().write(data)

        class RestoringStdin(io.StringIO):
            restored = False

            def readline(self, *args):
                if watch.refused and not self.restored:
                    session.scripts.read = real_read
                    self.restored = session.scripts.read is real_read
                return super().readline(*args)

        session.scripts = OneShot(real)
        watch = Watch()
        stdin = RestoringStdin('open\n6645\n900\nspeaker 110 63\n15088\nquit\n')
        self.assertEqual(session.run(stdin=stdin, stdout=watch), 0)
        text = watch.getvalue()
        self.assertEqual(text.count('could not be read'), 1)
        self.assertTrue(stdin.restored)
        self.assertIs(session.scripts.read, real_read)
        for page in (886, 899, 15090):
            self.assertIn('Page %d' % page, text)
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        self.assertEqual(session.committed['L23_zevfira_povtor'], 10.0)
        self.assertEqual((session.closed_view or {}).get('kind'), 'placed_close')

    def test_the_roster_and_result_survive_dismiss_reopen_with_unrelated_state(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        owner = session.hero_owner
        script_owners = dict(session.script_owners)
        requests = list(session.quest_requests)
        self.assertEqual(session.open()['phrase_key'], 886)
        self.assertEqual(session.choose(6645)['phrase_key'], 899)
        # A dismissal ends the conversation; reopening starts the entry page
        # again, but the roster and every carried field stay live.
        session.dismiss()
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        self.assertEqual(session.open()['phrase_key'], 886)
        self.assertEqual(session.choose(6645)['phrase_key'], 899)
        closed = session.choose(900)
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertEqual(session.party.members, ())
        self.assertEqual(session.party_result, 3.0)
        self.assertEqual(session.committed, {'L23_zevfira_povtor': 4.0})
        entry = session.select_speaker(110, 63)
        self.assertEqual(entry['phrase_key'], 15090)
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        self.assertEqual(session.party_result, 2.0)
        self.assertEqual(session.committed,
                         {'L23_zevfira_povtor': 4.0, 'HeroHasParty': 2.0})
        closed = session.choose(15088)
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertEqual(session.committed['L23_zevfira_povtor'], 10.0)
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        self.assertIs(session.hero_owner, owner)
        self.assertEqual(session.script_owners, script_owners)
        self.assertEqual(session.quest_requests, requests)

    def test_an_unknown_party_command_refuses_atomically_with_state_unchanged(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(6645)
        session.choose(900)
        before = (_transition_snapshot(session), session.party, session.party_result)
        candidate = {
            'party_commands': ({'command_id': 0x04000009,
                                'person': 'L2_1.P143_Zemfira'},),
            'state_writes': (('ShouldNotCommit', 1.0),),
        }
        with self.assertRaises(PlacedSessionRefused):
            session._apply_party(candidate)
        self.assertEqual((_transition_snapshot(session), session.party,
                          session.party_result), before)

    def test_the_companion_checkpoint_resumes_the_removed_and_rejoined_states(self):
        import tempfile
        from placed_checkpoint import PlacedCheckpointError

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            removed = os.path.join(base, 'removed.json')
            rejoined = os.path.join(base, 'rejoined.json')
            writer = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            writer.select_speaker(110, 63)
            writer.choose(6645)
            writer.choose(900)
            saved = writer.save(removed)
            self.assertEqual(saved['profile'], 'companion')
            self.assertEqual(writer.party.members, ())

            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            self.assertEqual(reader.resume(removed),
                             {'L23_zevfira_povtor': 4.0})
            self.assertEqual(reader.party.members, ())
            entry = reader.open()
            self.assertEqual(entry['phrase_key'], 15090)
            self.assertEqual(reader.party.members, ('L2_1.P143_Zemfira',))
            closed = reader.choose(15088)
            self.assertEqual(closed['kind'], 'placed_close')
            self.assertEqual(reader.committed['L23_zevfira_povtor'], 10.0)
            saved = reader.save(rejoined)
            self.assertEqual(saved['profile'], 'companion')

            third = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            self.assertEqual(third.resume(rejoined),
                             {'HeroHasParty': 2.0, 'L23_zevfira_povtor': 10.0})
            self.assertEqual(third.party.members, ('L2_1.P143_Zemfira',))

            raw = json.loads(open(rejoined, encoding='utf-8').read())
            raw['party'] = ['L2_1.P143_Other']
            tampered = os.path.join(base, 'tampered.json')
            with open(tampered, 'w', encoding='utf-8') as stream:
                json.dump(raw, stream)
            fourth = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            with self.assertRaises(PlacedCheckpointError):
                fourth.resume(tampered)

    def test_the_companion_checkpoint_carries_the_native_party_result(self):
        import tempfile
        from placed_checkpoint import PlacedCheckpointError

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            removed = os.path.join(base, 'removed.json')
            rejoined = os.path.join(base, 'rejoined.json')
            writer = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            writer.select_speaker(110, 63)
            writer.choose(6645)
            writer.choose(900)
            writer.save(removed)
            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            reader.resume(removed)
            self.assertEqual(reader.party_result, 3.0)
            self.assertEqual(reader.party.members, ())
            reader.open()
            reader.choose(15088)
            self.assertEqual(reader.party_result, 2.0)
            reader.save(rejoined)
            third = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            third.resume(rejoined)
            self.assertEqual(third.party_result, 2.0)
            self.assertEqual(third.party.members, ('L2_1.P143_Zemfira',))

            raw = json.loads(open(rejoined, encoding='utf-8').read())
            raw['party_result'] = 'not-a-result'
            tampered = os.path.join(base, 'tampered-result.json')
            with open(tampered, 'w', encoding='utf-8') as stream:
                json.dump(raw, stream)
            fourth = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            with self.assertRaises(PlacedCheckpointError):
                fourth.resume(tampered)

    def test_the_publication_boundary_keeps_the_file_and_live_state_untouched(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            path = os.path.join(base, 'removed.json')
            writer = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            writer.select_speaker(110, 63)
            writer.choose(6645)
            writer.choose(900)
            writer.save(path)
            with open(path, 'rb') as stream:
                before_bytes = stream.read()

            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            reader.resume(path)
            before = _transition_snapshot(reader)
            real_publish = reader.publish

            def failing_publish(*args, **kwargs):
                raise RuntimeError('injected boundary publication failure')

            reader.publish = failing_publish
            with self.assertRaises(PlacedSessionRefused):
                reader.open()
            after = _transition_snapshot(reader)
            self.assertEqual(after, before)
            self.assertEqual(reader.party.members, ())
            self.assertEqual(reader.committed, {'L23_zevfira_povtor': 4.0})
            self.assertEqual(reader.party_result, 3.0)
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), before_bytes)

            reader.publish = real_publish
            page = reader.open()
            self.assertEqual(page['phrase_key'], 15090)
            self.assertEqual(reader.party.members, ('L2_1.P143_Zemfira',))
            self.assertEqual(reader.party_result, 2.0)

    def test_the_boundary_snapshot_and_the_saved_document_agree(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            path = os.path.join(base, 'removed.json')
            session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            session.select_speaker(110, 63)
            session.choose(6645)
            session.choose(900)
            session.save(path)
            snapshot = _transition_snapshot(session)
            document = json.loads(open(path, encoding='utf-8').read())
            self.assertEqual(document['schema'], 8)
            # The removal leaves no orders in this route, so the block is empty.
            self.assertEqual(document['orders'], [])
            self.assertEqual(document['party'], [])
            self.assertEqual(document['party_result'], 3.0)
            self.assertEqual(snapshot['party'],
                             {'members': [], 'size': 1})
            self.assertEqual(snapshot['party_result'], 3.0)
            self.assertEqual(document['committed'], snapshot['committed'])
            self.assertEqual(document['identity']['level'], session.level)
            self.assertEqual(document['identity']['target'], list(session.target))

    def test_restart_returns_the_roster_to_the_admitted_source(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            path = os.path.join(base, 'removed.json')
            session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            session.checkpoint_path = path
            session.open()
            session.choose(6645)
            session.choose(900)
            session.save()
            with open(path, 'rb') as stream:
                before = stream.read()
            self.assertEqual(session.party.members, ())
            reopened = session.restart()
            self.assertEqual(reopened['phrase_key'], 886)
            self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
            self.assertIsNone(session.party_result)
            self.assertEqual(session.committed, {})
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), before)

    def test_a_corrupt_or_active_checkpoint_refuses_before_mutation(self):
        import tempfile
        from placed_checkpoint import PlacedCheckpointError

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            good = os.path.join(base, 'good.json')
            writer = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            writer.select_speaker(110, 63)
            writer.choose(6645)
            writer.choose(900)
            writer.save(good)

            corrupt = os.path.join(base, 'corrupt.json')
            with open(corrupt, 'wb') as stream:
                stream.write(b'{not json')
            session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            before = _transition_snapshot(session)
            with self.assertRaises(PlacedCheckpointError):
                session.resume(corrupt)
            self.assertEqual(_transition_snapshot(session), before)
            self.assertIsNone(session.checkpoint_path)

            session.open()
            active = _transition_snapshot(session)
            with self.assertRaises(PlacedSessionRefused):
                session.resume(good)
            self.assertEqual(_transition_snapshot(session), active)

    def test_the_companion_checkpoint_binds_the_admission_source(self):
        import tempfile
        from placed_checkpoint import PlacedCheckpointError

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            path = os.path.join(base, 'removed.json')
            writer = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            writer.select_speaker(110, 63)
            writer.choose(6645)
            writer.choose(900)
            writer.save(path)

            class AlteredLevels:
                """Same level records, one changed admission SEF byte."""

                def __init__(self, base_pak):
                    self.base = base_pak

                @property
                def by_name(self):
                    return self.base.by_name

                @property
                def entries(self):
                    return self.base.entries

                def __contains__(self, name):
                    return name in self.by_name

                def read(self, name):
                    blob = self.base.read(name)
                    if name.lower().endswith('.sef'):
                        return blob + b'\n'
                    return blob

            reader = PlacedTerminalSession(
                level='l2_2_1', target=(110, 63),
                levels_pak=AlteredLevels(writer.levels))
            with self.assertRaises(PlacedCheckpointError):
                reader.resume(path)
            self.assertIsNone(reader.party_result)
            self.assertEqual(reader.committed, {})

    def test_a_non_null_party_result_survives_dismissal_and_reopen(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.select_speaker(110, 63)
        session.choose(6645)
        session.choose(900)
        entry = session.select_speaker(110, 63)
        self.assertEqual(entry['phrase_key'], 15090)
        self.assertEqual(session.party_result, 2.0)
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        session.dismiss()
        self.assertEqual(session.party_result, 2.0)
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        self.assertEqual(session.committed['HeroHasParty'], 2.0)
        reopened = session.open()
        self.assertEqual(reopened['phrase_key'], 15090)
        self.assertEqual(session.party_result, 2.0)
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))

    def test_a_real_page_plus_an_unsupported_party_command_refuses_atomically(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.select_speaker(110, 63)
        session.choose(6645)
        session.choose(900)
        candidate = session._evaluate(dict(session.committed))
        self.assertEqual(candidate['phrase_key'], 15090)
        self.assertTrue(candidate.get('party_commands'))
        rejected = dict(candidate)
        rejected['party_commands'] = tuple(candidate['party_commands']) + (
            {'command_id': 0x04000009, 'person': 'L2_1.P143_Zemfira'},)
        before = (_transition_snapshot(session), session.party, session.party_result)
        with self.assertRaises(PlacedSessionRefused):
            session._apply_party(rejected)
        self.assertEqual((_transition_snapshot(session), session.party,
                          session.party_result), before)

    def test_save_as_writes_and_adopts_a_new_path_with_spaces(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            target = os.path.join(base, 'branch a.json')
            session = PlacedTerminalSession(level='l93_4', target=(103, 122))
            out = io.StringIO()
            code = session.run(
                stdin=io.StringIO('dismiss\nsave %s\nsave\nquit\n' % target),
                stdout=out)
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(target))
            self.assertEqual(session.checkpoint_path, target)
            receipt = 'Saved %d bytes to %s' % (os.path.getsize(target), target)
            self.assertEqual(out.getvalue().count(receipt), 2)

    def test_save_as_refuses_an_active_page_and_outside_destination(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            target = os.path.join(base, 'ok.json')
            session = PlacedTerminalSession(level='l93_4', target=(103, 122))
            out = io.StringIO()
            session.run(stdin=io.StringIO('save %s\nquit\n' % target), stdout=out)
            self.assertFalse(os.path.exists(target))
            self.assertIsNone(session.checkpoint_path)
            outside = os.path.join(ROOT, '..', 'escape.json')
            out = io.StringIO()
            code = session.run(
                stdin=io.StringIO('dismiss\nsave %s\nquit\n' % outside),
                stdout=out)
            self.assertEqual(code, 0)
            self.assertIn('Refused:', out.getvalue())
            self.assertIsNone(session.checkpoint_path)
            self.assertFalse(os.path.exists(os.path.abspath(outside)))

    def test_two_earned_branches_save_load_and_save_as_preserve_originals(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            a = os.path.join(base, 'A.json')
            b = os.path.join(base, 'B.json')
            c = os.path.join(base, 'C.json')
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = session.run(stdin=io.StringIO(
                '7629\ndismiss\n'
                'save %s\n'
                'travel L10_2\nspeaker 158 283\n7742\n7744\ndismiss\n'
                'save %s\nquit\n' % (a, b)), stdout=out)
            self.assertEqual(code, 0)
            for path in (a, b):
                self.assertIn('Saved %d bytes to %s' % (os.path.getsize(path), path),
                              out.getvalue())
            self.assertEqual(session.hero_owner.current_owner.items[0].amount, 995)
            self.assertEqual(session.script_owners,
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0}})
            with open(a, 'rb') as stream:
                a_bytes = stream.read()
            with open(b, 'rb') as stream:
                b_bytes = stream.read()

            loader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = loader.run(stdin=io.StringIO(
                'dismiss\nload %s\nsave %s\nsave\nquit\n' % (a, c)),
                stdout=out)
            self.assertEqual(code, 0)
            self.assertEqual(loader.hero_owner.current_owner.items[0].amount, 1000)
            self.assertEqual(loader.checkpoint_path, c)
            with open(c, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)
            with open(a, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)
            with open(b, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)

            reader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = reader.run(stdin=io.StringIO(
                'dismiss\nload %s\nquit\n' % b), stdout=out)
            self.assertEqual(code, 0)
            self.assertEqual(reader.level, 'l10_2')
            self.assertEqual(reader.hero_owner.current_owner.items[0].amount, 995)
            self.assertEqual(reader.script_owners,
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0}})
            with open(a, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)
            with open(b, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)

    def test_c354_nonwalking_paid_journey_save_load_and_resume(self):
        """C354: ordinary paid Save/Load is schema5, with live restore and a child."""
        import hashlib
        import subprocess

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            unpaid = os.path.join(base, 'unpaid.json')
            paid = os.path.join(base, 'paid.json')
            copy = os.path.join(base, 'paid-copy.json')
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = session.run(stdin=io.StringIO(
                '7629\ndismiss\nsave %s\n'
                'travel L10_2\nspeaker 158 283\n7742\n7744\ndismiss\n'
                'save %s\n'
                'load %s\ninspect\nload %s\ninspect\n'
                'open\nload %s\ninspect\ndismiss\nload %s\n'
                'open\nchoose 2\ninspect\nsave %s\nquit\n'
                % (unpaid, paid, unpaid, paid, unpaid, paid, copy)),
                stdout=out)
            self.assertEqual(code, 0)
            text = out.getvalue()
            self.assertIn('Refused: cannot load while a page is open', text)
            self.assertIn('Page 7741 (L10.P543_Anarchists_Agent)', text)
            self.assertIn('Choice 2 -> reply 7289.', text)
            for path in (unpaid, paid, copy):
                self.assertIn('Saved %d bytes to %s' % (os.path.getsize(path), path), text)
            with open(unpaid, 'rb') as stream:
                unpaid_bytes = stream.read()
            with open(paid, 'rb') as stream:
                paid_bytes = stream.read()
            with open(copy, 'rb') as stream:
                self.assertEqual(stream.read(), paid_bytes)
            self.assertEqual(session.checkpoint_path, copy)
            self.assertEqual(session.hero_owner.current_owner.items[0].amount, 995)
            self.assertEqual(session.script_owners,
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0}})

            document = json.loads(paid_bytes.decode('utf-8'))
            self.assertEqual(document['schema'], 5)
            self.assertEqual(
                document['profile'],
                'calculated-placed-hero-journey-closed-progress-v1')
            self.assertEqual(document['identity']['level'], 'l10_2')
            self.assertEqual(document['identity']['entry_point']['name'],
                             'L10_2_e_L10_1')
            self.assertEqual(
                sorted((row['item_reference'], row['amount'])
                       for row in document['owner']['items']),
                [(532, 1), (812, 995)])
            self.assertEqual(document['script_owners'],
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})

            # Both actual load commands restored the live states before open.
            snapshots = []
            for line in text.splitlines():
                start = line.find('{"identity"')
                if start < 0:
                    continue
                try:
                    snapshots.append(json.loads(line[start:]))
                except ValueError:
                    pass
            unpaid_live = [row for row in snapshots
                           if row.get('identity', {}).get('level') == 'l10_1'
                           and row.get('resumed')]
            paid_live = [row for row in snapshots
                         if row.get('identity', {}).get('level') == 'l10_2'
                         and row.get('resumed')]
            self.assertTrue(unpaid_live)
            self.assertEqual(unpaid_live[0]['current_owner']['items'][0]['amount'],
                             1000)
            self.assertEqual(unpaid_live[0]['script_owners'], {})
            self.assertTrue(paid_live)
            self.assertEqual(paid_live[0]['current_owner']['items'][0]['amount'],
                             995)
            self.assertEqual(paid_live[0]['script_owners'],
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
            self.assertEqual(paid_live[0]['committed_overrides'], {})
            refusal_live = [row for row in snapshots
                            if row.get('page') == 7741]
            self.assertTrue(refusal_live)
            self.assertEqual(refusal_live[0]['identity']['level'], 'l10_2')
            self.assertEqual(
                refusal_live[0]['current_owner']['items'][0]['amount'], 995)
            self.assertEqual(refusal_live[0]['script_owners'],
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})

            # A distinct OS process consumes the exact paid bytes and uses the
            # resumed offer without reapplying the payment.
            child = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', paid],
                cwd=ROOT, input='inspect\nchoose 2\ninspect\nquit\n',
                capture_output=True, text=True, timeout=300)
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertIn('Page 7741 (L10.P543_Anarchists_Agent)',
                          child.stdout)
            self.assertIn('Choice 2 -> reply 7289.', child.stdout)
            self.assertNotIn('Refused:', child.stdout)
            child_snapshots = []
            for line in child.stdout.splitlines():
                start = line.find('{"identity"')
                if start < 0:
                    continue
                try:
                    child_snapshots.append(json.loads(line[start:]))
                except ValueError:
                    pass
            self.assertTrue(child_snapshots)
            self.assertEqual(
                child_snapshots[-1]['current_owner']['items'][0]['amount'], 995)
            self.assertEqual(child_snapshots[-1]['script_owners'],
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
            with open(unpaid, 'rb') as stream:
                self.assertEqual(stream.read(), unpaid_bytes)
            with open(paid, 'rb') as stream:
                self.assertEqual(stream.read(), paid_bytes)

    def test_c356_paid_route_reaches_d551_and_plays_the_debt(self):
        """C356: paid l10_2 travels the exact SEF edge and plays P551."""
        import hashlib
        import subprocess

        paid_path = _c354_paid_fixture()
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            'b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9')
        commands = (
            'choose 2\n'
            'exits\n'
            'travel l10_1_4 tg_exit_L10_1_4.scr\n'
            'speakers\n'
            'speaker L10.P551_Debted_Woman\n'
            '8004\n8008\n9732\n9734\n'
            'inspect\nopen\ninspect\n8036\ninspect\n'
            'quest-requests\nquit\n')
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input=commands, capture_output=True, text=True,
            timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        for line in (
                'Page 7741 (L10.P543_Anarchists_Agent)',
                'Travelled to l10_1_4 entry=L10_1_4_e_L10_2 x=52 y=60 '
                'direction=0 script=tg_exit_L10_1_4.scr',
                'Speakers in l10_1_4',
                'x=29 y=40 person=L10.P551_Debted_Woman',
                'member=scripts\\dialogs\\l10_1\\'
                'l10.p551_debted_woman.d551.age.cs',
                'Page 16931 (L10.P551_Debted_Woman)',
                'Page 3255 (L10.P551_Debted_Woman)',
                'Page 9731 (L10.P551_Debted_Woman)',
                'Page 9733 (L10.P551_Debted_Woman)',
                'committed L11_Turbern_Capital_n3_GetMoney=1',
                'Page 5175 (L10.P551_Debted_Woman)',
                'Replies: 8036',
                'name=RS_QuestEnable reference=L10_money '
                'stage_reference=hvarung',
                'name=RS_StageEnable reference=L10_money '
                'stage_reference=L10_money_1'):
            self.assertIn(line, output)
        self.assertNotIn('Refused:', output)

        inspected = []
        for line in output.splitlines():
            marker = '{"identity"'
            if marker in line:
                inspected.append(json.loads(line[line.index(marker):]))
        self.assertEqual(len(inspected), 3)
        closed, reopened, after = inspected
        for state in inspected:
            self.assertEqual(state['identity']['level'], 'l10_1_4')
            self.assertEqual(state['identity']['target'], [29, 40])
            self.assertEqual(state['identity']['entry_point']['name'],
                             'L10_1_4_e_L10_2')
            self.assertEqual(state['committed_overrides'],
                             {'L11_Turbern_Capital_n3_GetMoney': 1.0})
            self.assertEqual(
                sorted((item['item_reference'], item['amount'])
                       for item in state['current_owner']['items']),
                [(532, 1), (812, 995)])
            self.assertEqual(state['script_owners'], {
                'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
            self.assertEqual(state['quest_requests'], [
                {'command_id': 0x07000002, 'reference': 'L10_money',
                 'stage_reference': 'hvarung'},
                {'command_id': 0x07000001, 'reference': 'L10_money',
                 'stage_reference': 'L10_money_1'}])
        self.assertIsNone(closed['page'])
        self.assertEqual(reopened['page'], 5175)
        self.assertEqual(reopened['replies'], [8036])
        self.assertIsNone(after['page'])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

    def test_c357_debtor_response_differs_after_earned_d551_assignment(self):
        """C357: earned D551 assignment opens the debtor's distinct response."""
        import hashlib

        paid_path = _c354_paid_fixture()
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            'b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9')

        def reach(debt):
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            session.resume(paid_path)
            session.open()
            session.select_ordinal(2)
            session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
            session.select_speaker_by_id('L10.P551_Debted_Woman')
            if debt:
                for key in (8004, 8008, 9732, 9734):
                    session.choose(key)
                self.assertEqual(session.committed,
                                 {'L11_Turbern_Capital_n3_GetMoney': 1.0})
                session.open()
                session.choose(8036)
            else:
                session.choose(8006)
                self.assertEqual(session.committed, {'L11_Woman_povtor': 2.0})
            session.travel_to('l10_2', 'tg_exit_L10_2.scr')
            session.select_speaker_by_id('L10.P552_Debtor')
            return session

        control = reach(False)
        self.assertEqual(control.view['phrase_key'], 1620)
        self.assertEqual(list(control.view['reply_keys']), [3285])
        self.assertEqual(
            sorted((item.item_reference, item.amount)
                   for item in control.hero_owner.current_owner.items),
            [(532, 1), (812, 995)])
        self.assertEqual(control.quest_requests, [])

        earned = reach(True)
        self.assertEqual(earned.entry_point['name'], 'L10_2_e_L10_1_4')
        self.assertEqual(earned.view['phrase_key'], 8057)
        self.assertEqual(list(earned.view['reply_keys']), [8058, 8060])
        earn_requests = [
            {'command_id': 0x07000002, 'reference': 'L10_money',
             'stage_reference': 'hvarung'},
            {'command_id': 0x07000001, 'reference': 'L10_money',
             'stage_reference': 'L10_money_1'}]
        self.assertEqual(earned.quest_requests, earn_requests)
        for key in (8058, 8062, 8065):
            earned.choose(key)
        self.assertEqual(earned.view['phrase_key'], 8067)
        result = earned.choose(8068)
        self.assertEqual(result['phrase_key'], 16933)
        self.assertEqual(list(result['reply_keys']), [2129])
        self.assertEqual(
            sorted((item.item_reference, item.amount)
                   for item in earned.hero_owner.current_owner.items),
            [(532, 1), (812, 1495)])
        self.assertEqual(earned.committed,
                         {'L11_Turbern_Capital_n3_GetMoney': 1.0})
        self.assertEqual(earned.quest_requests, earn_requests)
        closed = earned.choose(2129)
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertEqual(earned.committed, {
            'L11_Turbern_Capital_n3_GetMoney': 1.0,
            'L11_Kredit_man_povtor': 3.0})
        self.assertEqual(earned.quest_requests, earn_requests)
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

    def test_c359_repaid_debt_checkpoint_restores_held_and_fresh(self):
        """C359: the closed repaid P552 visit has one strict saved state."""
        import hashlib
        import subprocess
        import tempfile

        paid_path = _c354_paid_fixture()
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()

        def route(session, repay):
            session.resume(paid_path)
            session.open()
            session.select_ordinal(2)
            session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
            session.select_speaker_by_id('L10.P551_Debted_Woman')
            for key in (8004, 8008, 9732, 9734):
                session.choose(key)
            session.open()
            session.choose(8036)
            session.travel_to('l10_2', 'tg_exit_L10_2.scr')
            session.select_speaker_by_id('L10.P552_Debtor')
            if repay:
                for key in (8058, 8062, 8065, 8068, 2129):
                    session.choose(key)
            else:
                session.choose(8060)
            return session

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            saved = os.path.join(base, 'repaid.json')
            writer = route(
                PlacedTerminalSession(level='l10_1', target=(210, 125)), True)
            self.assertEqual(writer._checkpoint_profile(), 'debt_repaid')
            written = writer.save(saved)
            self.assertEqual(written['profile'], 'debt_repaid')
            with open(saved, 'rb') as stream:
                saved_bytes = stream.read()
            document = json.loads(saved_bytes)
            self.assertEqual(document['schema'], 24)
            self.assertEqual(document['profile'],
                             'calculated-placed-debt-repaid-closed-progress-v1')
            self.assertEqual(document['identity']['level'], 'l10_2')
            self.assertEqual(document['identity']['target'], [247, 129])
            self.assertEqual(document['identity']['entry_point']['name'],
                             'L10_2_e_L10_1_4')
            self.assertEqual(document['committed'], {
                'L11_Turbern_Capital_n3_GetMoney': 1.0,
                'L11_Kredit_man_povtor': 3.0})
            self.assertEqual(document['requests'], list(
                placed_checkpoint.P551_REQUESTS))

            page = writer.open()
            self.assertEqual(page['phrase_key'], 16934)
            with self.assertRaises(PlacedSessionRefused):
                writer.save(saved)
            with open(saved, 'rb') as stream:
                self.assertEqual(stream.read(), saved_bytes)
            writer.dismiss()

            bad = json.loads(saved_bytes)
            bad['requests'][1]['stage_reference'] = 'L10_money_2'
            bad_path = os.path.join(base, 'bad-requests.json')
            with open(bad_path, 'w', encoding='utf-8') as stream:
                json.dump(bad, stream, sort_keys=True)
            reader = route(
                PlacedTerminalSession(level='l10_1', target=(210, 125)), False)
            before = _transition_snapshot(reader)
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                reader.resume(bad_path)
            self.assertEqual(_transition_snapshot(reader), before)
            self.assertEqual(reader.checkpoint_path, before['checkpoint_path'])

            extra = json.loads(saved_bytes)
            extra['script_owners']['L10.P999_Synthetic'] = {
                'MON_1_0_1': 5}
            extra_path = os.path.join(base, 'extra-owner.json')
            with open(extra_path, 'w', encoding='utf-8') as stream:
                json.dump(extra, stream, sort_keys=True)
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                reader.resume(extra_path)
            self.assertEqual(_transition_snapshot(reader), before)

            wrong_entry = json.loads(saved_bytes)
            wrong_entry['identity']['entry_point']['name'] = 'L10_2_e_L10_1'
            entry_path = os.path.join(base, 'wrong-entry.json')
            with open(entry_path, 'w', encoding='utf-8') as stream:
                json.dump(wrong_entry, stream, sort_keys=True)
            with self.assertRaises(placed_checkpoint.PlacedCheckpointError):
                reader.resume(entry_path)
            self.assertEqual(_transition_snapshot(reader), before)

            walker = route(
                PlacedTerminalSession(level='l10_1', target=(210, 125)), True)
            walker.walk_mode = True
            self.assertNotEqual(walker._checkpoint_profile(), 'debt_repaid')

            non_journey = PlacedTerminalSession(level='l10_1', target=(210, 125))
            non_journey.allow_journey = False
            with self.assertRaises(PlacedSessionRefused):
                non_journey.resume(saved)

            restored = reader.resume(saved)
            self.assertEqual(restored, document['committed'])
            self.assertEqual(reader.level, 'l10_2')
            self.assertEqual(reader.target, (247, 129))
            self.assertEqual(reader.entry_point['name'], 'L10_2_e_L10_1_4')
            self.assertEqual(reader.committed, document['committed'])
            self.assertEqual(reader.quest_requests,
                             list(placed_checkpoint.P551_REQUESTS))
            self.assertEqual(
                sorted((item.item_reference, item.amount)
                       for item in reader.hero_owner.current_owner.items),
                [(532, 1), (812, 1495)])
            self.assertEqual(reader.script_owners, {
                'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
            follow = reader.open()
            self.assertEqual(follow['phrase_key'], 16934)
            self.assertEqual(list(follow['reply_keys']), [16935])
            closed = reader.choose(16935)
            self.assertEqual(closed['kind'], 'closed_without_page')
            self.assertEqual(
                sorted((item.item_reference, item.amount)
                       for item in reader.hero_owner.current_owner.items),
                [(532, 1), (812, 1495)])
            self.assertEqual(reader.quest_requests,
                             list(placed_checkpoint.P551_REQUESTS))

            child = subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal',
                 '--resume-checkpoint', saved],
                cwd=ROOT, input='inspect\n16935\ninspect\nquit\n',
                capture_output=True, text=True, timeout=300)
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertIn('Page 16934 (L10.P552_Debtor)', child.stdout)
            self.assertEqual(child.stdout.count(
                'Closed without a page (closed_without_page);'), 1)
            snapshots = []
            for line in child.stdout.splitlines():
                marker = '{"identity"'
                if marker in line:
                    snapshots.append(json.loads(line[line.index(marker):]))
            self.assertEqual(len(snapshots), 2)
            for state in snapshots:
                self.assertEqual(state['identity']['level'], 'l10_2')
                self.assertEqual(state['identity']['target'], [247, 129])
                self.assertEqual(state['identity']['entry_point']['name'],
                                 'L10_2_e_L10_1_4')
                self.assertEqual(state['committed_overrides'],
                                 document['committed'])
                self.assertEqual(state['quest_requests'],
                                 list(placed_checkpoint.P551_REQUESTS))
                self.assertEqual(
                    sorted((item['item_reference'], item['amount'])
                           for item in state['current_owner']['items']),
                    [(532, 1), (812, 1495)])
                self.assertEqual(state['script_owners'], {
                    'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
            with open(saved, 'rb') as stream:
                self.assertEqual(stream.read(), saved_bytes)
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

    def test_c360_journey_panel_consumes_repaid_schema24(self):
        """C360: the production Journey panel uses the closed repayment state."""
        import subprocess
        import tempfile

        paid_path = _c354_paid_fixture()

        def route(session):
            session.resume(paid_path)
            session.open()
            session.select_ordinal(2)
            session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
            session.select_speaker_by_id('L10.P551_Debted_Woman')
            for key in (8004, 8008, 9732, 9734):
                session.choose(key)
            session.open()
            session.choose(8036)
            session.travel_to('l10_2', 'tg_exit_L10_2.scr')
            session.select_speaker_by_id('L10.P552_Debtor')
            for key in (8058, 8062, 8065, 8068, 2129):
                session.choose(key)
            return session

        # The child owns Tk: importing it in the parent would make every
        # later terminal test refuse to construct a session.
        child_code = r'''
import os
import sys
import tkinter
from unittest import mock

repo, saved = sys.argv[1], sys.argv[2]
sys.path[:0] = [repo, os.path.join(repo, 'replay')]
import input_play
import placed_terminal

created = []
real_session = placed_terminal.PlacedTerminalSession

def capture(*args, **kwargs):
    session = real_session(*args, **kwargs)
    created.append(session)
    return session

def find_text(widget, text):
    for child in widget.winfo_children():
        try:
            if text in child.cget('text'):
                return child
        except Exception:
            pass
        found = find_text(child, text)
        if found is not None:
            return found
    return None

def fake_mainloop(root, *args, **kwargs):
    root.update()
    launcher = find_text(root, 'Open earned repaid P552 journey')
    assert launcher is not None
    launcher.invoke()
    root.update()
    panels = [w for w in root.winfo_children()
              if isinstance(w, tkinter.Toplevel)]
    assert len(panels) == 1
    panel = panels[0]
    import io
    import json
    def snapshot():
        buf = io.StringIO()
        created[0].print_inspect(buf)
        return json.loads(buf.getvalue())
    for label in ('Restart', 'Step up', 'Local map',
                  'Go to selected actor', 'Approach selected exit'):
        button = find_text(panel, label)
        assert button is not None, label
        before = snapshot()
        button.invoke()
        panel.update()
        assert 'nonwalking' in panel.journey_status.cget('text'), label
        assert snapshot() == before, label
    find_text(panel, 'Open / nearest speaker').invoke()
    panel.update()
    session = created[0]
    assert session.view['phrase_key'] == 16934
    assert list(session.view['selectable_keys']) == [16935]
    assert not getattr(session, 'walk_mode', False)
    assert not hasattr(session, 'walker')
    reply = find_text(panel, '1.')
    assert reply is not None
    reply.invoke()
    panel.update()
    assert session.view is None
    assert session.last_reply == 16935
    assert session._checkpoint_profile() == 'debt_repaid'
    entries = []
    def collect_entries(widget):
        for child in widget.winfo_children():
            if child.winfo_class() == 'Entry':
                entries.append(child)
            collect_entries(child)
    collect_entries(panel)
    assert entries
    entries[0].delete(0, 'end')
    entries[0].insert(0, sys.argv[3])
    panel.update()
    find_text(panel, 'Save journey').invoke()
    panel.update()
    assert 'Journey saved' in panel.journey_status.cget('text')
    with open(sys.argv[3], 'r', encoding='utf-8') as fh:
        written = json.load(fh)
    assert written['schema'] == 24
    assert written['profile'] == (
        'calculated-placed-debt-repaid-closed-progress-v1')
    panel.destroy()
    root.destroy()

with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                       side_effect=fake_mainloop):
    with mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                           side_effect=capture):
        input_play.main(['--play', 'l10_2', '--resume-checkpoint', saved])
print('C360_PANEL_OK')
'''
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            saved = os.path.join(base, 'repaid.json')
            target = os.path.join(base, 'panel-saved.json')
            writer = route(PlacedTerminalSession(level='l10_1',
                                                 target=(210, 125)))
            self.assertEqual(writer.save(saved)['profile'], 'debt_repaid')
            with open(saved, 'rb') as stream:
                saved_bytes = stream.read()
            outside = os.path.join(tempfile.gettempdir(), 'c360-outside.json')
            with self.assertRaises(ValueError):
                PlacedTerminalSession(level='l10_1', target=(210, 125)).resume(
                    outside, payload=saved_bytes)
            child = subprocess.run(
                [sys.executable, '-c', child_code, ROOT, saved, target],
                cwd=ROOT, capture_output=True, text=True, timeout=300)
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertIn('C360_PANEL_OK', child.stdout)

    def test_c361_production_panel_earns_and_saves_repayment(self):
        """C361: the produced Journey route writes the earned schema24 bytes."""
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            saved = os.path.join(base, 'debt-earned.json')
            result_path = os.path.join(base, 'debt-result.json')
            child = subprocess.run(
                [sys.executable, os.path.join('tests', 'c361_debt_panel_child.py'),
                 ROOT, saved, result_path],
                cwd=ROOT, capture_output=True, text=True, timeout=300)
            self.assertEqual(child.returncode, 0, child.stderr)
            with open(result_path, 'r', encoding='utf-8') as stream:
                result = json.load(stream)
            self.assertEqual(result['stages'], [
                'commander-grant', 'paid-debit', 'open-page-refusal',
                'sef-assignment', 'repayment-closed', 'visible-save'])
            # Bytes drifted with the bare-key dialogue fallback
            # (017daa816) changing page dependency digests; stages
            # above are unchanged. Re-measured 2026-12-13.
            self.assertEqual(result['sha256'],
                             '23faf8e098096218d1395f7d745017caca2be221'
                             'b6b3ef72085c893396058361')

    def test_c365_schema24_round_trip_keeps_repayment_state(self):
        """C365: a restored schema24 session completes the nonwalking round trip."""
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            saved, result_path = _c361_earned_fixture(base)
            with open(saved, 'rb') as stream:
                self.assertEqual(
                    __import__('hashlib').sha256(stream.read()).hexdigest(),
                    '23faf8e098096218d1395f7d745017caca2be221'
                    'b6b3ef72085c893396058361')

            session = PlacedTerminalSession(
                level='l10_1', target=(210, 125), allow_tk=True)
            session.resume(saved)

            def state():
                buf = io.StringIO()
                session.print_inspect(buf)
                rows = json.loads(buf.getvalue())
                return {key: rows.get(key) for key in (
                    'current_owner', 'committed_overrides',
                    'quest_requests', 'script_owners')}

            before = state()
            session.select_speaker_by_id('L10.P552_Debtor')
            self.assertEqual(session.view['phrase_key'], 16934)
            with self.assertRaises(PlacedSessionRefused):
                session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
            session.choose(16935)
            self.assertIsNone(session.view)
            session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
            self.assertEqual((session.level, session.target), ('l10_1_4', (52, 60)))
            session.select_speaker_by_id('L10.P551_Debted_Woman')
            self.assertEqual(session.view['phrase_key'], 5175)
            session.choose(8036)
            session.travel_to('l10_2', 'tg_exit_L10_2.scr')
            session.select_speaker_by_id('L10.P552_Debtor')
            self.assertEqual(session.view['phrase_key'], 16934)
            session.choose(16935)
            session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
            session.select_speaker_by_id('L10.P551_Debted_Woman')
            self.assertEqual(session.view['phrase_key'], 5175)
            self.assertFalse(getattr(session, 'walk_mode', False))
            self.assertEqual(session._checkpoint_profile(), 'journey')
            self.assertEqual(state(), before)

    def test_c365_graphical_panel_round_trip_without_second_grant(self):
        """C365: the production panel drives the exact restored round trip."""
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            saved, _earned = _c361_earned_fixture(base)

            result_path = os.path.join(base, 'panel-result.json')
            panel = subprocess.run(
                [sys.executable,
                 os.path.join('tests', 'c365_panel_roundtrip_child.py'),
                 ROOT, saved, result_path],
                cwd=ROOT, capture_output=True, text=True, timeout=300)
            self.assertEqual(panel.returncode, 0, panel.stderr)
            self.assertIn('C365_PANEL_ROUNDTRIP_OK', panel.stdout)
            with open(result_path, 'r', encoding='utf-8') as stream:
                result = json.load(stream)
            self.assertEqual(result['stages'], [
                'restored-ketil', 'open-refusal', 'fault-refusal',
                'sef-out', 'grimhild-close', 'ketil-return', 'reopen'])
            self.assertEqual(result['owner']['items'][0]['amount'], 1495)

    def test_c365_held_load_enables_round_trip_and_post_adoption_retry(self):
        """C365 r2: a held Load publishes usable nonwalking controls."""
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            saved, _earned = _c361_earned_fixture(base)

            result_path = os.path.join(base, 'held-result.json')
            panel = subprocess.run(
                [sys.executable,
                 os.path.join('tests', 'c365_panel_roundtrip_child.py'),
                 ROOT, saved, result_path, 'held'],
                cwd=ROOT, capture_output=True, text=True, timeout=300)
            self.assertEqual(panel.returncode, 0, panel.stderr)
            self.assertIn('C365_PANEL_ROUNDTRIP_OK', panel.stdout)
            with open(result_path, 'r', encoding='utf-8') as stream:
                result = json.load(stream)
            self.assertEqual(result['stages'][0], 'restored-ketil')
            self.assertEqual(result['owner']['items'][0]['amount'], 1495)




    def test_an_injected_owner_writer_failure_refuses_and_the_retry_succeeds(self):
        import tempfile
        import placed_checkpoint

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            a = os.path.join(base, 'A.json')
            d2 = os.path.join(base, 'D2.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.run(stdin=io.StringIO('7629\ndismiss\nsave %s\nquit\n' % a),
                       stdout=io.StringIO())
            with open(a, 'rb') as stream:
                a_bytes = stream.read()

            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            session.resume(a)
            original = placed_checkpoint.save_owner_checkpoint

            def failing(*args, **kwargs):
                raise OSError('injected checkpoint writer failure')

            placed_checkpoint.save_owner_checkpoint = failing
            state = {}
            watch = Watch(state) if 'Watch' in globals() else None

            class RefusalWatch(io.StringIO):
                def write(self, data):
                    if 'Refused:' in data and 'state unchanged' in data:
                        state['refused'] = True
                    return super().write(data)

            class RestoringStdin(io.StringIO):
                def __init__(self, script):
                    super().__init__(script)
                    self.restored = False

                def readline(self, *args):
                    if state.get('refused') and not self.restored:
                        state['refusal_state'] = _transition_snapshot(session)
                        state['d2_absent'] = not os.path.exists(d2)
                        placed_checkpoint.save_owner_checkpoint = original
                        self.restored = placed_checkpoint.save_owner_checkpoint is original
                    line = super().readline(*args)
                    if line.startswith('save ') and 'pre_save' not in state:
                        state['pre_save'] = _transition_snapshot(session)
                    return line

            out = RefusalWatch()
            stdin = RestoringStdin('dismiss\nsave %s\nsave %s\nquit\n' % (d2, d2))
            try:
                code = session.run(stdin=stdin, stdout=out)
            finally:
                placed_checkpoint.save_owner_checkpoint = original
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue().count('Refused:'), 1)
            self.assertTrue(stdin.restored)
            self.assertTrue(state['d2_absent'])
            self.assertEqual(state['refusal_state'], state['pre_save'])
            with open(d2, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)
            self.assertEqual(session.checkpoint_path, d2)

    def test_refusals_keep_the_live_state_and_existing_files_identical(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            a = os.path.join(base, 'A.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.run(stdin=io.StringIO('7629\ndismiss\nsave %s\nquit\n' % a),
                       stdout=io.StringIO())
            with open(a, 'rb') as stream:
                a_bytes = stream.read()

            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            session.resume(a)
            session.open()
            before = _transition_snapshot(session)
            active = os.path.join(base, 'active.json')
            with self.assertRaises(PlacedSessionRefused):
                session.save(active)
            self.assertEqual(_transition_snapshot(session), before)
            self.assertFalse(os.path.exists(active))
            with open(a, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)

            session.dismiss()
            corrupt = os.path.join(base, 'corrupt.json')
            with open(corrupt, 'wb') as stream:
                stream.write(b'{bad')
            closed = _transition_snapshot(session)
            with self.assertRaises(Exception):
                session.resume(corrupt)
            self.assertEqual(_transition_snapshot(session), closed)
            with open(a, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)

            outside = os.path.join(ROOT, '..', 'escape.json')
            with self.assertRaises((PlacedSessionRefused, ValueError)):
                session.save(outside)
            self.assertEqual(_transition_snapshot(session), closed)
            self.assertFalse(os.path.exists(os.path.abspath(outside)))

    def test_one_writer_loads_both_earned_branches_and_save_as_matches(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            a = os.path.join(base, 'A.json')
            b = os.path.join(base, 'B.json')
            d3 = os.path.join(base, 'D3.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.run(stdin=io.StringIO(
                '7629\ndismiss\nsave %s\ntravel L10_2\nspeaker 158 283\n'
                '7742\n7744\ndismiss\nsave %s\nquit\n' % (a, b)),
                stdout=io.StringIO())
            with open(a, 'rb') as stream:
                a_bytes = stream.read()
            with open(b, 'rb') as stream:
                b_bytes = stream.read()

            loader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = loader.run(stdin=io.StringIO(
                'dismiss\nload %s\nload %s\nsave %s\nquit\n' % (a, b, d3)),
                stdout=out)
            self.assertEqual(code, 0)
            self.assertEqual(loader.level, 'l10_2')
            self.assertEqual(loader.script_owners,
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0}})
            with open(d3, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)
            with open(a, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)
            with open(b, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)

            # C354: the unpaid owner document is loadable over the paid
            # journey; it restores l10_1 and clears the live P543 ledger.
            loader.resume(a)
            self.assertEqual(loader.level, 'l10_1')
            self.assertEqual(loader.hero_owner.current_owner.items[0].amount,
                             1000)
            self.assertEqual(loader.script_owners, {})
            self.assertEqual(loader.checkpoint_path, a)
            with open(a, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)
            with open(b, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)

    def test_load_b_adopts_its_path_and_save_as_preserves_the_branch(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            a = os.path.join(base, 'A.json')
            b = os.path.join(base, 'B.json')
            e = os.path.join(base, 'E.json')
            writer = PlacedTerminalSession(level='l10_1', target=(210, 125))
            writer.run(stdin=io.StringIO(
                '7629\ndismiss\nsave %s\ntravel L10_2\nspeaker 158 283\n'
                '7742\n7744\ndismiss\nsave %s\nquit\n' % (a, b)),
                stdout=io.StringIO())
            with open(a, 'rb') as stream:
                a_bytes = stream.read()
            with open(b, 'rb') as stream:
                b_bytes = stream.read()

            loader = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = loader.run(stdin=io.StringIO(
                'dismiss\nload %s\nsave %s\nsave\nquit\n' % (b, e)), stdout=out)
            self.assertEqual(code, 0)
            self.assertEqual(loader.checkpoint_path, e)
            with open(e, 'rb') as stream:
                e_bytes = stream.read()
            self.assertEqual(e_bytes, b_bytes)
            self.assertEqual(loader.level, 'l10_2')
            self.assertEqual(loader.script_owners,
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0}})
            with open(a, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)
            with open(b, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)

    def test_one_writer_whole_matrix_saves_loads_and_save_as(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            a = os.path.join(base, 'A3.json')
            b = os.path.join(base, 'B3.json')
            e = os.path.join(base, 'E3.json')
            session = PlacedTerminalSession(level='l10_1', target=(210, 125))
            out = io.StringIO()
            code = session.run(stdin=io.StringIO(
                '7629\ndismiss\nsave %s\nload %s\n'
                'travel L10_2\nspeaker 158 283\n7742\n7744\ndismiss\n'
                'save %s\nload %s\nsave %s\nquit\n'
                % (a, a, b, b, e)), stdout=out)
            text = out.getvalue()
            self.assertEqual(code, 0)
            self.assertEqual(text.count('Refused'), 0)
            for path in (a, b, e):
                self.assertIn('Saved %d bytes to %s' % (os.path.getsize(path), path), text)
            with open(b, 'rb') as stream:
                b_bytes = stream.read()
            with open(e, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)
            self.assertEqual(session.checkpoint_path, e)
            self.assertEqual(session.level, 'l10_2')
            self.assertEqual(session.script_owners,
                             {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0}})

    def test_choose_ordinal_maps_the_displayed_choice_and_updates_immediately(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO('choose 2\ninventory\nquit\n'),
                           stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn('Choices: choose 1=7628, choose 2=7629, choose 3=7630', text)
        self.assertIn('Choice 2 -> reply 7629', text)
        self.assertIn('Page 8390', text)
        self.assertIn('amount=1000', text)
        self.assertEqual(session.hero_owner.current_owner.items[0].amount, 1000)

        bare = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        bare.run(stdin=io.StringIO('7629\nquit\n'), stdout=out)
        self.assertIn('Page 8390', out.getvalue())

    def test_choose_ordinal_reports_the_same_close_and_preview_as_raw_key(self):
        ordinal = PlacedTerminalSession(level='l2_1', target=(233, 155))
        code, text = _run(ordinal, 'choose 1\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Choice 1 -> reply 4293', text)
        self.assertIn('Closed the conversation', text)
        self.assertIn('Trade request from', text)
        self.assertIn('page 1/', text)
        self.assertIsNotNone(ordinal.trade_preview)

        raw = PlacedTerminalSession(level='l2_1', target=(233, 155))
        code, bare = _run(raw, '4293\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Closed the conversation', bare)
        self.assertIn('Trade request from', bare)
        self.assertEqual(raw.committed, ordinal.committed)

        nontrade = PlacedTerminalSession(level='l2_1', target=(233, 155))
        _code, close_text = _run(nontrade, 'choose 2\nquit\n')
        self.assertIn('Choice 2 -> reply 2661', close_text)
        self.assertIn('Closed without a page (closed_without_page)', close_text)
        self.assertIsNone(nontrade.view)
        self.assertIsNone(nontrade.trade_preview)

    def test_choose_source_failure_refuses_inside_the_held_loop(self):
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        original = session.select_ordinal
        calls = []

        def fail_once(token):
            if not calls:
                calls.append(token)
                raise OSError('simulated ordinal source read')
            return original(token)

        with patch.object(session, 'select_ordinal', side_effect=fail_once):
            code, text = _run(session, 'choose 1\nchoose 2\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Refused: simulated ordinal source read; state unchanged.', text)
        self.assertIn('Choice 2 -> reply 2661', text)
        self.assertIn('Closed without a page (closed_without_page)', text)
        self.assertIsNone(session.view)

    def test_choose_ordinal_refusals_leave_state_unchanged(self):
        control = PlacedTerminalSession(level='l10_1', target=(210, 125))
        control.run(stdin=io.StringIO('choose 2\n'), stdout=io.StringIO())
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO(
            'choose 2\nchoose 0\nchoose -1\nchoose 99\nchoose x\nchoose\n'),
            stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        for phrase in ('needs a positive integer', 'is outside the current page',
                       'use choose <n>'):
            self.assertIn(phrase, text)
        self.assertEqual(_transition_snapshot(session), _transition_snapshot(control))

        closed_control = PlacedTerminalSession(level='l10_1', target=(210, 125))
        closed_control.run(stdin=io.StringIO('dismiss\n'), stdout=io.StringIO())
        closed = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        closed.run(stdin=io.StringIO('dismiss\nchoose 1\n'), stdout=out)
        self.assertIn('no page is open', out.getvalue())
        self.assertEqual(_transition_snapshot(closed), _transition_snapshot(closed_control))

    def test_choose_ordinal_is_reused_on_a_new_page_without_duplicate_effect(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO(
            'choose 2\ndismiss\ntravel L10_2\nspeaker 158 283\n'
            'choose 1\ninventory\nchoose 1\nquit\n'), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn('Choices: choose 1=7742, choose 2=7289', text)
        self.assertIn('Choices: choose 1=7744, choose 2=2114', text)
        self.assertIn('Page 7750', text)
        self.assertIn('Page 7748', text)
        money = [item.amount for item in session.hero_owner.current_owner.items
                 if item.item_reference == 812]
        self.assertEqual(money, [995])
        self.assertEqual(session.script_owners,
                         {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5.0}})

    def test_a_reached_publication_failure_preserves_state_and_the_retry_succeeds(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        real_publish = session.publish

        def failing(*args, **kwargs):
            raise RuntimeError('injected publication failure')

        session.publish = failing
        before = _transition_snapshot(session)
        with self.assertRaises(PlacedSessionRefused):
            session.choose(7629)
        self.assertEqual(_transition_snapshot(session), before)
        self.assertIs(session.publish, failing)
        session.publish = real_publish
        self.assertIs(session.publish, real_publish)
        page = session.choose(7629)
        self.assertEqual(page['phrase_key'], 8390)

    def test_select_ordinal_refuses_every_named_form_without_mutation(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        before = _transition_snapshot(session)
        for token in (0, -1, '0', '-2', 'x', '', None, True, 99):
            with self.assertRaises(PlacedSessionRefused) as caught:
                session.select_ordinal(token)
            self.assertIn('state', str(caught.exception) + 'state')
            self.assertEqual(_transition_snapshot(session), before)
        page = session.select_ordinal('2')
        self.assertEqual(page['phrase_key'], 8390)
        self.assertEqual(session.select_ordinal(2)['phrase_key'], 7648)
        closed = PlacedTerminalSession(level='l10_1', target=(210, 125))
        closed.open()
        closed.dismiss()
        with self.assertRaises(PlacedSessionRefused) as caught:
            closed.select_ordinal(1)
        self.assertIn('no page is open', str(caught.exception))

    def test_select_speaker_by_id_admits_a_unique_current_level_id(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.dismiss()
        page = session.select_speaker_by_id('L10.P540_Turbernian_Commander')
        self.assertEqual(page['phrase_key'], 7807)
        self.assertEqual(page['person_id'], 'L10.P540_Turbernian_Commander')
        self.assertEqual(session.target, (210, 125))

    def test_select_speaker_by_id_refuses_unknown_and_stale_ids(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.dismiss()
        before = _transition_snapshot(session)
        for token in ('L10.P543_Anarchists_Agent', 'L0.P000_None', '',
                      'l10.p540_turbernian_commander'):
            with self.assertRaises(PlacedSessionRefused):
                session.select_speaker_by_id(token)
            self.assertEqual(_transition_snapshot(session), before)

    def test_select_speaker_by_id_refuses_real_ambiguity_without_mutation(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.dismiss()
        session.travel_to('L10_2')
        before = _transition_snapshot(session)
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.select_speaker_by_id('L0.P728_bandit4')
        self.assertIn('ambiguous', str(caught.exception))
        self.assertEqual(_transition_snapshot(session), before)
        rows = {row['person_id']: 0 for row in session.speaker_rows()}
        for row in session.speaker_rows():
            rows[row['person_id']] += 1
        self.assertGreater(rows['L0.P728_bandit4'], 1)
        unique = session.select_speaker_by_id('L10.P543_Anarchists_Agent')
        self.assertEqual(unique['person_id'], 'L10.P543_Anarchists_Agent')

    def test_cli_speaker_id_and_coordinate_forms_stay_distinct(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO(
            'dismiss\nspeaker L10.P540_Turbernian_Commander\ndismiss\n'
            'speaker 210 125\ndismiss\nspeaker L0.P000_None\n'
            'speaker L0.P728_bandit4\nquit\n'), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertEqual(text.count('Page 7807'), 3)
        self.assertIn('no packaged speaker with person id L0.P000_None', text)
        self.assertIn('ambiguous', text)

    def test_speaker_source_failure_is_named_not_silent_absence(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(39, 18))
        original = placed_session.placed_person_entry

        def late_source(levels, scripts, level, position=None, display_name=None):
            if position is not None and tuple(position) == (39, 18):
                raise OSError('simulated late packaged person read')
            return original(levels, scripts, level, position=position,
                            display_name=display_name)

        with patch.object(placed_session, 'placed_person_entry',
                          side_effect=late_source):
            with self.assertRaises(OSError):
                session.speaker_rows()
            stream = io.StringIO()
            with self.assertRaises(OSError):
                session.print_speakers(stream)
            self.assertEqual(stream.getvalue(), '')
            before = _transition_snapshot(session)
            with self.assertRaises(PlacedSessionRefused) as caught:
                session.select_speaker_by_id('L2_2.P72_Alfey')
            self.assertIn('speaker source read failed', str(caught.exception))
            self.assertNotIn('no packaged speaker', str(caught.exception))
            self.assertEqual(_transition_snapshot(session), before)
            code, text = _run(session, 'speakers\nquit\n')
        self.assertEqual(code, 0)
        self.assertNotIn('Speakers in l2_2_1', text)
        self.assertIn('Refused: speaker source read failed', text)
        self.assertEqual(text.count('Refused:'), 1)

    def test_select_speaker_by_id_refuses_an_active_page(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        before = _transition_snapshot(session)
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.select_speaker_by_id('L10.P540_Turbernian_Commander')
        self.assertIn('while a page is open', str(caught.exception))
        self.assertEqual(_transition_snapshot(session), before)

    def test_cli_speaker_malformed_arity_refuses_without_selection(self):
        control = PlacedTerminalSession(level='l10_1', target=(210, 125))
        control.run(stdin=io.StringIO('dismiss\nquit\n'), stdout=io.StringIO())
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO('dismiss\nspeaker 1 2 3\n'
                                             'speaker 1 2 3 4\nspeaker\n'
                                             'speaker -1 2\nquit\n'),
                           stdout=out)
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().count(
            'use speaker <person-id> or speaker <x> <y>; state unchanged.'), 3)
        self.assertIn('unsigned 32-bit', out.getvalue())
        self.assertEqual(_transition_snapshot(session), _transition_snapshot(control))

    def test_select_speaker_tokens_covers_every_command_form(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        session.open()
        session.dismiss()
        before = _transition_snapshot(session)
        for tokens, phrase in ((('1', '2', '3'), 'use speaker <person-id>'),
                               (('x', 'y'), 'unsigned integers'),
                               (('-1', '2'), 'unsigned 32-bit')):
            with self.assertRaises(PlacedSessionRefused) as caught:
                session.select_speaker_tokens(tokens)
            self.assertIn(phrase, str(caught.exception))
            self.assertEqual(_transition_snapshot(session), before)
        self.assertEqual(session.select_speaker_tokens(
            ('L10.P540_Turbernian_Commander',))['phrase_key'], 7807)
        session.dismiss()
        self.assertEqual(session.select_speaker_tokens(('210', '125'))['phrase_key'], 7807)

    def test_party_readout_distinguishes_unavailable_empty_and_unset(self):
        unavailable = PlacedTerminalSession(level='l10_1', target=(210, 125))
        out = io.StringIO()
        unavailable.print_party(out)
        text = out.getvalue()
        self.assertIn('roster: unavailable', text)
        self.assertIn('companions: unavailable', text)
        self.assertNotIn('companions: 0', text)
        self.assertIn('last authored result: unset', text)

        admitted = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        out = io.StringIO()
        admitted.print_party(out)
        text = out.getvalue()
        self.assertIn('1. L2_1.P143_Zemfira', text)
        self.assertIn('companions: 1', text)
        self.assertIn('total including Hero: 2', text)
        self.assertIn('last authored result: unset', text)
        self.assertNotIn('last authored result: 0', text)

        admitted.party = HeroParty(())
        out = io.StringIO()
        admitted.print_party(out)
        text = out.getvalue()
        self.assertIn('members: (none)', text)
        self.assertIn('companions: 0', text)
        self.assertIn('total including Hero: 1', text)
        self.assertNotIn('unavailable', text)

        admitted.party_result = 3.0
        out = io.StringIO()
        admitted.print_party(out)
        self.assertIn('last authored result: 3.0', out.getvalue())

    def test_party_readout_is_read_only_and_refuses_arguments(self):
        control = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        control.run(stdin=io.StringIO('dismiss\nquit\n'), stdout=io.StringIO())
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO('party\nparty extra\ninspect\n'
                                             'dismiss\nparty\nquit\n'),
                           stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn('party takes no arguments', text)
        self.assertIn('companions: 1', text)
        self.assertGreaterEqual(text.count('last authored result: unset'), 2)
        self.assertEqual(_transition_snapshot(session), _transition_snapshot(control))
        self.assertEqual(session.party.members, ('L2_1.P143_Zemfira',))
        self.assertIsNone(session.party_result)
        self.assertIsNone(session.checkpoint_path)

    def test_cli_party_readout_matches_the_live_authority(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        out = io.StringIO()
        code = session.run(stdin=io.StringIO('party\ninspect\nquit\n'), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn('companions: 1', text)
        self.assertIn('total including Hero: 2', text)
        self.assertIn('"party": {"members": ["L2_1.P143_Zemfira"], "size": 2}', text)

    def test_authored_ally_orders_install_named_policy_state(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        session.choose(4462)
        state = session.policy_state
        self.assertEqual(state.policy_of('L2_1.P143_Zemfira'), 0)
        self.assertEqual(state.flag_of('L2_1.P143_Zemfira'), 1)
        readback = state.readback('L2_1.P143_Zemfira')
        self.assertEqual(readback['readback'], 'NO_POLICY')
        self.assertEqual(readback['decision'], 'FLEE')
        self.assertTrue(readback['decision_supported'])
        self.assertIsNone(session.party_result)
        readout = session.party_readout()
        self.assertEqual(readout['policies'][0]['policy_code'], 0)
        self.assertEqual(readout['policies'][0]['decision'], 'FLEE')
        session.choose(568)
        session.open()
        session.choose(4391)
        session.choose(4443)
        state = session.policy_state
        self.assertEqual(state.policy_of('L2_1.P143_Zemfira'), 1)
        self.assertEqual(state.flag_of('L2_1.P143_Zemfira'), 1)
        readback = state.readback('L2_1.P143_Zemfira')
        self.assertEqual(readback['readback'], 'POLICY_SET')
        self.assertEqual(readback['decision'], None)
        self.assertFalse(readback['decision_supported'])

    def test_ally_order_refusals_are_transactional(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        before = _transition_snapshot(session)
        for command in ({'command_id': 0x0400000A, 'person': 'L0.P000_None',
                         'policy': 'CMD_ALLY_ALL_TARGET'},
                        {'command_id': 0x0400000A,
                         'person': 'L2_1.P143_Zemfira',
                         'policy': 'CMD_ALLY_UNKNOWN'}):
            with self.assertRaises(PlacedSessionRefused):
                session._apply_policy({'ally_policy_commands': (command,)})
            self.assertEqual(_transition_snapshot(session), before)
        no_roster = PlacedTerminalSession(level='l10_1', target=(210, 125))
        with self.assertRaises(PlacedSessionRefused):
            no_roster._apply_policy({'ally_policy_commands': (
                {'command_id': 0x0400000A, 'person': 'L10.P540_Turbernian_Commander',
                 'policy': 'CMD_ALLY_ALL_TARGET'},)})

    def test_party_refuses_at_the_boundary_when_the_readout_fails(self):
        """A supported readout fault must refuse, not escape the command loop."""
        import placed_session

        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.dismiss()
        original = placed_session.PlacedSession.party_readout
        calls = []

        def faulty(self):
            calls.append(1)
            raise ValueError('injected readout fault')

        placed_session.PlacedSession.party_readout = faulty
        try:
            stream = io.StringIO()
            code = session.run(io.StringIO('party\nparty\nquit\n'), stream)
        finally:
            placed_session.PlacedSession.party_readout = original
        text = stream.getvalue()
        self.assertEqual(code, 0)
        self.assertEqual(len(calls), 2)
        self.assertEqual(text.count('Refused: party readout failed: injected '
                                    'readout fault; state unchanged.'), 2)
        self.assertIn('Session closed.', text)

    def test_stored_order_is_reported_when_membership_is_unavailable(self):
        """Traveling to a level without roster authority keeps the order visible."""
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        session.choose(4462)
        session.choose(568)
        if session.view is not None:
            session.dismiss()
        self.assertTrue(session.policy_state.has_orders())

        session.travel_to('L2_1')
        if session.view is not None:
            session.dismiss()
        readout = session.party_readout()
        self.assertEqual(readout['authority'], 'unavailable')
        self.assertEqual(readout['membership'], 'unavailable')
        self.assertEqual(readout['retained'],
                         [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                           'state_flag': 1, 'active': False}])

        stream = io.StringIO()
        session.print_party(stream)
        text = stream.getvalue()
        self.assertIn('retained orders (membership unavailable, inactive', text)
        self.assertIn('L2_1.P143_Zemfira: code=0 flag=1 active=no', text)
        self.assertNotIn('decision=', text)

    def test_retained_noncurrent_order_is_reported_as_inactive(self):
        """A stored order for a removed member is a noncurrent diagnostic."""
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        session.choose(4462)
        session.choose(568)
        self.assertEqual(session.party_readout().get('retained'), [])

        session.open()
        session.choose(6645)
        session.choose(900)
        readout = session.party_readout()
        self.assertEqual(readout['members'], [])
        self.assertEqual(readout['companions'], 0)
        self.assertEqual(readout['total'], 1)
        self.assertEqual(readout['retained'],
                         [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                           'state_flag': 1, 'active': False}])
        # The stored map is neither cleared nor migrated by the readout.
        self.assertEqual(session.policy_state.stored(),
                         {'policies': {'L2_1.P143_Zemfira': 0},
                          'flags': {'L2_1.P143_Zemfira': 1}})
        self.assertTrue(session.policy_state.has_orders())

        stream = io.StringIO()
        session.print_party(stream)
        text = stream.getvalue()
        self.assertIn('retained orders (noncurrent, inactive', text)
        self.assertIn('L2_1.P143_Zemfira: code=0 flag=1 active=no', text)
        self.assertIn('companions: 0', text)
        self.assertIn('total including Hero: 1', text)
        self.assertNotIn('decision=', text)

    def test_a_load_replaces_live_orders_with_the_file_state(self):
        """C184: the file represents orders, so Load installs what it holds."""
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.dismiss()
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as tmp:
            path = os.path.join(tmp, 'clean.sav.json')
            session.save(path)
            stored_bytes = open(path, 'rb').read()

            ordered = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            ordered.open()
            ordered.choose(4391)
            ordered.choose(4462)
            ordered.choose(568)
            if ordered.view is not None:
                ordered.dismiss()
            self.assertTrue(ordered.policy_state.has_orders())

            # The clean file carries no orders, and loading it replaces the live
            # map rather than being refused.
            ordered.resume(path)
            self.assertTrue(ordered.resumed)
            self.assertFalse(ordered.policy_state.has_orders())
            self.assertEqual(open(path, 'rb').read(), stored_bytes)

    def test_stored_ally_orders_can_be_saved_and_restart_clears_them(self):
        """C184: an order-bearing companion save succeeds; restart clears live state."""
        import json
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        session.choose(4462)
        session.choose(568)
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as tmp:
            path = os.path.join(tmp, 'ally.sav.json')
            saved = session.save(path)
            self.assertEqual(saved['profile'], 'companion')
            document = json.loads(open(path, encoding='utf-8').read())
            self.assertEqual(document['schema'], 8)
            self.assertEqual(document['orders'],
                             [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                               'state_flag': 1}])
        session.restart()
        self.assertIsNone(session.policy_state.policy_of('L2_1.P143_Zemfira'))
        self.assertIsNone(session.policy_state.flag_of('L2_1.P143_Zemfira'))

    def test_ally_only_entry_and_no_page_effects_install(self):
        """A raw API fixture reaches the real entry and no-page builders."""
        import placed_dialogue

        name = 'L2_1.P143_Zemfira'
        for phrase, kind in ((4512, 'placed_dialogue'), (None, 'placed_close')):
            with self.subTest(phrase=phrase):
                session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
                with patch.object(placed_dialogue, 'placed_dialogue_page',
                                  return_value=_raw_ally_page(phrase)):
                    result = session.open()
                self.assertEqual(result['kind'], kind)
                self.assertEqual(session.policy_state.stored(),
                                 {'policies': {name: 0}, 'flags': {name: 1}})
                self.assertEqual(session.policy_result['readback'], 'NO_POLICY')
                self.assertEqual(session.policy_result['decision'], 'FLEE')
                if phrase is None:
                    self.assertFalse(session.delivery.active)

    def test_entry_publication_refusal_restores_the_callable_and_installs_once(self):
        import placed_dialogue
        import placed_session

        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        original_publish = session.publish
        original_policy = session.policy_state
        apply_policy = placed_session.apply_policy_command
        prepared = []

        def prepare(*args, **kwargs):
            result = apply_policy(*args, **kwargs)
            prepared.append(result)
            return result

        with patch.object(placed_dialogue, 'placed_dialogue_page',
                          return_value=_raw_ally_page(4512)), \
                patch.object(placed_session, 'apply_policy_command', prepare):
            with patch.object(session, 'publish',
                              side_effect=RuntimeError('injected entry publication')) as fault:
                before = _whole_transition_snapshot(session)
                # An "unchanged" claim is vacuous unless the snapshot can see a
                # change at all, so prove it detects one and restores exactly.
                probe = before['last_reply']
                session.last_reply = 987654
                self.assertNotEqual(_whole_transition_snapshot(session), before)
                session.last_reply = probe
                self.assertEqual(_whole_transition_snapshot(session), before)
                with self.assertRaisesRegex(PlacedSessionRefused, 'publication failed'):
                    session.open()
                self.assertEqual(_whole_transition_snapshot(session), before)
                self.assertIs(session.policy_state, original_policy)
                self.assertEqual(len(prepared), 1)  # privately prepared, not installed
            self.assertEqual(fault.call_count, 1)
            self.assertIs(session.publish, original_publish)
            self.assertEqual(_whole_transition_snapshot(session), before)
            result = session.open()

        self.assertEqual(result['kind'], 'placed_dialogue')
        self.assertEqual(len(prepared), 2)
        self.assertIs(session.policy_state, prepared[1][0])
        self.assertIsNot(session.policy_state, prepared[0][0])
        self.assertEqual(session.policy_state.policy_of('L2_1.P143_Zemfira'), 0)

    def test_no_page_retirement_refusal_restores_receive_and_installs_once(self):
        import placed_dialogue
        import placed_session
        from interaction import DialoguePresentation

        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        original_receive = DialoguePresentation.receive
        original_policy = session.policy_state
        apply_policy = placed_session.apply_policy_command
        prepared = []

        def prepare(*args, **kwargs):
            result = apply_policy(*args, **kwargs)
            prepared.append(result)
            return result

        with patch.object(placed_dialogue, 'placed_dialogue_page',
                          return_value=_raw_ally_page(None)), \
                patch.object(placed_session, 'apply_policy_command', prepare):
            with patch.object(DialoguePresentation, 'receive',
                              return_value='REJECTED_CLEAR') as fault:
                before = _whole_transition_snapshot(session)
                with self.assertRaisesRegex(PlacedSessionRefused,
                                            'retirement did not clear'):
                    session.open()
                self.assertEqual(_whole_transition_snapshot(session), before)
                self.assertIs(session.policy_state, original_policy)
                self.assertEqual(len(prepared), 1)  # privately prepared, not installed
            self.assertEqual(fault.call_count, 1)
            self.assertIs(DialoguePresentation.receive, original_receive)
            self.assertEqual(_whole_transition_snapshot(session), before)
            result = session.open()

        self.assertEqual(result['kind'], 'placed_close')
        self.assertFalse(session.delivery.active)
        self.assertEqual(len(prepared), 2)
        self.assertIs(session.policy_state, prepared[1][0])
        self.assertIsNot(session.policy_state, prepared[0][0])
        self.assertEqual(session.policy_state.policy_of('L2_1.P143_Zemfira'), 0)

    def test_offered_trade_request_opens_the_person_bound_preview(self):
        """The offered 4293 close binds the preview to THAT placed person."""
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        entry = session.open()
        self.assertEqual(entry['phrase_key'], 11654)
        self.assertEqual(entry['inventory_reference'], 'inv009_armor_trader')
        self.assertIsNone(session.trade_preview)
        closed = session.choose(4293)
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertTrue(closed['trade_panel_requested'])
        preview = session.trade_preview
        self.assertEqual(preview['person_id'], 'L2_1.P55_Korchma_Trader1')
        self.assertEqual(preview['position'], [233, 155])
        self.assertEqual(preview['inventory_reference'], 'inv009_armor_trader')
        self.assertEqual(preview['resource_member'],
                         'scripts' + chr(92) + 'inventory' + chr(92)
                         + 'inv009_armor_trader.inv')
        self.assertEqual(len(preview['rows']), 417)
        # Every row is labelled from the packaged technical-name/item-text
        # sources, never from an invented table.
        self.assertTrue(all(row['packaged_name'] for row in preview['rows']))
        self.assertTrue(all(row['packaged_description']
                            for row in preview['rows']))
        money = [row for row in preview['rows'] if row['id'] == 'MON_1_0_1']
        self.assertEqual(len(money), 15)
        # Raw tuples stay raw: no price/quantity/stock label is produced.
        self.assertEqual(money[0]['raw_numbers'], [1, 10, 100, 500, 1000])
        self.assertEqual(money[0]['item_reference'], 812)
        self.assertEqual(money[0]['packaged_name'], 'Деньги')
        self.assertIn('Not merchant identity', preview['policy'])
        # The batched table must agree with the per-UID packaged helpers, or a
        # silent re-implementation could relabel rows.
        from item_catalog import packaged_item_description, packaged_item_name
        from placed_session import PlacedSession
        _items, sdb = session._owner_paks()
        names = PlacedSession._packaged_text_table(
            sdb, 'sdb' + chr(92) + 'items' + chr(92) + 'lit_names.sdb', str.strip)
        descriptions = PlacedSession._packaged_text_table(
            sdb, 'sdb' + chr(92) + 'items' + chr(92) + 'descriptions.sdb',
            lambda text: text.rstrip('\r\n'))
        checked = 0
        for row in preview['rows']:
            reference = row['item_reference']
            if reference is None:
                continue
            self.assertEqual(names.get(reference),
                             packaged_item_name(sdb, reference))
            self.assertEqual(
                descriptions.get(reference),
                packaged_item_description(sdb, reference))
            checked += 1
            if checked == 12:      # the per-UID helpers decode per call
                break
        self.assertEqual(checked, 12)

    def test_p55_offer_exposes_no_purchase_quote_or_commit(self):
        """The authored 4293 close carries a panel request, not a quote."""
        from inv_reader import parse_inv

        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        before_owner = session.hero_owner
        before_ledger = {person: dict(rows)
                         for person, rows in session.script_owners.items()}
        before_committed = dict(session.committed)
        session.open()
        closed = session.choose(4293)
        preview = session.trade_preview
        self.assertIsNotNone(preview)
        for absent in ('price', 'quantity', 'stock', 'currency', 'cost',
                       'funds', 'payment'):
            self.assertNotIn(absent, closed)
            self.assertNotIn(absent, preview)
        for empty in ('item_commands', 'party_commands', 'audio_commands',
                      'deferred_commands', 'state_writes'):
            self.assertEqual(closed[empty], ())
        self.assertTrue(closed['trade_panel_requested'])
        self.assertIn('native trade window is not modelled', closed['policy'])
        self.assertEqual(set(preview), {
            'person_id', 'display_name', 'position', 'inventory_reference',
            'resource_member', 'rows', 'policy'})
        self.assertEqual(set(preview['rows'][0]), {
            'id', 'item_reference', 'packaged_name',
            'packaged_description', 'raw_numbers'})
        member = preview['resource_member']
        parsed = parse_inv(session.scripts.read(member))
        self.assertEqual(set(parsed['header']), {
            'regenerate_chance', 'chance_decrease', 'quantity_decrease'})
        self.assertEqual(len(parsed['items']), 417)
        self.assertTrue(all(len(row['nums']) == 5
                            for row in parsed['items']))
        self.assertIs(session.hero_owner, before_owner)
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before_ledger)
        self.assertEqual(dict(session.committed), before_committed)

    def test_trade_preview_refuses_without_a_person_bound_resource(self):
        """A trade request with no SEF inventory reference installs nothing."""
        import placed_dialogue
        import placed_session

        raw = {'kind': 'placed_close', 'phrase_key': None, 'reply_keys': (),
               'selectable_keys': (), 'trade_panel_requested': True,
               'lines': (), 'person_id': 'L2_1.P55_Korchma_Trader1',
               'display_name': 'no-resource fixture', 'position': [233, 155],
               'dialogue_member': 'fixture', 'inventory_reference': None,
               'policy_commands': ({'command_id': 0x0700000D,
                                    'effect': 'trade-panel'},)}
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.dismiss()
        original = session._evaluate
        session._evaluate = lambda overrides: dict(raw)
        try:
            before = _whole_transition_snapshot(session)
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'no SEF inventory reference'):
                session.open()
            self.assertEqual(_whole_transition_snapshot(session), before)
            self.assertIsNone(session.trade_preview)
        finally:
            session._evaluate = original

    def test_trade_row_shows_the_exact_current_row_by_ordinal(self):
        """The ordinal selects one exact row; the id alone does not."""
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.choose(4293)
        preview = session.trade_preview
        self.assertIsNotNone(preview)
        import io
        stream = io.StringIO()
        session.print_trade_row(1, stream)
        text = stream.getvalue()
        row = preview['rows'][0]
        self.assertIn('Trade row 1 of 417 from ', text)
        self.assertIn('(L2_1.P55_Korchma_Trader1)', text)
        self.assertIn('scripts' + chr(92) + 'inventory' + chr(92)
                      + 'inv009_armor_trader.inv', text)
        self.assertIn('  ordinal: 1 (1-based source order; the technical id is '
                      'not a unique selector)', text)
        self.assertIn('  id: %s' % row['id'], text)
        self.assertIn('  reference: %s' % row['item_reference'], text)
        self.assertIn('  name: %s' % row['packaged_name'], text)
        self.assertIn('  description: %s' % row['packaged_description'], text)
        self.assertIn('  raw_numbers: %s'
                      % ','.join(str(value) for value in row['raw_numbers']),
                      text)
        # The tuple stays uninterpreted: the only field that carries it is
        # raw_numbers, never a price/stock/quantity label (the policy
        # sentence does mention those words to deny them).
        self.assertNotIn('  price:', text.casefold())
        self.assertNotIn('  stock:', text.casefold())
        self.assertNotIn('  quantity:', text.casefold())
        self.assertEqual(text.count('  raw_numbers: '), 1)
        # A row deep in the source order keeps its own identity, not row 1's.
        later = len(preview['rows'])
        stream = io.StringIO()
        session.print_trade_row(later, stream)
        text = stream.getvalue()
        last = preview['rows'][-1]
        self.assertIn('Trade row %d of %d' % (later, later), text)
        self.assertIn('  id: %s' % last['id'], text)

    def test_the_displayed_ordinal_selects_the_same_row(self):
        """The ordinal printed in the preview is the one trade-row resolves."""
        import io
        import re
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.choose(4293)
        shown = {}
        pages = session.trade_page_bounds(session.trade_preview, 1)['pages']
        for page in range(1, pages + 1):
            preview_stream = io.StringIO()
            session.print_trade_preview(preview_stream, session.trade_preview,
                                        page=page)
            for line in preview_stream.getvalue().splitlines():
                match = re.match(r'  \[(\d+)\] (\S+)\t', line)
                if match:
                    shown[int(match.group(1))] = match.group(2)
        # Every source row appears on exactly one page, in global order.
        self.assertEqual(sorted(shown), list(range(1, 418)))
        for ordinal in (1, 2, 200, 417):
            stream = io.StringIO()
            session.print_trade_row(ordinal, stream)
            self.assertIn('Trade row %d of 417' % ordinal, stream.getvalue())
            self.assertIn('  id: %s\n' % shown[ordinal], stream.getvalue())

    def test_trade_row_refusals_keep_the_preview_and_state(self):
        """No preview, non-integer and out-of-range ordinals all refuse."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        with self.assertRaisesRegex(PlacedSessionRefused,
                                    'no current trade request preview'):
            session.print_trade_row(1, io.StringIO())
        session.choose(4293)
        preview = session.trade_preview
        before = _whole_transition_snapshot(session)
        for ordinal in (0, -1, len(preview['rows']) + 1):
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'outside the current preview'):
                session.print_trade_row(ordinal, io.StringIO())
        self.assertEqual(_whole_transition_snapshot(session), before)
        self.assertIs(session.trade_preview, preview)

    def test_trade_row_command_refuses_before_and_after_the_preview(self):
        """The command line refuses a bad ordinal and a stale preview."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        stream = io.StringIO()
        stdin = io.StringIO('trade-row 1\ntrade-row abc\ntrade-row\ntrade-row '
                            '9999\nquit\n')
        session.run(stdin=stdin, stdout=stream)
        text = stream.getvalue()
        self.assertIn('there is no current trade request preview', text)
        self.assertIn('Refused: trade-row needs a 1-based integer ordinal; '
                      'state unchanged.', text)
        self.assertIn('Refused: use trade-row <n> (the 1-based ordinal shown in '
                      'the preview); state unchanged.', text)

    def test_preview_prints_ordinals_and_the_selector_hint(self):
        """The preview labels every row with its 1-based ordinal."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.choose(4293)
        stream = io.StringIO()
        session.print_trade_preview(stream, session.trade_preview)
        text = stream.getvalue()
        self.assertIn('  rows: 417 in 21 pages of 20; page 1/21 shows rows 1..20',
                      text)
        self.assertEqual(sum(1 for line in text.splitlines()
                             if line.startswith('  [')), 20)
        self.assertIn('  [1] ', text)
        self.assertIn('  [20] ', text)
        self.assertNotIn('  [21] ', text)
        self.assertIn('trade-page <n> shows another page of this preview (1..21)',
                      text)
        self.assertIn('GLOBAL 1-based source-order', text)
        # The last page is partial and keeps global ordinals.
        last = io.StringIO()
        session.print_trade_preview(last, session.trade_preview, page=21)
        last_text = last.getvalue()
        self.assertIn('page 21/21 shows rows 401..417', last_text)
        self.assertEqual(sum(1 for line in last_text.splitlines()
                             if line.startswith('  [')), 17)
        self.assertIn('  [417] ', last_text)

    def test_unicode_digits_cannot_escape_the_command_loop(self):
        """A superscript digit passes isdigit() but must not raise from int()."""
        import io
        def drive(lines):
            driven = PlacedTerminalSession(level='l2_1', target=(233, 155))
            out = io.StringIO()
            code = driven.run(stdin=io.StringIO(lines), stdout=out)
            return driven, out.getvalue(), code

        # The refusals must leave the session exactly where the same route
        # without them arrives: a control run supplies that state.
        control, _control_text, _code = drive('party\nquit\n')
        session, text, code = drive(
            'choose \u00b2\ntrade-row \u00b2\nparty\nquit\n')
        self.assertEqual(code, 0)
        self.assertIn('Refused: choose <n> needs a positive integer; '
                      'state unchanged.', text)
        self.assertIn('Refused: trade-row needs a 1-based integer ordinal; '
                      'state unchanged.', text)
        # The session survived both refusals and still served a later command.
        self.assertIn('Party (PORT_ONLY admitted roster; not native presence):',
                      text)
        self.assertIn('Session closed.', text)
        self.assertEqual(_whole_transition_snapshot(session),
                         _whole_transition_snapshot(control))

    def test_ordinary_offer_detail_repeat_invalidate_reoffer_route(self):
        """One ordinary route: offer, detail, repeat, refusal, invalidation, reoffer."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        stream = io.StringIO()
        stdin = io.StringIO(
            '4293\n'          # offered trade request -> preview published
            'trade-row 1\n'   # detail
            'trade-row 1\n'   # repeat, identical
            'trade-row 0\n'   # refusal
            'open\n'          # a non-trade page invalidates the preview
            'trade-row 1\n'   # stale preview refused
            '4293\n'          # reoffer
            'trade-row 1\n'   # detail works again
            'quit\n')
        session.run(stdin=stdin, stdout=stream)
        text = stream.getvalue()
        details = text.count('Trade row 1 of ')
        self.assertEqual(details, 3)
        self.assertIn('Refused: trade row 0 is outside the current preview '
                      '(1..417); state unchanged.', text)
        self.assertIn('there is no current trade request preview', text)
        self.assertIn('  ordinal: 1 (1-based source order; the technical id is '
                      'not a unique selector)', text)
        self.assertIn('  id: MON_1_0_1', text)
        self.assertEqual(text.count('Trade request from '), 2)
        self.assertIn('Session closed.', text)

    def test_trade_row_source_failure_refuses_at_the_boundary(self):
        """A real source failure refuses instead of escaping the loop."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        original = PlacedTerminalSession.print_trade_row
        calls = {'n': 0}

        def faulty(self, ordinal, stream):
            calls['n'] += 1
            calls['preview'] = getattr(self, 'trade_preview', None) is not None
            raise ValueError('injected trade row fault')

        PlacedTerminalSession.print_trade_row = faulty
        try:
            stream = io.StringIO()
            stdin = io.StringIO('4293\ntrade-row 1\nparty\nquit\n')
            self.assertEqual(session.run(stdin=stdin, stdout=stream), 0)
        finally:
            PlacedTerminalSession.print_trade_row = original
        self.assertIs(PlacedTerminalSession.print_trade_row, original)
        text = stream.getvalue()
        self.assertIn('Refused: trade row detail failed: injected trade row '
                      'fault; state unchanged.', text)
        self.assertEqual(calls['n'], 1)
        # The session survived the failure and served the next command.
        self.assertIn('Party (PORT_ONLY admitted roster; not native presence):',
                      text)
        self.assertIn('Session closed.', text)
        self.assertTrue(calls['preview'])

    def test_offered_nontrade_reply_reports_its_silent_close(self):
        """2661 closes without a page; the loop must say so and publish nothing."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        stream = io.StringIO()
        stdin = io.StringIO('2661\ntrade-row 1\nquit\n')
        self.assertEqual(session.run(stdin=stdin, stdout=stream), 0)
        text = stream.getvalue()
        self.assertIn('Closed without a page (closed_without_page); the shared '
                      'delivery is retired.', text)
        # The nontrade close neither publishes a preview nor leaves a page.
        self.assertNotIn('Trade request from ', text)
        self.assertIn('there is no current trade request preview', text)
        self.assertIn('Session closed.', text)

    def test_trade_find_preserves_every_exact_match_and_global_ordinal(self):
        """Exact-key discovery keeps all duplicate rows and source ordinals."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.choose(4293)
        preview = session.trade_preview
        expected = [(ordinal, row) for ordinal, row in enumerate(preview['rows'], 1)
                    if row['id'] == 'MON_1_0_1']
        self.assertEqual(len(expected), 15)
        stream = io.StringIO()
        session.print_trade_find('MON_1_0_1', stream)
        text = stream.getvalue()
        self.assertIn('Trade find MON_1_0_1 in the current preview from ', text)
        self.assertIn('  query: MON_1_0_1 (exact case-sensitive technical id); '
                      'matches: 15 of 417 in source order', text)
        match_lines = [line for line in text.splitlines()
                       if line.startswith('  [')]
        self.assertEqual(len(match_lines), 15)
        self.assertEqual([int(line.split(']', 1)[0][3:]) for line in match_lines],
                         [ordinal for ordinal, _row in expected])
        for ordinal, row in expected:
            self.assertIn('  [%d] %s\tref %s\t%s\t%s'
                          % (ordinal, row['id'], row['item_reference'],
                             row['packaged_name'], ','.join(
                                 str(value) for value in row['raw_numbers'])),
                          text)
        self.assertIn('this lookup selected nothing', text)
        # A nonmoney key resolves its own source row, not a nearest match.
        nonmoney = [(ordinal, row) for ordinal, row in enumerate(preview['rows'], 1)
                    if row['id'] == 'MAT_1_15_1']
        self.assertEqual(len(nonmoney), 1)
        self.assertEqual(nonmoney[0][0], 417)
        stream = io.StringIO()
        session.print_trade_find('MAT_1_15_1', stream)
        nonmoney_text = stream.getvalue()
        self.assertIn('matches: 1 of 417', nonmoney_text)
        self.assertIn('  [417] MAT_1_15_1\tref 436\t', nonmoney_text)
        self.assertEqual(nonmoney_text.count('  ['), 1)

    def test_trade_find_is_exact_case_sensitive_and_state_free(self):
        """No prefix/casefold match; no-match is a body, not a preview refusal."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.choose(4293)
        preview = session.trade_preview
        before = _whole_transition_snapshot(session)
        for key in ('mon_1_0_1', 'MON_1_0', 'MON_1_0_1_extra', 'NOPE'):
            stream = io.StringIO()
            session.print_trade_find(key, stream)
            text = stream.getvalue()
            self.assertIn('  query: %s (exact case-sensitive technical id); '
                          'matches: 0 of 417 in source order' % key, text)
            self.assertNotIn('  [', text)
            self.assertIn('no rows match this exact case-sensitive technical id',
                          text)
        self.assertEqual(_whole_transition_snapshot(session), before)
        self.assertIs(session.trade_preview, preview)

    def test_trade_find_preparation_failure_writes_nothing(self):
        """The complete response is prepared before the first byte."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.choose(4293)
        preview = session.trade_preview
        bad = dict(preview)
        rows = [dict(row) for row in preview['rows']]
        money = next(index for index, row in enumerate(rows)
                     if row['id'] == 'MON_1_0_1')
        rows[money]['raw_numbers'] = 5       # not iterable: preparation fails
        bad['rows'] = rows
        session.trade_preview = bad
        try:
            stream = io.StringIO()
            with self.assertRaises(TypeError):
                session.print_trade_find('MON_1_0_1', stream)
            self.assertEqual(stream.getvalue(), '')
        finally:
            session.trade_preview = preview

    def test_trade_find_command_refuses_malformed_and_stale_inputs(self):
        """Missing/extra arguments refuse; no preview and no-match stay distinct."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        stream = io.StringIO()
        session.run(stdin=io.StringIO(
            'trade-find MON_1_0_1\n'
            'trade-find\n'
            'trade-find MON_1_0_1 extra\n'
            '4293\n'
            'trade-find mon_1_0_1\n'
            'quit\n'), stdout=stream)
        text = stream.getvalue()
        self.assertIn('Refused: there is no current trade request preview', text)
        self.assertIn('Refused: use trade-find <technical-key> (one exact '
                      'case-sensitive id); state unchanged.', text)
        self.assertIn('matches: 0 of 417 in source order', text)
        self.assertNotIn('matches: 15 of 417', text)
        self.assertIn('Session closed.', text)


    def test_page_command_browses_the_bounded_resource(self):
        """Pages are bounded, ordered and navigable, with global ordinals."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        stream = io.StringIO()
        session.run(stdin=io.StringIO(
            '4293\n'             # offer: page 1 is printed
            'trade-page 2\n'     # second page
            'trade-page 21\n'    # last, partial page
            'trade-row 417\n'
            'quit\n'), stdout=stream)
        text = stream.getvalue()
        self.assertIn('page 1/21 shows rows 1..20', text)
        self.assertIn('page 2/21 shows rows 21..40', text)
        self.assertIn('page 21/21 shows rows 401..417', text)
        # Global ordinals, not per-page ones.
        self.assertIn('  [21] ', text)
        self.assertIn('  [417] ', text)
        self.assertNotIn('  [1] ', text.split('page 2/21')[1].split('page 21/21')[0])
        # The exact-row detail still works by the global ordinal.
        self.assertIn('  ordinal: 417 (1-based source order;', text)
        # Each page is a self-contained block, so its header repeats once per
        # printed page: the offer plus the two page commands.
        self.assertEqual(text.count('Trade request from '), 3)

    def test_page_refusals_leave_the_preview_untouched(self):
        """Invalid, out-of-range and stale page requests refuse without mutation."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        stream = io.StringIO()
        session.run(stdin=io.StringIO(
            'trade-page 1\n'      # no preview yet
            '4293\n'
            'trade-page 0\n'
            'trade-page 22\n'
            'trade-page abc\n'
            'trade-page\n'
            'page 2\n'            # the OLD command name is not retained
            'quit\n'), stdout=stream)
        text = stream.getvalue()
        self.assertIn('Refused: there is no current trade request preview', text)
        self.assertIn('Refused: trade page 0 is outside the current preview '
                      '(1..21, 417 rows of 20 per page); state unchanged.', text)
        self.assertIn('Refused: trade page 22 is outside the current preview',
                      text)
        self.assertIn('Refused: trade-page needs a 1-based integer; state '
                      'unchanged.', text)
        self.assertIn('Refused: use trade-page <n> (1..N as shown in the '
                      'preview); state unchanged.', text)
        self.assertIn('Refused: unknown command or reply key; state unchanged.',
                      text)
        self.assertNotIn('page 2/21', text)
        # A still-valid page works after every refusal.
        self.assertIn('page 1/21 shows rows 1..20', text)
        self.assertIn('Session closed.', text)

    def test_a_page_preparation_failure_writes_nothing(self):
        """The whole page is prepared first, so a failure cannot leave fragments."""
        import io
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        stream = io.StringIO()
        session.run(stdin=io.StringIO('4293\nquit\n'), stdout=stream)
        before = stream.getvalue()
        preview = session.trade_preview
        self.assertIsNotNone(preview)
        original = PlacedTerminalSession.trade_page_lines
        calls = {'n': 0}

        def failing(self, page_preview, page):
            calls['n'] += 1
            lines = original(self, page_preview, page)
            # Fail after preparing most of the page, before anything is written.
            if len(lines) > 5:
                raise ValueError('injected preparation fault')
            return lines

        PlacedTerminalSession.trade_page_lines = failing
        try:
            out = io.StringIO()
            session.run(stdin=io.StringIO('4293\ntrade-page 2\ntrade-page 2\nquit\n'),
                        stdout=out)
        finally:
            PlacedTerminalSession.trade_page_lines = original
        text = out.getvalue()
        # The offer's own page, then the two identical page commands.
        self.assertEqual(calls['n'], 3)
        self.assertIn('Trade preview failed after the close: injected '
                      'preparation fault', text)
        self.assertIn('Refused: trade page failed: injected preparation fault; '
                      'state unchanged.', text)
        # No page block and no row line from the failed attempt.
        self.assertNotIn('Trade request from ', text)
        self.assertEqual(sum(1 for line in text.splitlines()
                             if line.startswith('  [')), 0)
        self.assertIn('Session closed.', text)

    def test_companion_checkpoint_round_trips_stored_orders(self):
        """Schema 8 carries the stored order, and Load installs it."""
        import json
        import os
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        session.choose(4462)
        session.choose(568)
        stored = session.policy_state.stored()
        self.assertEqual(stored['policies'], {'L2_1.P143_Zemfira': 0})
        self.assertEqual(stored['flags'], {'L2_1.P143_Zemfira': 1})
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'companion-orders.sav.json')
            saved = session.save(path)
            self.assertEqual(saved['profile'], 'companion')
            document = json.loads(open(path, encoding='utf-8').read())
            self.assertEqual(document['schema'], 8)
            self.assertEqual(document['orders'],
                             [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                               'state_flag': 1}])
            # A FRESH session loads the order back: the file, not the live map.
            resumed = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            self.assertFalse(resumed.policy_state.has_orders())
            resumed.resume(path)
            self.assertTrue(resumed.policy_state.has_orders())
            self.assertEqual(resumed.policy_state.stored(), stored)
            readback = resumed.policy_state.readback('L2_1.P143_Zemfira')
            self.assertEqual(readback['policy_code'], 0)
            self.assertEqual(readback['state_flag'], 1)
            self.assertEqual(readback['decision'], 'FLEE')

    def test_a_profile_without_order_support_still_refuses_the_save(self):
        """The retained refusal: a non-companion profile cannot hold orders."""
        import os
        from party import AllyPolicyState
        session = PlacedTerminalSession(level='l93_4', target=(103, 122))
        session.open()
        session.policy_state = AllyPolicyState({'L2_1.P55_Korchma_Trader1': 0},
                                               {'L2_1.P55_Korchma_Trader1': 1})
        session.dismiss()
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'owner-orders.sav.json')
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'does not represent stored ally orders'):
                session.save(path)
            self.assertFalse(os.path.exists(path))

    def test_companion_orders_must_name_admitted_members(self):
        """A tampered order for a non-admitted person is refused on load."""
        import json
        import os
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        session.choose(4462)
        session.choose(568)
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as directory:
            path = os.path.join(directory, 'tampered-orders.sav.json')
            session.save(path)
            document = json.loads(open(path, encoding='utf-8').read())
            document['orders'][0]['person'] = 'L2_1.P999_Not_A_Member'
            open(path, 'w', encoding='utf-8').write(json.dumps(document))
            resumed = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            with self.assertRaisesRegex(Exception, 'not an admitted member'):
                resumed.resume(path)
            self.assertFalse(resumed.policy_state.has_orders())

    def test_companion_digest_binds_every_consumed_evaluator_input(self):
        """The companion digest covers the sheet and level persons, not just grants."""
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        before = session.companion_evaluation_digest()
        self.assertEqual(len(before), 64)
        original_sheet = session.session.get('hero_sheet_parameters')
        session.session['hero_sheet_parameters'] = dict(
            original_sheet or {}, __probe__=123.0)
        self.assertNotEqual(session.companion_evaluation_digest(), before)
        session.session['hero_sheet_parameters'] = original_sheet
        self.assertEqual(session.companion_evaluation_digest(), before)
        original_levels = session.session.get('level_persons')
        session.session['level_persons'] = dict(
            original_levels or {}, RL_9=('L9.P000_Probe',))
        self.assertNotEqual(session.companion_evaluation_digest(), before)
        session.session['level_persons'] = original_levels

    def test_an_unsupported_companion_state_refuses_the_save(self):
        """Save applies the same supported-state check as Load."""
        import os
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.dismiss()
        session.committed = {'L23_zevfira_povtor': 4.0, 'Extra': 1.0}
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as tmp:
            path = os.path.join(tmp, 'unsupported.json')
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'not one of the supported closed'):
                session.save(path)
            self.assertFalse(os.path.exists(path))

    def test_an_absent_flag_stays_absent_across_the_checkpoint(self):
        """None is distinct from an explicit zero, in the file and on load."""
        import json
        import os
        from party import AllyPolicyState
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.policy_state = AllyPolicyState({'L2_1.P143_Zemfira': 1}, {})
        session.open()
        session.dismiss()
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as tmp:
            path = os.path.join(tmp, 'absent-flag.json')
            session.save(path)
            document = json.loads(open(path, encoding='utf-8').read())
            self.assertEqual(document['orders'],
                             [{'person': 'L2_1.P143_Zemfira', 'policy_code': 1,
                               'state_flag': None}])
            resumed = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            resumed.resume(path)
            self.assertEqual(resumed.policy_state.policy_of('L2_1.P143_Zemfira'), 1)
            self.assertIsNone(resumed.policy_state.flag_of('L2_1.P143_Zemfira'))

    def test_a_non_companion_file_is_refused_beside_live_orders(self):
        """Only schema 8 represents orders; another profile still refuses."""
        import os
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        session.choose(4462)
        session.choose(568)
        self.assertTrue(session.policy_state.has_orders())
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as tmp:
            foreign = os.path.join(tmp, 'guardian.json')
            guardian = PlacedTerminalSession(level='l93_4', target=(103, 122))
            guardian.open()
            guardian.dismiss()
            guardian.save(foreign)
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'does not represent stored ally orders'):
                session.resume(foreign)

    def test_a_reunion_result_on_a_removed_roster_is_refused(self):
        """The authored closings are coherent with the roster."""
        import json
        import os
        from placed_checkpoint import PlacedCheckpointError
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.select_speaker(110, 63)
        session.choose(6645)
        session.choose(900)
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as tmp:
            path = os.path.join(tmp, 'removed.json')
            session.save(path)
            document = json.loads(open(path, encoding='utf-8').read())
            self.assertEqual(document['party_result'], 3.0)
            document['party_result'] = 2.0
            tampered = os.path.join(tmp, 'incoherent.json')
            open(tampered, 'w', encoding='utf-8').write(json.dumps(document))
            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            with self.assertRaisesRegex(PlacedCheckpointError,
                                        'removed roster cannot carry'):
                reader.resume(tampered)

    def test_trade_preview_cannot_migrate_past_its_close(self):
        """Dismissal, a new page and restart all clear the bound preview."""
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.choose(4293)
        self.assertIsNotNone(session.trade_preview)
        session.open()
        self.assertIsNone(session.trade_preview)
        session.dismiss()
        self.assertIsNone(session.trade_preview)
        session.restart()
        self.assertIsNone(session.trade_preview)

    def test_order_then_authored_removal_keeps_the_noncurrent_order_and_saves_it(self):
        """C184: a retained noncurrent order is now representable and round-trips."""
        import json
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        session.choose(4391)
        session.choose(4462)
        session.choose(568)
        session.open()
        session.choose(6645)
        session.choose(900)
        self.assertEqual(session.party.members, ())
        self.assertEqual(session.policy_state.policy_of('L2_1.P143_Zemfira'), 0)
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as tmp:
            path = os.path.join(tmp, 'noncurrent.sav.json')
            saved = session.save(path)
            self.assertEqual(saved['profile'], 'companion')
            document = json.loads(open(path, encoding='utf-8').read())
            # The retained order of a REMOVED member is persisted with its flag.
            self.assertEqual(document['orders'],
                             [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                               'state_flag': 1}])
            resumed = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            resumed.resume(path)
            self.assertEqual(resumed.party.members, ())
            self.assertEqual(resumed.policy_state.policy_of('L2_1.P143_Zemfira'), 0)
        session.restart()
        self.assertFalse(session.policy_state.has_orders())
        session.choose(4391)
        session.choose(4462)
        self.assertEqual(session.policy_state.policy_of('L2_1.P143_Zemfira'), 0)

    def test_ally_entry_policy_refuses_nonmembers_before_installing(self):
        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        entry = session._evaluate({'LastPhrase': 4394.0, 'LastAnswer': 4462.0})
        forged = json.loads(json.dumps(entry))
        forged['ally_policy_commands'] = (
            {'command_id': 0x0400000A, 'person': 'L0.P000_None',
             'policy': 'CMD_ALLY_ALL_TARGET'},)
        session.open()
        session.dismiss()
        session._evaluate = lambda overrides: forged
        before = _transition_snapshot(session)
        with self.assertRaises(PlacedSessionRefused) as caught:
            session.open()
        self.assertIn('not in the party', str(caught.exception))
        self.assertEqual(_transition_snapshot(session), before)

    def test_save_as_keeps_earlier_branches_and_load_adopts(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            a = os.path.join(base, 'a.json')
            b = os.path.join(base, 'b.json')
            c = os.path.join(base, 'c.json')
            session = PlacedTerminalSession(level='l93_4', target=(103, 122))
            out = io.StringIO()
            session.run(stdin=io.StringIO(
                'dismiss\nsave %s\nsave %s\nquit\n' % (a, b)), stdout=out)
            self.assertEqual(session.checkpoint_path, b)
            with open(a, 'rb') as stream:
                a_before = stream.read()
            with open(b, 'rb') as stream:
                b_before = stream.read()
            out = io.StringIO()
            session.run(stdin=io.StringIO('dismiss\nload %s\n' % a), stdout=out)
            self.assertEqual(session.checkpoint_path, a)
            out = io.StringIO()
            session.run(stdin=io.StringIO('dismiss\nsave %s\nsave\nquit\n' % c),
                        stdout=out)
            self.assertEqual(session.checkpoint_path, c)
            with open(a, 'rb') as stream:
                self.assertEqual(stream.read(), a_before)
            with open(b, 'rb') as stream:
                self.assertEqual(stream.read(), b_before)
            self.assertTrue(os.path.exists(c))

    def test_a_companion_checkpoint_refuses_another_live_context(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            path = os.path.join(base, 'companion.json')
            zemfira = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            zemfira.select_speaker(110, 63)
            zemfira.choose(6645)
            zemfira.choose(900)
            zemfira.save(path)
            owner = PlacedTerminalSession(level='l10_1', target=(210, 125))
            with self.assertRaises(PlacedSessionRefused):
                owner.resume(path)
            self.assertIsNone(owner.party)

    def test_a_party_command_refuses_atomically_outside_roster_authority(self):
        from party import REMOVE_FROM_HERO_PARTY_NAME

        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        self.assertIsNone(session.party)
        before = (_transition_snapshot(session), session.party)
        candidate = {'party_commands': ({
            'command_id': REMOVE_FROM_HERO_PARTY_NAME,
            'person': 'L2_1.P143_Zemfira', 'result': 3.0},)}
        with self.assertRaises(PlacedSessionRefused):
            session._apply_party(candidate)
        self.assertEqual((_transition_snapshot(session), session.party), before)

        # A source-backed roster refuses a result that the native rule denies.
        zemfira = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        roster = zemfira.party
        with self.assertRaises(PlacedSessionRefused):
            zemfira._apply_party({'party_commands': ({
                'command_id': REMOVE_FROM_HERO_PARTY_NAME,
                'person': 'L2_1.P143_Zemfira', 'result': 2.0},)})
        self.assertIs(zemfira.party, roster)

    def test_a_flag_only_stored_order_round_trips(self):
        import tempfile

        from party import AllyPolicyState
        from replay import placed_checkpoint

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            path = os.path.join(base, 'flag-only.json')
            session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            # No page is open, so the save boundary is reachable directly.
            session.policy_state = AllyPolicyState(
                {}, {'L2_1.P143_Zemfira': 1})
            session.save(path)
            document = json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
            self.assertEqual(document['orders'],
                             [{'person': 'L2_1.P143_Zemfira',
                               'policy_code': None, 'state_flag': 1}])
            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            reader.resume(path)
            self.assertEqual(reader.policy_state.stored(),
                             {'policies': {}, 'flags': {'L2_1.P143_Zemfira': 1}})
            # The loaded state round-trips again: a flag-only row is encodable,
            # so a resumed session can save without a fabricated policy code.
            second = os.path.join(base, 'flag-only-again.json')
            reader.save(second)
            again = json.loads(pathlib.Path(second).read_text(encoding='utf-8'))
            self.assertEqual(again['orders'],
                             [{'person': 'L2_1.P143_Zemfira',
                               'policy_code': None, 'state_flag': 1}])

    def test_the_writer_refuses_what_the_reader_would_refuse(self):
        import tempfile

        from party import AllyPolicyState

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            session.open()
            session.choose(4391)
            session.choose(4462)
            session.choose(568)
            good = os.path.join(base, 'good.json')
            session.save(good)
            written = pathlib.Path(good).read_bytes()

            # A result outside the authored closings is refused before writing.
            session.party_result = 4.0
            with self.assertRaises(PlacedSessionRefused):
                session.save(good)
            self.assertEqual(pathlib.Path(good).read_bytes(), written)

            # A removed roster cannot carry the reunion result. The roster is
            # EMPTY, not None: None is the pre-admission state, not a roster.
            from replay.placed_session import HeroParty
            session.party_result = 2.0
            members, party_result = session.party, session.party_result
            session.party = HeroParty(())
            try:
                with self.assertRaises(PlacedSessionRefused):
                    session.save(good)
                self.assertEqual(pathlib.Path(good).read_bytes(), written)
            finally:
                session.party, session.party_result = members, party_result

            # Writer/reader parity: a roster that is neither the admitted roster
            # nor empty must refuse exactly as the decoder would.
            session.party = HeroParty(('L2_1.P143_Zemfira', 'L2_1.P999_Not_A_Member'))
            try:
                with self.assertRaises(PlacedSessionRefused):
                    session.save(good)
                self.assertEqual(pathlib.Path(good).read_bytes(), written)
            finally:
                session.party = members

            # An order naming a person who is not an admitted member refuses.
            session.policy_state = AllyPolicyState(
                {'L2_1.P999_Not_A_Member': 0}, {'L2_1.P999_Not_A_Member': 1})
            with self.assertRaises(PlacedSessionRefused):
                session.save(good)
            self.assertEqual(pathlib.Path(good).read_bytes(), written)

    def test_a_companion_load_retires_the_previous_policy_result(self):
        import tempfile

        from party import AllyPolicyState

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            session.open()
            for reply in (4391, 4462, 568):
                session.choose(reply)
            self.assertEqual((session.policy_result or {}).get('policy_code'), 0)
            other = os.path.join(base, 'code1.json')
            # A code1/absent document: the stored maps replace the live ones, so
            # the code0 result computed against them is no longer represented.
            session.policy_state = AllyPolicyState({'L2_1.P143_Zemfira': 1}, {})
            session.party_result = None
            session.save(other)
            fresh = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            fresh.open()
            for reply in (4391, 4462, 568):
                fresh.choose(reply)
            self.assertIsNotNone(fresh.policy_result)
            fresh.resume(other)
            self.assertEqual(fresh.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 1}, 'flags': {}})
            self.assertIsNone(fresh.policy_result)
            # The order-free document retires a result the same way.
            empty = os.path.join(ROOT, 'runs', 'iteration1859-c184-consumer',
                                 'doc-E.json')
            if os.path.exists(empty):
                fresh.policy_state = AllyPolicyState({'L2_1.P143_Zemfira': 0},
                                                     {'L2_1.P143_Zemfira': 1})
                fresh.policy_result = {'person': 'L2_1.P143_Zemfira',
                                        'policy_code': 0, 'decision': 'FLEE'}
                fresh.resume(empty)
                self.assertEqual(fresh.policy_state.stored(),
                                 {'policies': {}, 'flags': {}})
                self.assertIsNone(fresh.policy_result)

    def _earned_ordered_journey(self, base, name='oj.json'):
        import json as _json

        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        for reply in (4391, 4462, 568):
            session.choose(reply)
        session.travel_to('L2_1')
        session.select_speaker_by_id('L2_1.P55_Korchma_Trader1')
        session.dismiss()
        path = os.path.join(base, name)
        session.save(path)
        return session, path, _json.loads(pathlib.Path(path).read_text(encoding='utf-8'))

    def test_an_ordered_journey_round_trips_the_stored_orders(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session, path, document = self._earned_ordered_journey(base)
            self.assertEqual(document['schema'], 6)
            self.assertEqual(document['profile'],
                             'calculated-placed-hero-ordered-journey-closed-progress-v2')
            # Owner absence is a recorded value, not a missing key.
            self.assertIsNone(document['owner'])
            self.assertEqual(document['orders'],
                             [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                               'state_flag': 1}])
            self.assertEqual(document['identity']['entry_point']['name'],
                             'L2_1_e_L2_2_1')
            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            reader.resume(path)
            self.assertEqual(reader.level, 'l2_1')
            self.assertEqual(reader.target, (233, 155))
            self.assertEqual(reader.entry_point['name'], 'L2_1_e_L2_2_1')
            self.assertEqual(reader.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            # Unknown destination membership and owner absence stay as recorded.
            self.assertIsNone(reader.party)
            self.assertIsNone(reader.hero_owner)
            self.assertIsNone(reader.policy_result)
            self.assertTrue(reader.resumed)

            # A changed live state is replaced by the document, not merged.
            live = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            live.open()
            for reply in (4391, 4462, 568):
                live.choose(reply)
            live.open()
            for reply in (4391, 4443, 568):
                live.choose(reply)
            self.assertEqual(live.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 1},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            live.resume(path)
            self.assertEqual(live.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertEqual(live.level, 'l2_1')

            # Restart discards the loaded journey and orders, keeping the bytes.
            before = pathlib.Path(path).read_bytes()
            live.restart()
            self.assertEqual(live.level, 'l2_2_1')
            self.assertEqual(live.policy_state.stored(), {'policies': {}, 'flags': {}})
            self.assertIsNone(live.entry_point)
            self.assertEqual(pathlib.Path(path).read_bytes(), before)

    def test_an_ordered_journey_refuses_an_owner_or_a_destination_roster(self):
        import json as _json
        import tempfile

        from replay.placed_session import HeroParty, bind_fresh_hero_current_owner, \
            initialize_fresh_hero_inventory
        from host_data import pak_data_dir
        from pak_reader import Pak

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session, path, document = self._earned_ordered_journey(base)
            directory = pak_data_dir()
            owner = bind_fresh_hero_current_owner(initialize_fresh_hero_inventory(
                Pak(os.path.join(directory, 'scripts.pak')),
                Pak(os.path.join(directory, 'sdb.pak')),
                Pak(os.path.join(directory, 'items.pak')),
                world_level=0, rng_seed=1))
            session.hero_owner = owner
            with self.assertRaises(PlacedSessionRefused):
                session.save(os.path.join(base, 'with-owner.json'))
            self.assertFalse(os.path.exists(os.path.join(base, 'with-owner.json')))
            session.hero_owner = None
            # The journey point records an UNKNOWN roster: a known one, empty or
            # not, would be silently rewritten as unknown, so it refuses here.
            for label, roster in (('known-empty', HeroParty(())),
                                   ('known', HeroParty(('L2_1.P143_Zemfira',)))):
                session.party = roster
                with self.assertRaises(PlacedSessionRefused):
                    session.save(os.path.join(base, 'journey-%s.json' % label))
                self.assertFalse(os.path.exists(
                    os.path.join(base, 'journey-%s.json' % label)))
            # At the RETURNED point the admitted roster IS the supported
            # population and writes schema 7.
            session.travel_to('L2_2_1')
            session.select_speaker_by_id('L2_1.P143_Zemfira')
            session.dismiss()
            admitted_path = os.path.join(base, 'with-roster.json')
            session.party = HeroParty(('L2_1.P143_Zemfira',))
            session.save(admitted_path)
            returned = _json.loads(pathlib.Path(admitted_path).read_text(encoding='utf-8'))
            self.assertEqual(returned['schema'], 7)
            self.assertEqual(returned['party'], ['L2_1.P143_Zemfira'])
            # A roster that is not the admitted one still refuses.
            session.party = HeroParty(('L2_1.P143_Zemfira', 'L2_1.P999_X'))
            with self.assertRaises(PlacedSessionRefused):
                session.save(os.path.join(base, 'foreign-roster.json'))
            self.assertFalse(os.path.exists(os.path.join(base, 'foreign-roster.json')))

    def test_an_ordered_journey_refuses_a_foreign_or_malformed_document(self):
        import json as _json
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session, path, document = self._earned_ordered_journey(base)
            wrong_target = _json.loads(_json.dumps(document))
            wrong_target['identity']['target'] = [1, 2]
            foreign = os.path.join(base, 'foreign.json')
            pathlib.Path(foreign).write_text(_json.dumps(wrong_target), encoding='utf-8')
            with self.assertRaises(PlacedSessionRefused):
                PlacedTerminalSession(level='l2_2_1', target=(110, 63)).resume(foreign)

            not_admitted = _json.loads(_json.dumps(document))
            not_admitted['orders'][0]['person'] = 'L2_1.P999_Not_A_Member'
            wrong_order = os.path.join(base, 'not-admitted.json')
            pathlib.Path(wrong_order).write_text(_json.dumps(not_admitted), encoding='utf-8')
            with self.assertRaises(PlacedSessionRefused):
                PlacedTerminalSession(level='l2_2_1', target=(110, 63)).resume(wrong_order)

            with_owner = _json.loads(_json.dumps(document))
            with_owner['owner'] = {'unexpected': True}
            owned = os.path.join(base, 'owner-present.json')
            pathlib.Path(owned).write_text(_json.dumps(with_owner), encoding='utf-8')
            with self.assertRaises(PlacedSessionRefused):
                PlacedTerminalSession(level='l2_2_1', target=(110, 63)).resume(owned)

    def _earned_ordered_return(self, base, name='ret.json'):
        import json as _json

        session = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
        session.open()
        for reply in (4391, 4462, 568):
            session.choose(reply)
        session.travel_to('L2_1')
        session.travel_to('L2_2_1')
        session.select_speaker_by_id('L2_1.P143_Zemfira')
        session.dismiss()
        path = os.path.join(base, name)
        session.save(path)
        return session, path, _json.loads(pathlib.Path(path).read_text(encoding='utf-8'))

    def test_an_ordered_return_round_trips_roster_and_orders(self):
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session, path, document = self._earned_ordered_return(base)
            self.assertEqual(document['schema'], 7)
            self.assertEqual(document['profile'],
                             'calculated-placed-hero-ordered-return-closed-progress-v3')
            self.assertIsNone(document['owner'])
            self.assertEqual(document['party'], ['L2_1.P143_Zemfira'])
            self.assertEqual(document['orders'],
                             [{'person': 'L2_1.P143_Zemfira', 'policy_code': 0,
                               'state_flag': 1}])
            self.assertEqual(document['identity']['entry_point']['name'],
                             'L2_2_1_e_L2_1')
            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            reader.resume(path)
            self.assertEqual(reader.level, 'l2_2_1')
            self.assertEqual(reader.entry_point['name'], 'L2_2_1_e_L2_1')
            # The roster is KNOWN here, unlike the destination journey.
            self.assertEqual(reader.party_json(),
                             {'members': ['L2_1.P143_Zemfira'], 'size': 2})
            self.assertEqual(reader.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertIsNone(reader.hero_owner)
            self.assertIsNone(reader.policy_result)

            # A changed live state (retained1) is replaced by the document.
            live = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            live.open()
            for reply in (4391, 4462, 568):
                live.choose(reply)
            live.open()
            for reply in (4391, 4443, 568):
                live.choose(reply)
            self.assertEqual(live.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 1},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            live.resume(path)
            self.assertEqual(live.policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})

    def test_an_ordered_return_refuses_a_wrong_roster_owner_or_target(self):
        import json as _json
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session, path, document = self._earned_ordered_return(base)
            # A KNOWN-EMPTY roster at the returned point is not representable:
            # schema 6 has no party key, so writing it would rewrite the known
            # empty roster as unknown membership. It refuses before writing.
            from replay.placed_session import HeroParty
            for label, roster in (('empty', HeroParty(())), ('unknown', None)):
                session.party = roster
                path = os.path.join(base, 'return-%s-roster.json' % label)
                with self.assertRaises(PlacedSessionRefused):
                    session.save(path)
                self.assertFalse(os.path.exists(path))
            # A roster that is neither the admitted one nor empty must refuse.
            session.party = HeroParty(('L2_1.P143_Zemfira', 'L2_1.P999_X'))
            with self.assertRaises(PlacedSessionRefused):
                session.save(os.path.join(base, 'extra-roster.json'))
            self.assertFalse(os.path.exists(os.path.join(base, 'extra-roster.json')))

            # A document whose roster is not the admitted one refuses on load.
            wrong = _json.loads(_json.dumps(document))
            wrong['party'] = ['L2_1.P999_Not_A_Member']
            bad_party = os.path.join(base, 'bad-party.json')
            pathlib.Path(bad_party).write_text(_json.dumps(wrong), encoding='utf-8')
            with self.assertRaises(PlacedSessionRefused):
                PlacedTerminalSession(level='l2_2_1', target=(110, 63)).resume(bad_party)

            owned = _json.loads(_json.dumps(document))
            owned['owner'] = {'unexpected': True}
            bad_owner = os.path.join(base, 'bad-owner.json')
            pathlib.Path(bad_owner).write_text(_json.dumps(owned), encoding='utf-8')
            with self.assertRaises(PlacedSessionRefused):
                PlacedTerminalSession(level='l2_2_1', target=(110, 63)).resume(bad_owner)

            foreign = _json.loads(_json.dumps(document))
            foreign['identity']['target'] = [1, 2]
            bad_target = os.path.join(base, 'bad-target.json')
            pathlib.Path(bad_target).write_text(_json.dumps(foreign), encoding='utf-8')
            with self.assertRaises(PlacedSessionRefused):
                PlacedTerminalSession(level='l2_2_1', target=(110, 63)).resume(bad_target)

    def _live_ordered_state(self, session):
        """The complete observable consumer state, not a sample of it."""
        import json as _json
        payload = {
            'level': session.level, 'target': tuple(session.target),
            'entry_point': dict(session.entry_point or {}),
            'party': session.party_json(), 'policy_state': session.policy_state.stored(),
            'checked_path': session.checkpoint_path, 'resumed': session.resumed,
            'policy_result': session.policy_result, 'committed': dict(session.committed),
            'allow_journey': session.allow_journey,
            'quest_requests': list(session.quest_requests),
            'script_owners': sorted(session.script_owners),
            'party_result': session.party_result,
            'last_reply': session.last_reply,
            'published': session.published,
            'view': session.view, 'closed_view': session.closed_view,
            'save_counts': session.counts,
            'save_rows': session.rows,
            'live_item_counts': dict(session._live_item_counts()),
            'session_inputs': _json.dumps(
                {name: repr(getattr(session.session, name, None))
                 for name in ('seed', 'world', 'rng_seed')}),
            'area_key': session.area_key,
            'last_clear_header': (None if session.last_clear_header is None
                                  else session.last_clear_header.hex()),
            'invocation_identity': session.invocation_identity,
            'session_values': session.session_values(),
            'seed': session.seed,
            'identity': session.identity(),
            'delivery': id(session.delivery), 'presentation': id(session.presentation),
            'policy_object': id(session.policy_state), 'party_object': id(session.party),
            'owner_object': id(session.hero_owner),
        }
        return _json.dumps(payload, sort_keys=True, default=repr)

    def test_an_ordered_reader_refuses_a_document_at_another_profiles_point(self):
        import json as _json
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session, journey_path, document = self._earned_ordered_journey(base)
            journey_bytes = pathlib.Path(journey_path).read_bytes()
            returned = self._earned_ordered_return(base, name='ret.json')[2]

            # 1) a schema-7 (returned) document carrying the JOURNEY identity.
            forged_return = _json.loads(_json.dumps(document))
            forged_return['schema'] = 7
            forged_return['profile'] = 'calculated-placed-hero-ordered-return-closed-progress-v3'
            forged_return['party'] = ['L2_1.P143_Zemfira']
            target = os.path.join(base, 'return-at-journey.json')
            pathlib.Path(target).write_text(_json.dumps(forged_return), encoding='utf-8')
            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            before = self._live_ordered_state(reader)
            with self.assertRaises(PlacedSessionRefused) as caught:
                reader.resume(target)
            self.assertIn('bound to l2_2_1 at [110, 63] in RL_5', str(caught.exception))
            self.assertIn('not l2_1 at [233, 155] in RL_5', str(caught.exception))
            self.assertEqual(self._live_ordered_state(reader), before)
            self.assertFalse(reader.resumed)
            self.assertIsNone(reader.checkpoint_path)

            # 2) the symmetric case: a schema-6 (journey) document at the RETURNED point.
            forged_journey = _json.loads(_json.dumps(returned))
            forged_journey['schema'] = 6
            forged_journey['profile'] = (
                'calculated-placed-hero-ordered-journey-closed-progress-v2')
            forged_journey.pop('party', None)
            other = os.path.join(base, 'journey-at-return.json')
            pathlib.Path(other).write_text(_json.dumps(forged_journey), encoding='utf-8')
            reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            before = self._live_ordered_state(reader)
            with self.assertRaises(PlacedSessionRefused) as caught:
                reader.resume(other)
            self.assertIn('bound to l2_1 at [233, 155] in RL_5', str(caught.exception))
            self.assertEqual(self._live_ordered_state(reader), before)

            # 3) both legitimate documents still load at their own points, and the
            #    refused attempts left the earned files byte-identical.
            self.assertEqual(pathlib.Path(journey_path).read_bytes(), journey_bytes)
            genuine = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            genuine.resume(journey_path)
            self.assertEqual(genuine.level, 'l2_1')
            self.assertEqual(genuine.target, (233, 155))
            back = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
            back.resume(self._earned_ordered_return(base, name='ret2.json')[1])
            self.assertEqual(back.level, 'l2_2_1')
            self.assertEqual(back.party.members, ('L2_1.P143_Zemfira',))

    def test_an_ordered_form_refuses_a_non_empty_committed_block(self):
        import json as _json
        import tempfile

        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, 'runs')) as base:
            session, journey_path, document = self._earned_ordered_journey(base)
            returned = self._earned_ordered_return(base, name='ret.json')[2]
            # A VALID numeric committed population: this is the shape the shared
            # owner decoder accepts, so a sibling parser rejection cannot satisfy
            # the assertion — only the whole-population guard can.
            numeric = {'L2_1.P143_Zemfira': 1.0, 'Hero': 2.0}
            self.assertEqual(set(numeric.values()), {1.0, 2.0})

            for label, form, path_name in (
                    ('journey', _json.loads(_json.dumps(document)), journey_path),
                    ('returned', _json.loads(_json.dumps(returned)), None)):
                form['committed'] = dict(numeric)
                path = os.path.join(base, 'committed-%s.json' % label)
                pathlib.Path(path).write_text(_json.dumps(form), encoding='utf-8')
                reader = PlacedTerminalSession(level='l2_2_1', target=(110, 63))
                before = self._live_ordered_state(reader)
                with self.assertRaises(PlacedSessionRefused) as caught:
                    reader.resume(path)
                self.assertIn('closed empty committed population', str(caught.exception))
                self.assertEqual(self._live_ordered_state(reader), before)
            self.assertFalse(os.path.exists(os.path.join(base, 'committed-save.json')))

            # The writer refuses the same population before any byte is written,
            # in BOTH ordered forms, and the earned files keep their exact bytes.
            earned = pathlib.Path(journey_path).read_bytes()
            session.committed = dict(numeric)
            before = self._live_ordered_state(session)
            refused = os.path.join(base, 'committed-save.json')
            with self.assertRaises(PlacedSessionRefused) as caught:
                session.save(refused)
            self.assertIn('closed empty committed population', str(caught.exception))
            self.assertFalse(os.path.exists(refused))
            self.assertEqual(self._live_ordered_state(session), before)
            self.assertEqual(pathlib.Path(journey_path).read_bytes(), earned)
            # the RETURNED writer refuses too, with its own untouched file.
            # Travel first: the speaker transition consumes `committed` as entry
            # inputs, so the injected population is cleared here and set only
            # after the transition settles.
            session.committed = {}
            session.travel_to('L2_2_1')
            session.select_speaker_by_id('L2_1.P143_Zemfira')
            session.dismiss()
            session.party = HeroParty(('L2_1.P143_Zemfira',))
            session.committed = dict(numeric)
            returned_before = self._live_ordered_state(session)
            returned_path = os.path.join(base, 'committed-return.json')
            with self.assertRaises(PlacedSessionRefused) as caught:
                session.save(returned_path)
            self.assertIn('closed empty committed population', str(caught.exception))
            self.assertFalse(os.path.exists(returned_path))
            self.assertEqual(self._live_ordered_state(session), returned_before)
            self.assertEqual(pathlib.Path(journey_path).read_bytes(), earned)
            session.committed = {}
            # With the population cleared the same session saves the journey again.
            again = os.path.join(base, 'returned-again.json')
            session.save(again)
            again_doc = _json.loads(pathlib.Path(again).read_text(encoding='utf-8'))
            self.assertEqual(again_doc['schema'], 7)
            self.assertEqual(again_doc['party'], ['L2_1.P143_Zemfira'])
            self.assertEqual(again_doc['committed'], {})

    def test_atlas_marks_only_an_exact_pin_and_never_fuzzily_matches(self):
        from host_data import pak_data_dir
        from pak_reader import Pak
        import sound_map
        pins = sound_map.load_locimages(
            Pak(os.path.join(pak_data_dir(), 'scripts.pak')))
        level = pins[0][0]
        folded = PlacedTerminalSession(level=level.lower())
        out = io.StringIO()
        folded.print_atlas(out)
        self.assertIn('exact pin: level=%s' % level, out.getvalue())
        for near in (level + ' ', ' ' + level, level + 'x', level[:-1]):
            if near.lower() == level.lower():
                continue
            session = PlacedTerminalSession(level=near)
            out = io.StringIO()
            session.print_atlas(out)
            self.assertNotIn('exact pin: level=%s' % level, out.getvalue())
            self.assertIn('no exact pin for this level', out.getvalue())


if __name__ == '__main__':
    unittest.main(verbosity=2)
