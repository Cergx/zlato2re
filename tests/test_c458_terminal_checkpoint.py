"""C458: bind the post-terminal Commander boundary and Save refusal."""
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
     'earned-schema26.journey', '1', 7637),
    ('branch7635', 'runs/iteration2588-c457/branch7635/'
     'earned-schema26.journey', '2', 4526),
)
OUTPUT = 'runs/iteration2589-c458'


class TestC458TerminalCheckpoint(unittest.TestCase):
    def test_terminal_state_and_save_refusal(self):
        os.makedirs(os.path.join(ROOT, OUTPUT), exist_ok=True)
        for label, document, branch_choice, terminal in DOCUMENTS:
            original = os.path.join(ROOT, document)
            session = PlacedTerminalSession('l10_1', (14, 142), allow_tk=True)
            session.walk_enable()
            session.walk_load_post_8390_position(original)
            out = io.StringIO()
            commands = ['open', 'choose 2', 'choose ' + branch_choice,
                        'choose 1', 'inspect']
            if label == 'branch7634':
                commands += ['dismiss']
            commands += ['inspect']
            output = os.path.join(OUTPUT, 'try-%s.journey' % label)
            commands += ['save ' + output, 'inspect', 'quit']
            session.run(io.StringIO('\n'.join(commands) + '\n'), out)
            lines = out.getvalue().splitlines()
            refused = [line for line in lines
                       if 'paid Hero owner is not exactly 812=995 and 532=1'
                       in line]
            self.assertEqual(len(refused), 1)
            checks = [json.loads(line[line.index('{"identity"'):])
                      for line in lines if '{"identity"' in line]
            self.assertEqual(len(checks), 3)
            self.assertEqual(checks[-2], checks[-1])
            for check in checks:
                self.assertEqual(sorted((row['item_reference'], row['amount'])
                                        for row in check['current_owner']['items']),
                                 [(532, 2), (812, 995)])
            self.assertFalse(os.path.exists(os.path.join(ROOT, output)))
            self.assertEqual(terminal, 7637 if label == 'branch7634' else 4526)
            self.assertIsNone(session.view)
            self.assertFalse(session.last_reply in (7634, 7635))


if __name__ == '__main__':
    unittest.main()
