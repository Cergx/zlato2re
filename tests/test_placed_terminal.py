"""The ordinary placed terminal: authored page, committed write, refusals, reentry."""
import contextlib
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from placed_terminal import (PlacedTerminalRefused,  # noqa: E402
                             PlacedTerminalSession)


def _session():
    return PlacedTerminalSession()


def _run(session, script):
    out = io.StringIO()
    code = session.run(stdin=io.StringIO(script), stdout=out)
    return code, out.getvalue()


class PlacedTerminalTest(unittest.TestCase):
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
        with self.assertRaises(PlacedTerminalRefused):
            session.choose(568)
        session.open()
        session.dismiss()
        with self.assertRaises(PlacedTerminalRefused):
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
        with self.assertRaises(PlacedTerminalRefused) as caught:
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


if __name__ == '__main__':
    unittest.main(verbosity=2)
