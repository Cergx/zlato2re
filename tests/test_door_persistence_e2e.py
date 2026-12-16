"""door_sklad end-to-end persistence through the ordinary terminal path.

Entry into L1_3 is the ordinary resume of the checked-in farewell walk
fixture (tests/fixtures/farewell-l1_3.journey, installed from the c255 Tk
journey save-path artifact
runs/c255-acq-20261120T112944Z-11160-320800/save-shots/c319-farewell.journey
of 2026-11-20). Every phase is a separate OS process; the save writes go
through the documented `save` command and the resumes through the
documented `--resume-checkpoint` startup. No internal setter imitates a
save or load result, and each phase asserts the exact positions and
passability outcomes of the resumed state:

1. open the door by interaction, pass through the doorway, save;
2. new process: resume, continue, close the door, prove the closed door
   blocks the exit, save;
3. new process: resume, prove the closed door persisted (blocked), reopen
   it by interaction and leave through the doorway.
"""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = [sys.executable, '-m', 'replay.placed_terminal']
FIXTURE = os.path.join(ROOT, 'tests', 'fixtures', 'farewell-l1_3.journey')
OUT = os.path.join(ROOT, 'runs', 'door-persistence-e2e')


def run(argv, commands, timeout=300):
    return subprocess.run(BASE + argv, cwd=ROOT, text=True, input=commands,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout)


class DoorPersistenceE2ETest(unittest.TestCase):
    def test_open_pass_save_resume_close(self):
        os.makedirs(OUT, exist_ok=True)
        phase1 = os.path.join(OUT, 'phase1.json')
        phase2 = os.path.join(OUT, 'phase2.json')

        first = run(['--resume-checkpoint', FIXTURE, '--walk'],
                    'status\n'
                    'door door_sklad\n'
                    'status\n'
                    'walk 1 1 8\n'
                    'status\n'
                    'save %s\n'
                    'quit\n' % phase1)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertNotIn('Refused', first.stdout)
        self.assertIn('Walker: x=3342 y=643 cell=278,71', first.stdout)
        self.assertIn('door_sklad=open (interact)', first.stdout)
        self.assertIn('Walker batch: completed=8 requested=8; '
                      'Walker: x=3138 y=1057 cell=261,117', first.stdout)
        self.assertIn('Saved', first.stdout)
        with open(phase1, encoding='utf-8') as stream:
            saved1 = json.load(stream)
        self.assertEqual((saved1['walker']['x'], saved1['walker']['y']),
                         (3138, 1057))
        self.assertEqual(saved1['walker']['doors'], {'door_sklad': 1})

        second = run(['--resume-checkpoint', phase1, '--walk'],
                     'status\n'
                     'walk 1 1 4\n'
                     'status\n'
                     'door door_sklad\n'
                     'status\n'
                     'walk -1 -1 12\n'
                     'status\n'
                     'save %s\n'
                     'quit\n' % phase2)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertNotIn('Refused', second.stdout)
        # The resumed process starts exactly at the saved position.
        self.assertIn('Walker: x=3138 y=1057 cell=261,117', second.stdout)
        self.assertIn('Walker batch: completed=4 requested=4; '
                      'Walker: x=3186 y=1093 cell=265,121', second.stdout)
        self.assertIn('door_sklad=closed (interact)', second.stdout)
        # Closed door: the exit batch stops blocked before the doorway.
        self.assertIn('Walker batch: completed=1 requested=12 '
                      'stopped=blocked; Walker: x=3090 y=1021 cell=257,113',
                      second.stdout)
        self.assertIn('Saved', second.stdout)
        with open(phase2, encoding='utf-8') as stream:
            saved2 = json.load(stream)
        self.assertEqual((saved2['walker']['x'], saved2['walker']['y']),
                         (3090, 1021))
        self.assertIn(saved2['walker'].get('doors'), (None, {}))

        third = run(['--resume-checkpoint', phase2, '--walk'],
                    'status\n'
                    'walk -1 -1 6\n'
                    'status\n'
                    'door door_sklad\n'
                    'status\n'
                    'walk -1 -1 6\n'
                    'status\n'
                    'quit\n')
        self.assertEqual(third.returncode, 0, third.stderr)
        self.assertNotIn('Refused', third.stdout)
        # The closed door persisted across the process boundary.
        self.assertIn('Walker: x=3090 y=1021 cell=257,113', third.stdout)
        self.assertIn('Walker batch: completed=0 requested=6 stopped=blocked',
                      third.stdout)
        self.assertIn('door_sklad=open (interact)', third.stdout)
        self.assertIn('Walker batch: completed=6 requested=6; '
                      'Walker: x=3018 y=967 cell=251,107', third.stdout)
        with open(os.path.join(OUT, 'door-persistence.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'phase1': {'walker': [3138, 1057],
                                 'doors': {'door_sklad': 1}},
                       'phase2': {'walker': [3090, 1021],
                                  'doors': None,
                                  'blocked_exit': [1, 12]},
                       'phase3': {'blocked_exit': [0, 6],
                                  'reopened_pass': [6, 6],
                                  'final': [3018, 967]}},
                      stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')


if __name__ == '__main__':
    unittest.main()
