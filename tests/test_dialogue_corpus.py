"""Dialogue container corpus conformance as a suite regression.

555 .cs files read pak-direct from scripts.pak (not the disposable tree):
every header holds, pass-1 reaches end-of-buffer within a 2-byte native
slop (4 files stop 1-2 bytes early: pass stream ends, nodes populate
clean), pass-2 yields nodes on all 555 with zero stray sentinels.

The 2-byte slop is a measured native shape (3x gap-2, 1x gap-1), not a
tolerance invention: the pass-1 advance is record-strided, so a file
whose payload does not land exactly on size stops at the last record
boundary. Asserting exact equality would fail 4 real shipped files.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from cs_reader import check_header, pass1_scan, pass2_populate  # noqa: E402
from pak_reader import Pak  # noqa: E402

SLOP = 2


class TestDialogueCorpus(unittest.TestCase):

    def test_all_cs_conform_with_measured_slop(self):
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        keys = [k for k in sp.by_name if k.endswith('.cs')]
        self.assertEqual(len(keys), 555)
        hdr = p1 = p2 = clean = 0
        short = []
        for k in keys:
            buf = sp.read(k)
            check_header(buf)
            hdr += 1
            _recs, end = pass1_scan(buf)
            size = int.from_bytes(buf[:4], 'little')
            if end >= size - SLOP:
                p1 += 1
            if end < size - SLOP:
                short.append(k)
            nodes = pass2_populate(buf)
            self.assertTrue(nodes, k)
            p2 += 1
            stray = sum(1 for nd in nodes if nd.tag == 0xFFFFFFFF)
            self.assertEqual(stray, 0, k)
            clean += 1
        self.assertEqual(hdr, 555)
        self.assertEqual(p1, 555, short[:5])
        self.assertEqual(p2, 555)
        self.assertEqual(clean, 555)


if __name__ == '__main__':
    unittest.main(verbosity=2)
