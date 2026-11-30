"""C458: strict post-terminal Commander checkpoint round-trip."""
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from placed_terminal import PlacedTerminalSession  # noqa: E402

DOCUMENTS = (
    ('branch7634', 'runs/iteration2588-c457/branch7634/'
     'earned-schema26.journey', '1', 7634, 7637),
    ('branch7635', 'runs/iteration2588-c457/branch7635/'
     'earned-schema26.journey', '2', 7635, 4526),
)
OUTPUT = 'runs/iteration2590-c458'


def _rows(session):
    return sorted((item.item_reference, item.amount)
                  for item in session.hero_owner.current_owner.items)


class TestC458TerminalCheckpoint(unittest.TestCase):
    def test_terminal_save_and_strict_fresh_load(self):
        os.makedirs(os.path.join(ROOT, OUTPUT), exist_ok=True)
        for label, document, branch_choice, branch, terminal in DOCUMENTS:
            source = os.path.join(ROOT, document)
            output = os.path.join(OUTPUT, 'terminal-%s.journey' % label)
            session = PlacedTerminalSession('l10_1', (14, 142), allow_tk=True)
            session.walk_enable()
            session.walk_load_post_8390_position(source)
            commands = ['open', 'choose 2', 'choose ' + branch_choice,
                        'choose 1']
            if label == 'branch7634':
                commands.append('dismiss')
            commands += ['save ' + output, 'inspect', 'quit']
            out = io.StringIO()
            session.run(io.StringIO('\n'.join(commands) + '\n'), out)
            with open(source, 'rb') as stream:
                source_bytes = stream.read()
            self.assertIn('Saved ', out.getvalue())
            self.assertNotIn('Refused:', out.getvalue())
            with open(output, 'rb') as stream:
                written = stream.read()
            payload = json.loads(written)
            self.assertEqual(payload['schema'], 26)
            self.assertEqual(payload['boundary'], 'terminal_closed')
            self.assertEqual(payload['terminal_reply'], terminal)
            self.assertEqual(payload['branch'], branch)
            self.assertEqual(_rows(session), [(532, 2), (812, 995)])
            with open(source, 'rb') as stream:
                self.assertEqual(stream.read(), source_bytes)

            fresh = PlacedTerminalSession('l10_1', (14, 142), allow_tk=True)
            fresh.walk_enable()
            fresh.walk_load_post_8390_position(output)
            self.assertIsNone(fresh.view)
            self.assertEqual(fresh.last_reply, terminal)
            self.assertEqual(_rows(fresh), [(532, 2), (812, 995)])
            with open(source, 'rb') as stream:
                self.assertEqual(stream.read(), source_bytes)
            self.assertEqual(fresh.quest_requests, session.quest_requests)
            self.assertEqual(fresh.script_owners, session.script_owners)
            bad = dict(payload, terminal_reply=(
                7637 if terminal == 4526 else 4526))
            bad_path = os.path.join(OUTPUT, 'bad-%s.journey' % label)
            with open(bad_path, 'wb') as stream:
                stream.write(json.dumps(bad, sort_keys=True,
                                        ensure_ascii=False).encode('utf-8'))
            refused = PlacedTerminalSession('l10_1', (14, 142), allow_tk=True)
            refused.walk_enable()
            with self.assertRaisesRegex(Exception,
                                        'terminal boundary does not match'):
                refused.walk_load_post_8390_position(bad_path)
            with open(output, 'rb') as stream:
                self.assertEqual(stream.read(), written)


if __name__ == '__main__':
    unittest.main()
