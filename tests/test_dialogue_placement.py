"""Placed-dialogue surface conformance.

Every SEF person row that carries an authored dialogue key is the game's own
placement-driven entry point: the dialogue member is named by that key, not by a
script command (the server's 20-command registry has no per-NPC start command;
dialogues are cached at startup and evicted when a person dies).

This test holds the measured surface, so a repack or a constructor change that
silently drops or invents reachable dialogues fails here instead of surfacing as
"this NPC does nothing".
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from dialogue_entry import DialogueEntryError, dialogue_member_for_key  # noqa: E402
from pak_reader import Pak  # noqa: E402
from sef_text import level_inhabitants  # noqa: E402

#: Measured 2026-11-02 over the packaged levels and scripts.
EXPECTED_PERSONS = 1427
EXPECTED_WITH_KEY = 1245
EXPECTED_RESOLVED = 863
EXPECTED_BARE_KEYS = 20
EXPECTED_BARE_SPLIT = {0: 2, 1: 10, 2: 6, 4: 1, 5: 1}


class TestDialoguePlacement(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.levels = Pak(os.path.join(BASE, 'levels.pak'))
        cls.scripts = Pak(os.path.join(BASE, 'scripts.pak'))
        by_stem = {}
        for name in cls.scripts.by_name:
            if name.lower().endswith('.cs'):
                by_stem.setdefault(name.lower().split('\\')[-1], []).append(name)
        cls.by_stem = by_stem
        persons, with_key, resolved, bare = 0, 0, 0, set()
        for member in cls.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(cls.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                persons += 1
                key = row[4]
                if not key:
                    continue
                with_key += 1
                try:
                    if dialogue_member_for_key(key) in cls.scripts.by_name:
                        resolved += 1
                except DialogueEntryError:
                    bare.add(key)
        cls.measured = (persons, with_key, resolved, bare)

    def test_control_the_scan_actually_sees_people(self):
        """A blind SEF walk would report zero persons and pass everything else."""
        persons, _with_key, _resolved, _bare = self.measured
        self.assertGreater(persons, 0)

    def test_measured_surface_is_unchanged(self):
        persons, with_key, resolved, bare = self.measured
        self.assertEqual(persons, EXPECTED_PERSONS)
        self.assertEqual(with_key, EXPECTED_WITH_KEY)
        self.assertEqual(resolved, EXPECTED_RESOLVED)
        self.assertEqual(len(bare), EXPECTED_BARE_KEYS)

    def test_bare_keys_split_and_are_ambiguous_where_they_are(self):
        """Bare keys are refused by construction, not by missing data."""
        _persons, _with_key, _resolved, bare = self.measured
        split = {}
        for key in bare:
            count = len(self.by_stem.get(key.lower() + '.cs', []))
            split[count] = split.get(count, 0) + 1
        self.assertEqual(split, EXPECTED_BARE_SPLIT)
        # The port refuses them explicitly rather than guessing a scene.
        for key in list(bare)[:5]:
            with self.assertRaises(DialogueEntryError):
                dialogue_member_for_key(key)


if __name__ == '__main__':
    unittest.main(verbosity=2)
