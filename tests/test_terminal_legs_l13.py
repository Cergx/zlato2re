"""Weapon-chain legs through the placed terminal (rows 15/18).

Slot0-source sessions; only the inter-leg linkage is seeded per leg.
The full chain gw0->4->2060 completes in ONE session
(test_full_chain_one_session). Voiced grants publish with audio
dropped (unclaimed); party/tribe/person mixes still refused.
"""
import copy
import hashlib
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from automation.host_paths import resolve_host_path
from dialogue_entry import (_load_world, hero_item_counts, hero_parameters,
                             level_person_names, packaged_item_grants)
from pak_reader import Pak
from placed_terminal import PlacedTerminalSession
from save_reader import load_vars

D382 = 'L1_2.P382_Weaponary_Leader'
KOTAR = 'L1_3.P1_Kotar'
ZAV = 'L1.P618_Svet_1Zav'


def _slot0_snapshot():
    """A slot0 source snapshot (area L1_3 is ambiguous 3-ways, so the
    configured resolver cannot select it; same loaders, explicit save)."""
    base = Path(os.fspath(resolve_host_path('authoritative_zlato2')))
    payload = (base / 'Saves' / 'slot0.sav').read_bytes()
    world = _load_world(payload)[1]
    pak_root = Path(os.fspath(resolve_host_path('pak_data_dir')))
    return {
        'identity': hashlib.sha256(payload).hexdigest(),
        'derived_identity': 'slot0-manual',
        'save_identity': {'number': 0, 'file_name': 'slot0.sav',
                          'area_key': 'L1_3'},
        'file_name': 'slot0.sav',
        'rows': load_vars(world)[1],
        'counts': hero_item_counts(world, Pak(str(pak_root / 'sdb.pak'))),
        'session': {
            'hero_sheet_parameters': hero_parameters(world),
            'item_grants': packaged_item_grants(
                Pak(str(pak_root / 'scripts.pak'))),
            'level_persons': level_person_names(
                Pak(str(pak_root / 'levels.pak'))),
            'dialog_enabled': {2: 100.0}, 'day_night': 1.0,
            'days_from_beginning': None, 'random_seed': None},
    }


def _session(target, committed=None, counts=None):
    session = PlacedTerminalSession(
        level='l1_3', target=target,
        source_snapshot=copy.deepcopy(_slot0_snapshot()))
    session.committed.update(committed or {})
    session.counts.update(counts or {})
    return session


