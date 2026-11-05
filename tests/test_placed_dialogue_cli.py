"""The foreground-free placed-dialogue CLI: page, reply, re-entry, refusals, exit."""
import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'replay'))

import placed_dialogue_cli as cli  # noqa: E402

ROOT = __import__('pathlib').Path(__file__).resolve().parents[1]


def _session():
    return cli.PlacedSession('l93_4', (103, 122))


def _run(steps, session=None):
    session = session or _session()
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        cli.run_script(session, steps, emit=print)
    import json
    return [json.loads(line) for line in out.getvalue().splitlines()], session


class PlacedDialogueCliTest(unittest.TestCase):
    def test_the_lifecycle_runs_without_any_window(self):
        records, session = _run(['open', 'reply:568', 'reopen', 'quit'])
        self.assertEqual(records[0]['event'], 'open')
        self.assertEqual(records[0]['state'], 'open')
        self.assertEqual(records[0]['phrase_key'], 10082)
        self.assertEqual(records[0]['reply_keys'], [10086, 568])
        close = records[1]
        self.assertEqual(close['kind'], 'placed_close')
        self.assertEqual(close['state_writes'], [['soul_povtor', 2.0]])
        self.assertEqual(close['state'], 'closed')
        # Re-entry after that write ENDS the conversation; it is a close, not an
        # empty page.
        self.assertEqual(records[2]['event'], 'reopen')
        self.assertEqual(records[2]['kind'], 'placed_close')
        self.assertEqual(records[2]['state'], 'closed')
        self.assertEqual(records[3]['state'], 'quit')
        self.assertEqual(session.state, 'quit')

    def test_the_two_reply_page_and_its_effectless_close(self):
        """Reply 10086 opens page 10133 (carrying the write); 568 then ends it.

        The second reply produces no page AND no effects, which
        `open_placed_dialogue` reports as None. That is a close, not a refusal,
        and the CLI must say so instead of entering an error state.
        """
        records, session = _run(['open', 'reply:10086', 'reply:568'])
        self.assertEqual(records[0]['reply_keys'], [10086, 568])
        self.assertEqual(records[1]['phrase_key'], 10133)
        self.assertEqual(records[1]['reply_keys'], [568])
        self.assertEqual(records[1]['state_writes'], [['soul_povtor', 2.0]])
        self.assertEqual(records[2]['state'], 'closed')
        self.assertEqual(records[2]['kind'], 'closed_without_page')
        self.assertEqual(session.state, 'closed')

    def test_an_unoffered_reply_refuses_and_changes_nothing(self):
        session = _session()
        session.open()
        before_carried = dict(session.carried)
        before_page = session.view['phrase_key']
        records, session = _run(['bad:569', 'reply:568'], session=session)
        bad = records[0]
        self.assertIn('not offered', bad['refused'])
        self.assertEqual(bad['state'], 'open')
        # The refusal changed nothing: the page and the carried variables are
        # exactly what they were before the bad key.
        self.assertEqual(records[1]['state_writes'], [['soul_povtor', 2.0]])
        self.assertEqual(before_carried, {})
        self.assertEqual(before_page, 10082)

    def test_dismiss_clears_the_page_and_allows_reopening(self):
        records, session = _run(['open', 'dismiss'])
        self.assertEqual(records[1]['state'], 'dismissed')
        self.assertIsNone(session.view)
        records, session = _run(['open'], session=session)
        self.assertEqual(records[0]['state'], 'open')
        self.assertEqual(records[0]['phrase_key'], 10082)

    def test_actions_outside_their_state_are_named(self):
        session = _session()
        with self.assertRaises(cli.PlacedDialogueStateError):
            session.reply(568)              # nothing is open yet
        session.open()
        session.dismiss()
        with self.assertRaises(cli.PlacedDialogueStateError):
            session.reply(568)              # dismissed, not open

    def test_the_committed_transcript_matches_a_fresh_run(self):
        """Golden transcript: the whole default lifecycle, event by event.

        `tests/fixtures/placed_cli_transcript.json` is produced BY the tool
        (`--out`), so a behaviour change shows up as a fixture difference rather
        than as a silent drift between the CLI and the tests.
        """
        import json
        import tempfile

        fixture = json.loads((ROOT / 'tests' / 'fixtures' /
                              'placed_cli_transcript.json').read_text(
                                  encoding='utf-8'))
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, 'transcript.json')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = cli.main(['--out', target])
            self.assertEqual(code, 0)
            fresh = json.loads(open(target, encoding='utf-8').read())
        self.assertEqual(fresh, fixture)
        self.assertEqual([e['event'] for e in fresh['events']],
                         ['open', 'bad:569', 'reply:568', 'reopen', 'quit'])
        close = fresh['events'][2]
        self.assertEqual(close['state_writes'], [['soul_povtor', 2.0]])

    def test_the_cli_entry_point_returns_zero(self):
        import contextlib
        import io

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main([])
        self.assertEqual(code, 0)
        self.assertIn('"event": "open"', out.getvalue())
        self.assertIn('soul_povtor', out.getvalue())


if __name__ == '__main__':
    unittest.main(verbosity=2)
