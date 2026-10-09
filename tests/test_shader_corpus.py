"""Shader corpus conformance as a suite regression (from replay/test_shader_corpus.py).

2502 .ssh files parse from scripts.pak with every block named and zero
unknown tags. Promoted so a parser change that drops a tag or misnames a
block fails here instead of silently narrowing the audio contract.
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

from pak_reader import Pak  # noqa: E402
from shader_script import BLOCK_NAMES, parse_shader  # noqa: E402


class TestShaderCorpus(unittest.TestCase):

    def test_all_ssh_parse_with_known_blocks_and_no_unknown_tags(self):
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        keys = [k for k in sp.by_name if k.lower().endswith('.ssh')]
        self.assertEqual(len(keys), 2502)
        bad_block = 0
        unknown = 0
        overflow = 0
        for k in keys:
            s = parse_shader(sp.read(k))
            if s.block not in BLOCK_NAMES:
                bad_block += 1
            unknown += len(s.unknown_tags)
            overflow += s.wave_capacity_overflow
        self.assertEqual(bad_block, 0)
        self.assertEqual(unknown, 0)
        self.assertEqual(overflow, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