class TerminalLegsTest(unittest.TestCase):
    def test_leg1_request(self):
        s = _session((208, 49))
        v = s.select_speaker_tokens([D382])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (2033, (2034, 2036)))
        v = s.choose(2036)
        self.assertEqual(v['phrase_key'], 2037)
        v = s.choose(2038)
        self.assertEqual(v['phrase_key'], 274)
        v = s.choose(2043)
        self.assertEqual(v['kind'], 'placed_close')
        self.assertEqual(s.committed['L1_Svetlograd_n1_GetWeapon'], 1.0)

    def test_leg2_revisit(self):
        s = _session((208, 49), {'L1_Svetlograd_n1_GetWeapon': 1.0})
        v = s.select_speaker_tokens([D382])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (2055, (924,)))
        v = s.choose(924)
        self.assertEqual(v['kind'], 'placed_close')

    def test_leg3_open_and_intro(self):
        s = _session((284, 68), {'L1_Svetlograd_n1_GetWeapon': 1.0})
        v = s.select_speaker_tokens([KOTAR])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (12803, (12826, 12829)))
        v = s.choose(12826)
        self.assertEqual(v['kind'], 'placed_close')

    def test_leg3_grant_publishes(self):
        # Was refused by the item+audio ownership gate; audio is
        # unclaimed/dropped, so voiced grants publish (party/tribe/
        # person still refused).
        s = _session((284, 68), {'L1_Svetlograd_n1_GetWeapon': 1.0})
        s.select_speaker_tokens([KOTAR])
        v = s.choose(12829)
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (12991, (12932,)))
        self.assertEqual(s.committed['L1_Svetlograd_n1_GetWeapon'], 2.0)

    def test_leg4_handover(self):
        s = _session((208, 49), {'L1_Svetlograd_n1_GetWeapon': 2.0,
                                 'Weaponary_Leader_povtor': 1.0},
                     {'QST_1_0_1': 1})
        v = s.select_speaker_tokens([D382])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (163, (168, 254)))
        v = s.choose(254)
        self.assertEqual(v['phrase_key'], 2059)
        self.assertEqual(s.committed['L1_Svetlograd_n1_GetWeapon'], 3.0)

    def test_leg5_warehouse_grant(self):
        s = _session((276, 114), {'L1_Svetlograd_n1_GetWeapon': 3.0,
                                  'item': 1.0, 'intel': 10.0},
                     {'QST_1_0_1': 1})
        v = s.select_speaker_tokens([ZAV])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (2061, (2063, 10800)))
        v = s.choose(10800)
        self.assertEqual(v['phrase_key'], 49)
        v = s.choose(2068)
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (2117, (2075,)))
        v = s.choose(2075)
        self.assertEqual(v['kind'], 'placed_close')
        self.assertEqual(s.committed['L1_Svetlograd_n1_GetWeapon'], 4.0)

    def test_leg6_farewells(self):
        for povtor, phrase, reply in ((1, 2060, 1590), (2, 170, 184)):
            s = _session((208, 49), {'L1_Svetlograd_n1_GetWeapon': 4.0,
                                     'Weaponary_Leader_povtor': float(povtor)},
                         {'QST_1_0_1': 1})
            v = s.select_speaker_tokens([D382])
            self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                             (phrase, (reply,)))

    def test_snapshot_rows_equal_bt_vars(self):
        from replay.bt_vars import load_vars
        from save_reader import load_world
        snap = _slot0_snapshot()
        world = load_world(
            (ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Saves'
             / 'slot0.sav').read_bytes())[1]
        start = world.find(b'BT_VARS')
        oracle = load_vars(world[start:world.find(b'BT_', start + 8)])
        rows = {name: value for name, value, *_ in snap['rows']}
        self.assertEqual(rows, oracle)

    def test_full_chain_one_session(self):
        # Row 15 complete: gw0->1->2->3->4->2060 in ONE slot0-source
        # session (paper granted, handed over, bow granted). Audio
        # rides dropped (unclaimed); party/tribe/person still refused.
        s = _session((208, 49))
        s.select_speaker_tokens([D382])
        s.choose(2036)
        s.choose(2038)
        s.choose(2043)
        self.assertEqual(s.committed['L1_Svetlograd_n1_GetWeapon'], 1.0)
        v = s.select_speaker_tokens([D382])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (2055, (924,)))
        s.choose(924)
        v = s.select_speaker_tokens([KOTAR])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (12803, (12826, 12829)))
        self.assertIsNone(s.hero_owner)
        v = s.choose(12829)
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (12991, (12932,)))
        s.choose(12932)
        self.assertEqual(s.committed['L1_Svetlograd_n1_GetWeapon'], 2.0)
        paper = [(item.item_reference, item.amount) for item in
                 s.hero_owner.current_owner.items]
        self.assertIn((971, 1), paper)
        v = s.select_speaker_tokens([D382])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (163, (168, 254)))
        v = s.choose(254)
        self.assertEqual(v['phrase_key'], 2059)
        self.assertEqual(s.committed['L1_Svetlograd_n1_GetWeapon'], 3.0)
        # Authored: the handover emits no removal, so the paper persists
        # (graph quirk or design; the session stays faithful).
        kept = [(item.item_reference, item.amount) for item in
                s.hero_owner.current_owner.items]
        self.assertIn((971, 1), kept)
        s.dismiss()
        v = s.select_speaker_tokens([ZAV])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (2061, (2063, 10800)))
        before = [(item.item_reference, item.amount) for item in
                  s.hero_owner.current_owner.items]
        self.assertNotIn((713, 1), before)
        self.assertNotIn((919, 50), before)
        # The grant commits when page 2117 displays (on choose(2068)),
        # not on the 2075 close: effects ride publication, not close.
        s.choose(10800)
        v = s.choose(2068)
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (2117, (2075,)))
        v = s.choose(2075)
        self.assertEqual(v['kind'], 'placed_close')
        self.assertEqual(s.committed['L1_Svetlograd_n1_GetWeapon'], 4.0)
        grant = [(item.item_reference, item.amount) for item in
                 s.hero_owner.current_owner.items]
        self.assertIn((713, 1), grant)
        self.assertIn((919, 50), grant)
        v = s.select_speaker_tokens([D382])
        self.assertEqual((v['phrase_key'], tuple(v['reply_keys'])),
                         (2060, (1590,)))


if __name__ == '__main__':
    unittest.main()
