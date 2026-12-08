"""Cast entry point anchor tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

import os

from automation.host_paths import resolve_host_path
from pe_map import load
from replay.cast_entrypoints import CONSUMER_VA, LOOKUP_VA


class CastEntrypointsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = os.fspath(resolve_host_path('authoritative_zlato2'))
        cls.image = load(os.path.join(base, 'Server.dll'))

    def test_lookup_mapped_with_frame(self):
        offset = self.image.va2off(LOOKUP_VA)
        self.assertEqual(self.image.data[offset:offset + 3].hex(' '),
                         '55 8b ec')

    def test_consumer_mapped(self):
        offset = self.image.va2off(CONSUMER_VA)
        self.assertEqual(self.image.data[offset:offset + 1].hex(), '56')


if __name__ == '__main__':
    unittest.main()
