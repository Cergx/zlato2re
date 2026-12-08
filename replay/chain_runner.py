"""Weapon-chain runner (slot0-source full chain), headless port.

Owns the slot0 snapshot loader, the speaker tokens and the
gw0->4->2060 walk used by the terminal legs test and the scenario
demo (one copy; tests import from replay, never the reverse).
"""
from __future__ import annotations

import copy
import hashlib
import os
from pathlib import Path

from automation.host_paths import resolve_host_path
from replay.dialogue_entry import (_load_world, hero_item_counts,
                                   hero_parameters, level_person_names,
                                   packaged_item_grants)
from replay.pak_reader import Pak
from replay.placed_terminal import PlacedTerminalSession
from replay.save_reader import load_vars

D382 = 'L1_2.P382_Weaponary_Leader'
KOTAR = 'L1_3.P1_Kotar'
ZAV = 'L1.P618_Svet_1Zav'


def slot0_snapshot():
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


def chain_session(target, committed=None, counts=None):
    """A fresh slot0-source placed session for the weapon chain."""
    session = PlacedTerminalSession(
        level='l1_3', target=target,
        source_snapshot=copy.deepcopy(slot0_snapshot()))
    session.committed.update(committed or {})
    session.counts.update(counts or {})
    return session


def play_weapon_chain(session=None, sink=None):
    """Walk gw0->4 in one session; returns the session (bow+arrows).

    sink, when given, receives every select/choose result view (the
    demo uses it to collect deferred RS_AddExp amounts).
    """
    s = session if session is not None else chain_session((208, 49))
    steps = (([D382], (2036, 2038, 2043)), ([D382], (924,)),
             ([KOTAR], (12829, 12932)), ([D382], (254,)),
             ([ZAV], (10800, 2068, 2075)))
    for tokens, replies in steps:
        emit = s.select_speaker_tokens(tokens)
        if sink is not None:
            sink(emit)
        for reply in replies:
            emit = s.choose(reply)
            if sink is not None:
                sink(emit)
        if tokens == [D382] and replies == (254,):
            s.dismiss()
    return s
