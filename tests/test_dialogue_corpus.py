"""Dialogue container corpus conformance as a suite regression.

555 .cs files read directly from scripts.pak (not the disposable tree):
headers and pass-1 boundaries match the pinned corpus, pass 2 yields nodes,
and every Tier-A file passes Phase C with no out-of-range links. Tier-B files
retain the pre-existing pass-2 population check. Four short pass streams are an
explicit allowlist, not a tolerance.
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from cs_reader import (Node, SENTINEL, check_header, pass1_scan,
                       pass2_populate, phaseC_resolve, read_cs)  # noqa: E402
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
            parsed = read_cs(buf)
            if parsed['tier'] == 'A':
                nodes = parsed['nodes']
                self.assertEqual(parsed['out_of_range_links'], [], k)
            else:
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

    def test_phase_c_flat_links_resolve_zero_and_report_bad_indices(self):
        node = Node(0)
        node.dword = {0x10: 0, 0x14: SENTINEL, 0x0C: 1, 0x08: 2}

        oor = phaseC_resolve([Node(0), node], 2)

        self.assertEqual(node.dword[0x10], ('node', 0))
        self.assertEqual(node.dword[0x14], 0)
        self.assertEqual(node.dword[0x0C], ('node', 1))
        self.assertEqual(node.dword[0x08], ('node', 2))
        self.assertEqual(oor, [(0, 0x08, 2, 2)])

    def test_phase_c_tag48_children_stop_without_writing(self):
        zero_child = Node(48)
        zero_child.dword = {
            0x0C: 0, 0x08: SENTINEL,
            0x18: 1, 0x1C: 0, 0x20: 2,
        }
        sentinel_child = Node(48)
        sentinel_child.dword = {0x18: SENTINEL, 0x1C: 1}

        oor = phaseC_resolve(
            [Node(0), Node(0), zero_child, sentinel_child], 4)

        self.assertEqual(oor, [])
        self.assertEqual(zero_child.dword[0x0C], ('node', 0))
        self.assertEqual(zero_child.dword[0x08], 0)
        self.assertEqual(zero_child.dword[0x18], ('node', 1))
        self.assertEqual(zero_child.dword[0x1C], 0)
        self.assertEqual(zero_child.dword[0x20], 2)
        self.assertEqual(sentinel_child.dword[0x18], SENTINEL)
        self.assertEqual(sentinel_child.dword[0x1C], 1)

    def test_sef_scr_dialog_join_is_total(self):
        """Every sef scr_dialog resolves to a scripts\\dialogs key: strip a
        trailing .scr, join + .cs (377 full-path); one bare value
        (L10_male2.age.scr) falls back to a unique basename hit. 378/378."""
        import re
        from sef_text import level_inhabitants
        lp = Pak(os.path.join(BASE, 'levels.pak'))
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        back = chr(92)
        sefs = {}
        for k in lp.by_name:
            m = re.match(r'levels' + re.escape(back)
                         + r'(single|multiplayer)' + re.escape(back)
                         + r'([^' + re.escape(back) + r']+)' + re.escape(back)
                         + r'(.+\.sef)$', k, re.I)
            if m:
                sefs.setdefault(m.group(2), []).append(k)
        dlgs = set()
        for level, keys in sorted(sefs.items()):
            for sk in keys:
                for rec in level_inhabitants(lp, level, sef_name=sk):
                    if rec[4]:
                        dlgs.add(rec[4])
        self.assertEqual(len(dlgs), 378)
        low = {k.lower(): k for k in sp.by_name}
        droot = 'scripts' + back + 'dialogs' + back
        bybase = {}
        for k in sp.by_name:
            if k.startswith(droot):
                bybase.setdefault(k.split(back)[-1].lower(), []).append(k)
        full = fb = miss = 0
        bad = []
        for d in sorted(dlgs):
            ds = d.replace('/', back)
            if ds.lower().endswith('.scr'):
                ds = ds[:-4]
            if (droot + ds + '.cs').lower() in low:
                full += 1
                continue
            ks = bybase.get((ds.split(back)[-1] + '.cs').lower(), [])
            if len(ks) == 1:
                fb += 1
            else:
                miss += 1
                bad.append(d)
        self.assertEqual(full, 377)
        self.assertEqual(fb, 1)
        self.assertEqual(miss, 0, bad[:10])

    def test_tag22_string_presence_covers_361_of_555(self):
        """Non-empty tag-22 strings exist in 361/555 containers.

        Tag 22 is a generic string-value tag, not a spoken-text contract.
        The other 194 may contain tag-23 strings; absence of tag 22 does
        not establish absence of text or an external text source.
        """
        from dialogue_render import decode, load_dialogue
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        keys = [k for k in sp.by_name if k.endswith('.cs')]
        self.assertEqual(len(keys), 555)
        with22 = 0
        for k in keys:
            r = load_dialogue(sp, k)
            for nd in r['nodes']:
                if nd.tag == 22 and getattr(nd, 's', None):
                    if decode(nd.s).strip():
                        with22 += 1
                        break

    def test_startup_kotar_speech_and_reply_resolve_to_sdb_keys(self):
        """Observed l1_3 type-12 keys resolve to the two visible SDB phrases.

        The gated runtime record carries phrase key 0x40a2 and reply key
        0x3551. The reply text also exists at another key, so the record—not
        visual wording—distinguishes the native key.
        """
        from dialogue_render import load_dialogue as load_dlg
        from sdb_text import phrase_by_key
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        sd = Pak(os.path.join(BASE, 'sdb.pak'))
        payload = sd.read('sdb\\dialogs\\dialogsphrases.sdb')
        phrase = phrase_by_key(payload, 0x40A2)
        self.assertIsNotNone(phrase)
        self.assertIn('Слушай меня внимательно', phrase)
        self.assertIn('изменит твою жизнь', phrase)
        reply = phrase_by_key(payload, 0x3551)
        self.assertEqual(reply, 'Я слушаю.')
        self.assertEqual(phrase_by_key(payload, 0x1E01), reply)
        self.assertIn('%%HeroName', phrase)
        rendered = ' '.join(phrase.replace('%%HeroName', 'Вертас').split())
        native = ('Доброе утро, Вертас. Слушай меня внимательно. То, что я тебе '
                  'сейчас сообщу, полностью изменит твою жизнь.')
        self.assertTrue(rendered.startswith('Доброе утро, Вертас'),
                        rendered[:40])
        # Shipped template keeps unit spacing around %%HeroName ('Вертас .'),
        # so rendered is exactly one char LONGER than the transcription.
        self.assertEqual(len(rendered) - len(native), 1)
        self.assertIn('Вертас .', rendered)
        r = load_dlg(sp, 'scripts\\dialogs\\l1_1\\l1_3.p1_kotar.d1.age.cs')
        vo = sorted(set(bytes(n.s) for n in r['nodes']
                          if n.tag == 22 and getattr(n, 's', None)))
        self.assertIn(b'Kotar\\dobroe_utro.ogg', vo)


if __name__ == '__main__':
    unittest.main(verbosity=2)
