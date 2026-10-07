"""Dialogue container corpus conformance as a suite regression.

555 .cs files read pak-direct from scripts.pak (not the disposable tree):
every header holds, pass-1 reaches end-of-buffer exactly except 4 named
shipped files that stop 1-2 bytes early (pass stream ends at the last
record boundary, nodes populate clean), pass-2 yields nodes on all 555
with zero stray sentinels.

The allowlist is explicit, not a tolerance: any NEW short file fails,
and any allowlisted file that drifts from its pinned gap fails.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from cs_reader import check_header, pass1_scan, pass2_populate  # noqa: E402
from pak_reader import Pak  # noqa: E402

# Measured 2026-10-07: pass-1 advance is record-strided, so a file whose
# payload does not land exactly on size stops at the last record boundary.
# Keyed by pak-internal path suffix, value = size - end in bytes.
SHORT_ALLOWLIST = {
    'l29_1.p478_escort_leader.d478.age.cs': 2,
    'l9.p610_5alivecitizen.d610.age.cs': 2,
    'l9_3.p433_docks_ghost.d433.age.cs': 1,
    'l50.p166_varuh.d166.age.cs': 2,
}


class TestDialogueCorpus(unittest.TestCase):

    def test_all_cs_conform_with_pinned_shorts(self):
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        keys = [k for k in sp.by_name if k.endswith('.cs')]
        self.assertEqual(len(keys), 555)
        hdr = exact = p2 = clean = 0
        seen_shorts = {}
        for k in keys:
            buf = sp.read(k)
            check_header(buf)
            hdr += 1
            _recs, end = pass1_scan(buf)
            size = int.from_bytes(buf[:4], 'little')
            short = k.split('\\')[-1]
            if end > size:
                self.fail('pass-1 overshoot: %s end=%d size=%d'
                          % (k, end, size))
            if end == size:
                exact += 1
            elif short in SHORT_ALLOWLIST:
                self.assertEqual(size - end, SHORT_ALLOWLIST[short], k)
                seen_shorts[short] = seen_shorts.get(short, 0) + 1
            else:
                self.fail('pass-1 underrun outside allowlist: %s gap=%d'
                          % (k, size - end))
            nodes = pass2_populate(buf)
            self.assertTrue(nodes, k)
            p2 += 1
            stray = sum(1 for nd in nodes if nd.tag == 0xFFFFFFFF)
            self.assertEqual(stray, 0, k)
            clean += 1
        self.assertEqual(hdr, 555)
        self.assertEqual(exact, 551)
        self.assertEqual(seen_shorts, {s: 1 for s in SHORT_ALLOWLIST})
        self.assertEqual(p2, 555)
        self.assertEqual(clean, 555)


if __name__ == '__main__':
    unittest.main(verbosity=2)
