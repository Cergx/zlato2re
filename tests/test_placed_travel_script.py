"""Exact packaged source-exit selection in ordinary placed travel (RE-C194).

`travel <target-level> [<script-name>]` must constrain the packaged edge by BOTH
identifiers, use that edge's own named entry, refuse mismatches before any state
change, and keep bare-target travel unchanged.
"""
import io
import json
import os
import sys
import unittest
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

import placed_session  # noqa: E402
from placed_session import PlacedSessionRefused  # noqa: E402
from placed_terminal import PlacedTerminalSession  # noqa: E402
from travel import EntryPoint, LevelExit  # noqa: E402


def _run(session, script):
    out = io.StringIO()
    code = session.run(stdin=io.StringIO(script), stdout=out)
    return code, out.getvalue()


def _state(session):
    return json.loads(json.dumps({
        'level': session.level, 'target': list(session.target),
        'entry_point': session.entry_point, 'party': session.party_json(),
        'committed': session.committed, 'view': session.view,
    }))


class TravelScriptSelectionTest(unittest.TestCase):
    def _l10_1(self):
        session = PlacedTerminalSession(level='l10_1', target=(210, 125))
        _run(session, '7629\ndismiss\n')
        return session

    def test_explicit_script_selects_the_same_packaged_edge_as_the_bare_target(self):
        bare = self._l10_1()
        bare_entry = bare.travel_to('L10_2')
        explicit = self._l10_1()
        entry = explicit.travel_to('L10_2', 'tg_exit_L10_2.scr')
        self.assertEqual(entry, bare_entry)
        self.assertEqual(entry['script_name'], 'tg_exit_L10_2.scr')
        self.assertEqual(entry['name'], 'L10_2_e_L10_1')
        self.assertEqual((entry['x'], entry['y'], entry['direction']), (26, 277, 7))
        self.assertEqual(_state(explicit), _state(bare))

    def test_cli_prints_the_selected_script_and_keeps_the_bare_form(self):
        session = self._l10_1()
        _code, text = _run(session, 'dismiss\ntravel L10_2 tg_exit_L10_2.scr\n'
                                    'travel L10_1\nquit\n')
        self.assertIn('Travelled to l10_2 entry=L10_2_e_L10_1 x=26 y=277 '
                      'direction=7 script=tg_exit_L10_2.scr', text)
        self.assertIn('Travelled to l10_1 entry=L10_1_e_L10_2', text)
        self.assertIn('script=tg_exit_L10_1.scr', text)

    def test_exit_listing_prints_standalone_commands_accepted_unchanged(self):
        session = self._l10_1()
        listing = io.StringIO()
        session.print_exits(listing)
        text = listing.getvalue()
        self.assertNotRegex(text, r'travel \S+ script=')
        commands = [line.strip() for line in text.splitlines()
                    if line.strip().startswith('travel ')]
        self.assertTrue(commands)
        for command in commands:
            parts = command.split()
            self.assertEqual(len(parts), 3, command)
            self.assertEqual(parts[0], 'travel')
        outward = next(c for c in commands if c.split()[1] == 'L10_2')
        fresh = self._l10_1()
        code, output = _run(fresh, 'dismiss\n%s\nquit\n' % outward)
        self.assertEqual(code, 0)
        self.assertIn('Travelled to l10_2 entry=L10_2_e_L10_1', output)

    def test_late_entry_failure_writes_no_partial_listing(self):
        session = self._l10_1()
        stream = io.StringIO()
        calls = []
        real = __import__('travel').destination_entry_point

        def late(pak, edge):
            calls.append(edge)
            if len(calls) == 2:
                raise OSError('late packaged entry read')
            return real(pak, edge)

        with patch('placed_terminal.destination_entry_point', side_effect=late):
            with self.assertRaises(OSError):
                session.print_exits(stream)
        self.assertEqual(stream.getvalue(), '')
        self.assertEqual(len(calls), 2)
        retry = io.StringIO()
        session.print_exits(retry)
        self.assertIn('travel L10_2', retry.getvalue())
        self.assertIn('entry=L10_2_e_L10_1', retry.getvalue())

    def test_same_basename_in_another_source_level_uses_that_levels_own_entry(self):
        # l10_1 and l10_1_4 both own tg_exit_L10_2.scr; the packaged copies differ
        # in their entry literal, so the source level decides the destination entry.
        session = PlacedTerminalSession(level='l10_1_4', target=(29, 40))
        entry = session.travel_to('L10_2', 'tg_exit_L10_2.scr')
        self.assertEqual(entry['name'], 'L10_2_e_L10_1_4')
        self.assertEqual(entry['source_level'], 'l10_1_4')
        self.assertNotEqual(entry['name'], 'L10_2_e_L10_1')

    def test_mismatched_foreign_unknown_and_casefolded_scripts_refuse_unchanged(self):
        session = self._l10_1()
        before = _state(session)
        cases = [
            # (target, script, refusal fragment)
            ('L10_2', 'tg_exit_NOPE.scr', 'no packaged outgoing script tg_exit_NOPE.scr from l10_1'),
            # a real packaged script, but of l10_2 (foreign source), not an l10_1 edge
            ('L10_1', 'tg_exit_L10_1.scr', 'no packaged outgoing script tg_exit_L10_1.scr from l10_1'),
            # a real l10_1 edge paired with another real l10_1 edge's target
            ('L10_2', 'tg_exit_L10_5.scr', 'tg_exit_L10_5.scr from l10_1 does not lead to L10_2'),
            # no substring/casefold guessing for the script token
            ('L10_2', 'tg_exit_l10_2.scr', 'no packaged outgoing script tg_exit_l10_2.scr from l10_1'),
            ('L10_2', 'tg_exit_L10_2', 'no packaged outgoing script tg_exit_L10_2 from l10_1'),
        ]
        for target, script, fragment in cases:
            with self.subTest(target=target, script=script):
                with self.assertRaises(PlacedSessionRefused) as raised:
                    session.travel_to(target, script)
                self.assertIn(fragment, str(raised.exception))
                self.assertEqual(_state(session), before)

    def test_cli_arity_and_refusals_leave_the_session_unchanged(self):
        control = self._l10_1()
        _run(control, 'dismiss\nquit\n')
        session = self._l10_1()
        code, text = _run(
            session,
            'dismiss\ntravel\ntravel L10_2 tg_exit_L10_2.scr extra\n'
            'travel L10_2 tg_exit_L10_5.scr\nquit\n')
        self.assertEqual(code, 0)
        self.assertEqual(
            text.count('use travel <target-level> [<script-name>]; state unchanged.'), 2)
        self.assertIn('does not lead to L10_2; state unchanged.', text)
        self.assertEqual(session.level, 'l10_1')
        self.assertIsNone(session.entry_point)
        self.assertEqual(_state(session), _state(control))

    def test_explicit_travel_source_fault_restores_and_the_identical_command_retries(self):
        session = self._l10_1()
        before = _state(session)
        with patch.object(placed_session, 'destination_entry_point',
                          side_effect=ValueError('injected travel source failure')):
            with self.assertRaises(ValueError):
                session.travel_to('L10_2', 'tg_exit_L10_2.scr')
        self.assertEqual(_state(session), before)
        entry = session.travel_to('L10_2', 'tg_exit_L10_2.scr')   # the SAME command
        self.assertEqual(entry['name'], 'L10_2_e_L10_1')
        self.assertEqual(session.level, 'l10_2')

    def test_c356_sef_only_l10_1_4_edge_is_exact_and_fault_retryable(self):
        session = PlacedTerminalSession(level='l10_2', target=(158, 283))
        before = _state(session)
        for target, script in (
                ('l10_1_4', 'tg_exit_L10_1.scr'),
                ('l10_1', 'tg_exit_L10_1_4.scr'),
                ('l10_1_4', 'tg_exit_l10_1_4.scr')):
            with self.subTest(target=target, script=script):
                with self.assertRaises(PlacedSessionRefused):
                    session.travel_to(target, script)
                self.assertEqual(_state(session), before)

        # Walking binds the parent l10_1 geometry for this SEF-only sublevel
        # (admitted 2026-12-14): the exact edge travels in walk mode; the
        # SEF contract still governs the nonwalking path below.
        session.walk_mode = True
        walked = session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
        self.assertEqual(walked['name'], 'L10_1_4_e_L10_2')
        self.assertEqual(session.level, 'l10_1_4')
        session = PlacedTerminalSession(level='l10_2', target=(158, 283))
        self.assertEqual(_state(session), before)

        class FlakySef:
            def __init__(self, pak):
                self.pak = pak
                self.sef = 'levels\\single\\l10_1_4\\l10_1_4.sef'
                self.fail_at = 3
                self.reads = 0

            @property
            def by_name(self):
                return self.pak.by_name

            def read(self, name):
                if name == self.sef:
                    self.reads += 1
                    if self.reads == self.fail_at:
                        raise OSError('injected SEF source failure')
                return self.pak.read(name)

        session.levels = FlakySef(session.levels)
        with self.assertRaises(PlacedSessionRefused) as raised:
            session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
        self.assertIn('SEF destination source refused: injected SEF source failure',
                      str(raised.exception))
        self.assertEqual(_state(session), before)
        entry = session.travel_to('l10_1_4', 'tg_exit_L10_1_4.scr')
        self.assertEqual(entry['name'], 'L10_1_4_e_L10_2')
        self.assertEqual((entry['x'], entry['y'], entry['direction']), (52, 60, 0))
        self.assertEqual(session.level, 'l10_1_4')
        self.assertEqual(session.target, (52, 60))
        self.assertEqual(session.speaker_rows()[0]['person_id'],
                         'L10.P551_Debted_Woman')

    def test_successful_travel_retires_the_source_preview_but_refusal_preserves_it(self):
        session = PlacedTerminalSession(level='l2_1', target=(233, 155))
        session.open()
        session.choose(4293)
        preview = session.trade_preview
        self.assertIsNotNone(preview)
        self.assertEqual(preview['person_id'], 'L2_1.P55_Korchma_Trader1')

        with self.assertRaises(PlacedSessionRefused):
            session.travel_to('L2_2_1', 'tg_exit_L2_1.scr')
        self.assertIs(session.trade_preview, preview)
        self.assertEqual(session.closed_view.get('kind'), 'placed_close')

        session.travel_to('L2_2_1', 'tg_exit_L2_2_1.scr')
        self.assertIsNone(session.trade_preview)
        self.assertIsNone(session.closed_view)
        self.assertIsNone(session.last_reply)
        self.assertFalse(session.delivery.active)
        stream = io.StringIO()
        with self.assertRaises(PlacedSessionRefused):
            session.print_trade_page(1, stream)
        self.assertEqual(stream.getvalue(), '')

        # The carried progression is separate: return through a packaged edge
        # and re-earn the source preview without Restart.
        session.travel_to('L2_1', 'tg_exit_L2_1.scr')
        session.select_speaker(233, 155)
        session.choose(4293)
        self.assertIsNotNone(session.trade_preview)
        stream = io.StringIO()
        session.print_trade_page(1, stream)
        self.assertIn('page 1/21', stream.getvalue())
        self.assertIn('[1] MON_1_0_1', stream.getvalue())

    def test_selector_uses_both_identifiers_when_exits_are_synthetically_parallel(self):
        # SYNTHETIC selector guard only: the packaged graph has no parallel
        # same-source/same-target edges, so this is not a packaged-data claim.
        edge_a = LevelExit('l10_1', 'tg_a.scr', 'L10_2', 'ENTRY_A')
        edge_b = LevelExit('l10_1', 'tg_b.scr', 'L10_2', 'ENTRY_B')
        received = []

        def destination(_pak, edge):
            received.append(edge)
            return EntryPoint(edge.entry, 1, 2, 3)

        session = self._l10_1()
        with patch.object(placed_session, 'load_exits',
                          return_value=((edge_a, edge_b), ())), \
                patch.object(placed_session, 'destination_entry_point',
                             side_effect=destination):
            with self.assertRaises(PlacedSessionRefused) as raised:
                session.travel_to('L10_2')
            self.assertIn('multiple packaged outgoing edges', str(raised.exception))
            self.assertEqual(received, [])
            entry = session.travel_to('L10_2', 'tg_b.scr')
        self.assertEqual(received, [edge_b])
        self.assertEqual(entry['name'], 'ENTRY_B')
        self.assertEqual(entry['script_name'], 'tg_b.scr')


if __name__ == '__main__':
    unittest.main()
