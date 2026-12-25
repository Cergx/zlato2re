"""Foreground-free ordinary placed-dialogue terminal (PORT_ONLY calculated play).

Run with ``python -m replay.placed_terminal``. It is the line consumer for a
packaged placed person: it resolves the target from the level record, opens the
person's authored page, publishes it through the shared
`present_placed_dialogue` path, commits the reply's returned variable writes to
the live session exactly once, and prints the authored phrase and replies.

This is calculated PORT_ONLY dialogue input: the packaged page, replies, carried
variables and text are real, while native actor admission, proximity, movement,
timing, audio and native RNG/persistence are **not** claimed.

Commands (see `help` in the session):
    <row number>      select that authored reply
    inspect           the live session, committed overrides and publication
    dismiss           close the current page without answering
    walk/status       opt-in --walk l10_1 debug movement and nearest readout
    open              re-open the target (source-derived reentry)
    help / quit       help, or close the session (EOF also exits cleanly)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_REPLAY = os.path.dirname(os.path.abspath(__file__))
if _REPLAY not in sys.path:
    sys.path.insert(0, _REPLAY)

from dialogue_entry import DialogueEntryError  # noqa: E402
from cs_dialogue import (D_QUEST_COMPLETE, RS_STAGE_COMPLETE,  # noqa: E402
                         RS_STAGE_ENABLE,
                         RS_STORYLINE_ENABLE, RS_QUEST_ENABLE,
                         UnsupportedDialogueScript)
from item_catalog import (ItemTemplateError, packaged_item_description,  # noqa: E402
                          packaged_item_name)
from inventory import (UnsupportedInventory, apply_person_item_moves,
                       technical_item_references)  # noqa: E402
from replay.trade_snapshot import (MERCHANT_REGISTRY,  # noqa: E402
                                   P662_INVENTORY_REFERENCE,
                                   P662_MERCHANT_PERSON_ID,
                                   P662_MERCHANT_POSITION,
                                   P662_SELLER_OWNER_KEY,
                                   TRADE_BUYER_OWNER_KEY,
                                   TRADE_INVENTORY_REFERENCE,
                                   TRADE_MERCHANT_PERSON_ID,
                                   TRADE_MERCHANT_POSITION,
                                   TRADE_SELLER_OWNER_KEY, TradeSnapshot,
                                   TradeSnapshotError)
from game_clock import GameClock  # noqa: E402
from host_data import pak_data_dir  # noqa: E402
from quest_registration import (DiaryRegistrations, QuestCatalog,  # noqa: E402
                                QuestRegistrations,
                                UnsupportedQuestRegistration)
from kotar_session import drain_calculated_quest_registrations  # noqa: E402
from pak_reader import Pak, PakError  # noqa: E402
from travel import (active_trigger_anchors, destination_entry_point,  # noqa: E402
                    exits_from, load_exits)
import placed_checkpoint  # noqa: E402
from placed_session import (DEFAULT_LEVEL, DEFAULT_TARGET, POLICY,  # noqa: E402
                            PlacedSession, PlacedSessionRefused,
                            PlacedSessionWalkedRefused, admitted_party)

QUEST_REQUEST_NAMES = {
    D_QUEST_COMPLETE: 'RS_QuestComplete',
    RS_STORYLINE_ENABLE: 'RS_StorylineEnable',
    RS_STAGE_ENABLE: 'RS_StageEnable',
    RS_QUEST_ENABLE: 'RS_QuestEnable',
    RS_STAGE_COMPLETE: 'RS_StageComplete',
}
QUEST_REQUEST_TWO_ARGUMENT = frozenset((RS_STAGE_ENABLE, RS_QUEST_ENABLE,
                                        RS_STAGE_COMPLETE))


class _ReloadingPak:
    """Fault-injection wrapper that re-reads one explicit package path per read."""

    def __init__(self, path):
        self.path = path

    @property
    def by_name(self):
        return Pak(self.path).by_name

    @property
    def entries(self):
        return Pak(self.path).entries

    def __contains__(self, name):
        return name in self.by_name

    def read(self, name):
        return Pak(self.path).read(name)


WALK_DESTINATIONS = ('l10_1', 'l10_2', 'l2_1', 'l2_2_1', 'l1_2', 'l1_1', 'l1_3')
WALK_EDGE_DESTINATIONS = {
    ('l10_1', 'tg_exit_L10_5.scr', 'l10_5'),
    ('l10_5', 'tg_exit_L10_1.scr', 'l10_1'),
    ('l10_5', 'tg_exit_L21_2.scr', 'l21_2'),
    ('l21_2', 'tg_exit_L10_5.scr', 'l10_5'),
    ('l10_2', 'tg_exit_L10_2_1.scr', 'l10_2_1'),
    ('l10_1', 'tg_exit_L10_1_1.scr', 'l10_1_1'),
    ('l10_1', 'tg_exit_L10_2.scr', 'l10_2'),
    ('l10_2_1', 'tg_exit_L21_2.scr', 'l21_2'),
    ('l21_2', 'tg_exit_L10_2_1.scr', 'l10_2_1'),
    ('l10_2_1', 'tg_exit_L10_2.scr', 'l10_2'),
    ('l10_2', 'tg_exit_L10_1.scr', 'l10_1'),
    ('l10_2', 'tg_exit_L10_1_4.scr', 'l10_1_4'),
    ('l3_1', 'tg_exit_L3_3.scr', 'l3_3'),
    ('l3_1', 'tg_exit_L3_2.scr', 'l3_2'),
    ('l3_2', 'tg_exit_L3_1.scr', 'l3_1'),
    ('l3_2', 'tg_exit_L3_3.scr', 'l3_3'),
    ('l3_3', 'tg_exit_L3_1.scr', 'l3_1'),
    ('l3_3', 'tg_exit_L3_2.scr', 'l3_2'),
    ('l3_3', 'tg_exit_L3_3_3.scr', 'l3_3_3'),
    ('l3_3', 'tg_exit_L3_3_4.scr', 'l3_3_4'),
    ('l3_3', 'tg_exit_L3_3_5.scr', 'l3_3_5'),
    ('l3_1', 'tg_exit_L3_1_3.scr', 'l3_1_3'),
    ('l3_1', 'tg_exit_L3_1_4.scr', 'l3_1_4'),
    ('l3_1', 'tg_exit_L3_1_2.scr', 'l3_1_2'),
    ('l3_2', 'tg_exit_L3_2_1.scr', 'l3_2_1'),
    ('l3_2', 'tg_exit_L3_2_2.scr', 'l3_2_2'),
    ('l3_2', 'tg_exit_L3_2_3.scr', 'l3_2_3'),
    ('l13_1', 'tg_exit_L13_1_1.scr', 'l13_1_1'),
    ('l13_1', 'tg_exit_L13_2.scr', 'l13_2'),
    ('l13_1', 'tg_exit_L13_1_2.scr', 'l13_1_2'),
    ('l10_1', 'tg_exit_RL_24.scr', 'rl_24'),
    ('rl_24', 'tg_exit_RL_40.scr', 'rl_40'),
    ('rl_24', 'tg_exit_L10_1.scr', 'l10_1'),
    ('rl_40', 'tg_exit_L41.scr', 'l41'),
    ('rl_40', 'tg_exit_RL_24.scr', 'rl_24'),
    ('l41', 'tg_exit_L14_1.scr', 'l14_1'),
    ('l41', 'tg_exit_RL_40.scr', 'rl_40'),
    ('l14_1', 'tg_exit_L41.scr', 'l41'),
    ('l14_1', 'tg_exit_L14_2.scr', 'l14_2'),
    ('l11_1', 'tg_exit_L11_2.scr', 'l11_2'),
    ('l9_1', 'tg_exit_L9_2.scr', 'l9_2'),
    ('l9_2', 'tg_exit_L9_2_3.scr', 'l9_2_3'),
    ('l9_2', 'tg_exit_L9_2_1.scr', 'l9_2_1'),
    ('l9_2', 'tg_exit_L9_3.scr', 'l9_3'),
    ('l9_2', 'tg_exit_L9_1.scr', 'l9_1'),
    ('l9_3', 'tg_exit_L9_3_2.scr', 'l9_3_2'),
    ('l9_3', 'tg_exit_L9_2.scr', 'l9_2'),
    ('l9_3', 'tg_exit_L9_3_4.scr', 'l9_3_4'),
    ('l2_1', 'tg_exit_L2_1_2.scr', 'l2_1_2'),
    ('l2_1', 'tg_exit_L2_1_4.scr', 'l2_1_4'),
    ('l2_1', 'tg_exit_L57.scr', 'l57'),
    ('l57', 'tg_exit_L2_1.scr', 'l2_1'),
    ('l4_1', 'tg_exit_L4_2.scr', 'l4_2'),
    ('l4_2', 'tg_exit_L4_2_2.scr', 'l4_2_2'),
    ('l4_2', 'tg_exit_L4_1.scr', 'l4_1'),
    ('l4_2', 'tg_exit_L4_2_1.scr', 'l4_2_1'),
    ('l4_2', 'tg_exit_L4_2_3.scr', 'l4_2_3'),
    ('l5_1', 'tg_exit_L5_2.scr', 'l5_2'),
    ('l6_1', 'tg_exit_L6_2.scr', 'l6_2'),
    ('l7_1', 'tg_exit_L7_2.scr', 'l7_2'),
    ('l7_2', 'tg_exit_L7_1.scr', 'l7_1'),
    ('l7_1', 'tg_exit_L7_2_9.scr', 'l7_2_9'),
    ('l7_1', 'tg_exit_L7_1_2.scr', 'l7_1_2'),
    ('l7_1', 'tg_exit_L7_2_1.scr', 'l7_2_1'),
    ('l7_2', 'tg_exit_L7_2_3.scr', 'l7_2_3'),
    ('l7_2', 'tg_exit_L7_2_10.scr', 'l7_2_10'),
    ('l7_2', 'tg_exit_L7_2_4.scr', 'l7_2_4'),
    ('l7_2', 'tg_exit_L7_2_5.scr', 'l7_2_5'),
    ('l7_2', 'tg_exit_L7_2_2.scr', 'l7_2_2'),
    ('l12_1', 'tg_exit_L12_2.scr', 'l12_2'),
    ('l12_2', 'tg_exit_L12_3.scr', 'l12_3'),
    ('l12_3', 'tg_exit_L12_2.scr', 'l12_2'),
    ('l12_2', 'tg_exit_L12_2_4.scr', 'l12_2_4'),
    ('l12_2', 'tg_exit_L12_2_1.scr', 'l12_2_1'),
    ('l12_2', 'tg_exit_L12_2_3.scr', 'l12_2_3'),
    ('l12_2', 'tg_exit_L12_1.scr', 'l12_1'),
    ('l12_3', 'tg_exit_L12_3_1.scr', 'l12_3_1'),
    ('l12_3', 'tg_exit_L12_3_2.scr', 'l12_3_2'),
    ('l12_3', 'tg_exit_L12_2_2.scr', 'l12_2_2'),
    ('l42', 'tg_exit_L42_1.scr', 'l42_1'),
    ('l19', 'tg_exit_L19_4.scr', 'l19_4'),
    ('l19', 'tg_exit_L19_2.scr', 'l19_2'),
    ('l1_2', 'tg_exit_L1_2_2.scr', 'l1_2_2'),
    # RE-C665 r2 (2986): asset36 native trip bound (carrier + door leg);
    # geometry parent tl2 via SEF pack fallback (no own .lvl).
    ('l1_2', 'tg_exit_L1_2_6.scr', 'l1_2_6'),
    # RE-C665 r2 (2987): asset45 native trip bound (door_reshetka);
    # geometry parent tl29 via SEF pack fallback (no own .lvl).
    ('l1_2', 'tg_exit_L1_2_10.scr', 'l1_2_10'),
    # RE-C665 r2 (2988): asset26 native trip bound (door_high);
    # geometry parent tl19 via SEF pack fallback (no own .lvl).
    ('l1_2', 'tg_exit_L1_2_1.scr', 'l1_2_1'),
    # RE-C666 (2991): reverse on-foot return bound natively
    # (interior door_to_street passage + active-pixel step);
    # source geometry tl29 via SEF pack fallback.
    ('l1_2_10', 'tg_exit_L1_2.scr', 'l1_2'),
    # RE-C666 (2992): reverse on-foot return bound natively
    # (interior door_1 passage + active step (774,704));
    # source geometry tl19 via SEF pack fallback.
    ('l1_2_1', 'tg_exit_L1_2.scr', 'l1_2'),
    # RE-C666 (2993): reverse on-foot return bound natively
    # (closed-phase feet control fired directly; shop interior
    # landing not pinned); source geometry l7_2_1 (own .lvl).
    ('l1_2_2', 'tg_exit_L1_2.scr', 'l1_2'),
    # RE-C664 corrective (2981): exact feet-entry edges whose native
    # firing is bound (C655 asset23, C657 asset1, C659 asset42,
    # C660 asset39, C662 asset49); admitted only as exact tuples.
    ('l1_2', 'tg_exit_L1_2_8.scr', 'l1_2_8'),
    ('l1_2', 'tg_exit_L1_2_4.scr', 'l1_2_4'),
    ('l1_2', 'tg_exit_L1_2_5.scr', 'l1_2_5'),
    ('l25_2', 'tg_exit_L25_1.scr', 'l25_1'),
    ('l25_1', 'tg_exit_L25_2.scr', 'l25_2'),
    ('l14_2', 'tg_exit_L14_1.scr', 'l14_1'),
    ('l42_1', 'tg_exit_L42.scr', 'l42'),
    ('l19_2', 'tg_exit_L19.scr', 'l19'),
    ('l3_2_1', 'tg_exit_L3_2.scr', 'l3_2'),
    ('l13_1_1', 'tg_exit_L13_1.scr', 'l13_1'),
    ('l9_2_1', 'tg_exit_L9_2.scr', 'l9_2'),
    ('l3_3_3', 'tg_exit_L3_3.scr', 'l3_3'),
    ('l12_3_1', 'tg_exit_L12_3.scr', 'l12_3'),
    ('l3_3_4', 'tg_exit_L3_3.scr', 'l3_3'),
    ('l12_3_2', 'tg_exit_L12_3.scr', 'l12_3'),
    ('l3_3_5', 'tg_exit_L3_3.scr', 'l3_3'),
    ('l13_1_2', 'tg_exit_L13_1.scr', 'l13_1'),
    ('l3_2_2', 'tg_exit_L3_2.scr', 'l3_2'),
    ('l19_4', 'tg_exit_L19.scr', 'l19'),
    ('l3_2_3', 'tg_exit_L3_2.scr', 'l3_2'),
    ('l13_2', 'tg_exit_L13_1.scr', 'l13_1'),
    ('l11_2', 'tg_exit_L11_1.scr', 'l11_1'),
    ('l12_2_2', 'tg_exit_L12_3.scr', 'l12_3'),
    ('l5_2', 'tg_exit_L5_1.scr', 'l5_1'),
    ('l6_2', 'tg_exit_L6_1.scr', 'l6_1'),
    ('l9_2_3', 'tg_exit_L9_2.scr', 'l9_2'),
    ('l7_2_3', 'tg_exit_L7_2.scr', 'l7_2'),
    ('l7_2_4', 'tg_exit_L7_2.scr', 'l7_2'),
    ('l7_2_5', 'tg_exit_L7_2.scr', 'l7_2'),
    ('l7_2_10', 'tg_exit_L7_2.scr', 'l7_2'),
    ('l7_2_2', 'tg_exit_L7_1.scr', 'l7_2'),
    ('l7_1_2', 'tg_exit_L7_1_2.scr', 'l7_1'),
    ('l7_2_1', 'tg_exit_L7_1.scr', 'l7_1'),
    ('l7_2_9', 'tg_exit_L7_1.scr', 'l7_1'),
}


def _centre_line_cells(a, b):
    """Cells crossed from the centre of cell a to the centre of cell b.

    The native executor moves in fractional world coordinates along
    the straight ray between waypoint centres (constant normalized
    direction, retarget at the next centre: FUN_14020444 port in
    ground_movement._select_segment), so the crossed cell on each
    axis is floor(t * delta + 0.5), computed here as
    x0 + floor(j * dx / n + 0.5) in integer arithmetic for both signs.

    Sampling at n = max(|dx|, |dy|) steps catches every MAJOR-axis
    crossing, not every crossed cell: a minor-axis crossing between
    two samples can open a short-lived cell that this unroll omits.
    The exact positive-length crossing set is a superset (28 native
    controls: 663 vs 428 cells, 522 vs 402 samples; the ported
    executor's tick trace explains 494). The sequence is also not
    invariant to speed at waypoint retargets - the per-axis stop
    rounding leaves each vertex off-centre by up to half a tick step
    with a tick-parity-dependent sign, so scaling profile_xy_step by
    0.8 changed 11 of 28 traces (499 vs 494 samples). The model stays
    within one cell of the tick trace at either speed; details in
    evidence/routing-smoothing-recheck-20261216.json.
    """
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = max(abs(dx), abs(dy))
    if not n:
        return []
    return [(a[0] + (2 * j * dx + n) // (2 * n),
             a[1] + (2 * j * dy + n) // (2 * n)) for j in range(1, n + 1)]


# RE-C666 r2 (2996): exact-tuple-selected strict return rule. The
# three natively captured returns (2991-2993) depart on foot only
# when the hero point reaches an actual active mask pixel; ordinary
# exit-go for these edges must goal a reachable unblocked cell
# CENTRE that is itself an active pixel and refuse (no handoff, no
# stored-cell/approach/radius fallback) when it cannot. Selecting
# the rule by exact (source, script, target) tuple membership makes
# the tuples load-bearing: remove one and that edge falls back to
# the generic stored-goal walk. Interior 6 (asset18) stays generic
# PORT_ONLY (no native return bound); the global l1_2 target
# allowance is unchanged.
STRICT_RETURN_EDGES = {
    ('l1_2_10', 'tg_exit_L1_2.scr', 'l1_2'): 5,
    ('l1_2_1', 'tg_exit_L1_2.scr', 'l1_2'): 4,
    ('l1_2_2', 'tg_exit_L1_2.scr', 'l1_2'): 0,
}


def walk_target_supported(source_level, script_name, target_level):
    target = str(target_level).casefold()
    return (target in WALK_DESTINATIONS
            or (str(source_level).casefold(), script_name, target)
            in WALK_EDGE_DESTINATIONS)


def _with_checkpoint_source(load):
    """Use the same bounded payload for source selection and walker validation."""
    from functools import wraps

    @wraps(load)
    def bound(self, path, payload=None, *args, **kwargs):
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        with self._checkpoint_source(payload):
            return load(self, path, payload, *args, **kwargs)
    return bound


class PlacedTerminalSession(PlacedSession):
    """Line consumer with an unconditional Tk-import refusal."""

    def __init__(self, *args, **kwargs):
        allow_tk = kwargs.pop('allow_tk', False)
        if not allow_tk and 'tkinter' in sys.modules:
            raise ValueError(
                'the placed terminal refuses a process that has imported Tk '
                'unless the embedded viewer requests allow_tk')
        super().__init__(*args, **kwargs)
        # This consumer owns the bounded travel-aware journey profile; the
        # graphical l10_1 session keeps refusing it (it must not re-place the
        # displayed scene/target).
        self.allow_journey = True
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()


    def attach_trade_snapshot(self, snapshot):
        """Bind one captured Gryn inventory state pre-input, or at the closed trade boundary."""

        if not isinstance(snapshot, TradeSnapshot):
            raise PlacedSessionRefused('trade snapshot has an unsupported type')
        generated = 'generated_first_entry' in dict(snapshot.provenance)
        pair_ok = (len(snapshot.instances) == 2 and all(
            item.reference == 491 and item.technical_name == 'AXE_2_1_1'
            for item in snapshot.instances))
        gryn_id = (snapshot.merchant_person_id == TRADE_MERCHANT_PERSON_ID
                   and snapshot.merchant_position == TRADE_MERCHANT_POSITION
                   and snapshot.inventory_reference
                   == TRADE_INVENTORY_REFERENCE
                   and snapshot.seller.owner_key == TRADE_SELLER_OWNER_KEY)
        save_derived = 'save_person_inventory' in dict(snapshot.provenance)
        registry_id = any(
            key != 'gryn'
            and snapshot.merchant_person_id == entry['person_id']
            and snapshot.merchant_position == entry['position']
            and snapshot.inventory_reference
            == entry['inventory_reference']
            and snapshot.seller.owner_key == entry['seller_owner_key']
            for key, entry in MERCHANT_REGISTRY.items())
        p662_id = registry_id and (generated or save_derived)
        merchant_level = next(
            (entry['level'] for entry in MERCHANT_REGISTRY.values()
             if entry['person_id'] == snapshot.merchant_person_id
             and tuple(entry['position']) == snapshot.merchant_position),
            None)
        if (self.level.casefold() != merchant_level
                or tuple(self.target) != snapshot.merchant_position
                or snapshot.buyer.owner_key != TRADE_BUYER_OWNER_KEY
                or not (gryn_id or p662_id)
                or not (pair_ok
                        or ((generated or save_derived)
                            and snapshot.instances))):
            raise PlacedSessionRefused(
                'trade snapshot is not a bounded registry merchant capture')
        pristine = (self.view is None and self.closed_view is None
                   and not self.resumed)
        if not pristine:
            # A mid-dialogue PassToTradePanel page (native: the panel opens
            # before the farewell close) binds the same way when its own
            # current preview names this exact merchant capture.
            preview_open = (self.view is not None
                            and self.closed_view is None
                            and self.trade_preview is not None
                            and self.trade_preview.get('person_id')
                            == snapshot.merchant_person_id
                            and tuple(self.trade_preview.get('position') or ())
                            == snapshot.merchant_position
                            and self.trade_preview.get('inventory_reference')
                            == snapshot.inventory_reference)
            if ((self.view is not None and not preview_open)
                    or (self.view is None and (self.closed_view is None
                                               or self.trade_preview is None))):
                raise PlacedSessionRefused(
                    'trade snapshot binds only before session input or at a '
                    'closed Gryn trade boundary with a current preview')
            try:
                # Save-derived stock may carry owned records outside
                # the template preview; presence is enforced per quote.
                if not save_derived:
                    for item in snapshot.instances:
                        snapshot.require_preview(self.trade_preview,
                                                 item.instance_id)
            except TradeSnapshotError as exc:
                raise PlacedSessionRefused(
                    'current trade preview does not match the captured '
                    'Gryn instance: %s' % exc) from exc
        if self.trade_market_initial is not None:
            raise PlacedSessionRefused(
                'trade snapshot cannot replace a market or walking session')
        if pristine and getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused(
                'trade snapshot binds in a walking session only at a closed '
                'Gryn trade boundary with a current preview')
        self.trade_market_initial = snapshot
        self.trade_market = snapshot
        self.trade_receipt = None
        self.trade_snapshot_pending = None

    def arm_trade_snapshot(self, snapshot):
        """Arm one captured Gryn ledger to bind at its matching trade boundary.

        The snapshot pins are validated now; the live scene/merchant identity
        is validated again when the trade preview publishes, so a route that
        starts elsewhere (Kotar, walking) needs no manual trade-bind.
        """
        if not isinstance(snapshot, TradeSnapshot):
            raise PlacedSessionRefused('trade snapshot has an unsupported type')
        generated = 'generated_first_entry' in dict(snapshot.provenance)
        pair_ok = (len(snapshot.instances) == 2 and all(
            item.reference == 491 and item.technical_name == 'AXE_2_1_1'
            for item in snapshot.instances))
        gryn_id = (snapshot.merchant_person_id == TRADE_MERCHANT_PERSON_ID
                   and snapshot.merchant_position == TRADE_MERCHANT_POSITION
                   and snapshot.inventory_reference
                   == TRADE_INVENTORY_REFERENCE
                   and snapshot.seller.owner_key == TRADE_SELLER_OWNER_KEY)
        save_derived = 'save_person_inventory' in dict(snapshot.provenance)
        registry_id = any(
            key != 'gryn'
            and snapshot.merchant_person_id == entry['person_id']
            and snapshot.merchant_position == entry['position']
            and snapshot.inventory_reference
            == entry['inventory_reference']
            and snapshot.seller.owner_key == entry['seller_owner_key']
            for key, entry in MERCHANT_REGISTRY.items())
        p662_id = registry_id and (generated or save_derived)
        if (snapshot.buyer.owner_key != TRADE_BUYER_OWNER_KEY
                or not (gryn_id or p662_id)
                or not (pair_ok
                        or ((generated or save_derived)
                            and snapshot.instances))):
            raise PlacedSessionRefused(
                'trade snapshot is not a bounded registry merchant capture')
        if (self.trade_market_initial is not None
                or self.trade_snapshot_pending is not None):
            raise PlacedSessionRefused(
                'trade snapshot cannot replace a market or walking session')
        self.trade_snapshot_pending = snapshot

    def _after_trade_preview_published(self):
        pending = self.trade_snapshot_pending
        preview = self.trade_preview
        if (pending is None or preview is None
                or self.trade_market_initial is not None):
            return
        merchant_level = next(
            (entry['level'] for entry in MERCHANT_REGISTRY.values()
             if entry['person_id'] == pending.merchant_person_id
             and tuple(entry['position'])
             == pending.merchant_position), None)
        if (self.level.casefold() != merchant_level
                or tuple(self.target) != pending.merchant_position
                or self.area_key != 'RL_5'
                or preview.get('person_id') != pending.merchant_person_id
                or tuple(preview.get('position') or ())
                != pending.merchant_position
                or preview.get('inventory_reference')
                != pending.inventory_reference):
            return
        try:
            self.attach_trade_snapshot(pending)
        except PlacedSessionRefused as exc:
            self.trade_auto_bind_refusal = str(exc)
            return
        self.trade_auto_bound = True

    @staticmethod
    def _trade_owner_reference_counts(owner):
        binding = getattr(owner, 'current_owner', None)
        if binding is None:
            raise PlacedSessionRefused(
                'Hero current-owner projection is unavailable')
        counts = {}
        for item in binding.items:
            if item.amount <= 0:
                raise PlacedSessionRefused(
                    'Hero current-owner contains a non-positive amount')
            counts[item.item_reference] = (
                counts.get(item.item_reference, 0) + item.amount)
        return counts

    @staticmethod
    def _trade_technical_name(reference, names, preferred=None):
        if preferred is not None and names.get(preferred) == reference:
            return preferred
        matches = [name for name, value in names.items()
                   if value == reference]
        if len(matches) != 1:
            raise PlacedSessionRefused(
                'item reference %d has no unique packaged technical key'
                % reference)
        return matches[0]

    def _prepare_trade_hero_owner(self, before, after, instance_id):
        """Prepare the Hero projection privately; install only with both ledgers."""
        if not before.buyer.complete_inventory:
            raise PlacedSessionRefused(
                'captured buyer inventory is incomplete')
        try:
            owner = (self.hero_owner if self.hero_owner is not None
                     else self._owner_init())
            if getattr(owner, 'person_name', None) != 'Hero':
                raise PlacedSessionRefused(
                    'captured trade requires the calculated Hero owner')
            items_pak, sdb = self._owner_paks()
            names = technical_item_references(
                sdb.read(r'sdb\items\tech_names.sdb'))
            expected_before = before.buyer.reference_counts()
            actual = self._trade_owner_reference_counts(owner)
            # Excess over the baseline refuses here; a shortfall (e.g.
            # a fresh Hero owner against a save-derived buyer) is
            # reconciled by the missing-item moves below and verified
            # exactly at the end.
            if (owner.current_owner.money > before.buyer.money
                    or actual.get(before.buyer.wallet_reference, 0)
                    > before.buyer.money):
                raise PlacedSessionRefused(
                    'Hero wallet exceeds the captured buyer baseline')
            if any(amount > expected_before.get(reference, 0)
                   for reference, amount in actual.items()):
                raise PlacedSessionRefused(
                    'Hero inventory has records outside the captured buyer baseline')
            for reference, amount in expected_before.items():
                missing = amount - actual.get(reference, 0)
                if missing < 0:
                    raise PlacedSessionRefused(
                        'Hero inventory exceeds the captured buyer baseline')
                if missing:
                    technical = self._trade_technical_name(reference, names)
                    owner = apply_person_item_moves(
                        owner, ({'person': 'Hero', 'reference': technical,
                                 'amount': missing, 'direction': 'in'},),
                        sdb, items_pak)
            if (self._trade_owner_reference_counts(owner) != expected_before
                    or owner.current_owner.money != before.buyer.money):
                raise PlacedSessionRefused(
                    'Hero owner could not be reconciled to the captured baseline')

            item = before.instance(instance_id)
            if names.get(item.technical_name) != item.reference:
                raise PlacedSessionRefused(
                    'captured item technical key/reference join disagrees')
            wallet_name = self._trade_technical_name(
                before.buyer.wallet_reference, names)
            if after.buyer.money >= before.buyer.money:
                moves = ({'person': 'Hero', 'reference': item.technical_name,
                          'amount': item.amount, 'direction': 'out'},
                         {'person': 'Hero', 'reference': wallet_name,
                          'amount': after.buyer.money - before.buyer.money,
                          'direction': 'in'})
            else:
                moves = ({'person': 'Hero', 'reference': wallet_name,
                          'amount': before.buyer.money - after.buyer.money,
                          'direction': 'out'},
                         {'person': 'Hero', 'reference': item.technical_name,
                          'amount': item.amount, 'direction': 'in'})
            owner = apply_person_item_moves(owner, moves, sdb, items_pak)
            if (self._trade_owner_reference_counts(owner)
                    != after.buyer.reference_counts()
                    or owner.current_owner.money != after.buyer.money):
                raise PlacedSessionRefused(
                    'prepared Hero owner does not match the purchased ledger')
            return owner
        except PlacedSessionRefused:
            raise
        except (UnsupportedInventory, OSError, KeyError, ValueError,
                TypeError, PakError) as exc:
            raise PlacedSessionRefused(
                'captured trade Hero-owner preparation refused: %s' % exc) from exc

    def print_trade_state(self, stream):
        market = self.trade_market
        if market is None:
            raise PlacedSessionRefused('no captured trade snapshot is loaded')
        generated = 'generated_first_entry' in dict(market.provenance)
        kind = 'generated' if generated else 'captured'
        noun = ('Gryn' if market.merchant_person_id
                == TRADE_MERCHANT_PERSON_ID else 'merchant')
        if market.revision == 0:
            print('Trade ledger (PORT_ONLY, %s %s session; not native live '
                  'stock; pre-purchase state is session-only): revision=%d merchant=%s'
                  % (kind, noun, market.revision, market.merchant_person_id), file=stream)
        else:
            print('Trade ledger (PORT_ONLY, %s %s session; not native live '
                  'stock; purchase persists through the trade checkpoint): revision=%d '
                  'merchant=%s'
                  % (kind, noun, market.revision, market.merchant_person_id), file=stream)
        print('  Hero owner=%d wallet=%d inventory=%d/%d ids=%s' %
              (market.buyer.owner_key, market.buyer.money,
               len(market.buyer.inventory_ids), market.buyer.capacity,
               ','.join(str(value) for value in market.buyer.inventory_ids)),
              file=stream)
        print('  %s owner=%d wallet=%d inventory=%d/%d known=%s%s' %
              (noun, market.seller.owner_key, market.seller.money,
               len(market.seller.inventory_ids), market.seller.capacity,
              ','.join('%d@%d x%d' % (row.instance_id, row.reference, row.amount)
                       for row in market.seller.known_records),
              ' seller wallet approximate (first generated 812 stack).'
              if generated else ''), file=stream)
        if self.trade_receipt is not None:
            receipt = self.trade_receipt
            print('  last transfer: instance=%d ref=%d x%d price=%d; '
                  'wallets Hero %d->%d, %s %d->%d%s' %
                  (receipt['instance_id'], receipt['reference'],
                   receipt['quantity'], receipt['total'],
                   receipt['buyer_before'], receipt['buyer_after'], noun,
                   receipt['seller_before'], receipt['seller_after'],
                   ' (seller wallet approximate)' if generated else ''),
                  file=stream)

    def print_trade_quote(self, instance_id, stream):
        if self.trade_market is None:
            raise PlacedSessionRefused('no captured trade snapshot is loaded')
        quote = self.trade_market.quote(self.trade_preview, instance_id)
        item = self.trade_market.instance(instance_id)
        generated = 'generated_first_entry' in dict(self.trade_market.provenance)
        print('%s offer (PORT_ONLY): instance=%d ref=%d quantity=%d '
              'base=%d durability=%d price_skill=%d addon=%s perks=%d '
              'unit_price=%d total=%d Hero_wallet=%d' %
              (('Generated' if generated else 'Captured'),
               quote.instance_id, quote.reference, quote.quantity,
               item.base_price, item.durability, self.trade_market.price_skill,
               self.trade_market.addon_mode, self.trade_market.special_perks,
               quote.unit_price, quote.total, quote.buyer_money), file=stream)
        print('  Valuation is for this captured item instance and current '
              'Gryn preview only; the .inv row supplies identity, not stock.',
              file=stream)

    def buy_trade_instance(self, instance_id, stream):
        if self.trade_market is None:
            raise PlacedSessionRefused('no captured trade snapshot is loaded')
        before = self.trade_market
        preview = self.trade_preview
        updated, receipt = before.buy(preview, instance_id)
        hero_owner = self._prepare_trade_hero_owner(
            before, updated, receipt['instance_id'])
        generated = 'generated_first_entry' in dict(before.provenance)
        noun = ('Gryn' if before.merchant_person_id
                == TRADE_MERCHANT_PERSON_ID else 'merchant')
        noun_cap = 'Gryn' if noun == 'Gryn' else 'Merchant'
        lines = [
            'PORT_ONLY %s %s purchase: instance=%d ref=%d x%d for %d.'
            % (('generated' if generated else 'captured'), noun,
               receipt['instance_id'], receipt['reference'], receipt['quantity'],
               receipt['total']),
            'Wallets: Hero %d->%d; %s %d->%d.'
            % (receipt['buyer_before'], receipt['buyer_after'], noun,
               receipt['seller_before'], receipt['seller_after']),
            'Seller tracked rows after transfer: %s.'
            % ', '.join('%d@%d x%d' % (row.instance_id, row.reference, row.amount)
                        for row in updated.seller.known_records),
        ]
        if generated:
            lines[1] += (' %s wallet approximate (first generated 812 '
                         'stack; consolidation untraced).' % noun_cap)
        self.trade_market = updated
        self.hero_owner = hero_owner
        self.trade_receipt = receipt
        print('\n'.join(lines), file=stream)

    def sell_trade_instance(self, instance_id, stream):
        if self.trade_market is None:
            raise PlacedSessionRefused('no captured trade snapshot is loaded')
        before = self.trade_market
        preview = self.trade_preview
        updated, receipt = before.sell(preview, instance_id)
        hero_owner = self._prepare_trade_hero_owner(
            before, updated, receipt['instance_id'])
        generated = 'generated_first_entry' in dict(before.provenance)
        noun = ('Gryn' if before.merchant_person_id
                == TRADE_MERCHANT_PERSON_ID else 'merchant')
        noun_cap = 'Gryn' if noun == 'Gryn' else 'Merchant'
        lines = [
            'PORT_ONLY %s %s sale: instance=%d ref=%d x%d for %d.'
            % (('generated' if generated else 'captured'), noun,
               receipt['instance_id'], receipt['reference'], receipt['quantity'],
               receipt['total']),
            'Wallets: Hero %d->%d; %s %d->%d.'
            % (receipt['buyer_before'], receipt['buyer_after'], noun,
               receipt['seller_before'], receipt['seller_after']),
            'Seller tracked rows after transfer: %s.'
            % ', '.join('%d@%d x%d' % (row.instance_id, row.reference, row.amount)
                        for row in updated.seller.known_records),
        ]
        if generated:
            lines[1] += (' %s wallet approximate (first generated 812 '
                         'stack; consolidation untraced).' % noun_cap)
        self.trade_market = updated
        self.hero_owner = hero_owner
        self.trade_receipt = receipt
        print('\n'.join(lines), file=stream)

    def _prepare_calculated_close(self, view, requests, previous=None):
        supported = {RS_STORYLINE_ENABLE, RS_STAGE_ENABLE, RS_STAGE_COMPLETE,
                     D_QUEST_COMPLETE}
        replay_from_start = previous == []
        previous = self.quest_requests if previous is None else previous
        if requests[:len(previous)] != previous:
            raise PlacedSessionRefused(
                'calculated diary request ledger is not an append-only prefix')
        delta = requests[len(previous):]
        if not delta:
            if self.calculated_quests is not None:
                return None
            delta = tuple(previous)
        if not delta or any(
                not isinstance(request, dict)
                or request.get('command_id') not in supported
                for request in delta):
            return None
        base_quests = (QuestRegistrations() if replay_from_start
                       else self.calculated_quests or QuestRegistrations())
        base_diary = (DiaryRegistrations() if replay_from_start
                      else self.calculated_diary or DiaryRegistrations())
        try:
            catalog = QuestCatalog.from_pak(
                Pak(os.path.join(pak_data_dir(), 'sdb.pak')))
            packed = base_quests.enqueue(delta, catalog, GameClock.fresh())
            quests, diary, _notifications = drain_calculated_quest_registrations(
                packed, base_diary)
            rows = diary.storyline_rows(catalog)
        except UnsupportedQuestRegistration:
            return None
        except (OSError, PakError, ValueError, KeyError, TypeError) as exc:
            raise PlacedSessionRefused(
                'calculated diary preparation refused: %s' % exc) from exc
        return quests, diary, rows

    def _commander_registration(self, quests, requests):
        # Stage-first P251 requests install a server root, not a diary header.
        # Replay against an empty ledger, never the state being replaced.
        if quests is None:
            return None, None, ()
        prepared = self._prepare_calculated_close(None, requests, previous=[])
        if prepared is None or prepared[0] != quests:
            raise PlacedSessionRefused('installed quests do not match the P251 requests')
        return quests, prepared[1], prepared[2]

    def _commander_save_quests(self):
        quests, diary, rows = self._commander_registration(
            self.calculated_quests, self.quest_requests)
        if (diary, rows) != (self.calculated_diary, self.calculated_diary_rows):
            raise PlacedSessionRefused('installed diary does not match the P251 requests')
        return quests

    def _install_calculated_close(self, prepared):
        if prepared is None:
            return
        self.calculated_quests, self.calculated_diary, self.calculated_diary_rows = prepared

    def checkpoint_info(self, path=None):
        selected = self.checkpoint_path if path is None else path
        if selected is None:
            return super().checkpoint_info(path)
        payload = placed_checkpoint.read_payload(selected)
        if (placed_checkpoint.document_profile(payload)
                != placed_checkpoint.PALACE_CAVE_WALK_PROFILE):
            return super().checkpoint_info(path)
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot inspect a checkpoint while a page is open; dismiss or '
                'answer it first')
        stored = placed_checkpoint.read_palace_cave_walk_identity(payload)
        identity = self._journey_walk_identity(stored['identity'])
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        blobs.update(self.cave_return_paid_resource_blobs())
        committed, owner, script_owners, requests, walker, _origin = (
            placed_checkpoint.decode_palace_cave_walk_checkpoint(
                payload, identity, blobs, self.session_values(),
                self.owner_evaluation_digest(), items, sdb))
        return {'path': str(placed_checkpoint.resolve_path(selected)),
                'payload': payload, 'document': json.loads(payload),
                'committed': committed, 'owner': owner,
                'script_owners': script_owners, 'requests': requests,
                'walker': walker, 'profile': 'palace_cave'}

    def resume(self, *args, **kwargs):
        self._loaded_farewell = False
        result = super().resume(*args, **kwargs)
        if not self._loaded_farewell:
            self.calculated_quests = None
            self.calculated_diary = None
            self.calculated_diary_rows = ()
        return result

    def restart(self, open_page=True):
        result = super().restart(open_page=open_page)
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        return result

    def exit_rows(self):
        """Structured current outgoing exits for CLI formatting and GUI selection."""
        from travel import native_trigger_domain
        exits = exits_from(self.level, load_exits(self.levels)[0])
        walk = getattr(self, 'walk_mode', False)
        rows = []
        for edge in exits:
            entry = destination_entry_point(self.levels, edge)
            row = {
                'target': edge.target_level,
                'script': edge.script_name,
                'entry_token': edge.entry,
                'entry_name': entry.name if entry is not None else None,
                'entry_position': [entry.x, entry.y] if entry is not None else None,
                'direction': entry.direction if entry is not None else None,
                'point': None,
                'resource': None,
                'rectangle': None,
                'fill_index': None,
                'active_pixels': None,
                'executable': False,
                'command': None,
                'support': None,
                'reason': None,
            }
            if entry is None:
                row['support'] = 'entry-unavailable'
                rows.append(row)
                continue
            if not walk:
                row.update(executable=True, support='diagnostic',
                           command=('travel', edge.target_level,
                                    edge.script_name))
                rows.append(row)
                continue
            if not walk_target_supported(edge.source_level, edge.script_name,
                                              edge.target_level):
                row['support'] = 'unsupported-target'
                rows.append(row)
                continue
            try:
                domain = native_trigger_domain(
                    self.levels, self.level, edge.script_name)
            except OSError:
                raise
            except (KeyError, ValueError) as exc:
                row.update(support='point-unavailable', reason=str(exc))
                rows.append(row)
                continue
            point = domain['representative_point']
            row.update(
                point=list(point), resource=domain['resource'],
                rectangle=domain['rectangle'], fill_index=domain['fill_index'],
                active_pixels=domain['active_pixels'], executable=True,
                support='walk-exit',
                command=('exit-select', edge.script_name, point[0], point[1]))
            rows.append(row)
        return rows

    def print_exits(self, stream):
        # Prepare the complete body before the first write. A late entry or
        # mask read failure leaves no header or partial listing behind.
        walk = getattr(self, 'walk_mode', False)
        lines = ['Exits from %s (packaged WD_LoadArea; PORT_ONLY %s):'
                 % (self.level,
                    'walk point selection' if walk else 'diagnostic travel')]
        rows = self.exit_rows()
        if not rows:
            lines.append('  (no outgoing packaged LoadArea edge)')
        else:
            for row in rows:
                if row['support'] == 'entry-unavailable':
                    lines.append(
                        '  (entry unavailable; no executable command) '
                        'target=%s script=%s entry=%s'
                        % (row['target'], row['script'], row['entry_token']))
                    continue
                entry = row['entry_name']
                if not walk:
                    lines.append('  travel %s %s'
                                 % (row['target'], row['script']))
                    lines.append(
                        '    entry=%s x=%d y=%d direction=%d'
                        % (entry, row['entry_position'][0],
                           row['entry_position'][1], row['direction']))
                    continue
                if row['support'] == 'unsupported-target':
                    lines.append(
                        '  (walk travel unsupported target=%s; packaged '
                        'diagnostic only) script=%s entry=%s'
                        % (row['target'], row['script'], row['entry_token']))
                    continue
                if row['support'] == 'point-unavailable':
                    lines.append(
                        '  (walk point unavailable: %s; no executable '
                        'exit-select) target=%s script=%s entry=%s'
                        % (row['reason'], row['target'], row['script'],
                           row['entry_token']))
                    continue
                point = row['point']
                lines.append('  exit-select %s %d %d'
                             % (row['script'], point[0], point[1]))
                lines.append(
                    '    point=%s resource=%s rectangle=%s key=%d '
                    'active=%d entry=%s direction=%d target=%s; PORT_ONLY '
                    'strict-interior/fill-key policy, not native hover'
                    % (point, row['resource'], row['rectangle'],
                       row['fill_index'], row['active_pixels'], entry,
                       row['direction'], row['target']))
        stream.write('\n'.join(lines) + '\n')

    def _print_trade_auto_bind(self, stream):
        """Report a hook bind/refusal from the latest preview publication."""
        if getattr(self, 'trade_auto_bound', False):
            self.trade_auto_bound = False
            generated = 'generated_first_entry' in dict(
                self.trade_market.provenance)
            print('Bound %s %s ledger: revision=%d merchant=%s '
                  'buyer_wallet=%d seller_wallet=%d%s.'
                  % (('generated' if generated else 'captured'),
                     'Gryn' if self.trade_market.merchant_person_id
                     == TRADE_MERCHANT_PERSON_ID else 'merchant',
                     self.trade_market.revision,
                     self.trade_market.merchant_person_id,
                     self.trade_market.buyer.money,
                     self.trade_market.seller.money,
                     ' (seller wallet approximate)' if generated else ''),
                  file=stream)
        elif getattr(self, 'trade_auto_bind_refusal', None):
            print('Trade auto-bind refused: %s; captured ledger not '
                  'bound.' % self.trade_auto_bind_refusal, file=stream)
            self.trade_auto_bind_refusal = None


    def _print_reply_result(self, result, stream):
        """One consumer completion authority for raw-key and ordinal replies."""
        if result is None:
            print('Closed without a page (closed_without_page); the shared '
                  'delivery is retired.', file=stream)
        elif result.get('kind') == 'placed_close':
            writes = ', '.join('%s=%g' % (name, value)
                               for name, value in
                               (result.get('state_writes') or ()))
            relations = result.get('tribe_relations') or []
            effect = ('; tribe effects ' + json.dumps(
                relations, sort_keys=True, ensure_ascii=False)
                if relations else '')
            print('Closed the conversation%s%s.'
                  % ((('; committed ' + writes) if writes else ''), effect),
                  file=stream)
            if self.trade_preview is not None:
                # The close is already applied; a preview failure is reported
                # after the committed close rather than refused.
                try:
                    self.print_trade_preview(stream, self.trade_preview)
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    print('Trade preview failed after the close: %s' % exc,
                          file=stream)
            self._print_trade_auto_bind(stream)
        elif self.view is None:
            print('Closed without a page (%s); the shared delivery is '
                  'retired.' % result.get('kind'), file=stream)
        else:
            self._print_page(stream)
            if self.trade_preview is not None:
                try:
                    self.print_trade_preview(stream, self.trade_preview)
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    print('Trade preview failed after the page: %s' % exc,
                          file=stream)
            self._print_trade_auto_bind(stream)

    def print_speakers(self, stream):
        rows = self.speaker_rows()
        lines = ['Speakers in %s (packaged placements; PORT_ONLY admission):'
                 % self.level]
        if not rows:
            lines.append('  (no packaged speaker with a supported dialogue '
                         'member)')
        else:
            seen = {}
            for row in rows:
                seen[row['person_id']] = seen.get(row['person_id'], 0) + 1
            for row in rows:
                unique = seen[row['person_id']] == 1
                lines.append('  x=%d y=%d person=%s display=%s member=%s%s'
                             % (row['position'][0], row['position'][1],
                                row['person_id'], row['display_name'],
                                row['dialogue_member'],
                                ' select=speaker %s' % row['person_id'] if unique
                                else ' (ambiguous; select by coordinates)'))
        stream.write('\n'.join(lines) + '\n')


    def _prepare_world_map_view(self):
        """Stage every fallible packaged world-map read before publication."""
        import sound_map
        if self.scripts is None:
            raise ValueError('packaged world-map source archive unavailable')
        if self.sdb is None:
            from host_data import pak_data_dir
            self.sdb = Pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        regions = sound_map.load_region_names(self.scripts)
        texts = sound_map.load_region_texts(
            self.sdb, [sid for _x, _y, sid in regions])
        pins = sound_map.load_locimages(self.scripts)
        return {'regions': regions, 'texts': texts, 'pins': pins,
                'current_level': self.level}

    def print_world_map(self, stream):
        view = getattr(self, 'world_map_view', None)
        if not getattr(self, 'world_map_mode', False) or view is None:
            raise PlacedSessionRefused('world map mode is not active')
        print('World map mode (packaged sources; PORT_ONLY; no destination '
              'selection or dispatch):', file=stream)
        print('  Regions: %d packaged rows' % len(view['regions']), file=stream)
        for x, y, sid in view['regions']:
            print('  region id=%d x=%d y=%d name=%s'
                  % (sid, x, y, view['texts'][sid]), file=stream)
        print('  Level pins: %d packaged rows (separate namespace; no region '
              'association)' % len(view['pins']), file=stream)
        for level, x, y, image in view['pins']:
            print('  level=%s x=%d y=%d image=%s'
                  % (level, x, y, image), file=stream)
        print('  Current level: %s; paid/local progress is held read-only '
              'while modal.' % view['current_level'], file=stream)

    def walk_globalmap_plan(self, script_name):
        """Plan to the exact authored global-map active-mask hook.

        Edge-flagged to the packaged GM hook bound natively:
        l10_1/trigger_3 (C475). The l25_1/trigger_0 allowance landed
        in RE-C656 r1 was WITHDRAWN in r2 (boundary (d)): the GM
        firing predicate stayed tied (inside clicks from active
        stands did not fire reproducibly in 2972).
        """
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot enter the world map while a page is open')
        if getattr(self, 'world_map_mode', False):
            raise PlacedSessionRefused('world map mode is already active')
        _gm_assets = {'l10_1': 3}
        _level = self.level.casefold()
        if _level not in _gm_assets:
            raise PlacedSessionRefused(
                'the world-map hook requires an exact bound GM level')
        if script_name != 'tg_exit_GM.scr':
            raise PlacedSessionRefused(
                'the %s world-map hook is exactly tg_exit_GM.scr' % _level)
        from travel import load_exits
        outgoing = [edge for edge in load_exits(self.levels)[1]
                    if edge.source_level.casefold() == _level
                    and edge.script_name == script_name]
        if len(outgoing) != 1:
            raise PlacedSessionRefused(
                'expected one packaged global-map hook %r from %s, found %d'
                % (script_name, _level, len(outgoing)))
        from scene_render import Player
        from travel import native_trigger_domain
        domain = native_trigger_domain(
            self.levels, self.level, script_name)
        if domain['asset_index'] != _gm_assets[_level]:
            raise PlacedSessionRefused(
                '%s world-map hook is not packaged trigger_%d'
                % (_level, _gm_assets[_level]))
        _sx, _sy = ((12, 9) if self.walker.native
                    else (Player.STEP, Player.STEP))
        active = active_trigger_anchors(
            self.levels, self.level, script_name,
            domain['representative_point'], (self.walker.x, self.walker.y),
            _sx, self.walk_scene.width, self.walk_scene.height,
            step_y=_sy)
        if not active['anchors']:
            raise PlacedSessionRefused(
                'no reachable active lattice candidate for the %s world map'
                % _level)
        plan = self._walk_plan_candidates(
            active['anchors'], 'globalmap:' + script_name,
            (domain['representative_point'][0] // 12,
             domain['representative_point'][1] // 9))
        plan.update({'global_map': True, 'domain': domain,
                     'active_mask': active})
        return plan

    def walk_globalmap_go(self, script_name, stream):
        """Walk to the active hook, reread it, stage, then publish map mode."""
        plan = self.walk_globalmap_plan(script_name)
        moved = 0
        for dx, dy, count in plan['runs']:
            remaining = count
            while remaining:
                chunk = min(remaining, 256)
                self.walk_run(dx, dy, chunk)
                remaining -= chunk
        endpoint = (self.walker.x, self.walker.y)
        if endpoint != tuple(plan['endpoint']):
            raise PlacedSessionWalkedRefused(
                'world-map endpoint %d,%d != planned anchor %d,%d; no entry'
                % (endpoint[0], endpoint[1], plan['endpoint'][0],
                   plan['endpoint'][1]))
        from travel import native_trigger_point
        point = native_trigger_point(
            self.levels, self.level, script_name, *endpoint)
        if point['status'] != 'hit':
            raise PlacedSessionWalkedRefused(
                'world-map arrival point %d,%d is %s, not an active mask '
                'pixel; no entry' % (endpoint[0], endpoint[1],
                                     point['status']))
        view = self._prepare_world_map_view()
        self.world_map_mode = True
        self.world_map_view = view
        print('World-map hook reached: script=%s stored=%s endpoint=%d,%d '
              'steps=%d mask=hit representative=%s; staged view published.'
              % (script_name, plan['domain']['representative_point'],
                 endpoint[0], endpoint[1], plan['steps'],
                 plan['domain']['representative_point']), file=stream)
        self.print_world_map(stream)
        print('World map mode active: local movement, exits, travel, dialogue, '
              'save/load and restart refuse until dismiss.', file=stream)
        return view

    def print_atlas(self, stream):
        """Read-only packaged atlas: region names, separate level pins, context."""
        import sound_map

        if self.scripts is None:
            raise ValueError('packaged atlas source archive unavailable')
        if self.sdb is None:
            from host_data import pak_data_dir
            self.sdb = Pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        # Stage every fallible required read before publishing any atlas line.
        regions = sound_map.load_region_names(self.scripts)
        texts = sound_map.load_region_texts(
            self.sdb, [sid for _x, _y, sid in regions])
        pins = sound_map.load_locimages(self.scripts)
        folded = self.level.lower()
        exact = [pin for pin in pins if pin[0].lower() == folded]

        print('Atlas (packaged sources; PORT_ONLY read-only, not a native map, '
              'discovery or travel):', file=stream)
        print('  region names: scripts\\globalmap\\region_names.scr '
              '(id = the packaged string ID)', file=stream)
        print('  region texts: sdb\\user_interface.sdb (exact keyed strings)',
              file=stream)
        print('  level pins: scripts\\globalmap\\pictures.scr locimage '
              '(separate namespace; no region association)', file=stream)
        print('Regions: %d packaged rows' % len(regions), file=stream)
        for x, y, sid in regions:
            print('  id=%d x=%d y=%d name=%s' % (sid, x, y, texts[sid]),
                  file=stream)
        print('Level pins: %d packaged rows' % len(pins), file=stream)
        for level, x, y, image in pins:
            print('  level=%s x=%d y=%d image=%s' % (level, x, y, image),
                  file=stream)
        print('Current level: %s' % self.level, file=stream)
        if exact:
            for level, x, y, image in exact:
                print('  exact pin: level=%s x=%d y=%d image=%s'
                      % (level, x, y, image), file=stream)
        else:
            print('  no exact pin for this level (exact case-insensitive '
                  'identity only; no nearest or inferred match)', file=stream)

    # -- printing ----------------------------------------------------------
    def _print_page(self, stream):
        view = self.view
        if view is None:
            return
        print('Page %s (%s)' % (view['phrase_key'], view.get('person_id')),
              file=stream)
        lines = list(view.get('lines') or ())
        if lines:
            for line in lines:
                print(line, file=stream)
        else:
            print('(the packaged page carries no authored lines)', file=stream)
        keys = [key for key in view['reply_keys']]
        print('Replies: %s' % ', '.join(str(k) for k in keys), file=stream)
        if keys:
            print('Choices: %s' % ', '.join(
                'choose %d=%d' % (index, key) for index, key in enumerate(keys, 1)),
                file=stream)

    def _inventory_rows(self):
        """Resolve the live owner's rows and packaged text without mutating it."""
        if self.hero_owner is None:
            return None
        owner = self.hero_owner
        items, sdb = self._owner_paks()
        references = technical_item_references(
            sdb.read(r'sdb\items\tech_names.sdb'))
        names = {}
        for name, reference in references.items():
            names.setdefault(reference, []).append(name)
        rows = []
        for item in owner.current_owner.items:
            technical = names.get(item.item_reference) or []
            rows.append({
                'kind': item.kind,
                'reference': item.item_reference,
                'amount': item.amount,
                'raw_flags': item.raw_flags,
                'stack_limit': item.stack_limit,
                'technical_name': technical[0] if len(technical) == 1 else None,
                'technical_name_ambiguous': len(technical) > 1,
                'packaged_name': packaged_item_name(sdb, item.item_reference),
            })
        return rows

    def _carried_total_with_contributions(self):
        """The carried total AND each record's own share, resolved once.

        The sum is the same shared aggregate `inventory.carried_weight` uses;
        the shares come from the same resolution so the total stays auditable.
        """
        from inventory import carried_weights

        items_pak, _sdb = self._owner_paks()
        owner = self.hero_owner.current_owner
        shares = carried_weights(owner, items_pak)
        rows = self._inventory_rows()
        if len(shares) != len(rows):
            raise PlacedSessionRefused(
                'carried weight resolved %d shares for %d owned rows'
                % (len(shares), len(rows)))
        return sum(shares), list(zip(rows, shares))

    def _carried_total(self):
        """The live owner's carried total through the shared aggregate.

        `inventory.carried_weight` is the recovered native rule: packaged weight
        per unit times the record's amount, failing closed when any source is
        missing or corrupt. It is resolved BEFORE anything is published so a
        late source error cannot leave a plausible partial readout.
        """
        from inventory import carried_weight

        items_pak, _sdb = self._owner_paks()
        return carried_weight(self.hero_owner.current_owner, items_pak)

    def print_inventory(self, stream):
        """Read-only list of the current calculated Hero owner, with its carry."""
        if self.hero_owner is None:
            print('Inventory unavailable: no earned or restored Hero owner exists; '
                  'configured save counts are not owned records.', file=stream)
            return
        rows = self._inventory_rows()
        # Assemble the whole block first: the total is resolved here, so a
        # missing or corrupt weight source refuses instead of publishing rows
        # and no total (or a partial one).
        lines = ['Inventory: Hero (calculated owner; PORT_ONLY):']
        if not rows:
            lines.append('  (no owned records)')
            lines.append('  carried total: 0 native units (0 kg)')
            print('\n'.join(lines), file=stream)
            return
        total, contributions = self._carried_total_with_contributions()
        for row in rows:
            technical = (row['technical_name']
                         if row['technical_name'] is not None else
                         ('ambiguous unavailable'
                          if row['technical_name_ambiguous'] else 'unavailable'))
            packaged = (row['packaged_name']
                        if row['packaged_name'] is not None else 'unavailable')
            lines.append('  kind=%d reference=%d amount=%d raw_flags=%d '
                         'stack_limit=%d technical=%s packaged_name=%s'
                         % (row['kind'], row['reference'], row['amount'],
                            row['raw_flags'], row['stack_limit'], technical, packaged))
        lines.append(
            '  carried total: %d native units (%g kg) from %d owned record(s) '
            '(provenance: inventory.carried_weight over each record\'s packaged '
            'stat tail; PORT_ONLY, no capacity denominator)'
            % (total, total / 10.0, len(rows)))
        # The total is auditable: each record's own units are published in the
        # owner's order, so a reader can re-add the sum instead of trusting it.
        for row, units in contributions:
            lines.append('  contribution: kind=%d reference=%d amount=%d units=%d'
                         % (row['kind'], row['reference'], row['amount'], units))
        print('\n'.join(lines), file=stream)

    def print_item_detail(self, kind, reference, stream):
        """Resolve exactly one owned row and its packaged text, read-only.

        Everything is resolved before a single line is printed: a late source
        failure refuses with no partial detail fragment.
        """
        from item_catalog import resolve_item_weight

        if self.hero_owner is None:
            print('Item unavailable: no earned or restored Hero owner exists.',
                  file=stream)
            return
        rows = self._inventory_rows()
        matches = [row for row in rows
                   if row['kind'] == kind and row['reference'] == reference]
        if not matches:
            raise PlacedSessionRefused(
                'item kind=%d reference=%d is not owned by the current Hero'
                % (kind, reference))
        if len(matches) != 1:
            raise PlacedSessionRefused(
                'item kind=%d reference=%d is ambiguous: %d owned records'
                % (kind, reference, len(matches)))
        row = matches[0]
        items_pak, sdb = self._owner_paks()
        description = packaged_item_description(sdb, reference)
        weight = resolve_item_weight(items_pak, reference)
        technical = (row['technical_name']
                     if row['technical_name'] is not None else
                     ('ambiguous unavailable'
                      if row['technical_name_ambiguous'] else 'unavailable'))
        packaged = (row['packaged_name']
                    if row['packaged_name'] is not None else 'unavailable')
        lines = [
            'Item: kind=%d reference=%d amount=%d raw_flags=%d stack_limit=%d'
            % (row['kind'], row['reference'], row['amount'],
               row['raw_flags'], row['stack_limit']),
            '  technical_name: %s' % technical,
            '  packaged_name: %s (provenance: sdb\\items\\lit_names.sdb; '
            'PORT_ONLY, not native-confirmed)' % packaged,
            '  packaged_description: %s (provenance: '
            'sdb\\items\\descriptions.sdb; PORT_ONLY, not native-confirmed)'
            % (description if description is not None else 'unavailable'),
            '  packaged_weight: %d native units (%g kg) per unit, %d units '
            'carried (provenance: %s)'
            % (weight.raw_units, weight.kilograms, row['amount'],
               weight.source_record),
        ]
        print('\n'.join(lines), file=stream)

    TRADE_PAGE_ROWS = 20

    def trade_page_bounds(self, preview, page):
        """The declared 1-based page window of the current preview."""
        total = len(preview['rows'])
        size = self.TRADE_PAGE_ROWS
        pages = max(1, -(-total // size))
        if not 0 < page <= pages:
            raise PlacedSessionRefused(
                'trade page %d is outside the current preview (1..%d, %d rows '
                'of %d per page)' % (page, pages, total, size))
        first = (page - 1) * size + 1
        last = min(total, page * size)
        return {'page': page, 'pages': pages, 'first': first, 'last': last,
                'total': total, 'size': size}

    def trade_page_lines(self, preview, page):
        """Every line of one page, prepared BEFORE anything is written.

        A failure while preparing (any row, any field) therefore raises before
        the stream sees a single byte, so a page can never be left half written.
        """
        bounds = self.trade_page_bounds(preview, page)
        rows = preview['rows']
        lines = [
            'Trade request from %s (%s) -> %s'
            % (preview['display_name'] or preview['person_id'],
               preview['person_id'], preview['resource_member']),
            '  PORT_ONLY read-only inventory RESOURCE: not merchant identity, '
            'owned/current stock, a price or a quantity; numeric tuples are raw.',
            '  rows: %d in %d pages of %d; page %d/%d shows rows %d..%d'
            % (bounds['total'], bounds['pages'], bounds['size'], bounds['page'],
               bounds['pages'], bounds['first'], bounds['last']),
        ]
        for ordinal in range(bounds['first'], bounds['last'] + 1):
            row = rows[ordinal - 1]
            label = row['packaged_name'] or '(no packaged item name)'
            reference = ('ref %s' % row['item_reference']
                         if row['item_reference'] is not None else 'ref unknown')
            lines.append('  [%d] %s\t%s\t%s\t%s'
                         % (ordinal, row['id'], reference, label,
                            ','.join(str(value) for value in row['raw_numbers'])))
        lines.append('  trade-page <n> shows another page of this preview (1..%d); '
                     'trade-row <n> shows one exact row by its GLOBAL 1-based '
                     'source-order ordinal, which is the only selector because '
                     'the technical id repeats (15 money rows share one).'
                     % bounds['pages'])
        return lines

    def print_trade_preview(self, stream, preview, page=1):
        """One bounded page of the person-bound inventory RESOURCE."""
        for line in self.trade_page_lines(preview, page):
            print(line, file=stream)

    def print_trade_page(self, page, stream):
        """One bounded page of the CURRENT preview; stateless and read-only."""
        preview = self.trade_preview
        if preview is None:
            raise PlacedSessionRefused(
                'there is no current trade request preview; open a closed '
                'trade request first')
        self.print_trade_preview(stream, preview, page=page)

    def print_trade_row(self, ordinal, stream):
        """Exact one-row detail of the CURRENT preview; stateless and read-only."""
        preview = self.trade_preview
        if preview is None:
            raise PlacedSessionRefused(
                'there is no current trade request preview; open a closed '
                'trade request first')
        rows = preview['rows']
        if not 0 < ordinal <= len(rows):
            raise PlacedSessionRefused(
                'trade row %d is outside the current preview (1..%d)'
                % (ordinal, len(rows)))
        row = rows[ordinal - 1]
        identifier = row.get('id')
        reference = row.get('item_reference')
        name = row.get('packaged_name')
        description = row.get('packaged_description')
        numbers = row.get('raw_numbers') or ()
        print('Trade row %d of %d from %s (%s) -> %s'
              % (ordinal, len(rows),
                 preview['display_name'] or preview['person_id'],
                 preview['person_id'], preview['resource_member']),
              file=stream)
        print('  PORT_ONLY read-only row detail of the current preview: not '
              'merchant identity, owned or current stock, a price or a '
              'quantity; the numeric tuple is raw.', file=stream)
        print('  ordinal: %d (1-based source order; the technical id is not a '
              'unique selector)' % ordinal, file=stream)
        print('  id: %s' % (identifier if identifier is not None
                            else 'unavailable'), file=stream)
        print('  reference: %s (provenance: sdb\\items\\tech_names.sdb)'
              % (reference if reference is not None else 'unavailable'),
              file=stream)
        print('  name: %s (provenance: sdb\\items\\lit_names.sdb)'
              % (name if name is not None else
                 ('(no packaged item name)' if reference is not None
                  else 'unavailable')), file=stream)
        print('  description: %s (provenance: sdb\\items\\descriptions.sdb)'
              % (description if description is not None else 'unavailable'),
              file=stream)
        print('  raw_numbers: %s'
              % (','.join(str(value) for value in numbers)
                 if numbers else 'empty'), file=stream)

    def trade_find_lines(self, preview, key):
        """Every line of one exact-key response, prepared BEFORE output.

        The key is compared as the exact case-sensitive packaged technical id.
        Every matching source row is retained with its original 1-based global
        ordinal, in source order; duplicate ids are separate rows, never merged.
        """
        if not isinstance(key, str) or not key:
            raise PlacedSessionRefused(
                'trade-find needs one non-empty exact technical id')
        rows = preview['rows']
        matches = []
        for ordinal, row in enumerate(rows, 1):
            if row.get('id') == key:
                matches.append((ordinal, row))
        lines = [
            'Trade find %s in the current preview from %s (%s) -> %s'
            % (key, preview['display_name'] or preview['person_id'],
               preview['person_id'], preview['resource_member']),
            '  PORT_ONLY read-only exact-key lookup in the current inventory '
            'RESOURCE: not merchant identity, owned/current stock, a price or '
            'a quantity; the numeric tuples are raw; duplicate ids are '
            'separate source rows.',
            '  query: %s (exact case-sensitive technical id); matches: %d of %d '
            'in source order' % (key, len(matches), len(rows)),
        ]
        for ordinal, row in matches:
            identifier = row.get('id')
            reference = row.get('item_reference')
            name = row.get('packaged_name') or '(no packaged item name)'
            numbers = row.get('raw_numbers') or ()
            lines.append('  [%d] %s\t%s\t%s\t%s'
                         % (ordinal, identifier,
                            'ref %s' % reference
                            if reference is not None else 'ref unknown',
                            name,
                            ','.join(str(value) for value in numbers)))
        if matches:
            lines.append('  trade-row <n> shows one exact match by its GLOBAL '
                         '1-based source-order ordinal; this lookup selected '
                         'nothing.')
        else:
            lines.append('  no rows match this exact case-sensitive technical '
                         'id; no prefix, casefold or fuzzy match was attempted.')
        return lines

    def print_trade_find(self, key, stream):
        """Every exact current-preview match, read-only and selection-free."""
        preview = self.trade_preview
        if preview is None:
            raise PlacedSessionRefused(
                'there is no current trade request preview; open a closed '
                'trade request first')
        for line in self.trade_find_lines(preview, key):
            print(line, file=stream)

    def print_party(self, stream):
        """Player-readable live roster; read-only, no publication or evaluation."""
        readout = self.party_readout()
        print('Party (PORT_ONLY admitted roster; not native presence):', file=stream)
        if readout['authority'] == 'unavailable':
            print('  roster: unavailable (no packaged party authority at %s)'
                  % readout['level'], file=stream)
            print('  companions: unavailable', file=stream)
            print('  total including Hero: unavailable', file=stream)
            retained = readout.get('retained') or ()
            if retained:
                print('  retained orders (membership unavailable, inactive; NOT an '
                      'active companion and NOT counted above):', file=stream)
                for entry in retained:
                    print('    %s: code=%s flag=%s active=no' % (
                        entry['person'], entry['policy_code'],
                        entry['state_flag']), file=stream)
        else:
            members = readout['members']
            if members:
                for index, member in enumerate(members, 1):
                    print('  %d. %s' % (index, member), file=stream)
            else:
                print('  members: (none)', file=stream)
            print('  companions: %d' % readout['companions'], file=stream)
            print('  total including Hero: %d' % readout['total'], file=stream)
            for entry in readout.get('policies') or ():
                print('  policy %s: code=%s name=%s flag=%s readback=%s '
                      'decision=%s' % (
                          entry['person'], entry['policy_code'],
                          entry['policy_name'], entry['state_flag'],
                          entry['readback'],
                          entry['decision'] if entry['decision_supported']
                          else 'unsupported'), file=stream)
            retained = readout.get('retained') or ()
            if retained:
                print('  retained orders (noncurrent, inactive; NOT an active '
                      'companion and NOT counted above):', file=stream)
                for entry in retained:
                    print('    %s: code=%s flag=%s active=no' % (
                        entry['person'], entry['policy_code'],
                        entry['state_flag']), file=stream)
        print('  last authored result: %s'
              % ('unset' if readout['result'] is None else readout['result']),
              file=stream)

    def print_inspect(self, stream):
        print(json.dumps({
            'identity': self.present_identity(),
            'source_snapshot': getattr(self, 'source_snapshot', None),
            'checkpoint_identity': self.identity(),
            'resumed': self.resumed,
            'walker': (None if not getattr(self, 'walk_mode', False) else {
                'level': self.level, 'x': self.walker.x, 'y': self.walker.y,
                'start': list(self.walk_start), 'step': 12,
            }),
            'page': None if self.view is None else self.view['phrase_key'],
            'replies': [] if self.view is None else list(self.view['reply_keys']),
            'last_reply': self.last_reply,
            'world_map_mode': bool(getattr(self, 'world_map_mode', False)),
            'world_map_regions': (None if getattr(self, 'world_map_view', None)
                                  is None else len(self.world_map_view['regions'])),
            'committed_overrides': self.committed,
            'quest_requests': self.quest_requests,
            'current_owner': self._owner_json(),
            'party': self.party_json(),
            'party_result': self.party_result,
            'script_owners': {person: dict(sorted(rows.items()))
                              for person, rows in
                              sorted(self.script_owners.items())},
            'calculated_diary': (None if getattr(self, 'calculated_diary', None)
                                 is None else {
                'roots': [{
                    'key': root.key, 'value_word': root.value_word,
                    'flag_word': root.flag_word, 'selector': root.selector,
                    'date_words': list(root.date_words),
                    'children': list(root.children),
                    'completed_children': list(root.completed_children),
                    'end_date_words': (None if root.end_date_words is None
                                       else list(root.end_date_words)),
                } for root in self.calculated_diary.roots],
                'pending': [{
                    'key': request.key, 'child_key': request.child_key,
                    'value_word': request.value_word,
                    'flag_word': request.flag_word,
                    'date_words': list(request.date_words),
                    'end_date_words': (None if request.end_date_words is None
                                       else list(request.end_date_words)),
                } for request in self.calculated_quests.pending],
            }),
            'calculated_quest_registration': (None if getattr(self, 'calculated_quests', None)
                                              is None else {
                'roots': [{
                    'key': root.key, 'value_word': root.value_word,
                    'flag_word': root.flag_word, 'selector': root.selector,
                    'date_words': list(root.date_words),
                    'children': list(root.children),
                    'completed_children': list(root.completed_children),
                    'end_date_words': (None if root.end_date_words is None
                                       else list(root.end_date_words)),
                } for root in self.calculated_quests.roots],
                'pending': [{
                    'key': request.key, 'child_key': request.child_key,
                    'value_word': request.value_word,
                    'flag_word': request.flag_word,
                    'date_words': list(request.date_words),
                    'end_date_words': (None if request.end_date_words is None
                                       else list(request.end_date_words)),
                } for request in self.calculated_quests.pending],
            }),
            'calculated_diary_rows': [{
                'key': row.key, 'title': row.title,
                'descriptions': list(row.descriptions),
                'partition_word': row.partition_word,
                'date_text': row.date_text,
            } for row in getattr(self, 'calculated_diary_rows', ())],
            'last_reply': self.last_reply,
            'published': None if self.published is None else {
                'phrase_key': self.published[0],
                'reply_keys': list(self.published[1]),
            },
            'closed_kind': (self.closed_view or {}).get('kind'),
            # The shared delivery is part of the live state: a finished page
            # leaves it retired, a new page re-activates it.
            'delivery': {'generation': self.delivery.generation,
                         'active': self.delivery.active},
            'retired_header': (None if self.last_clear_header is None
                               else self.last_clear_header.hex()),
        }, ensure_ascii=False), file=stream)

    def print_owners(self, stream):
        """Read-only enriched list of the non-Hero moves this run applied.

        Every required source is resolved and the complete body is prepared
        before the header or any row is printed: an unavailable table or an
        unresolved technical key refuses the whole readout instead of leaving a
        plausible partial body. A genuinely absent localized field is printed
        as `unavailable`, never invented.
        """
        header = ('Script owners: packaged non-Hero item moves this run '
                  '(calculated; PORT_ONLY):')
        if not self.script_owners:
            print(header, file=stream)
            print('  (no authored non-Hero moves)', file=stream)
            return
        _items_pak, sdb = self._owner_paks()
        references = technical_item_references(
            sdb.read(r'sdb\items\tech_names.sdb'))
        lines = [header]
        for person in sorted(self.script_owners):
            for reference, amount in sorted(self.script_owners[person].items()):
                item_reference = references.get(reference)
                if item_reference is None:
                    raise PlacedSessionRefused(
                        'script owner item %r has no packaged technical '
                        'reference; no partial owners output' % reference)
                name = packaged_item_name(sdb, item_reference)
                description = packaged_item_description(sdb, item_reference)
                lines.append(
                    '  person=%s item=%s reference=%d amount=%g '
                    'packaged_name=%s packaged_description=%s '
                    '(calculated executed move; PORT_ONLY)'
                    % (person, reference, item_reference, amount,
                       name if name is not None else 'unavailable',
                       description if description is not None else 'unavailable'))
        print('\n'.join(lines), file=stream)

    def quest_request_lines(self):
        """The complete carried-request body, prepared before any output."""
        requests = self.quest_requests
        if not isinstance(requests, list):
            raise PlacedSessionRefused(
                'the carried quest/stage request ledger is not a list')
        lines = [
            'Quest requests (PORT_ONLY carried authored requests; NOT a native '
            'Journal, active/completed quest state or a saved checkpoint):',
        ]
        if not requests:
            lines.append('  requests: 0 (empty carried ledger)')
            lines.append('  no authored quest/stage requests are carried by '
                         'this session.')
        else:
            lines.append('  requests: %d in stored order' % len(requests))
            for ordinal, request in enumerate(requests, 1):
                if not isinstance(request, dict):
                    raise PlacedSessionRefused(
                        'carried quest request %d is not an object' % ordinal)
                keys = set(request)
                if keys not in ({'command_id', 'reference'},
                                {'command_id', 'reference', 'stage_reference'}):
                    raise PlacedSessionRefused(
                        'carried quest request %d has an unsupported field set '
                        '%r' % (ordinal, sorted(keys)))
                command_id = request.get('command_id')
                if (not isinstance(command_id, int) or isinstance(command_id, bool)
                        or command_id not in QUEST_REQUEST_NAMES):
                    raise PlacedSessionRefused(
                        'carried quest request %d has an unsupported command id '
                        '%r' % (ordinal, command_id))
                reference = request.get('reference')
                if not isinstance(reference, str) or not reference:
                    raise PlacedSessionRefused(
                        'carried quest request %d has an empty reference' % ordinal)
                two = command_id in QUEST_REQUEST_TWO_ARGUMENT
                stage = request.get('stage_reference')
                if two:
                    if 'stage_reference' not in request or not isinstance(stage, str) \
                            or not stage:
                        raise PlacedSessionRefused(
                            'carried quest request %d is missing its second '
                            'literal argument' % ordinal)
                elif 'stage_reference' in request:
                    raise PlacedSessionRefused(
                        'carried quest request %d carries an unexpected second '
                        'argument' % ordinal)
                lines.append(
                    '  [%d] command_id=0x%08x name=%s reference=%s '
                    'stage_reference=%s'
                    % (ordinal, command_id, QUEST_REQUEST_NAMES[command_id],
                       reference, stage if two else '(absent)'))
        lines.append('  read-only carried ledger: no page evaluation, request '
                     'execution, deduplication, reordering, admission/path/'
                     'resumed/page change or file write.')
        return lines

    def print_calculated_diary(self, stream):
        """Print only the installed closed-session diary projection."""
        header = ('Diary (PORT_ONLY calculated installed state; not a native '
                  'Journal; read-only):')
        if self.calculated_diary is None:
            print(header, file=stream)
            print('  state: empty (no calculated diary installed by a close)', file=stream)
            print('  carried quest requests remain a separate diagnostic; '
                  'they are not executed or shown as diary state.', file=stream)
            return
        roots = {root.key: root for root in self.calculated_diary.roots}
        lines = [header]
        if not self.calculated_diary_rows:
            lines.append('  state: installed, no supported localizable root rows')
        for row in self.calculated_diary_rows:
            root = roots.get(row.key)
            if root is None:
                raise PlacedSessionRefused(
                    'installed diary row %r has no matching root state' % row.key)
            lines.append('  root key=%d title=%s value_word=%d flag_word=%d '
                         'partition=%d selector=%d date=%s'
                         % (row.key, row.title, root.value_word, root.flag_word,
                            row.partition_word, root.selector,
                            row.date_text if row.date_text is not None else '(absent)'))
            if not row.descriptions:
                lines.append('    children: none')
            for child, description in zip(root.children, row.descriptions):
                lines.append('    child key=%d title=%s completed=%s'
                             % (child, description,
                                'yes' if child in root.completed_children else 'no'))
        print('\n'.join(lines), file=stream)

    def print_quest_requests(self, stream):
        """One complete request-only readout; stateless and non-mutating."""
        lines = self.quest_request_lines()
        print('\n'.join(lines), file=stream)

    def print_checkpoint_info(self, stream, path=None):
        """One complete SAVED, NOT LIVE inspection body, prepared before write."""
        info = self.checkpoint_info(path)
        document = info['document']
        identity = document['identity']
        lines = [
            'Checkpoint info (SAVED, NOT LIVE) at %s:' % info['path'],
            '  schema: %s; profile: %s; boundary: %s'
            % (document['schema'], document['profile'], document['boundary']),
            '  bytes: %d; sha256: %s'
            % (len(info['payload']),
               hashlib.sha256(info['payload']).hexdigest()),
            '  saved identity: level=%s target=%s area=%s seed=%s'
            % (identity['level'], identity['target'], identity['area_key'],
               identity['seed']),
        ]
        if info.get('profile') == 'p551':
            lines.append('  saved requests (stored order, NOT executed):')
            if not info['requests']:
                lines.append('    (none)')
            for ordinal, row in enumerate(info['requests'], 1):
                command_id = row['command_id']
                lines.append(
                    '    [%d] command_id=0x%08x name=%s reference=%s '
                    'stage_reference=%s'
                    % (ordinal, command_id,
                       QUEST_REQUEST_NAMES.get(command_id, 'unknown'),
                       row['reference'], row['stage_reference']))
            lines.append('  saved committed (deterministic order):')
            if info['committed']:
                for name, value in sorted(info['committed'].items()):
                    lines.append('    %s=%g' % (name, value))
            else:
                lines.append('    (none)')
            lines.append('  SAVED inspection only: no overrides installed, path '
                         'not adopted, resumed not set, requests not executed, '
                         'page not opened or retired, file not written; live '
                         'progress is unchanged.')
            print('\n'.join(lines), file=stream)
            return
        if info.get('profile') == 'palace_cave':
            walker = info['walker']
            lines.extend([
                '  saved walker (SAVED, NOT LIVE): level=%s target=%s '
                'origin=%s xy=%s,%s step=%s'
                % (walker['level'], walker['target'], walker['start'],
                   walker['x'], walker['y'], walker['step']),
                '  saved ordered requests (stored order, NOT executed):',
            ])
            for ordinal, row in enumerate(info['requests'], 1):
                command_id = row['command_id']
                lines.append(
                    '    [%d] command_id=0x%08x name=%s reference=%s '
                    'stage_reference=%s'
                    % (ordinal, command_id,
                       QUEST_REQUEST_NAMES.get(command_id, 'unknown'),
                       row['reference'], row['stage_reference']))
            lines.append('  saved committed (deterministic order):')
            for name, value in sorted(info['committed'].items()):
                lines.append('    %s=%g' % (name, value))
            owner = info['owner']
            lines.append('  saved owner rows (document order):')
            for row in owner.current_owner.items:
                lines.append('    reference=%s amount=%s'
                             % (row.item_reference, row.amount))
            lines.append('  saved script ledger: %s'
                         % (info['script_owners'],))
            lines.append('  SAVED inspection only: no owner/overrides/walker/'
                         'requests installed, path not adopted, resumed not '
                         'set, page not opened or retired, file not written; '
                         'live progress is unchanged.')
            print('\n'.join(lines), file=stream)
            return
        if info.get('profile') in ('walker_owner', 'walker_companion'):
            walker = info['walker']
            lines.extend([
                '  saved walker (SAVED, NOT LIVE): level=%s target=%s '
                'origin=%s xy=%s,%s step=%s'
                % (walker['level'], walker['target'], walker['start'],
                   walker['x'], walker['y'], walker['step']),
            ])
        if info.get('profile') == 'walker_companion':
            lines.extend([
                '  saved party members (document order): %s'
                % (list(info['members']),),
                '  saved party result: %s'
                % ('null' if info['party_result'] is None else info['party_result']),
                '  saved retained orders (person, policy_code, state_flag):',
            ])
            if not info['orders']:
                lines.append('    (none)')
            for order in info['orders']:
                lines.append('    person=%s policy_code=%s state_flag=%s'
                             % (order['person'], order['policy_code'],
                                order['state_flag']))
            lines.append('  saved committed (deterministic order):')
            if info['committed']:
                for name, value in sorted(info['committed'].items()):
                    lines.append('    %s=%g' % (name, value))
            else:
                lines.append('    (none)')
            lines.append('  saved owner data: absent (owner-free companion profile)')
            lines.append('  SAVED inspection only: no roster/orders/overrides/'
                         'walker installed, path not adopted, resumed not set, page '
                         'not opened or retired, file not written; live state unchanged.')
            print('\n'.join(lines), file=stream)
            return
        owner = document['owner']
        lines.extend([
            '  saved owner: person=%s world_level=%s rng_state_after_fill=%s'
            % (owner['person_name'], owner['world_level'],
               owner['rng_state_after_fill']),
            '  saved owner rows (document order):',
        ])
        for row in owner['items']:
            lines.append(
                '    kind=%s reference=%s amount=%s raw_flags=%s stack_limit=%s '
                'technical_name=%s template_sha256=%s'
                % (row['kind_u32'], row['item_reference'], row['amount'],
                   row['raw_flags'], row['stack_limit'], row['technical_name'],
                   row['template_sha256']))
        lines.append('  saved committed (deterministic order):')
        if info['committed']:
            for name, value in sorted(info['committed'].items()):
                lines.append('    %s=%g' % (name, value))
        else:
            lines.append('    (none)')
        lines.append('  SAVED inspection only: no owner/overrides installed, '
                     'path not adopted, resumed not set, page not opened or '
                     'retired, file not written; live progress is unchanged.')
        print('\n'.join(lines), file=stream)

    def print_help(self, stream):
        print('Commands: a reply key shown on the page, open, dismiss, inspect, '
              'exits, travel <target-level> [<script-name>], speakers, speaker <x> <y>, inventory, '
              'item <kind> <reference>, trade-find <technical-key>, trade-page <n>, trade-row <n>, '
              'trade-bind <snapshot-path> [<level> <seed> [<merchant>] | <merchant>], trade-state, trade-quote <captured-instance-id>, '
              'trade-buy <captured-instance-id>, trade-sell <captured-instance-id>, party, owners, atlas, '
              'restart, save [<path>], checkpoint-info, diary, quest-requests, '
              'load <path>, choose <n>, speaker <person-id>, '
              'help, quit. EOF closes '
              'the session.', file=stream)
        print('exits/travel use packaged WD_LoadArea edges; travel <target-level> '
              '<script-name> selects only the current-level edge whose exact '
              'script token (as exits prints it, case-sensitive) AND target both '
              'match and uses that edge\'s own named entry, and refuses a '
              'foreign, unknown or mismatched script before any change; each '
              'listed travel line is a standalone command, while its indented '
              'entry line is metadata; '
              'speaker <person-id> '
              'publishes the single current-level placement with that exact packaged '
              'ID (ambiguous IDs are refused), and speaker <x> <y> remains the '
              'advanced coordinate form; both need a closed boundary.', file=stream)
        print('atlas is read-only: packaged region names plus separately keyed '
              'level pins; it never maps a region to a level or changes travel.',
              file=stream)
        print('inventory/item are read-only and show the live calculated Hero '
              'owner, never configured save counts; inventory also publishes '
              'that owner\'s carried total in the native 0.1 kg unit, resolved '
              'from each owned record\'s packaged weight times its amount before '
              'anything is printed; owners resolves every stored non-Hero move '
              'to its exact packaged technical key, numeric item reference, '
              'literal name/description (or a source-backed unavailable field) '
              'and recorded amount, read-only and with no NPC-stock, price or '
              'native-owner claim.', file=stream)
        print('exit-point <script-name> <x> <y> queries one authored map '
              'pixel against the exact packaged mask under an explicit '
              'PORT_ONLY strict-interior/fill-key policy. It is read-only and '
              'does not prove native mouse hover.', file=stream)
        print('exit-select <script-name> <x> <y> rechecks that same point and, '
              'only when it is an active mask pixel, invokes the existing '
              'staged destination handoff. The source Player need not enter '
              'the mask; no movement or native event parity is claimed.',
              file=stream)
        print('exit-go <script-name> plans to a reachable strict-interior '
              'active-mask anchor on the exact pinned l3_2 tg_exit_L3_1.scr '
              '(trigger_19), l3_1 tg_exit_L3_3.scr (trigger_33), l3_3 '
              'tg_exit_L3_1.scr (trigger_4), l3_1 tg_exit_L3_2.scr '
              '(trigger_38), l3_3 tg_exit_L3_2.scr and l21_2 cave edges; '
              'other edges use the '
              'packaged stored-cell goal. It walks there, rereads the actual '
              'endpoint as a mask hit, then invokes the staged handoff. The '
              'TDSC stored position is a source coordinate; no native trigger '
              'extent or radius is claimed. Coordinate-free travel remains '
              'diagnostic.', file=stream)
        print('worldmap-go tg_exit_GM.scr walks to the exact l10_1 authored '
              'global-map active-mask hook, rereads it, stages packaged region '
              'names and level pins, then enters modal world-map mode. '
              'worldmap reprints the staged view; dismiss leaves the modal and '
              'retains the local scene/Player and paid progress. No destination '
              'selection or dispatch is implemented. Local movement, exits, '
              'travel, dialogue and persistence refuse while modal.', file=stream)
        print('choose <n> selects the displayed current-page choice by its 1..N '
              'ordinal (the Choices line maps it to the packaged source key); a bare '
              'reply key remains the advanced source-key interface.', file=stream)
        print('trade-find <technical-key> prints every row of the CURRENT '
              'trade request preview whose exact case-sensitive technical id '
              'equals the argument, in source order with its original GLOBAL '
              '1-based ordinal, reference, packaged name and raw tuple. '
              'Duplicate ids are separate rows, never merged; an exact '
              'unmatched key prints an explicit no-match body, while no '
              'current preview refuses. It performs no prefix, casefold or '
              'fuzzy match, selects nothing and changes no state.', file=stream)
        print('trade-page <n> shows one bounded page of the CURRENT trade request '
              'preview: the preview prints page 1 with its range and total, and '
              'page numbers and row ordinals stay global across pages. It is '
              'stateless and read-only and is refused when no preview is '
              'current.', file=stream)
        print('trade-row <n> shows one exact row of the CURRENT trade request '
              'preview by its 1-based source-order ordinal: person, resource '
              'member, ordinal, id, reference, packaged name and description and '
              'the raw tuple. It is stateless and read-only, selects nothing and '
              'is refused when no preview is current.', file=stream)
        print('trade-state shows the captured/generated merchant buyer/seller '
              'instance ledger and last transfer. trade-quote '
              '<captured-instance-id> joins one admitted instance to the '
              'current exact merchant page preview and '
              'prints its measured offer. trade-buy <captured-instance-id> '
              'applies that quote to the session-only PORT_ONLY Hero projection '
              'and the seller ledger; trade-sell <captured-instance-id> sells a '
              'buyer-owned captured instance back at the native counter-price '
              '(adjusted / multiplier). Load it with --trade-snapshot; the '
              'snapshot is not native live stock or checkpoint persistence, '
               'and only the qualified captured pair, a generated '
               'first-entry ledger (seller wallet approximate) or a '
               'save-derived merchant ledger is admitted.',
              file=stream)
        print('trade-bind <snapshot-path> [<level> <seed> [<merchant>] | <merchant>] loads the same '
              'captured or generated ledger mid-session, but only at the '
              'closed merchant trade boundary with a current matching preview; '
              'it refuses on an open page or without a preview. The optional '
              'level/seed pair builds first-entry stock from a .sav without '
              'the merchant chunk through the same fail-closed loader as '
              '--trade-generation-*; an optional merchant token '
              '(gryn|p662) selects the generation identity; the bound line '
              'marks the seller wallet '
              'approximate. In walk mode it binds only at that same '
              'closed boundary (never pre-input); saving there writes the '
              'walk trade checkpoint carrying walker position and scene. '
              'After a purchase, a conversation closed at another packaged '
              'speaker in the merchant level saves the walk trade speaker '
              'checkpoint at that speaker instead. '
              'With --trade-snapshot the same ledger binds automatically at '
              'that boundary for the pinned L1_2 merchant identity.', file=stream)
        print('restart is accepted only at a closed boundary: it discards live '
              'progress, accepts a fresh opening at the invocation level/target '
              'and leaves the checkpoint path and file bytes untouched.',
              file=stream)
        print('diary (no argument) prints only the installed calculated diary '
              'state of the last ordinary close: localized root title, '
              'value/flag/partition/selector/date and each child title with '
              'completed yes/no; an empty state says so. It is PORT_ONLY, not '
              'a native Journal, reads installed state rather than converting '
              'the carried requests on demand, and is read-only.', file=stream)
        print('quest-requests (no argument) prints the CURRENT carried authored '
              'quest/stage requests in stored order, with a 1-based ordinal, the '
              'exact command id/name and both literal arguments (or an explicit '
              'absent second argument). It is PORT_ONLY requests, not a native '
              'Journal, active/completed quest state or saved checkpoint, and '
              'distinguishes the empty ledger from an unsupported record. It is '
              'read-only and legal on an open or closed page; it evaluates no '
              'page, executes/mutates/deduplicates/reorders no request, changes '
              'no admission/path/resumed/page state and writes no file. Extra '
              'arguments and malformed records refuse by name.', file=stream)
        print('checkpoint-info [<path>] reads the CURRENT checkpoint_path or the explicit '
              'read-only path at the original l10_1 commander context (schema3 owner) or the '
              'l10_1_4 P551 context (schema9 requests), validates the exact '
              'profile against the actual packaged resources and session '
              'inputs, and prints the guarded path, schema/profile, payload '
              'bytes/SHA256, saved identity and either every stored owner row '
              'or every ordered saved request plus committed value as '
              'explicitly SAVED, NOT LIVE. It is read-only: it installs no '
              'owner/overrides, adopts no path, does not set resumed, executes '
              'no request, opens/retires no page and writes no file. An active '
              'page, wrong context, extra argument, or missing, corrupt, '
              'unsupported, foreign or inaccessible document refuses by name.',
              file=stream)
        print('save [<path>] writes only at a closed boundary; the new path is '
              'adopted only after the write succeeds, and bare save keeps using it. '
              'At l10_1_4 it writes the bounded P551 request-bearing profile; '
              'other contexts keep their guarded profile. quit/EOF never autosave.',
              file=stream)
        print('load <path> consumes the complete remaining pathname (matching '
              'outer quotes are removed), so internal spaces are path data; '
              'unquoted no-space paths keep working.', file=stream)
        print('A production launch with only --resume-checkpoint adopts the '
              'strictly resumed placement as its fresh Restart invocation; '
              'any explicit --level/--x/--y/--area-key preserves the prior '
              'explicit/default invocation, and an in-session load never '
              'rebases it.', file=stream)
        walk_levels = ', '.join(sorted(
            set(WALK_DESTINATIONS) | set(self.WALK_ANCHORS)))
        print('Dismiss closes the open page; open re-evaluates the target from '
              'the packaged source. With --walk (%s) the session starts '
              % walk_levels +
              'outside reach with no page; map prints a 13x13 current-footprint view, '
              'route <speaker-id> plans a bounded cardinal walk-command route; go <speaker-id> '
              'executes the same plan as explicit product movement; '
              'walk <dx> <dy> [count] performs bounded '
              'PORT_ONLY Player step (optional count 1..256), status prints player cell/nearest, and open '
              'resolves only the nearest packaged speaker from live player XY. '
              'Remote speaker selection and travel refuse in walk mode; save '
              'requires the closed commander, the journey P552 end, the closed '
              'Zemfira companion boundary within reach, the earned journey '
              'interior entry, or the reached palace '
              'cave with the ordered P251 requests, and load re-enters a '
              'resumed journey at its stored walker position with no page: '
              'an entry-only document restores the entry target, while a '
              'speaker_closed journey document also restores the answered '
              'priest selection (target and reply 568) without opening a '
              'page (a companion document keeps the live walker and opens '
              'no page); restart returns to the declared start without opening a page.', file=stream)

    # -- loop --------------------------------------------------------------
    # -- opt-in PORT_ONLY walking mode ------------------------------------
    COMMANDER = (210, 125)
    WALK_ANCHORS = {'l10_1': (210, 125), 'l2_2_1': (110, 63),
                    'l3_1': (194, 64), 'l11_1': (194, 128),
                    'l12_1': (37, 43), 'l13_1': (34, 33),
                    'l9_1': (199, 76), 'l7_2': (287, 142),
                    'l5_1': (141, 31), 'l6_1': (167, 29),
                    'l7_1': (19, 152), 'l4_1': (170, 41), 'l42': (50, 69),
                    'l19': (186, 98), 'l1_1': (36, 60), 'l53': (32, 130)}

    def walk_enable(self):
        """Attach one bounded debug mover at the declared outside-reach start.

        A strict resumed journey has no stored player XY. Its live scene/Player
        are re-entered at the exact packaged entry (PORT_ONLY re-entry), while
        an explicit original invocation keeps its own outside Restart origin.
        """
        walk_level = self.level.casefold()
        if getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('walk mode is already enabled')
        from scene_render import Player, PERSON_UNIT, load_scene
        from interaction import REACH
        invocation = self.invocation_identity
        origin_level = invocation['level'].casefold()
        entry = self.entry_point if self.resumed else None
        if entry is not None:
            live_scene = load_scene(self.levels, walk_level, self.levels,
                                    self.scripts, None)
            live_player = Player(live_scene,
                                 entry['x'] * PERSON_UNIT[0] + PERSON_UNIT[0] // 2,
                                 entry['y'] * PERSON_UNIT[1] + PERSON_UNIT[1] // 2,
                                 native=True)
            if live_player.blocked(live_player.x, live_player.y):
                # Mirror the exit-select arrival adjustment: first unblocked
                # anchor cell in Chebyshev rings up to 12 cells (native spawn
                # applies a nearby-cell adjustment; deterministic order).
                placed = None
                for dist in range(1, 13):
                    for dy in range(-dist, dist + 1):
                        for dx in range(-dist, dist + 1):
                            if max(abs(dx), abs(dy)) != dist:
                                continue
                            cx = (entry['x'] + dx) * PERSON_UNIT[0] \
                                + PERSON_UNIT[0] // 2
                            cy = (entry['y'] + dy) * PERSON_UNIT[1] \
                                + PERSON_UNIT[1] // 2
                            if not live_player.blocked(cx, cy):
                                placed = (cx, cy)
                                break
                        if placed is not None:
                            break
                    if placed is not None:
                        break
                if placed is None:
                    raise PlacedSessionRefused(
                        'resumed entry %s has a blocked/out-of-frame debug footprint'
                        % entry['name'])
                # Validation only: the resumed walker is restored from the
                # checkpoint XY by the loader, and walk_start must stay the
                # exact entry centre for checkpoint origin equality.
        packaged = None
        if entry is None and origin_level not in self.WALK_ANCHORS:
            from walk_admission import producer_rows
            rows = producer_rows(self.levels, self.scripts)
            claims = {}
            for row in rows:
                if row['level'].casefold() != origin_level:
                    continue
                best = row['best']
                if best is not None:
                    claims[(best['source_level'], best['entry'],
                            best['x'], best['y'])] = best
            if len(claims) > 1:
                raise PlacedSessionRefused(
                    'walk mode has ambiguous packaged admissions for %s: %s'
                    % (origin_level, sorted(claims)))
            if claims:
                packaged = next(iter(claims.values()))
        if packaged is not None:
            origin_scene = load_scene(self.levels, origin_level, self.levels,
                                      self.scripts, None)
            origin_x = packaged['x'] * PERSON_UNIT[0] + PERSON_UNIT[0] // 2
            origin_y = packaged['y'] * PERSON_UNIT[1] + PERSON_UNIT[1] // 2
        elif (entry is not None and origin_level == walk_level
                and getattr(self, '_walk_trade_entry', False)):
            # Walk-trade resumed documents keep the exact entry centre
            # as walk_start (checkpoint origin equality); this precedes
            # the anchor branch so loop-back arrivals on anchor
            # levels (e.g. l9_1) resume instead of mismatching. Other
            # profiles (journey/farewell) keep the anchor-first order.
            origin_scene = live_scene
            origin_x, origin_y = live_player.x, live_player.y
        elif origin_level in self.WALK_ANCHORS:
            anchor = self.WALK_ANCHORS[origin_level]
            origin_scene = load_scene(self.levels, origin_level, self.levels,
                                      self.scripts, None)
            steps = (REACH + 24) // Player.STEP
            origin_x = anchor[0] * PERSON_UNIT[0] - steps * Player.STEP
            origin_y = anchor[1] * PERSON_UNIT[1]
        elif entry is not None and origin_level == walk_level:
            origin_scene = live_scene
            origin_x, origin_y = live_player.x, live_player.y
        elif entry is not None and hasattr(self, '_journey_origin_start'):
            origin_scene = load_scene(self.levels, origin_level, self.levels,
                                      self.scripts, None)
            origin_x, origin_y = self._journey_origin_start
        else:
            raise PlacedSessionRefused(
                'walk mode supports fresh anchors %s; resumed walk needs an exact '
                'packaged entry for %s, not %s'
                % (sorted(self.WALK_ANCHORS), self.level, self.invocation_identity['level']))
        if entry is not None:
            self.walk_scene = live_scene
            self.walker = live_player
        else:
            self.walk_scene = origin_scene
            self.walker = Player(origin_scene, origin_x, origin_y,
                                 native=True)
            if self.walker.blocked(origin_x, origin_y):
                # Native spawn nearby-cell adjustment (mirrors the
                # entry validation above): fresh anchor origins tuned
                # under the void mask can land on MHDR-blocked cells.
                rx, ry = origin_x % 12, origin_y % 9
                ocx, ocy = origin_x // 12, origin_y // 9
                placed = None
                for dist in range(1, 13):
                    for dy in range(-dist, dist + 1):
                        for dx in range(-dist, dist + 1):
                            if max(abs(dx), abs(dy)) != dist:
                                continue
                            cx = (ocx + dx) * 12 + rx
                            cy = (ocy + dy) * 9 + ry
                            if not self.walker.blocked(cx, cy):
                                placed = (cx, cy)
                                break
                        if placed is not None:
                            break
                    if placed is not None:
                        break
                if placed is None:
                    raise PlacedSessionRefused(
                        'fresh walk anchor %d,%d has no free spawn cell '
                        'within 12 cells' % (origin_x, origin_y))
                origin_x, origin_y = placed
                self.walker.x, self.walker.y = placed
        self.walk_origin_scene = origin_scene
        self.walk_start = (origin_x, origin_y)
        self.walk_mode = True
        return self.walk_status()

    def prepare_walk_geometry(self, identity):
        """Validate a journey destination scene/Player before session install."""
        from scene_render import Player, PERSON_UNIT, load_scene
        cell = identity['entry_point']
        scene = load_scene(self.levels, identity['level'].casefold(),
                           self.levels, self.scripts, None)
        player = Player(scene,
                        cell['x'] * PERSON_UNIT[0] + PERSON_UNIT[0] // 2,
                        cell['y'] * PERSON_UNIT[1] + PERSON_UNIT[1] // 2,
                        native=True)
        if player.blocked(player.x, player.y):
            raise PlacedSessionRefused(
                'resumed entry %s has a blocked/out-of-frame debug footprint'
                % cell['name'])
        return scene, player

    def walk_resume_layout(self):
        """Re-enter the resumed journey at its exact packaged entry, page-free."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('walk mode is not enabled')
        if self.entry_point is None:
            raise PlacedSessionRefused(
                'the resumed document carries no packaged entry to re-enter')
        prepared = getattr(self, '_prepared_walk_geometry', None)
        if prepared is None:
            prepared = self.prepare_walk_geometry(
                {'level': self.level, 'entry_point': self.entry_point})
        scene, player = prepared
        self._prepared_walk_geometry = None
        self.walk_scene = scene
        self.walker = player
        if self.invocation_identity['level'].casefold() == self.level.casefold():
            self.walk_origin_scene = scene
            self.walk_start = (player.x, player.y)
        return self.walk_status()

    def walk_companion_context(self):
        """The exact closed Zemfira companion boundary, if currently in reach."""
        if (self.level.casefold() == 'l2_2_1'
                and tuple(self.target) == (110, 63)):
            cell, row = self.walk_nearest()
            if (row is not None and row[0] == 'L2_1.P143_Zemfira'
                    and tuple(row[1]) == (110, 63)):
                return row
        return None

    def walk_save_companion_position(self, target):
        """Save exact companion roster/orders with the live walker XY (schema 13)."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('walk companion save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused('cannot save while a page is open')
        if self.walk_companion_context() is None:
            raise PlacedSessionRefused('walk companion save requires the Zemfira boundary')
        if self._checkpoint_profile(require_owner=True) != 'companion':
            raise PlacedSessionRefused('walk companion save requires schema8 companion state')
        members = tuple(self.party.members)
        if not self._companion_state_supported(members, self.committed):
            raise PlacedSessionRefused('companion state is not a supported closed state')
        result = self.party_result
        if result is not None and float(result) not in (2.0, 3.0):
            raise PlacedSessionRefused('companion party result is unsupported')
        if not members and result is not None and float(result) != 3.0:
            raise PlacedSessionRefused('removed roster cannot carry reunion result')
        if members and float(result or 0.0) == 3.0:
            raise PlacedSessionRefused('admitted roster cannot carry removal result')
        admitted = admitted_party(self.levels, self.level)
        admitted_members = () if admitted is None else tuple(admitted.members)
        if members and members != admitted_members:
            raise PlacedSessionRefused('saved roster is neither admitted nor empty')
        orders = self._companion_orders()
        for row in orders:
            if row['person'] not in admitted_members:
                raise PlacedSessionRefused('order names a non-admitted person')
        x, y = self.walker.x, self.walker.y
        if (not isinstance(x, int) or isinstance(x, bool)
                or not isinstance(y, int) or isinstance(y, bool)):
            raise PlacedSessionRefused('live walker position is not an integer pair')
        if x < 0 or y < 0 or x >= self.walk_scene.width or y >= self.walk_scene.height:
            raise PlacedSessionRefused('live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused('live walker position is blocked')
        if not placed_checkpoint.walker_on_lattice(x, y, self.walk_start, 'cell'):
            raise PlacedSessionRefused('live walker position is off the 12px lattice')
        walker = {'level': self.level, 'target': list(self.target),
                  'start': list(self.walk_start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        return placed_checkpoint.save_walker_companion_checkpoint(
            target, self.identity(), self.committed, members, result, walker,
            self.resource_blobs(), self.session_values(),
            self.companion_evaluation_digest(), orders=orders)

    def walk_load_companion_position(self, path, startup=False):
        """Decode schema 13 and install roster/orders/walker only after preparation."""
        payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != placed_checkpoint.WALKER_COMPANION_PROFILE:
            raise PlacedSessionRefused('not a walker companion checkpoint')
        if not startup and self.walk_companion_context() is None:
            raise PlacedSessionRefused('walker companion load requires the Zemfira boundary')
        admitted = admitted_party(self.levels, self.level)
        admitted_members = () if admitted is None else tuple(admitted.members)
        committed, members, result, orders, walker = (
            placed_checkpoint.decode_walker_companion_checkpoint(
                payload, self.identity(), admitted_members, self.resource_blobs(),
                self.session_values(), self.companion_evaluation_digest()))
        if not self._companion_state_supported(members, committed):
            raise PlacedSessionRefused('checkpoint companion state is unsupported')
        if walker['level'] != self.level or tuple(walker['target']) != tuple(self.target):
            raise PlacedSessionRefused('checkpoint walker target does not match this session')
        if tuple(walker['start']) != tuple(self.walk_start):
            raise PlacedSessionRefused('checkpoint walker origin does not match this session')
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player
        prepared = _Player(self.walk_scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused('checkpoint walker position is blocked or outside the frame')
        if not placed_checkpoint.walker_on_lattice(x, y, self.walk_start, 'cell'):
            raise PlacedSessionRefused('checkpoint walker position is off the 12px lattice')
        from placed_session import HeroParty, AllyPolicyState, DialogueDelivery
        from interaction import DialoguePresentation
        self.committed = committed
        self.party = HeroParty(tuple(members))
        self.party_result = result
        self.policy_state = AllyPolicyState(
            {entry['person']: entry['policy_code'] for entry in orders
             if entry['policy_code'] is not None},
            {entry['person']: entry['state_flag'] for entry in orders
             if entry['state_flag'] is not None})
        self.policy_result = None
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        return committed

    def walk_save_position(self, target):
        """Save the exact live walker XY with the earned closed owner (schema 12)."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('walk position save requires --walk')
        self.walk_require_save_context()
        profile = self._checkpoint_profile(require_owner=True)
        if profile not in ('owner', 'farewell', 'journey'):
            raise PlacedSessionRefused(
                'walk position save requires the closed commander, farewell owner '
                'or earned l1_2 journey')
        x, y = self.walker.x, self.walker.y
        if not isinstance(x, int) or isinstance(x, bool) or not isinstance(y, int) or isinstance(y, bool):
            raise PlacedSessionRefused('the live walker position is not an integer pair')
        if x < 0 or y < 0 or x >= self.walk_scene.width or y >= self.walk_scene.height:
            raise PlacedSessionRefused('the live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused('the live walker position is blocked')
        if not placed_checkpoint.walker_on_lattice(x, y, self.walk_start, 'cell'):
            raise PlacedSessionRefused('the live walker position is off the 12px lattice')
        items, sdb = self._owner_paks()
        walker = {'level': self.level, 'target': list(self.target),
                  'start': list(self.walk_start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        if profile == 'guardian_walk':
            return self.walk_save_guardian_position(target)
        if profile == 'journey':
            return self.walk_save_journey_position(target)
        if profile == 'farewell':
            diary = getattr(self, 'calculated_diary', None)
            if diary is None:
                raise PlacedSessionRefused(
                    'the spatial farewell needs one installed calculated diary')
            return placed_checkpoint.save_farewell_walk_checkpoint(
                target, self.identity(), self.committed, self.hero_owner, walker,
                self.farewell_walk_resource_blobs(), self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb,
                requests=self.quest_requests, diary=diary)
        return placed_checkpoint.save_walker_owner_checkpoint(
            target, self.identity(), self.committed, self.hero_owner, walker,
            self.owner_resource_blobs(), self.session_values(),
            evaluation_digest=self.owner_evaluation_digest(),
            items_pak=items, sdb_pak=sdb)

    @_with_checkpoint_source
    def walk_load_position(self, path, payload=None):
        """Decode schema 12/15 and install exact XY only after full preparation.

        A caller that already selected this profile may pass the exact bytes it
        read, so one action cannot route by one document and install another.
        """
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        profile = placed_checkpoint.document_profile(payload)
        if profile == placed_checkpoint.FAREWELL_WALK_PROFILE:
            stored_identity = placed_checkpoint.read_farewell_walk_identity(
                payload)
            stored_level = stored_identity['level'].casefold()
            stored_target = list(stored_identity['target'])
            direct = (stored_level == self.level.casefold()
                      and stored_target == list(self.target)
                      and tuple(json.loads(payload)['walker']['start'])
                      == tuple(self.walk_start))
            cross = False
            expected_start = list(self.walk_start)
            if not direct:
                invocation = getattr(self, 'invocation_identity', None) or {}
                entry = getattr(self, 'entry_point', None) or {}
                cross = (
                    stored_level != self.level.casefold()
                    and invocation.get('level', '').casefold() == stored_level
                    and list(invocation.get('target') or []) == stored_target
                    and entry.get('name') == 'L1_2_e_L1_3')
                if not cross:
                    raise PlacedSessionRefused(
                        'farewell checkpoint matches neither this origin nor '
                        'the supported forward entry: saved %s %s, live %s %s, '
                        'entry %s'
                        % (stored_level, stored_target, self.level,
                           list(self.target), entry.get('name')))
                expected_start = list(getattr(
                    self, '_journey_origin_start', self.walk_start))
            if (stored_identity.get('area_key') != self.area_key
                    or stored_identity.get('seed') != self.seed):
                raise PlacedSessionRefused(
                    'farewell checkpoint area/seed does not match this session')
            identity = {
                'level': stored_level, 'target': stored_target,
                'area_key': self.area_key, 'seed': self.seed}
            items, sdb = self._owner_paks()
            try:
                blobs = self.farewell_walk_resource_blobs()
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'farewell walk sources refused: %s' % exc) from exc
            try:
                committed, owner, requests, diary, walker = (
                    placed_checkpoint.decode_farewell_walk_checkpoint(
                        payload, identity, blobs, self.session_values(),
                        self.owner_evaluation_digest(), items, sdb))
                from quest_registration import QuestCatalog
                rows = diary.storyline_rows(QuestCatalog.from_pak(sdb))
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'farewell walker checkpoint refused: %s' % exc) from exc
            except (OSError, KeyError, ValueError, TypeError) as exc:
                raise PlacedSessionRefused(
                    'farewell walker diary source refused: %s' % exc) from exc
            if (walker['level'].casefold() != stored_level
                    or tuple(walker['target']) != tuple(stored_target)):
                raise PlacedSessionRefused(
                    'checkpoint walker target does not match this invocation')
            if tuple(walker['start']) != tuple(expected_start):
                raise PlacedSessionRefused(
                    'checkpoint walker origin does not match this invocation')
            x, y = placed_checkpoint.canonical_walker_xy(walker)
            from scene_render import Player as _Player, load_scene
            scene = self.walk_scene
            if cross:
                scene = load_scene(self.levels, stored_level, self.levels,
                                   self.scripts, None)
            prepared = _Player(scene, x, y, native=True)
            if prepared.blocked(x, y):
                raise PlacedSessionRefused(
                    'checkpoint walker position is blocked or outside the frame')
            if cross:
                self.level = stored_level
                self.target = tuple(stored_target)
                self.entry_point = None
                self.walk_scene = scene
                self.walk_origin_scene = scene
                self.walk_start = tuple(expected_start)
                self._journey_origin_start = tuple(expected_start)
                self._prepared_walk_geometry = None
            self.hero_owner = owner
            self.committed = committed
            self.quest_requests = list(requests)
            self.calculated_quests = QuestRegistrations(tuple(diary.roots), ())
            self.calculated_diary = diary
            self.calculated_diary_rows = rows
            self.walker = prepared
            self._apply_walker_doors(walker)
            self.checkpoint_path = path
            self.resumed = True
            self.closed_view = None
            self.last_reply = None
            self.published = None
            self.last_clear_header = None
            self.trade_preview = None
            from interaction import DialoguePresentation
            from placed_session import DialogueDelivery
            self.presentation = DialoguePresentation(None)
            self.delivery = DialogueDelivery(self.delivery.generation, False)
            return committed
        if profile != placed_checkpoint.WALKER_OWNER_PROFILE:
            raise PlacedSessionRefused('not a walker owner checkpoint')
        items, sdb = self._owner_paks()
        committed, owner, walker = placed_checkpoint.decode_walker_owner_checkpoint(
            payload, self.identity(), self.owner_resource_blobs(),
            self.session_values(), evaluation_digest=self.owner_evaluation_digest(),
            items_pak=items, sdb_pak=sdb)
        if walker['level'] != self.level or tuple(walker['target']) != tuple(self.target):
            raise PlacedSessionRefused('checkpoint walker target does not match this session')
        if tuple(walker['start']) != tuple(self.walk_start):
            raise PlacedSessionRefused('checkpoint walker origin does not match this session')
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player
        prepared = _Player(self.walk_scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused('checkpoint walker position is blocked or outside the frame')
        if not placed_checkpoint.walker_on_lattice(x, y, self.walk_start, 'cell'):
            raise PlacedSessionRefused('checkpoint walker position is off the 12px lattice')
        self.hero_owner = owner
        self.committed = committed
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        return committed

    def walk_adopt_walk_trade_entry(self, path):
        """Adopt the packaged L1_2 entry before walk geometry (schema 34)."""
        payload = placed_checkpoint.read_payload(path)
        try:
            if (placed_checkpoint.document_profile(payload)
                    == placed_checkpoint.WALK_TRADE_SPEAKER_PROFILE):
                stored = placed_checkpoint.read_walk_trade_speaker_identity(payload)
                entry = placed_checkpoint.read_walk_trade_speaker_entry(payload)
            else:
                stored = placed_checkpoint.read_walk_trade_identity(payload)
                entry = placed_checkpoint.read_walk_trade_entry(payload)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'walk trade checkpoint refused: %s' % exc) from exc
        if (stored['level'].casefold() != self.level.casefold()
                or list(stored['target']) != list(self.target)
                or stored['area_key'] != self.area_key
                or stored['seed'] != self.seed):
            raise PlacedSessionRefused(
                'walk trade checkpoint destination does not match this '
                'invocation')
        self.entry_point = dict(entry) if entry is not None else None
        self._walk_trade_entry = True
        self.resumed = True

    def walk_save_walk_trade_position(self, target):
        """Save exact walker XY with the purchased Gryn ledger (schema 34)."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('walk trade save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if self._checkpoint_profile(require_owner=True) != 'walk_trade_purchase':
            raise PlacedSessionRefused(
                'walk trade save requires the purchased Gryn trade at its '
                'closed boundary')
        if self.script_owners:
            raise PlacedSessionRefused(
                'the walk trade checkpoint does not represent script-person '
                'item moves')
        x, y = self.walker.x, self.walker.y
        if (not isinstance(x, int) or isinstance(x, bool)
                or not isinstance(y, int) or isinstance(y, bool)):
            raise PlacedSessionRefused(
                'the live walker position is not an integer pair')
        if x < 0 or y < 0 or x >= self.walk_scene.width or y >= self.walk_scene.height:
            raise PlacedSessionRefused(
                'the live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused('the live walker position is blocked')
        if self.entry_point is None:
            # Direct walk start: lattice origin is the invocation
            # walk_start itself (stored in the walker block).
            start = tuple(self.walk_start)
        else:
            # walk_travel never advances walk_start past the invocation
            # origin, so the destination lattice origin is the packaged
            # entry start itself.
            from scene_render import PERSON_UNIT
            start = (self.entry_point['x'] * PERSON_UNIT[0]
                     + PERSON_UNIT[0] // 2,
                     self.entry_point['y'] * PERSON_UNIT[1]
                     + PERSON_UNIT[1] // 2)
        if not placed_checkpoint.walker_on_lattice(x, y, start, 'cell'):
            raise PlacedSessionRefused(
                'the live walker position is off the 12px lattice')
        items, sdb = self._owner_paks()
        walker = {'level': self.level, 'target': list(self.target),
                  'start': list(start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        return placed_checkpoint.save_walk_trade_checkpoint(
            target, self.identity(), self.committed, self.hero_owner,
            self.trade_market, self.trade_receipt, self.quest_requests,
            walker, self.entry_point, self.owner_resource_blobs(),
            self.session_values(),
            evaluation_digest=self.owner_evaluation_digest(),
            items_pak=items, sdb_pak=sdb)

    def walk_load_walk_trade_position(self, path, payload=None):
        """Decode schema 34 and install walker XY plus the purchased ledger."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('the walk trade profile requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        try:
            stored = placed_checkpoint.read_walk_trade_identity(payload)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'walk trade checkpoint refused: %s' % exc) from exc
        if (stored['area_key'] != self.area_key or stored['seed'] != self.seed
                or stored['level'].casefold() != self.level.casefold()
                or list(stored['target']) != list(self.target)):
            raise PlacedSessionRefused(
                'walk trade checkpoint does not match this walking invocation')
        items, sdb = self._owner_paks()
        try:
            committed, owner, market, receipt, requests, walker, _entry = (
                placed_checkpoint.decode_walk_trade_purchase_checkpoint(
                    payload, stored, self.owner_resource_blobs(),
                    self.session_values(),
                    evaluation_digest=self.owner_evaluation_digest(),
                    items_pak=items, sdb_pak=sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'walk trade checkpoint refused: %s' % exc) from exc
        if (walker['level'].casefold() != stored['level'].casefold()
                or list(walker['target']) != list(stored['target'])):
            raise PlacedSessionRefused(
                'checkpoint walker target does not match this invocation')
        # RE-C668 r3 (3008): transactional reader - the restart origin
        # is adopted only in the install block after every late
        # validation, so a refused held load leaves it untouched.
        new_start = (tuple(walker['start']) if _entry is None
                     else tuple(self.walk_start))
        if tuple(walker['start']) != new_start:
            raise PlacedSessionRefused(
                'checkpoint walker origin does not match this invocation')
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player
        prepared = _Player(self.walk_scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint walker position is blocked or outside the frame')
        prepared_calculated = self._prepare_calculated_close(
            None, list(requests), previous=[])
        self.hero_owner = owner
        self.committed = committed
        self.quest_requests = list(requests)
        self.walk_start = new_start
        self.entry_point = dict(_entry) if _entry is not None else None
        if prepared_calculated is None:
            self.calculated_quests = None
            self.calculated_diary = None
            self.calculated_diary_rows = ()
        else:
            self._install_calculated_close(prepared_calculated)
        self.trade_market = market
        self.trade_market_initial = None
        self.trade_receipt = receipt
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self._speaker_close = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        return committed

    def walk_save_walk_trade_speaker_position(self, target):
        """Save walker XY at a closed speaker with the purchased ledger (schema 35)."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('walk trade speaker save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if self._checkpoint_profile(require_owner=True) != 'walk_trade_speaker_purchase':
            raise PlacedSessionRefused(
                'walk trade speaker save requires a purchased registry '
                'ledger at a closed speaker in the merchant level')
        _close = getattr(self, '_speaker_close', None)
        if _close is None or tuple(_close[0]) != tuple(self.target):
            raise PlacedSessionRefused(
                'walk trade speaker save requires a conversation closed '
                'at the current speaker')
        from dialogue_entry import placed_person_entry
        try:
            placed_person_entry(self.levels, self.scripts, self.level,
                                position=tuple(self.target))
        except Exception as exc:
            raise PlacedSessionRefused(
                'walk trade speaker target is not a packaged speaker: %s'
                % exc) from exc
        if self.script_owners:
            raise PlacedSessionRefused(
                'the walk trade speaker checkpoint does not represent '
                'script-person item moves')
        x, y = self.walker.x, self.walker.y
        if (not isinstance(x, int) or isinstance(x, bool)
                or not isinstance(y, int) or isinstance(y, bool)):
            raise PlacedSessionRefused(
                'the live walker position is not an integer pair')
        if x < 0 or y < 0 or x >= self.walk_scene.width or y >= self.walk_scene.height:
            raise PlacedSessionRefused(
                'the live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused('the live walker position is blocked')
        if self.entry_point is None:
            start = tuple(self.walk_start)
        else:
            from scene_render import PERSON_UNIT
            start = (self.entry_point['x'] * PERSON_UNIT[0]
                     + PERSON_UNIT[0] // 2,
                     self.entry_point['y'] * PERSON_UNIT[1]
                     + PERSON_UNIT[1] // 2)
        if not placed_checkpoint.walker_on_lattice(x, y, start, 'cell'):
            raise PlacedSessionRefused(
                'the live walker position is off the 12px lattice')
        items, sdb = self._owner_paks()
        walker = {'level': self.level, 'target': list(self.target),
                  'merchant_person_id': self.trade_market.merchant_person_id,
                  'merchant_position': list(self.trade_market.merchant_position),
                  'start': list(start), 'x': x, 'y': y, 'step': 12,
                  'lattice': 'cell', **self._walker_doors_field()}
        return placed_checkpoint.save_walk_trade_speaker_checkpoint(
            target, self.identity(), self.committed, self.hero_owner,
            self.trade_market, self.trade_receipt, self.quest_requests,
            walker, self.entry_point, self.owner_resource_blobs(),
            self.session_values(),
            evaluation_digest=self.owner_evaluation_digest(),
            items_pak=items, sdb_pak=sdb)

    def walk_load_walk_trade_speaker_position(self, path, payload=None):
        """Decode schema 35 and install walker XY plus the purchased ledger."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused(
                'the walk trade speaker profile requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        try:
            stored = placed_checkpoint.read_walk_trade_speaker_identity(payload)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'walk trade speaker checkpoint refused: %s' % exc) from exc
        if (stored['area_key'] != self.area_key or stored['seed'] != self.seed
                or stored['level'].casefold() != self.level.casefold()
                or list(stored['target']) != list(self.target)):
            raise PlacedSessionRefused(
                'walk trade speaker checkpoint does not match this '
                'walking invocation')
        items, sdb = self._owner_paks()
        try:
            committed, owner, market, receipt, requests, walker, _entry = (
                placed_checkpoint.decode_walk_trade_speaker_checkpoint(
                    payload, stored, self.owner_resource_blobs(),
                    self.session_values(),
                    evaluation_digest=self.owner_evaluation_digest(),
                    items_pak=items, sdb_pak=sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'walk trade speaker checkpoint refused: %s' % exc) from exc
        if (walker['level'].casefold() != stored['level'].casefold()
                or list(walker['target']) != list(stored['target'])
                or walker['merchant_person_id'] != market.merchant_person_id
                or list(walker['merchant_position'])
                != list(market.merchant_position)):
            raise PlacedSessionRefused(
                'checkpoint speaker walker does not match this invocation')
        new_start = (tuple(walker['start']) if _entry is None
                     else tuple(self.walk_start))
        if tuple(walker['start']) != new_start:
            raise PlacedSessionRefused(
                'checkpoint speaker walker origin does not match this '
                'invocation')
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player
        prepared = _Player(self.walk_scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint speaker walker position is blocked or outside '
                'the frame')
        prepared_calculated = self._prepare_calculated_close(
            None, list(requests), previous=[])
        self.hero_owner = owner
        self.committed = committed
        self.quest_requests = list(requests)
        self.walk_start = new_start
        self.entry_point = dict(_entry) if _entry is not None else None
        if prepared_calculated is None:
            self.calculated_quests = None
            self.calculated_diary = None
            self.calculated_diary_rows = ()
        else:
            self._install_calculated_close(prepared_calculated)
        self.trade_market = market
        self.trade_market_initial = None
        self.trade_receipt = receipt
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = {'kind': 'closed_without_page'}
        self._speaker_close = (tuple(self.target), None)
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        return committed

    def walk_adopt_journey_entry(self, path):
        """Adopt only the packaged destination entry before walk geometry."""
        payload = placed_checkpoint.read_payload(path)
        profile = placed_checkpoint.document_profile(payload)
        if profile == placed_checkpoint.GUARDIAN_WALK_PROFILE:
            stored = placed_checkpoint.read_guardian_walk_identity(payload)
        elif profile == placed_checkpoint.PAID_L10_PROFILE:
            stored = placed_checkpoint.read_paid_l10_identity(payload)
        elif profile == placed_checkpoint.RETURNED_JOURNEY_PROFILE:
            stored = placed_checkpoint.read_returned_journey_identity(payload)
        elif profile in (placed_checkpoint.JOURNEY_INTERIOR_PROFILE,
                         placed_checkpoint.JOURNEY_RETURN_PROFILE):
            stored = placed_checkpoint.read_journey_walk_identity(
                payload, **placed_checkpoint.journey_trio(profile))
        else:
            stored = placed_checkpoint.read_journey_walk_identity(payload)
        identity = stored['identity']
        if (identity['level'].casefold() != self.level.casefold()
                or tuple(identity['target']) != tuple(self.target)):
            raise PlacedSessionRefused(
                'journey checkpoint destination does not match this invocation')
        self.entry_point = dict(identity['entry_point'])
        self.resumed = True
        origin = stored['origin']
        self.invocation_identity = {
            'level': origin['level'], 'target': tuple(origin['target']),
            'area_key': origin['area_key'], 'seed': origin['seed']}
        self._journey_origin_start = tuple(origin['start'])

    def _journey_walk_identity(self, stored):
        """Rebuild the exact destination identity from packaged edges."""
        from travel import destination_entry_point, exits_from, load_exits
        if not isinstance(stored, dict) or stored.get('entry_point') is None:
            raise PlacedSessionRefused(
                'journey checkpoint has no packaged destination entry')
        entry = stored['entry_point']
        level = stored['level'].casefold()
        if entry['target_level'].casefold() != level:
            raise PlacedSessionRefused(
                'journey entry targets %s, not stored level %s'
                % (entry['target_level'], level))
        source = entry['source_level']
        edges = [edge for edge in exits_from(source, load_exits(self.levels)[0])
                 if edge.target_level.casefold() == level]
        if len(edges) != 1:
            raise PlacedSessionRefused(
                'the packaged route %s -> %s is not a single supported edge'
                % (source, level))
        edge = edges[0]
        if (edge.script_name != entry['script_name']
                or edge.entry != entry['name']):
            raise PlacedSessionRefused(
                'journey checkpoint entry does not match the packaged edge')
        resolved = destination_entry_point(self.levels, edge)
        if resolved is None or resolved.name != entry['name']:
            raise PlacedSessionRefused(
                'journey checkpoint entry is not the packaged destination entry')
        expected = {
            'level': level, 'target': [resolved.x, resolved.y],
            'area_key': self.area_key, 'seed': self.seed,
            'entry_point': {
                'name': resolved.name, 'x': resolved.x, 'y': resolved.y,
                'direction': resolved.direction, 'source_level': edge.source_level,
                'script_name': edge.script_name,
                'target_level': edge.target_level}}
        if (stored['target'] != expected['target']
                or stored['entry_point'] != expected['entry_point']):
            raise PlacedSessionRefused(
                'journey checkpoint destination geometry does not match the '
                'packaged edge')
        return expected

    def _guardian_walk_identity(self, stored):
        if not isinstance(stored, dict) or stored.get('entry_point') is None:
            raise PlacedSessionRefused(
                'guardian checkpoint has no packaged destination entry')
        entry = stored['entry_point']
        if (stored['level'].casefold() != 'l1_1'
                or list(stored['target']) != [38, 51]
                or entry['name'] != 'L1_1_e_L1_2'
                or entry['x'] != 36 or entry['y'] != 60
                or entry['direction'] != 5):
            raise PlacedSessionRefused(
                'guardian checkpoint identity is not the earned L1_1 endpoint')
        check = dict(stored)
        check['target'] = [entry['x'], entry['y']]
        expected = self._journey_walk_identity(check)
        expected['target'] = [38, 51]
        return expected

    def walk_save_guardian_position(self, target):
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('guardian position save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if (self.level.casefold() != 'l1_1'
                or tuple(self.target) != (38, 51)
                or self.entry_point is None
                or self.entry_point.get('name') != 'L1_1_e_L1_2'):
            raise PlacedSessionRefused(
                'the guardian save requires the earned L1_1 endpoint')
        if self._checkpoint_profile(require_owner=True) != 'guardian_walk':
            raise PlacedSessionRefused(
                'the guardian save requires the earned guardian close state')
        x, y = self.walker.x, self.walker.y
        if x < 0 or y < 0 or x >= self.walk_scene.width or y >= self.walk_scene.height:
            raise PlacedSessionRefused('the live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused('the live walker position is blocked')
        diary = getattr(self, 'calculated_diary', None)
        if diary is None:
            raise PlacedSessionRefused(
                'the guardian save needs one installed calculated diary')
        identity = dict(self.identity())
        identity['entry_point'] = dict(self.entry_point)
        walker = {'level': self.level, 'target': list(self.target),
                  'start': list(self.walk_start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        return placed_checkpoint.save_guardian_walk_checkpoint(
            target, identity, self.committed, self.hero_owner, walker,
            self.journey_walk_origin(),
            self.journey_walk_resource_blobs(identity), self.session_values(),
            evaluation_digest=self.owner_evaluation_digest(),
            items_pak=items, sdb_pak=sdb,
            requests=self.quest_requests, diary=diary)

    @_with_checkpoint_source
    def walk_load_guardian_position(self, path, payload=None):
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        stored = placed_checkpoint.read_guardian_walk_identity(payload)
        expected = self._guardian_walk_identity(stored['identity'])
        identity = dict(expected)
        identity['entry_point'] = dict(expected['entry_point'])
        origin = self.journey_walk_origin()
        at_destination = (identity['level'].casefold() == self.level.casefold()
                          and tuple(identity['target']) == tuple(self.target))
        at_origin = (origin['level'].casefold() == self.level.casefold()
                     and tuple(origin['target']) == tuple(self.target))
        if not (at_destination or at_origin):
            raise PlacedSessionRefused(
                'guardian checkpoint destination matches neither this session '
                'nor its restart origin')
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        committed, owner, requests, diary, walker, stored_origin = (
            placed_checkpoint.decode_guardian_walk_checkpoint(
                payload, identity, origin, blobs, self.session_values(),
                self.owner_evaluation_digest(), items, sdb))
        from quest_registration import QuestCatalog
        rows = diary.storyline_rows(QuestCatalog.from_pak(sdb))
        if tuple(walker['start']) != tuple(origin['start']):
            raise PlacedSessionRefused(
                'guardian checkpoint walker origin does not match this invocation')
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        if at_destination:
            scene = self.walk_scene
        else:
            scene = load_scene(self.levels, identity['level'].casefold(),
                               self.levels, self.scripts, None)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'guardian checkpoint walker position is blocked or outside the frame')
        if at_origin:
            origin_scene = self.walk_scene
        else:
            origin_scene = self.walk_origin_scene
            if origin_scene is None:
                origin_scene = load_scene(self.levels, origin['level'].casefold(),
                                          self.levels, self.scripts, None)
        self.level = identity['level'].casefold()
        self.target = tuple(identity['target'])
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = tuple(origin['start'])
        self.hero_owner = owner
        self.committed = committed
        self.quest_requests = list(requests)
        self.calculated_quests = QuestRegistrations(tuple(diary.roots), ())
        self.calculated_diary = diary
        self.calculated_diary_rows = rows
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed

    def paid_l10_resource_blobs(self, identity):
        """Exact packaged scenes and both dialogue members for the paid route."""
        from dialogue_entry import placed_person_entry
        blobs = {}
        for level in ('l10_1', 'l10_2'):
            key = 'levels\\lvl\\%s.lvl' % level
            if key not in self.levels.by_name:
                raise PlacedSessionRefused(
                    'the paid route scene %s is not packaged' % level)
            blobs[key] = self.levels.read(key)
            for prefix in ('levels\\single\\', 'levels\\multiplayer\\'):
                member = prefix + level + '\\' + level + '.sef'
                if member in self.levels.by_name:
                    blobs[member] = self.levels.read(member)
                    break
        for level, position in (('l10_1', (210, 125)),
                                ('l10_2', (158, 283))):
            record = placed_person_entry(self.levels, self.scripts, level,
                                         position=position)
            blobs[record['dialogue_member']] = self.scripts.read(
                record['dialogue_member'])
        return blobs

    def commander_close_resource_blobs(self, identity):
        """Schema25's paid sources plus the earned P251 and return-script copies."""
        blobs = self.paid_l10_resource_blobs(identity)
        p251 = 'scripts\\dialogs\\scen1\\l10_2_1.p251_king.d251.age.cs'
        if p251 not in self.scripts.by_name:
            raise PlacedSessionRefused(
                'the earned P251 dialogue member is not packaged')
        blobs[p251] = self.scripts.read(p251)
        for member in self.levels.by_name:
            if member.rsplit('\\', 1)[-1].casefold() == 'tg_exit_l10_1.scr':
                blobs[member] = self.levels.read(member)
        if not any(key.rsplit('\\', 1)[-1].casefold()
                   == 'tg_exit_l10_1.scr' for key in blobs):
            raise PlacedSessionRefused(
                'the road-to-capital exit script is not packaged')
        return blobs

    def commander_reward_resource_blobs(self, identity):
        """Schema26 sources: schema25 pins plus both packaged P540 graphs."""
        blobs = self.commander_close_resource_blobs(identity)
        for member in (
                'scripts\\dialogs\\l10_1\\'
                'l10.p540_turbernian_commander.d540.age.cs',
                'scripts\\dialogs\\multic\\'
                'l10.p540_turbernian_commander.d540.age.cs'):
            if member not in self.scripts.by_name:
                raise PlacedSessionRefused(
                    'the earned Commander reward dialogue is not packaged')
            blobs[member] = self.scripts.read(member)
        return blobs

    def walk_save_paid_l10_position(self, target):
        """Save the earned closed l10_2 paid pair with the l10_1 Restart origin."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('paid l10 save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if self._checkpoint_profile(require_owner=True) != 'paid_l10':
            raise PlacedSessionRefused(
                'the paid l10 save requires the earned 812/995+532/1 Hero '
                'and recipient MON_1_0_1=5 at l10_2')
        x, y = self.walker.x, self.walker.y
        if x < 0 or y < 0 or x >= self.walk_scene.width or y >= self.walk_scene.height:
            raise PlacedSessionRefused('the live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused('the live walker position is blocked')
        identity = dict(self.identity())
        identity['entry_point'] = dict(self.entry_point)
        identity['target'] = [identity['entry_point']['x'],
                             identity['entry_point']['y']]
        walker = {'level': self.level, 'target': list(identity['target']),
                  'start': list(self.walk_start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        return placed_checkpoint.save_paid_l10_checkpoint(
            target, identity, self.committed, self.hero_owner,
            self.script_owners, walker, self.journey_walk_origin(),
            self.session_values(), items, sdb,
            self.paid_l10_resource_blobs(identity),
            self.owner_evaluation_digest())

    def walk_load_paid_l10_position(self, path, payload=None):
        """Decode and install the paid l10_2 pair only after scene preparation.

        A caller that already selected this profile may pass the exact bytes it
        read, so one action cannot route by one document and install another.
        """
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        stored = placed_checkpoint.read_paid_l10_identity(payload)
        stored_identity = stored['identity']
        expected = self._journey_walk_identity(stored_identity)
        identity = dict(expected)
        identity['entry_point'] = dict(expected['entry_point'])
        origin = self.journey_walk_origin()
        items, sdb = self._owner_paks()
        try:
            decoded = placed_checkpoint.decode_paid_l10_checkpoint(
                payload, identity, origin, self.session_values(), items, sdb,
                self.paid_l10_resource_blobs(identity),
                self.owner_evaluation_digest())
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'paid l10 checkpoint refused: %s' % exc) from exc
        walker = decoded['walker']
        if tuple(walker['start']) != tuple(origin['start']):
            raise PlacedSessionRefused(
                'checkpoint paid walker origin does not match this invocation')
        from scene_render import Player as _Player, load_scene
        scene = load_scene(self.levels, identity['level'].casefold(),
                           self.levels, self.scripts, None)
        prepared = _Player(
            scene, *placed_checkpoint.canonical_walker_xy(walker),
            native=True)
        if prepared.blocked(prepared.x, prepared.y):
            raise PlacedSessionRefused(
                'checkpoint paid walker position is blocked or outside the frame')
        origin_scene = self.walk_origin_scene
        if origin_scene is None:
            origin_scene = load_scene(self.levels, origin['level'].casefold(),
                                      self.levels, self.scripts, None)
        self.level = identity['level'].casefold()
        self.target = tuple(identity['target'])
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = tuple(origin['start'])
        self.hero_owner = decoded['owner']
        self.script_owners = decoded['script_owners']
        self.committed = decoded['committed']
        self.quest_requests = []
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored['origin']['level'],
            'target': tuple(stored['origin']['target']),
            'area_key': stored['origin']['area_key'],
            'seed': stored['origin']['seed']}
        self._journey_origin_start = tuple(stored['origin']['start'])
        return decoded['committed']

    def _journey_snapshot_identity(self):
        """Packaged l1_2 entry identity for a live entry or speaker target."""
        if self.entry_point is None:
            raise PlacedSessionRefused(
                'the walk journey save requires the earned l1_2 entry state')
        entry = dict(self.entry_point)
        if self.level.casefold() != str(
                entry.get('target_level', '')).casefold():
            raise PlacedSessionRefused(
                'the walk journey save requires the earned l1_2 entry state')
        expected = self._journey_walk_identity({
            'level': entry['target_level'],
            'target': [entry['x'], entry['y']],
            'entry_point': entry})
        if tuple(self.target) == tuple(expected['target']):
            return expected
        if any(tuple(row['position']) == tuple(self.target)
               for row in self.speaker_rows()):
            return expected
        raise PlacedSessionRefused(
            'the walk journey save requires the adopted entry or a current '
            'speaker target')

    def _journey_speaker_close(self):
        """Validated answered-priest selection for a town journey save.

        One shared decision for the CLI save gate and every writer
        (including the panel, which calls the writer directly): entry
        target with no current close is an ordinary walking save;
        a speaker target is a speaker save only with the exact
        answered close, and any inconsistent or dismissed selection
        refuses instead of silently demoting to the entry.
        """
        entry = dict(self.entry_point)
        if entry not in (placed_checkpoint.JOURNEY_TOWN_ENTRY,
                         placed_checkpoint.JOURNEY_RETURN_ENTRY):
            if (entry == placed_checkpoint.JOURNEY_INTERIOR_ENTRY
                    and tuple(self.target) != (entry['x'], entry['y'])):
                raise PlacedSessionRefused(
                    'the journey interior save requires the entry target; '
                    'speaker selection is not represented there')
            return None
        want = placed_checkpoint.JOURNEY_SPEAKER_CLOSE
        close = getattr(self, '_speaker_close', None)
        if tuple(self.target) == (entry['x'], entry['y']):
            if close is not None:
                raise PlacedSessionRefused(
                    'journey save selection is inconsistent: entry target '
                    'with a stale speaker close; state unchanged')
            return None
        if tuple(self.target) != tuple(want['target']):
            raise PlacedSessionRefused(
                'the journey save requires the adopted entry or the '
                'closed priest selection; state unchanged')
        if close != (tuple(want['target']), want['reply']):
            raise PlacedSessionRefused(
                'journey save at the priest requires the answered close '
                '(reply 568); dismissed or unanswered selection refused')
        if self.last_reply != want['reply']:
            raise PlacedSessionRefused(
                'journey save selection is inconsistent: last reply is '
                'not the answered priest reply; state unchanged')
        if (self.closed_view or {}).get('kind') != 'closed_without_page':
            raise PlacedSessionRefused(
                'journey save selection is inconsistent: conversation '
                'is not closed without a page; state unchanged')
        from dialogue_entry import placed_person_entry
        try:
            record = placed_person_entry(
                self.levels, self.scripts, 'l1_2',
                position=tuple(want['target']))
            rows = [row for row in self.speaker_rows()
                    if tuple(row['position']) == tuple(want['target'])
                    and row['person_id'] == want['person_id']]
        except Exception as exc:
            raise PlacedSessionRefused(
                'journey priest selection source refused: %s' % exc) from exc
        if (len(rows) != 1 or record.get('person_id') != want['person_id']
                or record.get('dialogue_member')
                != rows[0]['dialogue_member']):
            raise PlacedSessionRefused(
                'journey priest selection is not the packaged bound '
                'speaker; state unchanged')
        return {'person_id': want['person_id'],
                'target': list(want['target']), 'reply': want['reply']}

    def walk_save_journey_position(self, target):
        """Save exact destination XY, carried progress and the l1_3 Restart origin."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('journey position save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        identity = self._journey_snapshot_identity()
        if self._checkpoint_profile(require_owner=True) != 'journey':
            raise PlacedSessionRefused(
                'the walk journey save requires the earned destination journey')
        x, y = self.walker.x, self.walker.y
        if x < 0 or y < 0 or x >= self.walk_scene.width or y >= self.walk_scene.height:
            raise PlacedSessionRefused('the live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused('the live walker position is blocked')
        returned_entry = (identity['entry_point'].get('name')
                          == 'L1_2_e_L1_1')
        if (not returned_entry
                and not placed_checkpoint.walker_on_lattice(
                    x, y, self.walk_start, 'cell')):
            raise PlacedSessionRefused('the live walker position is off the 12px lattice')
        diary = getattr(self, 'calculated_diary', None)
        if diary is None:
            raise PlacedSessionRefused(
                'the journey save needs one installed calculated diary')
        # RE-C670 r2 leg 5 / r3 leg 1: refuse before replacing any
        # file when the live state is not the exact state the journey
        # reader pins for this reconstructed route; never drop
        # script-person moves to fit the profile. The genuine schema
        # 19 return requires its own three-key commitments including
        # CryindgGuard_povtor; town/interior routes keep farewell.
        _expected_committed = (
            placed_checkpoint.RETURNED_JOURNEY_COMMITTED if returned_entry
            else placed_checkpoint.FAREWELL_COMMITTED)
        if dict(self.committed or {}) != dict(_expected_committed):
            raise PlacedSessionRefused(
                'the journey save requires the exact earned commitments '
                'for this route; state unchanged')
        _owner_items = tuple(
            (item.kind, item.item_reference, item.amount,
             item.raw_flags, item.stack_limit)
            for item in self.hero_owner.current_owner.items)
        if _owner_items != placed_checkpoint.FAREWELL_ITEMS:
            raise PlacedSessionRefused(
                'the journey save requires the exact earned owner rows; '
                'state unchanged')
        if getattr(self, 'script_owners', None):
            raise PlacedSessionRefused(
                'the journey save cannot represent script-person item '
                'moves; state unchanged')
        speaker_close = self._journey_speaker_close()
        identity = dict(identity)
        identity['entry_point'] = dict(self.entry_point)
        walker = {'level': self.level, 'target': list(identity['target']),
                  'start': list(self.walk_start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        # RE-C670 r4 leg 1: refuse before replacing any file when the
        # live door delta names no packaged destination door.
        _saved_doors = walker.get('doors')
        if _saved_doors:
            _unknown = sorted(set(_saved_doors)
                              - set(self._door_initial_states()))
            if _unknown:
                raise PlacedSessionRefused(
                    'the journey save door state is not representable '
                    'for this level: %s; state unchanged'
                    % (', '.join(_unknown),))
        items, sdb = self._owner_paks()
        if returned_entry:
            return placed_checkpoint.save_returned_journey_walk_checkpoint(
                target, identity, self.committed, self.hero_owner, walker,
                self.journey_walk_origin(),
                self.journey_walk_resource_blobs(identity),
                self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb,
                requests=self.quest_requests, diary=diary,
                script_owners=self.script_owners)
        if identity['entry_point'].get('name') == 'L1_2_e_L1_2_1':
            return placed_checkpoint.save_journey_walk_checkpoint(
                target, identity, self.committed, self.hero_owner, walker,
                self.journey_walk_origin(),
                self.journey_walk_resource_blobs(identity),
                self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb,
                requests=self.quest_requests, diary=diary,
                destination=placed_checkpoint.JOURNEY_RETURN_DESTINATION,
                schema=placed_checkpoint.JOURNEY_RETURN_SCHEMA,
                profile=placed_checkpoint.JOURNEY_RETURN_PROFILE,
                speaker_close=speaker_close)
        if identity['entry_point'].get('name') == 'L1_2_1_e_L1_2':
            return placed_checkpoint.save_journey_walk_checkpoint(
                target, identity, self.committed, self.hero_owner, walker,
                self.journey_walk_origin(),
                self.journey_walk_resource_blobs(identity),
                self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb,
                requests=self.quest_requests, diary=diary,
                destination=placed_checkpoint.JOURNEY_INTERIOR_DESTINATION,
                schema=placed_checkpoint.JOURNEY_INTERIOR_SCHEMA,
                profile=placed_checkpoint.JOURNEY_INTERIOR_PROFILE)
        return placed_checkpoint.save_journey_walk_checkpoint(
            target, identity, self.committed, self.hero_owner, walker,
            self.journey_walk_origin(),
            self.journey_walk_resource_blobs(identity), self.session_values(),
            evaluation_digest=self.owner_evaluation_digest(),
            items_pak=items, sdb_pak=sdb,
            requests=self.quest_requests, diary=diary,
            speaker_close=speaker_close)

    def walk_save_l10_5_position(self, target):
        """Save the closed P551 visit only on the exact authored l10_5 edge."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('l10_5 save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if (self.level.casefold() != 'l10_5'
                or self.entry_point is None
                or self.entry_point.get('name') != 'L10_5_e_L10_1'
                or self.entry_point.get('x') != 90
                or self.entry_point.get('y') != 126
                or self.entry_point.get('direction') != 0):
            raise PlacedSessionRefused(
                'the l10_5 save requires the exact L10_5_e_L10_1 entry')
        committed = dict(self.committed or {})
        if (committed.get('L12_Colonel_povtor') != 1.0
                or committed.get('L13_female1_povtor') != 1.0
                or set(committed) != {'L12_Colonel_povtor',
                                      'L13_female1_povtor'}):
            raise PlacedSessionRefused(
                'the l10_5 save requires Commander scalar1 and the closed '
                'P551 scalar')
        if self.hero_owner is None:
            raise PlacedSessionRefused(
                'the l10_5 save needs the earned Hero owner')
        rows = {(item.item_reference, item.amount)
                for item in self.hero_owner.current_owner.items}
        if rows != {(532, 1), (812, 1000)}:
            raise PlacedSessionRefused(
                'the l10_5 save requires owner 532/1+812/1000')
        if self.script_owners:
            raise PlacedSessionRefused(
                'the l10_5 checkpoint cannot carry script item moves')
        if getattr(self, 'quest_requests', None):
            raise PlacedSessionRefused(
                'the l10_5 checkpoint cannot carry quest requests')
        if getattr(self, 'calculated_diary', None) is not None:
            raise PlacedSessionRefused(
                'the l10_5 checkpoint cannot carry a calculated diary')
        x, y = self.walker.x, self.walker.y
        if (x < 0 or y < 0 or x >= self.walk_scene.width
                or y >= self.walk_scene.height):
            raise PlacedSessionRefused(
                'the live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused(
                'the live walker position is blocked')
        identity = dict(self.identity())
        identity['target'] = [90, 126]
        identity['entry_point'] = dict(self.entry_point)
        origin = self.journey_walk_origin()
        walker = {'level': 'l10_5', 'target': [90, 126],
                  'start': list(origin['start']), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        return placed_checkpoint.save_l10_5_walk_checkpoint(
            target, identity, committed, self.hero_owner, walker, origin,
            self.journey_walk_resource_blobs(identity), self.session_values(),
            self.owner_evaluation_digest(), items, sdb,
            script_owners=self.script_owners)

    @_with_checkpoint_source
    def walk_load_l10_5_position(self, path, payload=None, startup=False):
        """Install the bounded l10_5 closed visit after preparing its scene."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.L10_5_WALK_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the l10_5 P551 visit profile')
        stored = placed_checkpoint.read_l10_5_walk_identity(payload)
        expected = self._journey_walk_identity(stored['identity'])
        identity = dict(expected)
        identity['entry_point'] = dict(expected['entry_point'])
        at_visit = self.level.casefold() == 'l10_5'
        returned = (self.level.casefold() == 'l10_1'
                    and (self.entry_point is None
                         or (self.entry_point.get('name')
                             == 'L10_1_e_L10_5')))
        if not (at_visit or returned):
            raise PlacedSessionRefused(
                'the l10_5 checkpoint matches neither the destination nor '
                'its authored l10_1 return')
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        try:
            committed, owner, walker, stored_origin = (
                placed_checkpoint.decode_l10_5_walk_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'l10_5 checkpoint refused: %s' % exc) from exc
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        if at_visit:
            scene = self.walk_scene
            origin_scene = self.walk_origin_scene
        else:
            scene = load_scene(self.levels, 'l10_5', self.levels,
                               self.scripts, None)
            origin_scene = self.walk_scene
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint l10_5 walker position is blocked or outside the '
                'frame')
        self.level = 'l10_5'
        self.target = [90, 126]
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in stored_origin['start']]
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = {}
        self.quest_requests = []
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed

    def walk_save_l21_2_position(self, target):
        """Save the reached l21_2 cave visit after an ordinary walk."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('l21_2 save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if (self.level.casefold() != 'l21_2'
                or self.entry_point is None
                or self.entry_point.get('name') != 'L21_2_e_L10_5'
                or self.entry_point.get('x') != 95
                or self.entry_point.get('y') != 338
                or self.entry_point.get('direction') != 0):
            raise PlacedSessionRefused(
                'the l21_2 save requires the exact L21_2_e_L10_5 entry')
        if self.hero_owner is None:
            raise PlacedSessionRefused(
                'the l21_2 save needs the earned Hero owner')
        try:
            committed, script_owners = placed_checkpoint.l21_2_walk_state(
                self.committed, self.hero_owner, self.script_owners)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(str(exc)) from exc
        if getattr(self, 'quest_requests', None):
            raise PlacedSessionRefused(
                'the l21_2 checkpoint cannot carry quest requests')
        if getattr(self, 'calculated_diary', None) is not None:
            raise PlacedSessionRefused(
                'the l21_2 checkpoint cannot carry a calculated diary')
        x, y = self.walker.x, self.walker.y
        if (x < 0 or y < 0 or x >= self.walk_scene.width
                or y >= self.walk_scene.height):
            raise PlacedSessionRefused(
                'the live cave walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused(
                'the live cave walker position is blocked')
        identity = dict(self.identity())
        identity['target'] = [95, 338]
        identity['entry_point'] = dict(self.entry_point)
        origin = self.journey_walk_origin()
        walker = {'level': 'l21_2', 'target': [95, 338],
                  'start': list(origin['start']), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        return placed_checkpoint.save_l21_2_walk_checkpoint(
            target, identity, committed, self.hero_owner, walker, origin,
            self.journey_walk_resource_blobs(identity), self.session_values(),
            self.owner_evaluation_digest(), items, sdb,
            script_owners=script_owners)

    @_with_checkpoint_source
    def walk_load_l21_2_position(self, path, payload=None, startup=False):
        """Install the closed cave visit after preparing l21_2 and its origin."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.L21_2_WALK_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the l21_2 cave visit profile')
        stored = placed_checkpoint.read_l21_2_walk_identity(payload)
        expected = self._journey_walk_identity(stored['identity'])
        identity = dict(expected)
        identity['entry_point'] = dict(expected['entry_point'])
        at_cave = self.level.casefold() == 'l21_2'
        returned = (self.level.casefold() == 'l10_5'
                    and self.entry_point is not None
                    and self.entry_point.get('name') == 'L10_5_e_L21_2')
        fresh_commander = (self.level.casefold() == 'l10_1'
                           and tuple(self.target) == (210, 125)
                           and self.entry_point is None)
        cave_returned_commander = (
            self.level.casefold() == 'l10_1'
            and tuple(self.target) == (210, 125)
            and self.entry_point is not None
            and self.entry_point.get('name') == 'L10_1_e_L10_5')
        if not (at_cave or returned or fresh_commander
                or cave_returned_commander):
            raise PlacedSessionRefused(
                'the l21_2 checkpoint matches neither the cave, its l10_5 '
                'return nor a Commander launcher/closed state')
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        try:
            committed, owner, script_owners, walker, stored_origin = (
                placed_checkpoint.decode_l21_2_walk_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'l21_2 checkpoint refused: %s' % exc) from exc
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        if at_cave:
            scene = self.walk_scene
        else:
            scene = load_scene(self.levels, 'l21_2', self.levels,
                               self.scripts, None)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint l21_2 walker position is blocked or outside the frame')
        if fresh_commander or cave_returned_commander:
            origin_scene = self.walk_scene
        else:
            origin_scene = load_scene(self.levels, 'l10_1', self.levels,
                                      self.scripts, None)
        self.level = 'l21_2'
        self.target = [95, 338]
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in stored_origin['start']]
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = dict(script_owners)
        self.quest_requests = []
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed

    def walk_save_palace_cave_position(self, target):
        """Save the walked palace-origin cave visit with the P251 requests."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused(
                'palace cave save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        entry = self.entry_point or {}
        if (self.level.casefold() != 'l21_2'
                or tuple(self.target) != (325, 322)
                or entry.get('name') != 'L21_2_e_L10_2_1'
                or entry.get('x') != 325 or entry.get('y') != 322
                or entry.get('direction') != 0
                or entry.get('source_level', '').casefold() != 'l10_2_1'
                or entry.get('script_name') != 'tg_exit_L21_2.scr'
                or entry.get('target_level', '').casefold() != 'l21_2'):
            raise PlacedSessionRefused(
                'the palace cave save requires L21_2_e_L10_2_1 at the '
                'exact cave destination')
        if self.hero_owner is None:
            raise PlacedSessionRefused(
                'the palace cave save needs the earned Hero owner')
        try:
            placed_checkpoint.palace_cave_walk_state(
                self.committed, self.hero_owner, self.script_owners,
                self.quest_requests)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(str(exc)) from exc
        x, y = self.walker.x, self.walker.y
        if (x < 0 or y < 0 or x >= self.walk_scene.width
                or y >= self.walk_scene.height):
            raise PlacedSessionRefused(
                'the live palace cave walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused(
                'the live palace cave walker position is blocked')
        identity = dict(self.identity())
        identity['target'] = [325, 322]
        identity['entry_point'] = dict(entry)
        origin = self.journey_walk_origin()
        walker = {'level': 'l21_2', 'target': [325, 322],
                  'start': list(origin['start']), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        blobs.update(self.cave_return_paid_resource_blobs())
        return placed_checkpoint.save_palace_cave_walk_checkpoint(
            target, identity, self.committed, self.hero_owner, walker,
            origin, self.quest_requests, blobs, self.session_values(),
            self.owner_evaluation_digest(), items, sdb,
            script_owners=self.script_owners)

    @_with_checkpoint_source
    def walk_load_palace_cave_position(self, path, payload=None, startup=False):
        """Install the saved walked palace cave XY and ordered P251 requests."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.PALACE_CAVE_WALK_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the palace cave request profile')
        stored = placed_checkpoint.read_palace_cave_walk_identity(payload)
        identity = self._journey_walk_identity(stored['identity'])
        at_cave = (self.level.casefold() == 'l21_2'
                   and self.entry_point is not None
                   and self.entry_point.get('name') == 'L21_2_e_L10_2_1')
        fresh = (self.level.casefold() == 'l21_2'
                 and tuple(self.target) == (325, 322)
                 and self.entry_point is None)
        if not (at_cave or fresh):
            raise PlacedSessionRefused(
                'the palace cave checkpoint matches neither the reached cave '
                'nor a fresh cave launch')
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        blobs.update(self.cave_return_paid_resource_blobs())
        try:
            committed, owner, script_owners, requests, walker, stored_origin = (
                placed_checkpoint.decode_palace_cave_walk_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'palace cave checkpoint refused: %s' % exc) from exc
        prepared_registration = self._prepare_calculated_close(
            None, requests, previous=[])
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        if at_cave:
            scene = self.walk_scene
        else:
            scene = load_scene(self.levels, 'l21_2', self.levels,
                               self.scripts, None)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint palace cave walker position is blocked or outside '
                'the frame')
        origin_scene = getattr(self, 'walk_origin_scene', None)
        if origin_scene is None:
            origin_scene = load_scene(self.levels, 'l10_1', self.levels,
                                      self.scripts, None)
        self.level = 'l21_2'
        self.target = [325, 322]
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_mode = True
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in stored_origin['start']]
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = dict(script_owners)
        self.quest_requests = [dict(request) for request in requests]
        self._install_calculated_close(prepared_registration)

        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed

    def walk_save_commander_close_position(self, target):
        """Save the earned closed Commander boundary with ordered requests."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('commander close save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        entry = self.entry_point or {}
        close_entry = placed_checkpoint.COMMANDER_CLOSE_ENTRY
        if (self.level.casefold() != 'l10_1'
                or tuple(self.target) not in ((210, 125), (14, 142))
                or entry.get('name') != close_entry['name']
                or entry.get('x') != close_entry['x']
                or entry.get('y') != close_entry['y']
                or entry.get('direction') != close_entry['direction']
                or entry.get('source_level', '').casefold()
                != close_entry['source_level']
                or entry.get('script_name') != close_entry['script_name']
                or entry.get('target_level', '').casefold()
                != close_entry['target_level'].casefold()):
            raise PlacedSessionRefused(
                'the commander close save requires L10_1_e_L10_5 at the '
                'exact reached capital entry')
        quests = self._commander_save_quests()
        try:
            placed_checkpoint.commander_close_state(
                self.committed, self.hero_owner, self.script_owners,
                self.quest_requests)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(str(exc)) from exc
        x, y = self.walker.x, self.walker.y
        if (x < 0 or y < 0 or x >= self.walk_scene.width
                or y >= self.walk_scene.height or self.walker.blocked(x, y)):
            raise PlacedSessionRefused(
                'the live commander close walker position is outside the '
                'frame or blocked')
        identity = dict(self.identity())
        identity['entry_point'] = dict(entry)
        identity['target'] = [14, 142]
        origin = self.journey_walk_origin()
        walker = {'level': 'l10_1', 'target': [14, 142],
                  'start': list(self.walk_start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        blobs = self.commander_close_resource_blobs(identity)
        blobs.update(self.save_blobs(self.area_key))
        return placed_checkpoint.save_commander_close_checkpoint(
            target, identity, self.committed, self.hero_owner, walker,
            origin, self.quest_requests, blobs, self.session_values(),
            self.owner_evaluation_digest(), items, sdb,
            script_owners=self.script_owners, calculated_quests=quests)

    @_with_checkpoint_source
    def walk_load_commander_close_position(self, path, payload=None,
                                           startup=False):
        """Install the exact post-7651 XY, requests and paid state."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused(
                'the commander close request profile requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.COMMANDER_CLOSE_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the commander close request profile')
        stored = placed_checkpoint.read_commander_close_identity(payload)
        identity = self._journey_walk_identity(stored['identity'])
        at_capital = (self.level.casefold() == 'l10_1'
                      and self.entry_point is not None
                      and self.entry_point.get('name')
                      == placed_checkpoint.COMMANDER_CLOSE_ENTRY['name'])
        fresh = (self.level.casefold() == 'l10_1'
                 and tuple(self.target) == (14, 142)
                 and self.entry_point is None)
        if not (at_capital or fresh):
            raise PlacedSessionRefused(
                'the commander close checkpoint matches neither the reached '
                'capital boundary nor a fresh capital launch')
        items, sdb = self._owner_paks()
        blobs = self.commander_close_resource_blobs(identity)
        self._bind_commander_save(blobs, payload)
        try:
            committed, owner, script_owners, requests, walker, stored_origin = (
                placed_checkpoint.decode_commander_close_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'commander close checkpoint refused: %s' % exc) from exc
        registration = self._commander_registration(stored['calculated_quests'], requests)
        from scene_render import Player as _Player, load_scene
        scene = self.walk_scene if at_capital else load_scene(
            self.levels, 'l10_1', self.levels, self.scripts, None)
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint commander close walker position is blocked or '
                'outside the frame')
        origin_scene = getattr(self, 'walk_origin_scene', None)
        if origin_scene is None:
            origin_scene = load_scene(self.levels, 'l10_1', self.levels,
                                      self.scripts, None)
        self.level = 'l10_1'
        self.target = [14, 142]
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_mode = True
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in stored_origin['start']]
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = dict(script_owners)
        self.quest_requests = [dict(request) for request in requests]
        self._install_calculated_close(registration)
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed


    def walk_save_post_7651_position(self, target):
        """Save the exact post-7651 second-audience Commander boundary."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('post-7651 save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        entry = self.entry_point or {}
        close_entry = placed_checkpoint.COMMANDER_CLOSE_ENTRY
        if (self.level.casefold() != 'l10_1'
                or tuple(self.target) not in ((210, 125), (14, 142))
                or entry.get('name') != close_entry['name']
                or entry.get('x') != close_entry['x']
                or entry.get('y') != close_entry['y']
                or entry.get('direction') != close_entry['direction']
                or entry.get('source_level', '').casefold()
                != close_entry['source_level']
                or entry.get('script_name') != close_entry['script_name']
                or entry.get('target_level', '').casefold()
                != close_entry['target_level'].casefold()):
            raise PlacedSessionRefused(
                'the post-7651 save requires L10_1_e_L10_5 at the exact '
                'reached capital entry')
        if (getattr(self, 'calculated_diary', None) is not None
                and getattr(self, 'calculated_diary_rows', ())):
            raise PlacedSessionRefused(
                'the post-7651 checkpoint cannot carry installed Diary rows')
        try:
            placed_checkpoint.post_7651_state(
                self.committed, self.hero_owner, self.script_owners,
                self.quest_requests)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(str(exc)) from exc
        x, y = self.walker.x, self.walker.y
        if (x < 0 or y < 0 or x >= self.walk_scene.width
                or y >= self.walk_scene.height or self.walker.blocked(x, y)):
            raise PlacedSessionRefused(
                'the live post-7651 walker position is outside the frame or blocked')
        identity = dict(self.identity())
        identity['entry_point'] = dict(entry)
        identity['target'] = [14, 142]
        origin = {'level': 'l10_1', 'target': [210, 125],
                  'area_key': 'RL_5', 'seed': 12345,
                  'start': list(self.walk_start)}
        walker = {'level': 'l10_1', 'target': [14, 142],
                  'start': list(self.walk_start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        blobs = self.commander_close_resource_blobs(identity)
        return placed_checkpoint.save_post_7651_checkpoint(
            target, identity, self.committed, self.hero_owner, walker,
            origin, self.quest_requests, blobs, self.session_values(),
            self.owner_evaluation_digest(), items, sdb,
            script_owners=self.script_owners)

    @_with_checkpoint_source
    def walk_load_post_7651_position(self, path, payload=None,
                                     startup=False):
        """Install the exact post-7651 walker, requests and paid state."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused(
                'the post-7651 request profile requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.POST_7651_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the post-7651 Commander close profile')
        stored = placed_checkpoint.read_post_7651_identity(payload)
        identity = self._journey_walk_identity(stored['identity'])
        at_capital = (self.level.casefold() == 'l10_1'
                      and self.entry_point is not None
                      and self.entry_point.get('name')
                      == placed_checkpoint.COMMANDER_CLOSE_ENTRY['name'])
        fresh = (self.level.casefold() == 'l10_1'
                 and tuple(self.target) == (14, 142)
                 and self.entry_point is None)
        if not (at_capital or fresh):
            raise PlacedSessionRefused(
                'the post-7651 checkpoint matches neither the reached capital '
                'boundary nor a fresh capital launch')
        items, sdb = self._owner_paks()
        blobs = self.commander_close_resource_blobs(identity)
        try:
            committed, owner, script_owners, requests, walker, stored_origin = (
                placed_checkpoint.decode_post_7651_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'post-7651 checkpoint refused: %s' % exc) from exc
        from scene_render import Player as _Player, load_scene
        scene = self.walk_scene if at_capital else load_scene(
            self.levels, 'l10_1', self.levels, self.scripts, None)
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint post-7651 walker position is blocked or outside the frame')
        origin_scene = getattr(self, 'walk_origin_scene', None)
        if origin_scene is None:
            origin_scene = load_scene(self.levels, 'l10_1', self.levels,
                                      self.scripts, None)
        self.level = 'l10_1'
        self.target = [14, 142]
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_mode = True
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in stored_origin['start']]
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = dict(script_owners)
        self.quest_requests = [dict(request) for request in requests]
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed
    def walk_save_post_audience_position(self, target):
        """Save the closed second-audience cave state with ordered requests."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('post-audience save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        entry = self.entry_point or {}
        palace_entry = placed_checkpoint.PALACE_CAVE_ENTRY
        if (self.level.casefold() != 'l21_2'
                or tuple(self.target) != (325, 322)
                or entry.get('name') != palace_entry['name']
                or entry.get('x') != palace_entry['x']
                or entry.get('y') != palace_entry['y']
                or entry.get('direction') != palace_entry['direction']
                or entry.get('source_level', '').casefold()
                != palace_entry['source_level']
                or entry.get('script_name') != palace_entry['script_name']
                or entry.get('target_level', '').casefold()
                != palace_entry['target_level'].casefold()):
            raise PlacedSessionRefused(
                'the post-audience save requires L21_2_e_L10_2_1 at the '
                'exact cave destination')
        if (getattr(self, 'calculated_diary', None) is not None
                and getattr(self, 'calculated_diary_rows', ())):
            raise PlacedSessionRefused(
                'the post-audience checkpoint cannot carry installed Diary rows')
        try:
            placed_checkpoint._post_audience_state(
                self.committed, self.hero_owner, self.script_owners,
                self.quest_requests)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(str(exc)) from exc
        x, y = self.walker.x, self.walker.y
        if (x < 0 or y < 0 or x >= self.walk_scene.width
                or y >= self.walk_scene.height or self.walker.blocked(x, y)):
            raise PlacedSessionRefused(
                'the live post-audience walker position is outside the frame '
                'or blocked')
        identity = dict(self.identity())
        identity['target'] = [325, 322]
        identity['entry_point'] = dict(entry)
        origin = self.journey_walk_origin()
        walker = {'level': 'l21_2', 'target': [325, 322],
                  'start': list(origin['start']), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        blobs.update(self.cave_return_paid_resource_blobs())
        return placed_checkpoint.save_post_audience_checkpoint(
            target, identity, self.committed, self.hero_owner, walker,
            origin, self.quest_requests, blobs, self.session_values(),
            self.owner_evaluation_digest(), items, sdb,
            script_owners=self.script_owners)

    @_with_checkpoint_source
    def walk_load_post_audience_position(self, path, payload=None,
                                         startup=False):
        """Install the exact post-audience cave XY, requests and paid state."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.POST_AUDIENCE_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the post-audience palace cave profile')
        stored = placed_checkpoint.read_post_audience_identity(payload)
        identity = self._journey_walk_identity(stored['identity'])
        at_cave = (self.level.casefold() == 'l21_2'
                   and self.entry_point is not None
                   and self.entry_point.get('name') == 'L21_2_e_L10_2_1')
        fresh = (self.level.casefold() == 'l21_2'
                 and tuple(self.target) == (325, 322)
                 and self.entry_point is None)
        if not (at_cave or fresh):
            raise PlacedSessionRefused(
                'the post-audience checkpoint matches neither the reached '
                'cave nor a fresh cave launch')
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        blobs.update(self.cave_return_paid_resource_blobs())
        try:
            committed, owner, script_owners, requests, walker, stored_origin = (
                placed_checkpoint.decode_post_audience_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'post-audience checkpoint refused: %s' % exc) from exc
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        if at_cave:
            scene = self.walk_scene
        else:
            scene = load_scene(self.levels, 'l21_2', self.levels,
                               self.scripts, None)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint post-audience walker position is blocked or '
                'outside the frame')
        origin_scene = getattr(self, 'walk_origin_scene', None)
        if origin_scene is None:
            origin_scene = load_scene(self.levels, 'l10_1', self.levels,
                                      self.scripts, None)
        self.level = 'l21_2'
        self.target = [325, 322]
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_mode = True
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in stored_origin['start']]
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = dict(script_owners)
        self.quest_requests = [dict(request) for request in requests]
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed

    def walk_save_post_8390_position(self, target):
        """Save a dismissed post-8390 reward branch with its earned owner."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('post-8390 save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        entry = self.entry_point or {}
        close_entry = placed_checkpoint.COMMANDER_CLOSE_ENTRY
        if (self.level.casefold() != 'l10_1'
                or tuple(self.target) not in ((210, 125), (14, 142))
                or entry.get('name') != close_entry['name']
                or entry.get('x') != close_entry['x']
                or entry.get('y') != close_entry['y']
                or entry.get('direction') != close_entry['direction']
                or entry.get('source_level', '').casefold()
                != close_entry['source_level']
                or entry.get('script_name') != close_entry['script_name']
                or entry.get('target_level', '').casefold()
                != close_entry['target_level'].casefold()):
            raise PlacedSessionRefused(
                'the post-8390 save requires L10_1_e_L10_5 at the exact '
                'reached capital entry')
        terminal_reply = self.last_reply
        if terminal_reply in placed_checkpoint.POST_8390_TERMINAL:
            branch = placed_checkpoint.POST_8390_TERMINAL[terminal_reply]
        else:
            terminal_reply = None
            branch = self.last_reply
        quests = self._commander_save_quests()
        try:
            placed_checkpoint.post_8390_state(
                self.committed, self.hero_owner, self.script_owners,
                self.quest_requests)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(str(exc)) from exc
        x, y = self.walker.x, self.walker.y
        if (x < 0 or y < 0 or x >= self.walk_scene.width
                or y >= self.walk_scene.height or self.walker.blocked(x, y)):
            raise PlacedSessionRefused(
                'the live post-8390 walker position is outside the frame or '
                'blocked')
        identity = dict(self.identity())
        identity['entry_point'] = dict(entry)
        identity['target'] = [14, 142]
        origin = self.journey_walk_origin()
        walker = {'level': 'l10_1', 'target': [14, 142],
                  'start': list(origin['start']), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        blobs = self.commander_reward_resource_blobs(identity)
        blobs.update(self.save_blobs(self.area_key))
        return placed_checkpoint.save_post_8390_checkpoint(
            target, identity, branch, self.committed, self.hero_owner,
            walker, origin, self.quest_requests, blobs, self.session_values(),
            self.owner_evaluation_digest(), items, sdb,
            script_owners=self.script_owners,
            terminal_reply=terminal_reply,
            calculated_quests=quests)

    def _bind_commander_save(self, blobs, payload):
        # Originally schemas 25/26 fingerprinted only packaged resources.
        if 'Saves\\' + self.source_snapshot['file_name'] in placed_checkpoint.checkpoint_resources(payload):
            blobs.update(self.save_blobs(self.area_key))

    @_with_checkpoint_source
    def walk_load_post_8390_position(self, path, payload=None, startup=False):
        """Install the exact dismissed branch, owner and Restart boundary."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.POST_8390_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the closed post-8390 reward profile')
        stored = placed_checkpoint.read_post_8390_identity(payload)
        identity = self._journey_walk_identity(stored['identity'])
        at_capital = (self.level.casefold() == 'l10_1'
                      and self.entry_point is not None
                      and self.entry_point.get('name')
                      == placed_checkpoint.COMMANDER_CLOSE_ENTRY['name'])
        fresh = (self.level.casefold() == 'l10_1'
                 and tuple(self.target) == (14, 142)
                 and self.entry_point is None)
        if not (at_capital or fresh):
            raise PlacedSessionRefused(
                'the post-8390 checkpoint matches neither the reached capital '
                'boundary nor a fresh capital launch')
        items, sdb = self._owner_paks()
        blobs = self.commander_reward_resource_blobs(identity)
        self._bind_commander_save(blobs, payload)
        expected_branch = (
            self.last_reply if at_capital
            and self.last_reply in placed_checkpoint.POST_8390_BRANCHES
            else stored['branch'])
        try:
            (branch, committed, owner, script_owners, requests, walker,
             stored_origin) = placed_checkpoint.decode_post_8390_checkpoint(
                payload, expected_branch, identity, blobs,
                self.session_values(), self.owner_evaluation_digest(),
                items, sdb)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'post-8390 checkpoint refused: %s' % exc) from exc
        registration = self._commander_registration(stored['calculated_quests'], requests)
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        if at_capital:
            scene = self.walk_scene
        else:
            scene = load_scene(self.levels, 'l10_1', self.levels,
                               self.scripts, None)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint post-8390 walker position is blocked or outside '
                'the frame')
        origin_scene = getattr(self, 'walk_origin_scene', None)
        if origin_scene is None:
            origin_scene = load_scene(self.levels, 'l10_5', self.levels,
                                      self.scripts, None)
        self.level = 'l10_1'
        self.target = [14, 142]
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_mode = True
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in stored_origin['start']]
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = dict(script_owners)
        self.quest_requests = [dict(request) for request in requests]
        self._install_calculated_close(registration)
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = stored.get('terminal_reply') or branch
        self.view = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed

    def _cave_return_identity(self, stored):
        from travel import destination_entry_point, exits_from, load_exits
        entry = dict(stored['entry_point'])
        if (stored['level'].casefold() != 'l10_1'
                or list(stored['target']) != [210, 125]
                or entry.get('name') != 'L10_1_e_L10_5'
                or entry.get('x') != 14 or entry.get('y') != 142
                or entry.get('direction') != 6
                or entry.get('source_level', '').casefold() != 'l10_5'
                or entry.get('script_name') != 'tg_exit_L10_1.scr'
                or entry.get('target_level', '').casefold() != 'l10_1'):
            raise PlacedSessionRefused(
                'checkpoint is not the cave-side returned Commander state')
        edges = [edge for edge in exits_from('l10_5', load_exits(self.levels)[0])
                 if edge.target_level.casefold() == 'l10_1'
                 and edge.script_name == 'tg_exit_L10_1.scr']
        if len(edges) != 1:
            raise PlacedSessionRefused(
                'the packaged l10_5 -> l10_1 return is not a single edge')
        resolved = destination_entry_point(self.levels, edges[0])
        if (resolved is None or resolved.name != 'L10_1_e_L10_5'
                or resolved.x != 14 or resolved.y != 142
                or resolved.direction != 6):
            raise PlacedSessionRefused(
                'the packaged cave-side return entry does not match')
        return {'level': 'l10_1', 'target': [210, 125],
                'area_key': self.area_key, 'seed': self.seed,
                'entry_point': entry}

    def walk_save_cave_returned_commander_position(self, target):
        """Save the closed Colonel1/2 Commander state reached via l10_5."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused(
                'cave-returned Commander save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if (self.level.casefold() != 'l10_1'
                or tuple(self.target) != (210, 125)
                or self.entry_point is None
                or self.entry_point.get('name') != 'L10_1_e_L10_5'
                or self.entry_point.get('x') != 14
                or self.entry_point.get('y') != 142):
            raise PlacedSessionRefused(
                'the cave-return save requires L10_1_e_L10_5 at the Commander')
        if not placed_checkpoint.is_cave_return_committed(
                dict(self.committed or {})):
            raise PlacedSessionRefused(
                'the cave-return save requires Colonel1 or 2 plus the '
                'P551 scalar')
        if self.hero_owner is None:
            raise PlacedSessionRefused(
                'the cave-return save needs the earned Hero owner')
        try:
            committed, script_owners = placed_checkpoint.cave_return_walk_state(
                self.committed, self.hero_owner, self.script_owners)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(str(exc)) from exc
        if getattr(self, 'quest_requests', None):
            raise PlacedSessionRefused(
                'the cave-return checkpoint cannot carry quest requests')
        if getattr(self, 'calculated_diary', None) is not None:
            raise PlacedSessionRefused(
                'the cave-return checkpoint cannot carry a calculated diary')
        x, y = self.walker.x, self.walker.y
        if (x < 0 or y < 0 or x >= self.walk_scene.width
                or y >= self.walk_scene.height):
            raise PlacedSessionRefused(
                'the live Commander walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused(
                'the live Commander walker position is blocked')
        identity = dict(self.identity())
        identity['target'] = [210, 125]
        identity['entry_point'] = dict(self.entry_point)
        origin = self.journey_walk_origin()
        walker = {'level': 'l10_1', 'target': [210, 125],
                  'start': list(origin['start']), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        if script_owners:
            blobs.update(self.cave_return_paid_resource_blobs())
        return placed_checkpoint.save_cave_return_walk_checkpoint(
            target, identity, committed, self.hero_owner, walker,
            origin, blobs,
            self.session_values(), self.owner_evaluation_digest(), items, sdb,
            script_owners=script_owners)

    @_with_checkpoint_source
    def walk_load_cave_returned_commander_position(self, path, payload=None,
                                                   startup=False):
        """Install the closed scalar2 Commander state reached via l10_5."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.CAVE_RETURN_WALK_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the cave-returned Commander profile')
        stored = placed_checkpoint.read_cave_return_walk_identity(payload)
        identity = self._cave_return_identity(stored['identity'])
        returned = (self.level.casefold() == 'l10_1'
                    and self.entry_point is not None
                    and self.entry_point.get('name') == 'L10_1_e_L10_5')
        from_cave = (self.level.casefold() == 'l21_2'
                     and self.entry_point is not None
                     and self.entry_point.get('name') == 'L21_2_e_L10_5')
        fresh = (self.level.casefold() == 'l10_1'
                 and self.entry_point is None
                 and tuple(self.target) == (210, 125))
        if not (returned or from_cave or fresh):
            raise PlacedSessionRefused(
                'the cave-return checkpoint matches neither the cave-side '
                'return, the closed cave state nor the Commander launcher')
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        paid_blobs = dict(blobs)
        paid_blobs.update(self.cave_return_paid_resource_blobs())
        try:
            committed, owner, script_owners, walker, stored_origin = (
                placed_checkpoint.decode_cave_return_walk_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb,
                    paid_resource_blobs=paid_blobs))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'cave-return checkpoint refused: %s' % exc) from exc
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        if returned:
            scene = self.walk_scene
        else:
            scene = load_scene(self.levels, 'l10_1', self.levels,
                               self.scripts, None)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint Commander walker position is blocked or outside '
                'the frame')
        origin_scene = scene
        self.level = 'l10_1'
        self.target = [210, 125]
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in stored_origin['start']]
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = dict(script_owners)
        self.quest_requests = []
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        return committed

    def walk_save_returned_commander_position(self, target):
        """Save the earned unpaid or observed paid returned Commander state."""
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('returned commander save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if (self.level.casefold() != 'l10_1'
                or tuple(self.target) != (210, 125)
                or self.entry_point is None
                or self.entry_point.get('name') != 'L10_1_e_L10_2'):
            raise PlacedSessionRefused(
                'the returned commander save requires L10_1_e_L10_2')
        if self.hero_owner is None:
            raise PlacedSessionRefused(
                'the returned commander save needs the earned Hero owner')
        try:
            committed, script_owners = placed_checkpoint.returned_commander_state(
                self.committed, self.hero_owner, self.script_owners)
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(str(exc)) from exc
        x, y = self.walker.x, self.walker.y
        if x < 0 or y < 0 or x >= self.walk_scene.width or y >= self.walk_scene.height:
            raise PlacedSessionRefused(
                'the live walker position is outside the frame')
        if self.walker.blocked(x, y):
            raise PlacedSessionRefused('the live walker position is blocked')
        identity = dict(self.identity())
        identity['entry_point'] = dict(self.entry_point)
        walker = {'level': self.level, 'target': list(self.target),
                  'start': list(self.walk_start), 'x': x, 'y': y, 'step': 12, 'lattice': 'cell', **self._walker_doors_field()}
        items, sdb = self._owner_paks()
        return placed_checkpoint.save_returned_commander_checkpoint(
            target, identity, committed, self.hero_owner, walker,
            self.journey_walk_origin(), self.resource_blobs(),
            self.session_values(), self.owner_evaluation_digest(),
            items, sdb, script_owners=script_owners)

    @_with_checkpoint_source
    def walk_load_returned_commander_position(self, path, payload=None,
                                              startup=False):
        """Decode and install the earned returned commander state."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if (placed_checkpoint.document_profile(payload)
                != placed_checkpoint.RETURNED_COMMANDER_PROFILE):
            raise PlacedSessionRefused(
                'not a returned commander checkpoint')
        stored = placed_checkpoint.read_returned_commander_identity(payload)
        identity = dict(self.identity())
        identity['entry_point'] = dict(stored['identity']['entry_point'])
        origin = self.journey_walk_origin()
        if (self.level.casefold() != 'l10_1'
                or tuple(self.target) != (210, 125)):
            raise PlacedSessionRefused(
                'the returned commander load requires l10_1 commander')
        if (self.entry_point is not None
                and self.entry_point != identity['entry_point']):
            raise PlacedSessionRefused(
                'checkpoint return entry does not match the adopted entry')
        items, sdb = self._owner_paks()
        committed, owner, script_owners, walker, stored_origin = (
            placed_checkpoint.decode_returned_commander_checkpoint(
                payload, identity, origin, self.resource_blobs(),
                self.session_values(), self.owner_evaluation_digest(),
                items, sdb))
        if tuple(walker['start']) != tuple(origin['start']):
            raise PlacedSessionRefused(
                'checkpoint walker origin does not match this invocation')
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player
        prepared = _Player(self.walk_scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint walker position is blocked or outside the frame')
        self.hero_owner = owner
        self.script_owners = dict(script_owners)
        self.committed = committed
        self.entry_point = dict(identity['entry_point'])
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        return committed

    @_with_checkpoint_source
    def walk_load_returned_journey_position(self, path, payload=None):
        """Decode the earned L1_2_e_L1_1 return and install it."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        stored = placed_checkpoint.read_returned_journey_identity(payload)
        stored_identity = stored['identity']
        expected = self._journey_walk_identity(stored_identity)
        if expected['entry_point'] != placed_checkpoint.RETURNED_JOURNEY_ENTRY:
            raise PlacedSessionRefused(
                'checkpoint is not the returned L1_2_e_L1_1 entry')
        identity = dict(expected)
        identity['entry_point'] = dict(expected['entry_point'])
        origin = self.journey_walk_origin()
        # RE-C669 r2 (3011): bind the restart origin start to the
        # independently declared fresh start, never the document's own.
        _declared = self._declared_origin_start(origin['level'])
        if _declared is not None:
            origin = dict(origin)
            origin['start'] = list(_declared)
        same_entry = (self.entry_point is not None
                      and self.entry_point == identity['entry_point'])
        speaker_target = (same_entry
                          and any(tuple(row['position']) == tuple(self.target)
                                  for row in self.speaker_rows()))
        at_destination = (self.level.casefold() == 'l1_2'
                          and (tuple(identity['target']) == tuple(self.target)
                               or speaker_target))
        at_origin = (origin['level'].casefold() == self.level.casefold()
                     and tuple(origin['target']) == tuple(self.target))
        if not (at_destination or at_origin):
            raise PlacedSessionRefused(
                'checkpoint returned journey destination matches neither this '
                'session nor its restart origin')
        if (self.entry_point is not None
                and self.entry_point != identity['entry_point']):
            raise PlacedSessionRefused(
                'checkpoint returned journey entry does not match the adopted entry')
        items, sdb = self._owner_paks()
        try:
            blobs = self.journey_walk_resource_blobs(identity)
        except PlacedSessionRefused:
            raise
        except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
            raise PlacedSessionRefused(
                'returned journey sources refused: %s' % exc) from exc
        try:
            committed, owner, requests, diary, walker, stored_origin = (
                placed_checkpoint.decode_returned_journey_checkpoint(
                    payload, identity, origin, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb))
            from quest_registration import QuestCatalog, QuestRegistrations
            rows = diary.storyline_rows(QuestCatalog.from_pak(sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'returned journey checkpoint refused: %s' % exc) from exc
        except (OSError, KeyError, ValueError, TypeError) as exc:
            raise PlacedSessionRefused(
                'returned journey diary source refused: %s' % exc) from exc
        if tuple(walker['start']) != tuple(origin['start']):
            raise PlacedSessionRefused(
                'checkpoint returned journey walker origin does not match this invocation')
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        # RE-C670 r3 leg 2: staged private destination scene with the
        # complete saved door delta applied once before collision.
        scene = load_scene(self.levels, identity['level'].casefold(),
                           self.levels, self.scripts, None)
        self._apply_walker_doors(walker, scene, strict=True)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint returned journey walker position is blocked or outside the frame')
        if at_origin:
            origin_scene = self.walk_scene
        else:
            origin_scene = self.walk_origin_scene
            if origin_scene is None:
                origin_scene = load_scene(self.levels, origin['level'].casefold(),
                                          self.levels, self.scripts, None)
        self.level = identity['level'].casefold()
        self.target = tuple(identity['target'])
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_scene = scene
        self.walker = prepared
        self.walk_origin_scene = origin_scene
        self.walk_start = tuple(origin['start'])
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = {}
        self.quest_requests = list(requests)
        self.calculated_quests = QuestRegistrations(tuple(diary.roots), ())
        self.calculated_diary = diary
        self.calculated_diary_rows = rows
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        self._speaker_close = None
        return committed

    def _declared_origin_start(self, level):
        """Independent fresh-start centre for a journey origin level.

        Mirrors the entry-free branch of walk_enable (packaged producer
        claim or walk anchor) without reading any checkpoint document,
        so a coordinated false origin start cannot adopt itself.
        """
        from scene_render import PERSON_UNIT, Player
        from interaction import REACH
        level = str(level).casefold()
        if level in self.WALK_ANCHORS:
            anchor = self.WALK_ANCHORS[level]
            steps = (REACH + 24) // Player.STEP
            return (anchor[0] * PERSON_UNIT[0] - steps * Player.STEP,
                    anchor[1] * PERSON_UNIT[1])
        from walk_admission import producer_rows
        claims = {}
        for row in producer_rows(self.levels, self.scripts):
            if row['level'].casefold() != level:
                continue
            best = row['best']
            if best is not None:
                claims[(best['source_level'], best['entry'],
                        best['x'], best['y'])] = best
        if len(claims) != 1:
            return None
        best = next(iter(claims.values()))
        return (best['x'] * PERSON_UNIT[0] + PERSON_UNIT[0] // 2,
                best['y'] * PERSON_UNIT[1] + PERSON_UNIT[1] // 2)

    @_with_checkpoint_source
    def walk_load_journey_position(self, path, payload=None):
        """Decode schema16 and install exact destination only after preparation."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if (placed_checkpoint.document_profile(payload)
                == placed_checkpoint.RETURNED_JOURNEY_PROFILE):
            return self.walk_load_returned_journey_position(
                path, payload=payload)
        stored = placed_checkpoint.read_journey_walk_identity(
            payload,
            **placed_checkpoint.journey_trio(
                placed_checkpoint.document_profile(payload)))
        stored_identity = stored['identity']
        expected = self._journey_walk_identity(stored_identity)
        identity = dict(expected)
        identity['entry_point'] = dict(expected['entry_point'])
        origin = self.journey_walk_origin()
        # RE-C669 r2 (3011): bind the restart origin start to the
        # independently declared fresh start, never the document's own.
        _declared = self._declared_origin_start(origin['level'])
        if _declared is not None:
            origin = dict(origin)
            origin['start'] = list(_declared)
        same_entry = (self.entry_point is not None
                      and self.entry_point == identity['entry_point'])
        speaker_target = (same_entry
                          and any(tuple(row['position']) == tuple(self.target)
                                  for row in self.speaker_rows()))
        at_destination = (identity['level'].casefold() == self.level.casefold()
                          and (tuple(identity['target']) == tuple(self.target)
                               or speaker_target))
        at_origin = (origin['level'].casefold() == self.level.casefold()
                     and tuple(origin['target']) == tuple(self.target))
        if not (at_destination or at_origin):
            raise PlacedSessionRefused(
                'checkpoint journey destination matches neither this session '
                'nor its restart origin')
        if (self.entry_point is not None
                and self.entry_point != identity['entry_point']):
            raise PlacedSessionRefused(
                'checkpoint journey entry does not match the adopted entry')
        items, sdb = self._owner_paks()
        try:
            blobs = self.journey_walk_resource_blobs(identity)
        except PlacedSessionRefused:
            raise
        except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
            raise PlacedSessionRefused(
                'journey walk sources refused: %s' % exc) from exc
        _trio = placed_checkpoint.journey_trio(
            placed_checkpoint.document_profile(payload))
        try:
            committed, owner, requests, diary, walker, stored_origin = (
                placed_checkpoint.decode_journey_walk_checkpoint(
                    payload, identity, origin, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb, **_trio))
            from quest_registration import QuestCatalog
            rows = diary.storyline_rows(QuestCatalog.from_pak(sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'journey walker checkpoint refused: %s' % exc) from exc
        except (OSError, KeyError, ValueError, TypeError) as exc:
            raise PlacedSessionRefused(
                'journey walker diary source refused: %s' % exc) from exc
        if tuple(walker['start']) != tuple(origin['start']):
            raise PlacedSessionRefused(
                'checkpoint journey walker origin does not match this invocation')
        _speaker_close = walker.get('speaker_close')
        if _speaker_close is not None:
            from dialogue_entry import placed_person_entry as _ppe
            try:
                _record = _ppe(
                    self.levels, self.scripts,
                    identity['level'].casefold(),
                    position=tuple(_speaker_close['target']))
            except Exception as exc:
                raise PlacedSessionRefused(
                    'checkpoint journey speaker source refused: %s'
                    % exc) from exc
            if _record.get('person_id') != _speaker_close['person_id']:
                raise PlacedSessionRefused(
                    'checkpoint journey speaker_close person mismatch')
        x, y = placed_checkpoint.canonical_walker_xy(walker)
        from scene_render import Player as _Player, load_scene
        # RE-C670 r3 leg 2: stage a private destination scene from
        # packaged defaults and apply the complete saved door delta
        # there once, before collision is tested. Absent doors mean
        # defaults, never the previous live door state.
        scene = load_scene(self.levels, identity['level'].casefold(),
                           self.levels, self.scripts, None)
        self._apply_walker_doors(walker, scene, strict=True)
        prepared = _Player(scene, x, y, native=True)
        if prepared.blocked(x, y):
            raise PlacedSessionRefused(
                'checkpoint journey walker position is blocked or outside the frame')
        if at_origin:
            origin_scene = self.walk_scene
        else:
            origin_scene = self.walk_origin_scene
            if origin_scene is None:
                origin_scene = load_scene(self.levels, origin['level'].casefold(),
                                          self.levels, self.scripts, None)
        self.level = identity['level'].casefold()
        self.target = tuple(identity['target'])
        self.area_key = identity['area_key']
        self.entry_point = dict(identity['entry_point'])
        self.walk_scene = scene
        self.walker = prepared
        self.walk_origin_scene = origin_scene
        self.walk_start = tuple(origin['start'])
        self.hero_owner = owner
        self.committed = committed
        self.script_owners = {}
        self.quest_requests = list(requests)
        self.calculated_quests = QuestRegistrations(tuple(diary.roots), ())
        self.calculated_diary = diary
        self.calculated_diary_rows = rows
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self._speaker_close = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': stored_origin['level'],
            'target': tuple(stored_origin['target']),
            'area_key': stored_origin['area_key'],
            'seed': stored_origin['seed']}
        self._journey_origin_start = tuple(stored_origin['start'])
        if _speaker_close is not None:
            self.target = tuple(_speaker_close['target'])
            self._speaker_close = (tuple(_speaker_close['target']),
                                   _speaker_close['reply'])
            self.last_reply = _speaker_close['reply']
            self.closed_view = {'kind': 'closed_without_page'}
        return committed

    def walk_require_save_context(self):
        """Save at the commander, journey P552 end, companion or farewell."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        if (self.level.casefold() == 'l1_3'
                and tuple(self.target) == (284, 68)
                and self._checkpoint_profile(require_owner=True) == 'farewell'):
            return None
        if (self.level.casefold() == 'l1_2'
                and self.entry_point is not None
                and self._checkpoint_profile(require_owner=True) == 'journey'):
            # RE-C670 r2 (3013): both evidenced town entries admit the
            # journey save through the one shared writer decision -
            # entry target with no current close (ordinary walking
            # save, even beside the priest), or the exact answered
            # priest close encoded as speaker_close. A dismissed or
            # inconsistent selection refuses here and in the writer.
            _entry = dict(self.entry_point)
            if _entry in (placed_checkpoint.JOURNEY_TOWN_ENTRY,
                          placed_checkpoint.JOURNEY_RETURN_ENTRY):
                self._journey_speaker_close()
                return None
        if (self.level.casefold() == 'l1_2_1'
                and tuple(self.target) == (64, 76)
                and self.entry_point is not None
                and dict(self.entry_point)
                == placed_checkpoint.JOURNEY_INTERIOR_ENTRY
                and self._checkpoint_profile(require_owner=True) == 'journey'):
            return None
        cell, row = self.walk_nearest()
        if row is not None and tuple(row[1]) == self.COMMANDER:
            return row
        if (row is not None and row[0] == 'L10.P552_Debtor'
                and tuple(row[1]) == (247, 129)
                and self.level.casefold() == 'l10_2'
                and self.entry_point is not None
                and self._checkpoint_profile(require_owner=True) == 'journey'):
            return row
        if (self.walk_companion_context() is not None
                and self._checkpoint_profile(require_owner=True) == 'companion'):
            return row
        raise PlacedSessionRefused(
            'save requires the l10_1 commander, the journey P552 end, or the '
            'closed Zemfira companion boundary within reach; nearest is %s'
            % ('none' if row is None else row[0]))

    def walk_nearest(self):
        from placed_dialogue import nearest_placed_person
        from sef_text import level_inhabitants
        from dialogue_entry import DialogueEntryError
        rows = level_inhabitants(self.levels, self.level)
        cell = (self.walker.x // 12, self.walker.y // 9)
        return cell, nearest_placed_person(rows, cell, max_distance=6)

    _NATIVE_DIRS = ((1, 0, 10), (-1, 0, 10), (0, 1, 10), (0, -1, 10),
                    (1, -1, 14), (1, 1, 14), (-1, -1, 14), (-1, 1, 14))
    _FOOTPRINT_3X3 = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))

    def _walk_occ(self):
        """SEF occupancy stamps for native admission: each packaged
        person stamps a 3x3 block (native occupancy grid shape, RL_5
        controlled_footprint proof); stamp ids are 1-based row marks."""
        cache = getattr(self, '_walk_occ_cache', None)
        if cache is not None and cache[0] == self.level:
            return cache[1]
        from sef_text import level_inhabitants
        rows = level_inhabitants(self.levels, self.level)
        occ = {}
        stamp_by_speaker = {}
        for i, row in enumerate(rows):
            sid = i + 1
            stamp_by_speaker[(row[0], (row[1][0], row[1][1]))] = sid
            cx, cy = row[1][0], row[1][1]
            for dx, dy in self._FOOTPRINT_3X3:
                occ[(cx + dx, cy + dy)] = sid
        out = (occ, stamp_by_speaker)
        self._walk_occ_cache = (self.level, out)
        return out

    def _native_dims(self):
        doors = getattr(self.walk_scene, 'door_layer', None)
        if doors is not None:
            return doors.grid[0] * 2, doors.grid[1] * 2
        return self.walk_scene.width // 12, self.walk_scene.height // 9

    def _native_cell_ok(self, cell, occ, admitted):
        """Native _expand_round twin admission: control cell vs the
        collision bitfield (walker.blocked native), footprint cells
        vs occupancy only (admitted ids pass)."""
        cx, cy = cell
        w, h = self._native_dims()
        if not (0 <= cx < w and 0 <= cy < h):
            return False
        if self.walker.blocked(cx * 12 + 6, cy * 9 + 4):
            return False
        for dx, dy in self._FOOTPRINT_3X3:
            v = occ.get((cx + dx, cy + dy))
            if v is not None and v not in admitted:
                return False
        return True

    def _native_first_occupant(self, cell, occ):
        for dx, dy in self._FOOTPRINT_3X3:
            v = occ.get((cell[0] + dx, cell[1] + dy))
            if v is not None:
                return v
        return None

    def _walk_native_search(self, start_cell, rank_of, admitted,
                            stop_rank, label):
        """Bounded native-order Dijkstra over the 8-dir cell graph.

        rank_of(cell) -> rank int or None (goal test at pop). Stops at
        the first pop with rank == stop_rank; returns (end_cell,
        parent, dist, limit, reached) where reached lists popped
        (rank, cell) anchors. Raises like the cardinal planner on
        exhaustion/limit (reached fallback is the caller's)."""
        import heapq
        occ, _stamps = self._walk_occ()
        dist = {start_cell: 0}
        parent = {start_cell: None}
        heap = [(0, 0, start_cell)]
        order = 0
        limit = False
        reached = []
        end = None
        while heap:
            d, _o, cur = heapq.heappop(heap)
            if d != dist.get(cur):
                continue
            rank = rank_of(cur)
            if rank is not None:
                reached.append((rank, cur))
                if rank == stop_rank:
                    end = cur
                    break
            for dx, dy, cost in self._NATIVE_DIRS:
                nxt = (cur[0] + dx, cur[1] + dy)
                if dist.get(nxt) is not None and dist[nxt] <= d + cost:
                    continue
                if not self._native_cell_ok(nxt, occ, admitted):
                    continue
                if len(dist) >= 400000:
                    limit = True
                    break
                dist[nxt] = d + cost
                parent[nxt] = cur
                order += 1
                heapq.heappush(heap, (d + cost, order, nxt))
            if limit:
                break
        return end, parent, dist, limit, reached

    def _native_runs(self, start_cell, end_cell, parent, sx, sy):
        cells = []
        node = end_cell
        while node is not None:
            cells.append(node)
            node = parent[node]
        cells.reverse()
        steps = []
        for a, b in zip(cells, cells[1:]):
            steps.append((b[0] - a[0], b[1] - a[1]))
        runs = []
        for dx, dy in steps:
            if runs and runs[-1][0] == dx and runs[-1][1] == dy:
                runs[-1][2] += 1
            else:
                runs.append([dx, dy, 1])
        endpoint = (sx + (end_cell[0] - start_cell[0]) * 12,
                    sy + (end_cell[1] - start_cell[1]) * 9)
        return runs, endpoint, len(steps)

    def _walk_plan_goal_exact(self, dest_cell, label, packaged, sx, sy):
        """Exact-destination plan via the restored native search twin
        (pathfind.find_path_to_dest, FUN_14010d38 port): MHDR+door
        collision, SEF 3x3 occupancy, dest-footprint occupant admitted
        (pair+0x20 rule). The native LOS predicate (los.los_clear,
        FUN_14014d70 port) is bound, so the twin returns the smoothed
        waypoint list the native planner hands to the executor.
        Execution follows those waypoints unrolled to cells with
        _centre_line_cells, the cell trace of the native fractional
        executor (constant normalized direction, retarget at waypoint
        centres: ground_movement._select_segment, FUN_14020444 port);
        short-lived cells between a minor-axis crossing and the next
        major-axis sample are omitted (the tick trace is the bound).
        Evidence: on the 28 native L1_3 movement controls every sampled
        cell is at most one cell from this centre line, versus up to
        four from the raw A* cells, and the raw route never wins on
        aggregate coverage (evidence/routing-smoothing-recheck-20261216.json).
        Sampling at 50-60 ms cannot prove full trajectory equality;
        endpoint agreement alone is never claimed as trajectory
        agreement."""
        from pathfind import find_path_to_dest
        from los import los_clear
        start = (sx, sy)
        start_cell = (sx // 12, sy // 9)
        if start_cell == dest_cell:
            return {'level': self.level, 'source': start,
                    'speaker': label, 'packaged': packaged,
                    'endpoint': start, 'steps': 0, 'runs': []}
        w, h = self._native_dims()
        occ_dict, _stamps = self._walk_occ()
        occ = [-1] * (w * h)
        for (x, y), sid in occ_dict.items():
            if 0 <= x < w and 0 <= y < h:
                occ[y * w + x] = sid
        admitted = self._native_first_occupant(dest_cell, occ_dict)
        if admitted is None:
            admitted = -1

        def _collision(cx, cy):
            return self.walker.blocked(cx * 12 + 6, cy * 9 + 4)

        def _los(a, b):
            return a == b or los_clear(
                a, b, width=w, height=h, pass_grid=occ,
                collision=_collision, mgr_w=w, mgr_h=h,
                footprint=list(self._FOOTPRINT_3X3), blocked_id=admitted)

        found, smoothed, _raw = find_path_to_dest(
            w, h, occ, _collision, w, h, start_cell, dest_cell,
            list(self._FOOTPRINT_3X3), blocked_id=admitted, los=_los)
        if not found:
            raise PlacedSessionRefused(
                'no native route to %s under current collision/occupancy'
                % label)
        cells = [start_cell]
        for waypoint in smoothed:
            cells.extend(_centre_line_cells(cells[-1], tuple(waypoint)))
        if cells[-1] != dest_cell:
            raise PlacedSessionRefused(
                'smoothed native route ends at %s, not the requested %s'
                % (cells[-1], dest_cell))
        runs = []
        for a, b in zip(cells, cells[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            if runs and runs[-1][0] == dx and runs[-1][1] == dy:
                runs[-1][2] += 1
            else:
                runs.append([dx, dy, 1])
        endpoint = (sx + (dest_cell[0] - start_cell[0]) * 12,
                    sy + (dest_cell[1] - start_cell[1]) * 9)
        return {'level': self.level, 'source': start,
                'speaker': label, 'packaged': packaged,
                'endpoint': endpoint, 'steps': len(cells) - 1,
                'runs': runs}

    def _walk_plan_goal(self, goal, label, packaged, admitted_id=None,
                        exact_cell=None):
        """Structured bounded plan to one exact goal predicate.

        Native walker: 8-dir native-order Dijkstra over MHDR/door
        collision + SEF occupancy (live-proven on L1_3: diagonal
        steps, corner squeezes, blocked-dest rejection). Legacy
        walker: cardinal BFS over the void footprint (unchanged)."""
        if self.view is not None:
            raise PlacedSessionRefused('cannot route while a page is open; dismiss it first')
        from collections import deque
        from scene_render import PERSON_UNIT, Player
        step_x, step_y = (PERSON_UNIT if self.walker.native
                          else (Player.STEP, Player.STEP))
        sx, sy = self.walker.x, self.walker.y
        # Start cell is seeded unconditionally (native search seeds
        # the actor cell without a collision test; e.g. a door closing
        # on the walker's current cell must not strand replanning).
        start = (sx, sy)
        if self.walker.native:
            if exact_cell is not None:
                return self._walk_plan_goal_exact(
                    tuple(exact_cell), label, packaged, sx, sy)
            admitted = ({admitted_id} if admitted_id is not None
                        else set())
            start_cell = (sx // 12, sy // 9)

            def _rank_of(cell):
                return 0 if goal(cell[0] * 12 + 6, cell[1] * 9 + 4) else None

            end_cell, parent_c, _dist, limit, _reached = (
                self._walk_native_search(start_cell, _rank_of, admitted,
                                         0, label))
            if end_cell is None:
                if limit:
                    raise PlacedSessionRefused(
                        'route search reached the 400000-anchor limit; not proven impossible')
                raise PlacedSessionRefused(
                    'no native route to %s under current collision/occupancy'
                    % label)
            runs, endpoint, nsteps = self._native_runs(
                start_cell, end_cell, parent_c, sx, sy)
            return {'level': self.level, 'source': start,
                    'speaker': label, 'packaged': packaged,
                    'endpoint': endpoint, 'steps': nsteps, 'runs': runs}
        parent = {start: None}
        end = None
        if goal(sx, sy):
            end = start
        else:
            queue = deque([start])
            limit = False
            while queue:
                x, y = queue.popleft()
                for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                    nxt = (x + dx * step_x, y + dy * step_y)
                    if nxt in parent:
                        continue
                    if len(parent) >= 400000:
                        limit = True
                        break
                    if self.walker.blocked(*nxt):
                        continue
                    parent[nxt] = (x, y)
                    if goal(*nxt):
                        end = nxt
                        break
                    queue.append(nxt)
                if end is not None or limit:
                    break
            if end is None:
                if limit:
                    raise PlacedSessionRefused(
                        'route search reached the 400000-anchor limit; not proven impossible')
                raise PlacedSessionRefused(
                    'no cardinal route to %s under the current footprint' % label)
        steps = []
        node = end
        while parent[node] is not None:
            px, py = parent[node]
            steps.append(((node[0] - px) // step_x,
                          (node[1] - py) // step_y))
            node = (px, py)
        steps.reverse()
        runs = []
        for dx, dy in steps:
            if runs and runs[-1][0] == dx and runs[-1][1] == dy:
                runs[-1][2] += 1
            else:
                runs.append([dx, dy, 1])
        return {'level': self.level, 'source': start, 'speaker': label,
                'packaged': packaged, 'endpoint': end, 'steps': len(steps),
                'runs': runs}

    def _walk_plan_candidates(self, candidates, label, packaged=None):
        """One bounded cardinal traversal selecting the best ranked anchor."""
        if self.view is not None:
            raise PlacedSessionRefused('cannot route while a page is open; dismiss it first')
        from collections import deque
        from scene_render import PERSON_UNIT, Player
        step_x, step_y = (PERSON_UNIT if self.walker.native
                          else (Player.STEP, Player.STEP))
        anchors = {}
        for rank, (cx, cy) in enumerate(candidates):
            anchors.setdefault((int(cx), int(cy)), rank)
        eligible_rank = None
        for (cx, cy), rank in anchors.items():
            if not self.walker.blocked(cx, cy):
                eligible_rank = rank
                break
        sx, sy = self.walker.x, self.walker.y
        # Start cell seeded unconditionally (see _walk_plan_goal).
        if eligible_rank is None:
            raise PlacedSessionRefused(
                'no cardinal route to %s under the current footprint' % label)
        start = (sx, sy)
        if self.walker.native:
            occ, _stamps = self._walk_occ()
            anchors_cell = {}
            rank_px = {}
            admitted = set()
            for (px, py), rank in anchors.items():
                cell = (px // 12, py // 9)
                if cell not in anchors_cell:
                    anchors_cell[cell] = rank
                    rank_px[rank] = (px, py)
                occ_id = self._native_first_occupant(cell, occ)
                if occ_id is not None:
                    admitted.add(occ_id)
            start_cell = (sx // 12, sy // 9)
            end_cell, parent_c, _dist, limit, reached_c = (
                self._walk_native_search(start_cell, anchors_cell.get,
                                         admitted, eligible_rank, label))
            if end_cell is None and reached_c:
                end_cell = min(reached_c,
                               key=lambda rc: (rc[0],
                                               _dist.get(rc[1], 1 << 62)))[1]
            if end_cell is None:
                if limit:
                    raise PlacedSessionRefused(
                        'route search reached the 400000-anchor limit; not proven impossible')
                raise PlacedSessionRefused(
                    'no native route to %s under current collision/occupancy'
                    % label)
            runs, endpoint, nsteps = self._native_runs(
                start_cell, end_cell, parent_c, sx, sy)
            reached_out = [[rank, rank_px[rank][0], rank_px[rank][1]]
                           for rank, _cell in reached_c]
            return {'level': self.level, 'source': start,
                    'speaker': label, 'packaged': packaged,
                    'endpoint': [endpoint[0], endpoint[1]],
                    'steps': nsteps, 'runs': runs,
                    'search_invocations': 1,
                    'search_expansions': len(parent_c),
                    'search_limit_reached': limit,
                    'search_candidates': len(anchors),
                    'search_best_rank': min(r for r, _c in reached_c),
                    'search_eligible_rank': eligible_rank,
                    'search_reached': reached_out}
        parent = {start: None}
        reached = []

        def note(node):
            rank = anchors.get(node)
            if rank is not None:
                reached.append((rank, node[0], node[1]))
                return rank
            return None

        note(start)
        queue = deque([start])
        limit = False
        best_rank = reached[0][0] if reached else None
        while queue and best_rank != eligible_rank:
            x, y = queue.popleft()
            stop = False
            for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                nxt = (x + dx * step_x, y + dy * step_y)
                if nxt in parent:
                    continue
                if len(parent) >= 400000:
                    limit = True
                    stop = True
                    break
                if self.walker.blocked(*nxt):
                    continue
                parent[nxt] = (x, y)
                rank = note(nxt)
                if rank is not None and (best_rank is None or rank < best_rank):
                    best_rank = rank
                    if best_rank == eligible_rank:
                        stop = True
                        break
                queue.append(nxt)
            if stop:
                break
        if not reached:
            if limit:
                raise PlacedSessionRefused(
                    'route search reached the 400000-anchor limit; not proven impossible')
            raise PlacedSessionRefused(
                'no cardinal route to %s under the current footprint' % label)
        best_rank, end_x, end_y = min(reached)
        steps = []
        node = (end_x, end_y)
        while parent[node] is not None:
            px, py = parent[node]
            steps.append(((node[0] - px) // step_x,
                          (node[1] - py) // step_y))
            node = (px, py)
        steps.reverse()
        runs = []
        for dx, dy in steps:
            if runs and runs[-1][0] == dx and runs[-1][1] == dy:
                runs[-1][2] += 1
            else:
                runs.append([dx, dy, 1])
        return {'level': self.level, 'source': start, 'speaker': label,
                'packaged': packaged, 'endpoint': [end_x, end_y],
                'steps': len(steps), 'runs': runs,
                'search_invocations': 1,
                'search_expansions': len(parent),
                'search_limit_reached': limit,
                'search_candidates': len(anchors),
                'search_best_rank': best_rank,
                'search_eligible_rank': eligible_rank,
                'search_reached': [list(item) for item in reached]}

    def _walk_goal_cells(self, rows, target_row):
        from placed_dialogue import nearest_placed_person
        from dialogue_entry import DialogueEntryError
        target_cell = (target_row[1][0], target_row[1][1])
        goal_cells = set()
        for grid_x in range(target_cell[0] - 6, target_cell[0] + 7):
            for grid_y in range(target_cell[1] - 6, target_cell[1] + 7):
                try:
                    row = nearest_placed_person(rows, (grid_x, grid_y), 6)
                except DialogueEntryError:
                    continue
                if row is not None and row == target_row:
                    goal_cells.add((grid_x, grid_y))
        return goal_cells

    def walk_plan(self, speaker_id):
        """Structured bounded cardinal plan shared by route rendering and go."""
        from sef_text import level_inhabitants
        rows = level_inhabitants(self.levels, self.level)
        matches = [row for row in rows if row[0] == speaker_id]
        if not matches:
            raise PlacedSessionRefused(
                'speaker %r is not present in the current level' % speaker_id)
        if len(matches) > 1:
            raise PlacedSessionRefused(
                'speaker %r is ambiguous in the current level' % speaker_id)
        target_row = matches[0]
        goal_cells = self._walk_goal_cells(rows, target_row)

        def goal(x, y):
            return (x // 12, y // 9) in goal_cells

        _occ, stamps = self._walk_occ()
        return self._walk_plan_goal(
            goal, speaker_id, (target_row[1][0], target_row[1][1]),
            admitted_id=stamps.get(
                (target_row[0], (target_row[1][0], target_row[1][1]))))

    def walk_plan_at(self, x, y):
        """Coordinate form: plan to the unique packaged speaker at (x, y)."""
        from sef_text import level_inhabitants
        rows = level_inhabitants(self.levels, self.level)
        matches = [row for row in rows if row[1] == (x, y)]
        if not matches:
            raise PlacedSessionRefused(
                'no packaged speaker at %d,%d in the current level' % (x, y))
        if len(matches) > 1:
            raise PlacedSessionRefused(
                'speaker at %d,%d is ambiguous in the current level' % (x, y))
        target_row = matches[0]
        goal_cells = self._walk_goal_cells(rows, target_row)

        def goal(px, py):
            return (px // 12, py // 9) in goal_cells

        _occ, stamps = self._walk_occ()
        return self._walk_plan_goal(
            goal, '%s@%d,%d' % (target_row[0], x, y), (x, y),
            admitted_id=stamps.get(
                (target_row[0], (target_row[1][0], target_row[1][1]))))

    def _walk_exit_edge(self, script_name):
        """One exact packaged outgoing edge from the current walk level."""
        from travel import exits_from, load_exits
        outgoing = [edge for edge in exits_from(self.level, load_exits(self.levels)[0])
                    if edge.script_name == script_name]
        if len(outgoing) != 1:
            raise PlacedSessionRefused(
                'expected one packaged outgoing exit script %r from %s, found %d'
                % (script_name, self.level, len(outgoing)))
        return outgoing[0]

    def exit_point(self, script_name, x, y):
        """Read-only per-point query against the authored trigger mask."""
        from travel import native_trigger_point
        edge = self._walk_exit_edge(script_name)
        result = native_trigger_point(self.levels, self.level, script_name, x, y)
        result.update({'target_level': edge.target_level, 'entry': edge.entry})
        return result

    def walk_exit_select(self, script_name, x, y, stream):
        """Explicit PORT_ONLY point-selected exit through staged travel."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot select an exit while a page is open; dismiss it first')
        edge = self._walk_exit_edge(script_name)
        point = self.exit_point(script_name, x, y)
        if point['status'] != 'hit':
            raise PlacedSessionRefused(
                'source point %s on %s is %s, not an active mask pixel; no handoff'
                % ([x, y], script_name, point['status']))
        domain = point['domain']
        print('Exit point selected: script=%s resource=%s point=%s local=%s '
              'pixel=%s target=%s entry=%s PORT_ONLY strict-interior/fill-key '
              'policy; no mouse/native hover parity'
              % (script_name, domain['resource'], point['point'],
                 point['local'], point['pixel_index'], edge.target_level,
                 edge.entry), file=stream)
        entry = self.walk_travel(edge.target_level, script_name)
        print('Exit handoff: %s entry=%s x=%d y=%d direction=%d'
              % (edge.target_level, entry['name'], entry['x'], entry['y'],
                 entry['direction']), file=stream)
        return entry

    def _exit_approach_candidates(self, target_cells, reference_px,
                                  max_ring=1):
        """Ranked walker-lattice px in free cells near targets.

        PORT approach rule: when a trigger mask (or stored exit cell)
        lies entirely in MHDR-blocked cells, the native-faithful
        reachable goal is a free neighbor cell; native firing from
        adjacency is unproven (activation samples a client point).
        Candidates are free cells at Chebyshev distance
        1..max_ring from any target cell (targets excluded), ranked
        by (ring, px distance to the reference point).
        Returns (px_candidates, neighbor_cell_set).
        """
        step_x, step_y = ((12, 9) if self.walker.native
                          else (12, 12))
        rx, ry = self.walker.x % step_x, self.walker.y % step_y
        ring_of = {}
        for (cx, cy) in target_cells:
            for dx in range(-max_ring, max_ring + 1):
                for dy in range(-max_ring, max_ring + 1):
                    dist = max(abs(dx), abs(dy))
                    if dist == 0:
                        continue
                    cell = (cx + dx, cy + dy)
                    if ring_of.get(cell, dist + 1) > dist:
                        ring_of[cell] = dist
        pxs = []
        for (cx, cy), dist in ring_of.items():
            if (cx, cy) in target_cells:
                continue
            px, py = cx * 12 + rx, cy * 9 + ry
            if not self.walker.blocked(px, py):
                pxs.append((dist, abs(px - reference_px[0])
                            + abs(py - reference_px[1]), px, py, (cx, cy)))
        pxs.sort()
        return ([(px, py) for _r, _d, px, py, _c in pxs],
                {c for _r, _d, _px, _py, c in pxs})

    def walk_exit_plan(self, script_name):
        """Plan to the exact stored source goal of one outgoing exit script."""
        from travel import exit_source_goal
        edge = self._walk_exit_edge(script_name)
        goal = exit_source_goal(self.levels, self.level, script_name)
        cell = tuple(goal['cell'])
        center = (cell[0] * 12 + 6, cell[1] * 9 + 4)
        cave_edge = (
            (self.level.casefold() == 'l21_2'
             and script_name == 'tg_exit_L10_5.scr'
             and edge.target_level == 'L10_5')
            or (self.level.casefold() == 'l10_2_1'
                and script_name == 'tg_exit_L21_2.scr'
                and edge.target_level == 'L21_2')
            or (self.level.casefold() == 'l10_5'
                and script_name == 'tg_exit_L10_1.scr'
                and edge.target_level == 'L10_1'))
        p344_edge = (self.level.casefold() == 'l3_2'
                     and script_name == 'tg_exit_L3_1.scr'
                     and edge.target_level == 'L3_1')
        l31_l33_edge = (self.level.casefold() == 'l3_1'
                        and script_name == 'tg_exit_L3_3.scr'
                        and edge.target_level == 'L3_3')
        l33_return = (self.level.casefold() == 'l3_3'
                      and script_name == 'tg_exit_L3_1.scr'
                      and edge.target_level == 'L3_1')
        l38_edge = (self.level.casefold() == 'l3_1'
                    and script_name == 'tg_exit_L3_2.scr'
                    and edge.target_level == 'L3_2')
        l33_l32_edge = (self.level.casefold() == 'l3_3'
                        and script_name == 'tg_exit_L3_2.scr'
                        and edge.target_level == 'L3_2')
        l122_l123_edge = (self.level.casefold() == 'l12_2'
                          and script_name == 'tg_exit_L12_3.scr'
                          and edge.target_level == 'L12_3')
        l42_l41_edge = (self.level.casefold() == 'l4_2'
                        and script_name == 'tg_exit_L4_1.scr'
                        and edge.target_level == 'L4_1')
        l101_l105_edge = (self.level.casefold() == 'l10_1'
                          and script_name == 'tg_exit_L10_5.scr'
                          and edge.target_level == 'L10_5')
        l105_l212_edge = (self.level.casefold() == 'l10_5'
                          and script_name == 'tg_exit_L21_2.scr'
                          and edge.target_level == 'L21_2')
        l102_l101_edge = (self.level.casefold() == 'l10_2'
                          and script_name == 'tg_exit_L10_1.scr'
                          and edge.target_level == 'L10_1')
        l71_l72_edge = (self.level.casefold() == 'l7_1'
                        and script_name == 'tg_exit_L7_2.scr'
                        and edge.target_level == 'L7_2')
        # RE-C654 (2969): trigger_11 feet entry bound natively - the
        # actor on foot enters the mask domain and the transition
        # fires; the ordinary walk goals a native-free mask cell.
        l13_l12_feet_edge = (self.level.casefold() == 'l1_3'
                             and script_name == 'tg_exit_L1_2.scr'
                             and edge.target_level == 'L1_2')
        # RE-C655 (2970): T23 feet entry bound natively the same way -
        # on-foot traversal into active mask cells fired the transition
        # to the packaged entry; goal a native-free active mask cell.
        l25_l251_feet_edge = (self.level.casefold() == 'l25_2'
                              and script_name == 'tg_exit_L25_1.scr'
                              and edge.target_level == 'L25_1')
        # RE-C657 (2973): reverse trigger_1 feet entry bound the same
        # way - on-foot entry into active mask cells fired the
        # transition back to the packaged L25_2 entry.
        l251_l252_feet_edge = (self.level.casefold() == 'l25_1'
                               and script_name == 'tg_exit_L25_2.scr'
                               and edge.target_level == 'L25_2')
        # RE-C658 (2974): reverse trigger_57 feet entry bound the same
        # way - on-foot entry into active mask cells fired the
        # transition back to the packaged L1_3 entry.
        l12_l13_feet_edge = (self.level.casefold() == 'l1_2'
                             and script_name == 'tg_exit_L1_3.scr'
                             and edge.target_level == 'L1_3')
        # RE-C659 (2976): reverse trigger_42 feet entry bound natively
        # through the opened door_durazky (CG_durazky passage cells):
        # door-area clicks opened the door during the priced legs
        # (exact opener between rep-click contact and the door-point
        # click at (3409,1289) not separated; no transition from the
        # opening itself), then on-foot entry into active mask cell
        # (290,153) fired the transition to the packaged L1_2_8 entry
        # (45,84). The ordinary walk goals a native-free active mask
        # cell for this edge only.
        l12_l128_feet_edge = (self.level.casefold() == 'l1_2'
                              and script_name == 'tg_exit_L1_2_8.scr'
                              and edge.target_level == 'L1_2_8')
        # RE-C660 (2977): trigger_42-analogous feet entry for asset39
        # bound the same way - mask cells behind the closed
        # door_market CG passage (CG_market); hover at the asserted
        # stand no-fire, rep-click walk no transition, feet click
        # into active mask cell (235,180) fired the transition to
        # the packaged L1_2_4 entry (32,56) under the owned sampler
        # (door state at the feet click not frame-separated).
        l12_l124_feet_edge = (self.level.casefold() == 'l1_2'
                              and script_name == 'tg_exit_L1_2_4.scr'
                              and edge.target_level == 'L1_2_4')
        # RE-C661 (2978): trigger_51 feet entry bound natively the
        # same way (no door/CG precondition decoded) - hover at the
        # asserted stand no-fire, rep-click walk through active mask
        # pixel (4000,2651) fired the transition to the packaged
        # L1_1 entry (36,60) under the owned sampler.
        l12_l11_feet_edge = (self.level.casefold() == 'l1_2'
                             and script_name == 'tg_exit_L1_1.scr'
                             and edge.target_level == 'L1_1')
        # RE-C662 (2979): trigger_49 feet entry bound natively
        # through the opened door_kuzna (CG_kuzna passage): hover
        # no-fire, closed-door feet control no entry, rep-click and
        # door-area clicks no transition, then feet click into
        # active mask cell (263,250) fired the transition to the
        # packaged L1_2_5 entry (49,64). Opener attribution between
        # the two door-area clicks unseparated.
        l12_l125_feet_edge = (self.level.casefold() == 'l1_2'
                              and script_name == 'tg_exit_L1_2_5.scr'
                              and edge.target_level == 'L1_2_5')
        # RE-C666 (2990): asset36/45 feet entry bound natively in
        # C665 (2986/2987) - hero point on an active mask pixel fires.
        # Ordinary plan endpoints (1434,2605)/(2382,2776) are INACTIVE
        # mask pixels (offline census 2990), so goal a native-free
        # active mask cell for these two edges only, unconditional
        # branch entry like asset51; stored-goal fallback unchanged.
        l12_l126_feet_edge = (self.level.casefold() == 'l1_2'
                              and script_name == 'tg_exit_L1_2_6.scr'
                              and edge.target_level == 'L1_2_6')
        l12_l1210_feet_edge = (self.level.casefold() == 'l1_2'
                               and script_name == 'tg_exit_L1_2_10.scr'
                               and edge.target_level == 'L1_2_10')
        l42_l421_edge = (self.level.casefold() == 'l4_2'
                         and script_name == 'tg_exit_L4_2_1.scr'
                         and edge.target_level == 'L4_2_1')
        l42_l423_edge = (self.level.casefold() == 'l4_2'
                         and script_name == 'tg_exit_L4_2_3.scr'
                         and edge.target_level == 'L4_2_3')
        sub_active = (
            ('l7_1', 'tg_exit_L7_2_9.scr', 'L7_2_9', 2),
            ('l7_2', 'tg_exit_L7_2_3.scr', 'L7_2_3', 11),
            ('l7_2', 'tg_exit_L7_2_10.scr', 'L7_2_10', 10),
            ('l7_2', 'tg_exit_L7_2_4.scr', 'L7_2_4', 8),
            ('l12_2', 'tg_exit_L12_2_1.scr', 'L12_2_1', 17),
            ('l12_2', 'tg_exit_L12_1.scr', 'L12_1', 13),
            ('l12_3', 'tg_exit_L12_3_2.scr', 'L12_3_2', 14),
            ('l3_1', 'tg_exit_L3_1_4.scr', 'L3_1_4', 37),
            ('l3_2', 'tg_exit_L3_2_3.scr', 'L3_2_3', 30),
            ('l13_1', 'tg_exit_L13_1_1.scr', 'L13_1_1', 14),
            ('l13_1', 'tg_exit_L13_2.scr', 'L13_2', 12),
            ('l13_1', 'tg_exit_L13_1_2.scr', 'L13_1_2', 13),
            ('l9_3', 'tg_exit_L9_3_2.scr', 'L9_3_2', 32),
            ('l2_1', 'tg_exit_L2_1_2.scr', 'L2_1_2', 48),
            ('l57', 'tg_exit_L2_1.scr', 'L2_1', 0),
        )
        sub_edge = next((asset for lvl, scr, tgt, asset in sub_active
                         if self.level.casefold() == lvl
                         and script_name == scr
                         and edge.target_level == tgt), None)
        # RE-C666 r2 (2996): strict active-centre return for the
        # natively captured interiors (see STRICT_RETURN_EDGES).
        # Planning stays pure: no door assumption is touched here.
        _strict_asset = STRICT_RETURN_EDGES.get(
            (self.level.casefold(), script_name,
             str(edge.target_level).casefold()))
        if (_strict_asset is not None
                and (self.level.casefold(), script_name,
                     str(edge.target_level).casefold())
                in WALK_EDGE_DESTINATIONS):
            from travel import native_trigger_domain
            domain = native_trigger_domain(
                self.levels, self.level, script_name)
            if domain['asset_index'] != _strict_asset:
                raise PlacedSessionRefused(
                    'return exit is not packaged trigger_%d' % _strict_asset)
            _active = set(domain['active_points'])
            _cells = {(x // 12, y // 9) for x, y in _active}
            _entry = sorted(
                (abs(cx * 12 + 6 - goal['position'][0])
                 + abs(cy * 9 + 4 - goal['position'][1]), cx, cy)
                for cx, cy in _cells
                if (cx * 12 + 6, cy * 9 + 4) in _active
                and not self.walker.blocked(cx * 12 + 6, cy * 9 + 4))
            if not _entry:
                raise PlacedSessionRefused(
                    'no reachable active-centre candidate for the '
                    'strict return mask; no handoff')
            try:
                plan = self._walk_plan_candidates(
                    [(cx * 12 + 6, cy * 9 + 4) for _d, cx, cy in _entry],
                    'exit:' + script_name, cell)
            except PlacedSessionRefused as exc:
                raise PlacedSessionRefused(
                    'strict return route refused (%s); no fallback, '
                    'no handoff' % exc)
            # Execution gate lives in walk_exit_go's active_mask
            # branch: endpoint equality + native hit required, and
            # no approach_cells means a miss refuses instead of
            # degrading to the PORT approach arrival.
            plan.pop('approach_cells', None)
            plan.update({'target_level': edge.target_level,
                         'source_goal': goal,
                         'active_mask': {'point': plan['endpoint']}})
            return plan
        active_edge = (cave_edge or p344_edge or l31_l33_edge
                       or l33_return or l38_edge or l33_l32_edge
                       or l122_l123_edge or l42_l41_edge
                       or l101_l105_edge or l105_l212_edge
                       or l102_l101_edge or l71_l72_edge
                       or l42_l421_edge or l42_l423_edge
                       or sub_edge is not None)
        # RE-C661 (2978): for the asset51 edge the stored goal cell is
        # walker-free (3618,2641), so the blocked-center gate below
        # would skip the bound feet plan and goal the stored point
        # outside the mask (0 active px); enter the branch for this
        # edge unconditionally (feet plan preferred, approach
        # fallback unchanged if it refuses).
        if not active_edge and (self.walker.blocked(*center)
                                or l12_l11_feet_edge
                                or l12_l126_feet_edge
                                or l12_l1210_feet_edge):
            _feet_door = ('door_durazky' if l12_l128_feet_edge
                          else 'door_market' if l12_l124_feet_edge
                          else 'door_kuzna' if l12_l125_feet_edge
                          else 'door_supracseno' if l12_l126_feet_edge
                          else 'door_reshetka' if l12_l1210_feet_edge
                          else None)
            # RE-C664 corrective (2981): planning is pure. The
            # opened-door assumption is snapshotted before the
            # feet/approach computation and restored exactly after it
            # (record write, incl. None; set_state would coerce).
            # The returned plan carries 'door_open'; walk_exit_go
            # applies it at execution only (PORT_ONLY door-opening
            # model). RE-C659 (2976) / RE-C660 (2977) binding: the
            # mask cells sit behind a closed-door CG passage; no
            # transition came from any door-area click itself.
            _doors = getattr(self.walker.scene, 'door_layer', None)
            _door_snap = None
            if (_feet_door is not None and _doors is not None
                    and _feet_door in _doors.doors):
                _door_snap = (_doors, _feet_door,
                              _doors.doors[_feet_door].get('state'))
                _doors.set_state(_feet_door, 1)
            try:
                if (l13_l12_feet_edge or l251_l252_feet_edge
                        or l12_l13_feet_edge or l12_l128_feet_edge
                        or l12_l124_feet_edge or l12_l11_feet_edge
                        or l12_l125_feet_edge or l12_l126_feet_edge
                        or l12_l1210_feet_edge):
                    from travel import native_trigger_domain
                    domain = native_trigger_domain(
                        self.levels, self.level, script_name)
                    _feet_asset = (57 if l12_l13_feet_edge
                                   else 42 if l12_l128_feet_edge
                                   else 39 if l12_l124_feet_edge
                                   else 49 if l12_l125_feet_edge
                                   else 36 if l12_l126_feet_edge
                                   else 45 if l12_l1210_feet_edge
                                   else 51 if l12_l11_feet_edge
                                   else 1 if l251_l252_feet_edge else 11)
                    if domain['asset_index'] != _feet_asset:
                        raise PlacedSessionRefused(
                            'exit is not packaged trigger_%d' % _feet_asset)
                    mask_cells = {(x // 12, y // 9)
                                  for x, y in domain['active_points']}
                    # RE-C666 (2990): for assets 36/45 the nearest mask
                    # CELL center is itself an inactive pixel (1434,2605)
                    # / (2382,2776), and the planner quantizes targets to
                    # cell centers - restrict candidates to mask cells
                    # whose CENTER is an active pixel (native rule: hero
                    # point on an active mask pixel, 2989). Other feet
                    # edges keep their cell-center candidates unchanged.
                    if l12_l126_feet_edge or l12_l1210_feet_edge:
                        _active = set(domain['active_points'])
                        cand_targets = None
                        entry = sorted(
                            (abs(cx * 12 + 6 - goal['position'][0])
                             + abs(cy * 9 + 4 - goal['position'][1]), cx, cy)
                            for cx, cy in mask_cells
                            if (cx * 12 + 6, cy * 9 + 4) in _active
                            and not self.walker.blocked(cx * 12 + 6,
                                                         cy * 9 + 4))
                    else:
                        cand_targets = None
                        entry = sorted(
                            (abs(cx * 12 + 6 - goal['position'][0])
                             + abs(cy * 9 + 4 - goal['position'][1]), cx, cy)
                            for cx, cy in mask_cells
                            if not self.walker.blocked(cx * 12 + 6, cy * 9 + 4))
                    if entry:
                        entry_cells = {(cx, cy) for _d, cx, cy in entry}
                        try:
                            plan = self._walk_plan_candidates(
                                cand_targets if cand_targets is not None
                                else [(cx * 12 + 6, cy * 9 + 4)
                                      for _d, cx, cy in entry],
                                'exit:' + script_name, cell)
                        except PlacedSessionRefused:
                            plan = None
                        if plan is not None:
                            plan.update(
                                {'target_level': edge.target_level,
                                 'source_goal': goal,
                                 'approach_cells': entry_cells,
                                 'feet_entry_cells': entry_cells})
                            if _door_snap is not None:
                                plan['door_open'] = _feet_door
                            return plan
                # Stored exit cell is admission-blocked (e.g. MHDR cell in
                # a doorway threshold): approach from a free neighbor cell
                # instead of refusing outright (PORT approach rule).
                pxs, cells = self._exit_approach_candidates(
                    {cell}, goal['position'])
                if not pxs:
                    # Stored cell sits deep in a blocked block: approach
                    # from free neighbors of the trigger mask cells.
                    try:
                        from travel import native_trigger_domain
                        mask_cells = {
                            (x // 12, y // 9) for x, y in
                            native_trigger_domain(
                                self.levels, self.level,
                                script_name)['active_points']}
                    except (KeyError, ValueError):
                        mask_cells = set()
                    if mask_cells:
                        pxs, cells = self._exit_approach_candidates(
                            mask_cells, goal['position'])
                    if not pxs and mask_cells:
                        pxs, cells = self._exit_approach_candidates(
                            mask_cells, goal['position'], max_ring=2)
                if not pxs:
                    raise PlacedSessionRefused(
                        'source exit goal cell %s (stored %s) is blocked under '
                        'the port footprint and has no free approach cell; '
                        'no source approach or handoff'
                        % (cell, goal['position']))
                plan = self._walk_plan_candidates(pxs, 'exit:' + script_name,
                                                  cell)
                plan.update({'target_level': edge.target_level,
                             'source_goal': goal, 'approach_cells': cells})
                if _door_snap is not None:
                    plan['door_open'] = _feet_door
                return plan
            finally:
                if _door_snap is not None:
                    _layer, _name, _prev = _door_snap
                    _layer.doors[_name]['state'] = _prev
        if active_edge:
            from scene_render import Player
            from travel import native_trigger_domain
            domain = native_trigger_domain(
                self.levels, self.level, script_name)
            if p344_edge and domain['asset_index'] != 19:
                raise PlacedSessionRefused(
                    'L3_2 reverse exit is not packaged trigger_19')
            if l31_l33_edge and domain['asset_index'] != 33:
                raise PlacedSessionRefused(
                    'L3_1 onward exit is not packaged trigger_33')
            if l33_return and domain['asset_index'] != 4:
                raise PlacedSessionRefused(
                    'L3_3 return exit is not packaged trigger_4')
            if l38_edge and domain['asset_index'] != 38:
                raise PlacedSessionRefused(
                    'L3_1 return exit is not packaged trigger_38')
            if l122_l123_edge and domain['asset_index'] != 14:
                raise PlacedSessionRefused(
                    'L12_2 onward exit is not packaged trigger_14')
            if l42_l41_edge and domain['asset_index'] != 5:
                raise PlacedSessionRefused(
                    'L4_2 return exit is not packaged trigger_5')
            if l101_l105_edge and domain['asset_index'] != 1:
                raise PlacedSessionRefused(
                    'L10_1 onward exit is not packaged trigger_1')
            if l105_l212_edge and domain['asset_index'] != 1:
                raise PlacedSessionRefused(
                    'L10_5 cave exit is not packaged trigger_1')
            if l102_l101_edge and domain['asset_index'] != 2:
                raise PlacedSessionRefused(
                    'L10_2 return exit is not packaged trigger_2')
            if l42_l421_edge and domain['asset_index'] != 18:
                raise PlacedSessionRefused(
                    'L4_2_1 exit is not packaged trigger_18')
            if l42_l423_edge and domain['asset_index'] != 16:
                raise PlacedSessionRefused(
                    'L4_2_3 exit is not packaged trigger_16')
            if sub_edge is not None and domain['asset_index'] != sub_edge:
                raise PlacedSessionRefused(
                    'sublevel exit is not packaged trigger_%d' % sub_edge)
            _sx, _sy = ((12, 9) if self.walker.native
                        else (Player.STEP, Player.STEP))
            active = active_trigger_anchors(
                self.levels, self.level, script_name,
                domain['representative_point'],
                (self.walker.x, self.walker.y), _sx,
                self.walk_scene.width, self.walk_scene.height,
                step_y=_sy)
            if not active['anchors']:
                raise PlacedSessionRefused(
                    'no active lattice candidate for the cave exit mask')
            if not any(not self.walker.blocked(px, py)
                       for px, py in active['anchors']):
                # No mask pixel is admission-free on the walker lattice
                # (mask over MHDR-blocked cells): approach from free
                # neighbor cells of the mask (PORT approach rule).
                mask_cells = {(x // 12, y // 9)
                              for x, y in domain['active_points']}
                pxs, cells = self._exit_approach_candidates(
                    mask_cells, domain['representative_point'])
                if not pxs:
                    pxs, cells = self._exit_approach_candidates(
                        mask_cells, domain['representative_point'],
                        max_ring=2)
                if not pxs:
                    raise PlacedSessionRefused(
                        'no active lattice candidate for the cave exit mask')
                plan = self._walk_plan_candidates(
                    pxs, 'exit:' + edge.target_level,
                    (domain['representative_point'][0] // 12,
                     domain['representative_point'][1] // 9))
                plan.update({'target_level': edge.target_level,
                             'source_goal': goal, 'active_mask': active,
                             'approach_cells': cells})
                return plan
            plan = self._walk_plan_candidates(
                active['anchors'], 'exit:' + edge.target_level,
                (domain['representative_point'][0] // 12,
                 domain['representative_point'][1] // 9))
            plan.update({'target_level': edge.target_level,
                         'source_goal': goal, 'active_mask': active})
            return plan
        if l25_l251_feet_edge:
            from travel import native_trigger_domain
            domain = native_trigger_domain(
                self.levels, self.level, script_name)
            if domain['asset_index'] != 23:
                raise PlacedSessionRefused(
                    'L25_2 exit is not packaged trigger_23')
            mask_cells = {(x // 12, y // 9)
                          for x, y in domain['active_points']}
            entry = sorted(
                (abs(cx * 12 + 6 - goal['position'][0])
                 + abs(cy * 9 + 4 - goal['position'][1]), cx, cy)
                for cx, cy in mask_cells
                if not self.walker.blocked(cx * 12 + 6, cy * 9 + 4))
            if entry:
                entry_cells = {(cx, cy) for _d, cx, cy in entry}
                try:
                    plan = self._walk_plan_candidates(
                        [(cx * 12 + 6, cy * 9 + 4)
                         for _d, cx, cy in entry],
                        'exit:' + script_name, cell)
                except PlacedSessionRefused:
                    plan = None
                if plan is not None:
                    plan.update(
                        {'target_level': edge.target_level,
                         'source_goal': goal,
                         'approach_cells': entry_cells,
                         'feet_entry_cells': entry_cells})
                    return plan
        plan = self._walk_plan_goal(
            lambda x, y: (x // 12, y // 9) == cell,
            'exit:' + script_name, cell)
        plan.update({'target_level': edge.target_level, 'source_goal': goal})
        return plan

    def _door_event_note(self, result, stream):
        idx = result.find('; door:')
        if idx >= 0:
            print('Door:%s' % result[idx + len('; door'):], file=stream)

    def walk_exit_go(self, script_name, stream):
        """Walk to the source goal, gate on arrival, then invoke staged travel."""
        # RE-C664 corrective (2981): admissibility fail-fast - refuse
        # unsupported targets before planning or walking (previously
        # the walk completed and walk_travel refused at handoff).
        # Geometry stays in walk_exit_plan; the walk_travel gate
        # remains as backstop.
        edge = self._walk_exit_edge(script_name)
        if not walk_target_supported(edge.source_level, edge.script_name,
                                      edge.target_level):
            raise PlacedSessionRefused(
                'walk mode supports only exact admitted edges, including '
                'l3_1 tg_exit_L3_3.scr -> l3_3, not %s'
                % str(edge.target_level).casefold())

        def _apply_plan_door(plan):
            # Execution-only application of the plan's opened-door
            # assumption (planning itself is pure; see walk_exit_plan).
            door = plan.get('door_open')
            if door:
                layer = getattr(self.walker.scene, 'door_layer', None)
                if layer is not None and door in layer.doors:
                    layer.set_state(door, 1)

        plan = self.walk_exit_plan(script_name)
        _apply_plan_door(plan)
        moved = 0
        replans = 0
        while True:
            blocked_mid_route = False
            for dx, dy, count in plan['runs']:
                remaining = count
                while remaining:
                    chunk = min(remaining, 256)
                    before = (self.walker.x, self.walker.y)
                    try:
                        result = self.walk_run(dx, dy, chunk)
                    except PlacedSessionRefused:
                        after = (self.walker.x, self.walker.y)
                        _dsx, _dsy = ((12, 9)
                                      if self.walker.native
                                      else (12, 12))
                        moved += (abs(after[0] - before[0]) // _dsx
                                  + abs(after[1] - before[1]) // _dsy)
                        if before == after or replans >= 3:
                            raise
                        blocked_mid_route = True
                        break
                    self._door_event_note(result, stream)
                    after = (self.walker.x, self.walker.y)
                    _dsx, _dsy = ((12, 9)
                                  if self.walker.native
                                  else (12, 12))
                    moved += (abs(after[0] - before[0]) // _dsx
                              + abs(after[1] - before[1]) // _dsy)
                    if 'stopped=blocked' in result:
                        if before != after and replans < 3:
                            blocked_mid_route = True
                            break
                    remaining -= chunk
                if blocked_mid_route:
                    break
            if not blocked_mid_route:
                break
            replans += 1
            print('Replanning exit route after %d steps (attempt %d)'
                  % (moved, replans), file=stream)
            plan = self.walk_exit_plan(script_name)
            _apply_plan_door(plan)
        cell = (self.walker.x // 12, self.walker.y // 9)
        active = plan.get('active_mask')
        if active is not None:
            endpoint = (self.walker.x, self.walker.y)
            if endpoint != tuple(plan['endpoint']):
                error = PlacedSessionWalkedRefused(
                    'cave exit endpoint %d,%d != planned active anchor %d,%d '
                    'after %d steps; no handoff'
                    % (endpoint[0], endpoint[1], plan['endpoint'][0],
                       plan['endpoint'][1], plan['steps']))
                raise error
            from travel import native_trigger_point
            if (self.level.casefold() == 'l3_2'
                    and script_name == 'tg_exit_L3_1.scr'
                    and os.environ.pop(
                        'ZLATO2RE_TEST_P344_ARRIVAL_FAULT', None) == 'once'):
                raise PlacedSessionWalkedRefused(
                    'P344 reverse arrival mask read refused after %d steps '
                    'at %d,%d; no handoff'
                    % (plan['steps'], endpoint[0], endpoint[1]))
            if (self.level.casefold() == 'l3_1'
                    and script_name == 'tg_exit_L3_3.scr'
                    and os.environ.pop(
                        'ZLATO2RE_TEST_L31_ARRIVAL_FAULT', None) == 'once'):
                raise PlacedSessionWalkedRefused(
                    'L3_1 onward arrival mask read refused after %d steps '
                    'at %d,%d; no handoff'
                    % (plan['steps'], endpoint[0], endpoint[1]))
            if (self.level.casefold() == 'l3_3'
                    and script_name == 'tg_exit_L3_1.scr'
                    and os.environ.pop(
                        'ZLATO2RE_TEST_L33_RETURN_FAULT', None) == 'once'):
                raise PlacedSessionWalkedRefused(
                    'L3_3 return arrival mask read refused after %d steps '
                    'at %d,%d; no handoff'
                    % (plan['steps'], endpoint[0], endpoint[1]))
            try:
                point = native_trigger_point(
                    self.levels, self.level, script_name, *endpoint)
            except (OSError, KeyError, ValueError) as exc:
                error = PlacedSessionWalkedRefused(
                    'cave arrival mask read failed after %d steps at %d,%d; '
                    'no handoff (%s)' % (plan['steps'], endpoint[0],
                                         endpoint[1], exc))
                raise error
            if point['status'] != 'hit':
                if plan.get('approach_cells') and cell in plan['approach_cells']:
                    print('Exit goal reached: script=%s stored=%s cell=%s '
                          'endpoint=%d,%d steps=%d mask=approach '
                          'representative=%s PORT approach arrival gate; %s'
                          % (script_name, plan['source_goal']['position'],
                             plan['source_goal']['cell'], self.walker.x,
                             self.walker.y, plan['steps'], active['point'],
                             self.walk_status()), file=stream)
                    point = {'status': 'approach'}
                else:
                    error = PlacedSessionWalkedRefused(
                        'cave arrival point %d,%d is %s, not an active mask '
                        'pixel after %d steps; no handoff'
                        % (endpoint[0], endpoint[1], point['status'],
                           plan['steps']))
                    raise error
            if point['status'] == 'hit':
                print('Exit goal reached: script=%s stored=%s cell=%s endpoint=%d,%d '
                      'steps=%d mask=hit representative=%s PORT_ONLY active-mask '
                      'arrival gate; %s'
                  % (script_name, plan['source_goal']['position'],
                     plan['source_goal']['cell'], self.walker.x, self.walker.y,
                     plan['steps'], active['point'], self.walk_status()),
                  file=stream)
        else:
            if cell != tuple(plan['source_goal']['cell']):
                if not (plan.get('approach_cells')
                        and cell in plan['approach_cells']):
                    raise PlacedSessionRefused(
                        'source exit goal not reached: player cell %s != packaged %s; '
                        'no handoff' % (cell, tuple(plan['source_goal']['cell'])))
                print('Exit goal reached: script=%s stored=%s cell=%s '
                      'endpoint=%d,%d steps=%d PORT approach source-position '
                      'gate; %s'
                      % (script_name, plan['source_goal']['position'],
                         plan['source_goal']['cell'], self.walker.x,
                         self.walker.y, plan['steps'], self.walk_status()),
                      file=stream)
            else:
                print('Exit goal reached: script=%s stored=%s cell=%s endpoint=%d,%d '
                      'steps=%d PORT_ONLY source-position gate; %s'
                  % (script_name, plan['source_goal']['position'],
                     plan['source_goal']['cell'], self.walker.x, self.walker.y,
                     plan['steps'], self.walk_status()), file=stream)
        try:
            entry = self.walk_travel(plan['target_level'], script_name)
        except (PlacedSessionRefused, OSError, KeyError, ValueError) as exc:
            if active is None:
                raise
            raise PlacedSessionWalkedRefused(
                'cave destination preparation failed after %d steps at %d,%d; '
                'no handoff (%s)'
                % (plan['steps'], self.walker.x, self.walker.y, exc)) from exc
        print('Exit handoff: %s entry=%s x=%d y=%d direction=%d'
              % (plan['target_level'], entry['name'], entry['x'], entry['y'],
                 entry['direction']), file=stream)
        return entry

    def walk_route_at(self, x, y):
        """Render the coordinate plan as existing read-only walk commands."""
        return self._render_walk_route(self.walk_plan_at(x, y))

    def walk_route(self, speaker_id):
        """Render the shared plan as existing read-only walk commands."""
        return self._render_walk_route(self.walk_plan(speaker_id))

    def _render_walk_route(self, plan):
        commands = []
        for dx, dy, count in plan['runs']:
            remaining = count
            while remaining:
                n = min(remaining, 256)
                commands.append('walk %d %d %d' % (dx, dy, n))
                remaining -= n
        lines = ['Route: level=%s source=%d,%d speaker=%s packaged=%d,%d endpoint=%d,%d steps=%d native admission, port cardinal planner'
                 % (plan['level'], plan['source'][0], plan['source'][1],
                    plan['speaker'], plan['packaged'][0], plan['packaged'][1],
                    plan['endpoint'][0], plan['endpoint'][1], plan['steps'])]
        lines.extend(commands)
        return '\n'.join(lines)

    def walk_go(self, speaker_id, stream):
        """Consume the shared plan as explicit bounded product movement."""
        self._walk_consume(self.walk_plan(speaker_id), speaker_id, stream)

    def walk_go_at(self, x, y, stream):
        """Consume the coordinate plan as bounded product movement."""
        plan = self.walk_plan_at(x, y)
        self._walk_consume(plan, plan['speaker'], stream)

    def _walk_consume(self, plan, speaker_id, stream):
        _sx, _sy = (12, 9) if self.walker.native else (12, 12)

        def _moved(before, after):
            return (abs(after[0] - before[0]) // _sx
                    + abs(after[1] - before[1]) // _sy)

        moved = 0
        replans = 0
        while True:
            blocked_mid_route = False
            for dx, dy, count in plan['runs']:
                remaining = count
                while remaining:
                    chunk = min(remaining, 256)
                    before = (self.walker.x, self.walker.y)
                    try:
                        result = self.walk_run(dx, dy, chunk)
                    except PlacedSessionRefused:
                        after = (self.walker.x, self.walker.y)
                        moved += _moved(before, after)
                        if before == after:
                            print('Go stopped: speaker=%s requested_steps=%d '
                                  'moved_steps=%d endpoint=%d,%d; %s'
                                  % (speaker_id, plan['steps'], moved,
                                     plan['endpoint'][0], plan['endpoint'][1],
                                     self.walk_status()), file=stream)
                            return
                        if replans >= 3:
                            raise
                        blocked_mid_route = True
                        break
                    self._door_event_note(result, stream)
                    after = (self.walker.x, self.walker.y)
                    moved += _moved(before, after)
                    if 'stopped=blocked' in result or before == after:
                        if before != after and replans < 3:
                            blocked_mid_route = True
                            break
                        print('Go stopped: speaker=%s requested_steps=%d moved_steps=%d '
                              'endpoint=%d,%d; %s'
                              % (speaker_id, plan['steps'], moved,
                                 plan['endpoint'][0], plan['endpoint'][1],
                                 self.walk_status()), file=stream)
                        return
                    remaining -= chunk
                if blocked_mid_route:
                    break
            if not blocked_mid_route:
                break
            replans += 1
            print('Replanning route to %s after %d steps (attempt %d)'
                  % (speaker_id, moved, replans), file=stream)
            if '@' in speaker_id:
                _person, _xy = speaker_id.rsplit('@', 1)
                _x, _y = (int(v) for v in _xy.split(','))
                plan = self.walk_plan_at(_x, _y)
            else:
                plan = self.walk_plan(speaker_id)
        print('Arrived: speaker=%s source=%d,%d endpoint=%d,%d steps=%d native admission, port cardinal planner; %s'
              % (speaker_id, plan['source'][0], plan['source'][1],
                 plan['endpoint'][0], plan['endpoint'][1], plan['steps'],
                 self.walk_status()), file=stream)

    def walk_map(self):
        """A fixed 13x13 PORT_ONLY footprint map around the current walker."""
        from scene_render import PERSON_UNIT, Player
        x, y = self.walker.x, self.walker.y
        step = PERSON_UNIT[0] if self.walker.native else Player.STEP
        step_y = PERSON_UNIT[1] if self.walker.native else Player.STEP
        lines = ['Map: level=%s center=%d,%d step=%d x=columns y=rows PORT_ONLY; '
                 'center_blocked=%s' % (self.level, x, y, step,
                                        self.walker.blocked(x, y))]
        for j in range(-6, 7):
            cells = []
            for i in range(-6, 7):
                if i == 0 and j == 0:
                    cells.append('@')
                elif self.walker.blocked(x + i * step, y + j * step_y):
                    cells.append('#')
                else:
                    cells.append('.')
            lines.append(''.join(cells))
        lines.append('Legend: @=current #=blocked footprint .=accepted footprint')
        lines.append(self.walk_status())
        return '\n'.join(lines)

    def walk_status(self):
        x, y = self.walker.x, self.walker.y
        try:
            cell, row = self.walk_nearest()
        except DialogueEntryError:
            return ('Walker: x=%d y=%d cell=%d,%d blocked=%s nearest=ambiguous'
                    % (x, y, x // 12, y // 9,
                       self.walker.blocked(x, y)))
        if row is None:
            return ('Walker: x=%d y=%d cell=%d,%d blocked=%s nearest=none'
                    % (x, y, cell[0], cell[1],
                       self.walker.blocked(x, y)))
        distance = max(abs(row[1][0] - cell[0]), abs(row[1][1] - cell[1]))
        return ('Walker: x=%d y=%d cell=%d,%d blocked=%s nearest=%s@%d,%d '
                'distance=%d'
                % (x, y, cell[0], cell[1], self.walker.blocked(x, y),
                   row[0], row[1][0], row[1][1], distance))

    def _door_initial_states(self):
        cache = getattr(self, '_door_initial_cache', None)
        if cache is None or cache[0] != self.level:
            from door_layer import DoorLayer
            fresh = DoorLayer(self.level)
            cache = (self.level,
                     {d: r['state'] for d, r in fresh.doors.items()})
            self._door_initial_cache = cache
        return cache[1]

    def _walker_doors_field(self):
        """Checkpoint doors snapshot: only states differing from SEF."""
        layer = getattr(self.walk_scene, 'door_layer', None)
        if layer is None:
            return {}
        initial = self._door_initial_states()
        snap = {d: r['state'] for d, r in layer.doors.items()
                if r['state'] is not None and initial.get(d) != r['state']}
        return {'doors': snap} if snap else {}

    def _apply_walker_doors(self, walker, scene=None, strict=False):
        doors = walker.get('doors') if isinstance(walker, dict) else None
        if not doors:
            return
        layer = getattr(scene if scene is not None else self.walk_scene,
                        'door_layer', None)
        if layer is None:
            if strict:
                raise PlacedSessionRefused(
                    'checkpoint door state has no destination door layer')
            return
        for door, state in doors.items():
            if door in layer.doors:
                layer.set_state(door, state)
            elif strict:
                # RE-C670 r4 leg 1: an unbound saved door fact refuses
                # instead of vanishing silently on re-save.
                raise PlacedSessionRefused(
                    'checkpoint door state names unknown door %r' % (door,))

    def _door_trigger_domains(self):
        """Active TDSC mask pixels per real door object of this level."""
        domains = getattr(self, '_door_domains_cache', None)
        if domains is not None and domains[0] == self.level:
            return domains[1]
        from door_triggers import load_doors
        from travel import door_trigger_domain
        layer = getattr(self.walk_scene, 'door_layer', None)
        out = {}
        if layer is not None:
            for rec in load_doors(self.level):
                door = rec['door']
                state = layer.doors.get(door, {}).get('state')
                if state is None:
                    continue  # no native door object (SEF-absent)
                out[door] = {
                    'open': frozenset(door_trigger_domain(
                        self.levels, self.level, rec['open']
                    )['active_points']),
                    'close': frozenset(door_trigger_domain(
                        self.levels, self.level, rec['close']
                    )['active_points']),
                }
        self._door_domains_cache = (self.level, out)
        self._door_inside = None
        return out

    def _door_trigger_poll(self):
        """No-op kept for call-site compatibility.

        The previous PORT_ONLY enter-domain toggle was replaced by
        explicit click interaction (walk_door): live L1_3 evidence
        (2026-12-16) shows the native door does NOT open on approach
        (clicking beyond a closed door registers the destination but
        the hero stays at the front cell); clicking the door cell
        itself steps the hero to an adjacent interaction cell and
        flips the state. Walking onto TDSC domains must not toggle.
        """
        return ''

    def _door_toggle(self, door):
        """Flip one native door object's state (no walking)."""
        layer = getattr(self.walk_scene, 'door_layer', None)
        if layer is None or door not in layer.doors:
            raise PlacedSessionRefused(
                'no native door %r on this level' % door)
        rec = layer.doors[door]
        if rec['state'] is None:
            raise PlacedSessionRefused(
                'door %s has no native door object on this level' % door)
        layer.set_state(door, 0 if rec['state'] else 1)
        self._door_domains_cache = None
        return layer.doors[door]['state']

    def _door_ring_cells(self, door):
        layer = self.walk_scene.door_layer
        cg = layer.doors[door]['cg']
        ring = set()
        for (cx, cy) in cg:
            for dx in (-2, -1, 0, 1, 2):
                for dy in (-2, -1, 0, 1, 2):
                    cell = (cx + dx, cy + dy)
                    if cell not in cg:
                        ring.add(cell)

        def _dist(cell):
            return min(max(abs(cell[0] - x), abs(cell[1] - y))
                       for x, y in cg)

        return sorted(ring, key=lambda c: (_dist(c), c[1], c[0]))

    def door_interaction_cells(self, door):
        """Ring cells in the order the interact walks them.

        Native interact steps to the nearest adjacent cell on the
        actor's own side: rank by walk proximity first, then the
        deterministic y,x order. Shared by the terminal `door`
        command and the Viewer's door click so both pick the same
        interaction cell.
        """
        ranked = self._door_ring_cells(door)
        _wc = (self.walker.x // 12, self.walker.y // 9)
        ranked.sort(key=lambda c: (max(abs(c[0] - _wc[0]),
                                       abs(c[1] - _wc[1])), c[1], c[0]))
        return ranked

    def walk_door(self, door):
        """Native door interaction: walk to a reachable cell beside
        the door passage, arrive, then toggle. Refuses (state
        unchanged) when no native door object exists or no
        interaction cell is reachable; a blocked mid-route raises
        PlacedSessionWalkedRefused without toggling."""
        layer = getattr(self.walk_scene, 'door_layer', None)
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot interact while a page is open; dismiss it first')
        if layer is None or door not in layer.doors:
            raise PlacedSessionRefused(
                'no native door %r on this level' % door)
        if layer.doors[door]['state'] is None:
            raise PlacedSessionRefused(
                'door %s has no native door object on this level' % door)
        ranked = self.door_interaction_cells(door)
        ox, oy = self.walker.x % 12, self.walker.y % 9
        anchors = [(c[0] * 12 + ox, c[1] * 9 + oy) for c in ranked]
        plan = self._walk_plan_candidates(
            anchors, 'door:' + door, ranked[0])
        for dx, dy, count in plan['runs']:
            remaining = count
            while remaining:
                chunk = min(remaining, 256)
                self.walk_run(dx, dy, chunk)
                remaining -= chunk
        endpoint = (self.walker.x, self.walker.y)
        if endpoint != tuple(plan['endpoint']):
            raise PlacedSessionWalkedRefused(
                'door interaction endpoint %d,%d != planned %d,%d; '
                'door %s not toggled'
                % (endpoint[0], endpoint[1],
                   plan['endpoint'][0], plan['endpoint'][1], door))
        state = self._door_toggle(door)
        return self.walk_status() + '; door: %s=%s (interact)' % (
            door, 'open' if state else 'closed')

    def walk_step(self, dx, dy):
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot walk while a page is open; dismiss it first')
        if dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or (dx == 0 and dy == 0):
            raise PlacedSessionRefused('walk needs dx/dy in -1,0,1 and a direction')
        moved = self.walker.step(dx, dy)
        if not moved:
            raise PlacedSessionRefused(
                'step outside the decoded level void or frame; position unchanged')
        return self.walk_status() + self._door_trigger_poll()

    def walk_run(self, dx, dy, count=1):
        """Run 1..256 bounded Player steps; stop at the first fully blocked one."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot walk while a page is open; dismiss it first')
        if dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or (dx == 0 and dy == 0):
            raise PlacedSessionRefused('walk needs dx/dy in -1,0,1 and a direction')
        if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= 256:
            raise PlacedSessionRefused('walk count must be between 1 and 256')
        if count == 1:
            return self.walk_step(dx, dy)
        moved = 0
        blocked = False
        door_events = []
        for _ in range(count):
            if not self.walker.step(dx, dy):
                blocked = True
                break
            moved += 1
            event = self._door_trigger_poll()
            if event:
                door_events.append(event)
        status = self.walk_status() + ''.join(door_events)
        if blocked:
            return ('Walker batch: completed=%d requested=%d stopped=blocked; %s'
                    % (moved, count, status))
        return 'Walker batch: completed=%d requested=%d; %s' % (moved, count, status)

    def walk_open(self):
        if self.view is not None:
            raise PlacedSessionRefused('a page is already open')
        cell, row = self.walk_nearest()
        if row is None:
            raise PlacedSessionRefused(
                'no packaged speaker within 6 cells of player %d,%d'
                % cell)
        return self.select_speaker(*row[1])

    def walk_require_commander(self, operation):
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot %s while a page is open; dismiss it first' % operation)
        cell, row = self.walk_nearest()
        if row is None or tuple(row[1]) != self.COMMANDER:
            raise PlacedSessionRefused(
                '%s requires the l10_1 commander within reach; nearest is %s'
                % (operation, 'none' if row is None else row[0]))
        return row

    def walk_travel(self, target_level, script_name=None):
        """Prepare a supported destination scene/player, then install it."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot travel while a page is open; dismiss it first')
        target = str(target_level).casefold()
        if not isinstance(script_name, str) or not script_name:
            raise PlacedSessionRefused(
                'walk travel needs the exact packaged script token')
        if not walk_target_supported(self.level, script_name, target):
            raise PlacedSessionRefused(
                'walk mode supports only exact admitted edges, including '
                'l3_1 tg_exit_L3_3.scr -> l3_3, not %s' % target)
        from scene_render import Player, PERSON_UNIT
        from travel import destination_entry_point, load_destination_scene
        edge = self._travel_edge(target, script_name)
        entry = destination_entry_point(self.levels, edge)
        if entry is None:
            raise PlacedSessionRefused(
                'destination entry %s is unavailable' % edge.entry)
        exact_l33 = (self.level.casefold() == 'l3_1'
                     and script_name == 'tg_exit_L3_3.scr'
                     and target == 'l3_3')
        if exact_l33 and str(self.area_key).casefold() != 'l3_1':
            raise PlacedSessionRefused(
                'exact L3_1 -> L3_3 admission requires the L3_1 configured '
                'source, not %s; state unchanged' % self.area_key)
        if exact_l33 and (entry.name != 'L3_3_e_L3_1'
                          or (entry.x, entry.y, entry.direction)
                          != (157, 38, 5)):
            raise PlacedSessionRefused(
                'unexpected L3_3 entry %s; state unchanged'
                % (entry.name,))
        exact_l38 = (self.level.casefold() == 'l3_1'
                     and script_name == 'tg_exit_L3_2.scr'
                     and target == 'l3_2')
        exact_l32 = (self.level.casefold() == 'l3_2'
                     and script_name == 'tg_exit_L3_1.scr'
                     and target == 'l3_1')
        exact_l33_out = (self.level.casefold() == 'l3_3'
                         and script_name == 'tg_exit_L3_1.scr'
                         and target == 'l3_1')
        pinned = None
        if exact_l38:
            pinned = ('L3_2_e_L3_1', 24, 154, 7)
        elif exact_l32:
            pinned = ('L3_1_e_L3_2', 194, 64, 3)
        elif exact_l33_out:
            pinned = ('L3_1_e_L3_3', 246, 179, 2)
        if pinned is not None and (
                entry.name != pinned[0]
                or (entry.x, entry.y, entry.direction) != pinned[1:]):
            raise PlacedSessionRefused(
                'unexpected %s entry %s; state unchanged'
                % (target, entry.name))
        scene = load_destination_scene(
            self.levels, edge, scripts_pak=self.scripts, persons_pak=None)
        player = Player(scene,
                        entry.x * PERSON_UNIT[0] + PERSON_UNIT[0] // 2,
                        entry.y * PERSON_UNIT[1] + PERSON_UNIT[1] // 2,
                        native=True)
        if player.blocked(player.x, player.y):
            # Native spawn applies a nearby-cell adjustment (unmodelled
            # radius/mode in load_destination_scene); the PORT_ONLY debug
            # walker mirrors it boundedly: first unblocked anchor cell in
            # Chebyshev rings up to 12 cells, deterministic order.
            placed = None
            for dist in range(1, 13):
                for dy in range(-dist, dist + 1):
                    for dx in range(-dist, dist + 1):
                        if max(abs(dx), abs(dy)) != dist:
                            continue
                        cx = (entry.x + dx) * PERSON_UNIT[0] \
                            + PERSON_UNIT[0] // 2
                        cy = (entry.y + dy) * PERSON_UNIT[1] \
                            + PERSON_UNIT[1] // 2
                        if not player.blocked(cx, cy):
                            placed = (cx, cy)
                            break
                    if placed is not None:
                        break
                if placed is not None:
                    break
            if placed is None:
                raise PlacedSessionRefused(
                    'destination entry %s has a blocked/out-of-frame debug footprint; '
                    'session/scene/player unchanged' % entry.name)
            player.x, player.y = placed
        entry_result = self.travel_to(target, script_name)
        self.walk_scene = scene
        self.walker = player
        return entry_result

    def walk_restart(self):
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot restart while a page is open; dismiss it first')
        fresh = self.restart(open_page=False)
        self.walk_scene = self.walk_origin_scene
        self.walker.scene = self.walk_origin_scene
        self.walker.x, self.walker.y = self.walk_start
        return self.walk_status()

    def run(self, stdin=None, stdout=None):
        stdin = sys.stdin if stdin is None else stdin
        stdout = sys.stdout if stdout is None else stdout
        print('Admission: %s' % POLICY, file=stdout)
        print('argv=%r pid=%d level=%s target=%s seed=%d'
              % (sys.argv, os.getpid(), self.level, list(self.target),
                 self.seed), file=stdout)
        self.print_help(stdout)
        # Ordinary start: open the target's page straight away. Walk mode
        # deliberately starts with no page; interaction is proximity-derived.
        if getattr(self, 'walk_mode', False):
            print(self.walk_status(), file=stdout)
            opened = None
            self._print_walk_opened = False
        elif self.resumed and getattr(self, 'calculated_diary', None) is not None:
            print('Resumed closed calculated diary; no page auto-opened. '
                  'Use diary, open or restart.', file=stdout)
            opened = None
        else:
            try:
                opened = self.open()
            except (DialogueEntryError, UnsupportedDialogueScript,
                    PlacedSessionRefused, OSError, KeyError) as exc:
                print('Refused: %s; state unchanged.' % exc, file=stdout)
                opened = None
        if opened is not None and self.view is not None:
            self._print_page(stdout)
        elif opened is not None:
            print('Closed without a page (%s).' % opened.get('kind'), file=stdout)

        while True:
            stdout.write('reply> ' if self.view is not None else 'session> ')
            stdout.flush()
            raw = stdin.readline()
            if raw == '':
                self._retire(dismissed=self.view is not None)
                print('EOF: no page remains; session closed.', file=stdout)
                return 0
            command = raw.strip()
            if not command:
                print('Refused: enter a reply key or command; state unchanged.',
                      file=stdout)
                continue
            folded = command.casefold()
            if folded in ('quit', 'exit'):
                self._retire(dismissed=self.view is not None)
                print('Session closed.', file=stdout)
                return 0
            if folded == 'help':
                self.print_help(stdout)
                continue
            if getattr(self, 'world_map_mode', False):
                base = folded.split()[0] if folded else ''
                if base not in ('worldmap', 'atlas', 'dismiss', 'inspect',
                                'status', 'help', 'quit', 'exit'):
                    print('Refused: world map mode is active; local movement, '
                          'exits, travel, dialogue and persistence are '
                          'blocked; dismiss it first.', file=stdout)
                    continue
            if folded == 'worldmap-go' or folded.startswith('worldmap-go '):
                parts = command.split()
                if len(parts) != 2:
                    print('Refused: use worldmap-go tg_exit_GM.scr; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    self.walk_globalmap_go(parts[1], stdout)
                except (PlacedSessionRefused, PlacedSessionWalkedRefused,
                        OSError, KeyError, ValueError, PakError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if folded == 'worldmap':
                try:
                    self.print_world_map(stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if folded == 'choose' or folded.startswith('choose '):
                parts = command.split()
                token = parts[1] if len(parts) == 2 else None
                key = None
                if (self.view is not None and token is not None
                        and token.isascii() and token.isdigit()):
                    keys = list(self.view['reply_keys'])
                    ordinal = int(token, 10)
                    if 0 < ordinal <= len(keys):
                        key = keys[ordinal - 1]
                try:
                    result = self.select_ordinal(token)
                except (DialogueEntryError, PlacedSessionRefused, OSError,
                        KeyError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                    continue
                if key is not None:
                    print('Choice %s -> reply %d.' % (token, key), file=stdout)
                self._print_reply_result(result, stdout)
                continue
            if folded == 'diary' or folded.startswith('diary '):
                if len(command.split()) != 1:
                    print('Refused: use diary with no argument; state unchanged.',
                          file=stdout)
                    continue
                try:
                    self.print_calculated_diary(stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if folded == 'quest-requests' or folded.startswith('quest-requests '):
                parts = command.split()
                if len(parts) != 1:
                    print('Refused: use quest-requests with no argument; state '
                          'unchanged.', file=stdout)
                    continue
                try:
                    self.print_quest_requests(stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                except (ValueError, KeyError, TypeError) as exc:
                    print('Refused: quest request readout failed: %s; state '
                          'unchanged.' % exc, file=stdout)
                continue
            if folded == 'checkpoint-info' or folded.startswith('checkpoint-info '):
                parts = command.split()
                if len(parts) > 2:
                    print('Refused: use checkpoint-info [<path>]; state '
                          'unchanged.', file=stdout)
                    continue
                selected = None if len(parts) == 1 else parts[1].strip('"\'')
                try:
                    self.print_checkpoint_info(stdout, selected)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                except (placed_checkpoint.PlacedCheckpointError, OSError,
                        ValueError, KeyError, TypeError) as exc:
                    print('Refused: checkpoint info failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'save' or folded.startswith('save '):
                target = None
                if folded != 'save':
                    target = command[len('save '):].strip()
                    if len(target) >= 2 and target[0] == target[-1] \
                            and target[0] in ('"', "'"):
                        target = target[1:-1]
                    if not target:
                        print('Refused: use save [<path>]; state unchanged.',
                              file=stdout)
                        continue
                if self.trade_market is not None and (
                        self.trade_market.revision == 0
                        or self.trade_receipt is None):
                    print('Refused: captured trade ledger is session-only and '
                          'cannot be checkpointed; state unchanged.', file=stdout)
                    continue
                try:
                    if getattr(self, 'walk_mode', False):
                        profile = self._checkpoint_profile(require_owner=True)
                        if profile == 'post_audience':
                            size = self.walk_save_post_audience_position(target)
                            self.checkpoint_path = str(target)
                            saved = {'path': str(target), 'bytes': size,
                                     'committed': dict(self.committed),
                                     'profile': placed_checkpoint.POST_AUDIENCE_PROFILE}
                        elif profile == 'l33_p333':
                            size = self.walk_save_l33_p333_position(target)
                            self.checkpoint_path = str(target)
                            saved = {'path': str(target), 'bytes': size,
                                     'committed': dict(self.committed),
                                     'profile': placed_checkpoint.L33_P333_PROFILE}
                        elif profile == 'palace_cave':
                            size = self.walk_save_palace_cave_position(target)
                            self.checkpoint_path = str(target)
                            saved = {'path': str(target), 'bytes': size,
                                     'committed': dict(self.committed),
                                     'profile': 'palace_cave_walk'}
                        elif profile == 'post_8390':
                            size = self.walk_save_post_8390_position(target)
                            self.checkpoint_path = str(target)
                            saved = {'path': str(target), 'bytes': size,
                                     'committed': dict(self.committed),
                                     'profile': placed_checkpoint.POST_8390_PROFILE}
                        elif profile == 'post_7651':
                            size = self.walk_save_post_7651_position(target)
                            self.checkpoint_path = str(target)
                            saved = {'path': str(target), 'bytes': size,
                                     'committed': dict(self.committed),
                                     'profile': placed_checkpoint.POST_7651_PROFILE}
                        elif profile == 'commander_close':
                            size = self.walk_save_commander_close_position(target)
                            self.checkpoint_path = str(target)
                            saved = {'path': str(target), 'bytes': size,
                                     'committed': dict(self.committed),
                                     'profile': 'commander_close'}
                        elif profile == 'walk_trade_purchase':
                            size = self.walk_save_walk_trade_position(target)
                            self.checkpoint_path = str(target)
                            saved = {'path': str(target), 'bytes': size,
                                     'committed': dict(self.committed),
                                     'profile': placed_checkpoint.WALK_TRADE_PURCHASE_PROFILE}
                        elif profile == 'walk_trade_speaker_purchase':
                            size = self.walk_save_walk_trade_speaker_position(target)
                            self.checkpoint_path = str(target)
                            saved = {'path': str(target), 'bytes': size,
                                     'committed': dict(self.committed),
                                     'profile': placed_checkpoint.WALK_TRADE_SPEAKER_PROFILE}
                        else:
                            self.walk_require_save_context()
                            if profile == 'owner':
                                size = self.walk_save_position(target)
                                self.checkpoint_path = str(target)
                                saved = {'path': str(target), 'bytes': size,
                                         'committed': dict(self.committed),
                                         'profile': 'walker_owner'}
                            elif profile == 'farewell':
                                size = self.walk_save_position(target)
                                self.checkpoint_path = str(target)
                                saved = {'path': str(target), 'bytes': size,
                                         'committed': dict(self.committed),
                                         'profile': 'farewell_walk'}
                            elif profile == 'journey':
                                size = self.walk_save_position(target)
                                self.checkpoint_path = str(target)
                                saved = {'path': str(target), 'bytes': size,
                                         'committed': dict(self.committed),
                                         'profile': 'journey_walk'}
                            elif (self.walk_companion_context() is not None
                                  and profile == 'companion'):
                                size = self.walk_save_companion_position(target)
                                self.checkpoint_path = str(target)
                                saved = {'path': str(target), 'bytes': size,
                                         'committed': dict(self.committed),
                                         'profile': 'walker_companion'}
                            else:
                                saved = self.save(target)
                    else:
                        saved = self.save(target)
                except (PlacedSessionRefused, placed_checkpoint.PlacedCheckpointError,
                        OSError, ValueError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    print('Saved %d bytes to %s (committed: %s).'
                          % (saved['bytes'], saved['path'],
                             ', '.join('%s=%g' % item
                                       for item in sorted(saved['committed'].items()))
                             or 'none'), file=stdout)
                continue
            if folded == 'load' or folded.startswith('load '):
                path = command[len('load'):].strip()
                if len(path) >= 2 and path[0] == path[-1] \
                        and path[0] in ('"', "'"):
                    path = path[1:-1]
                if not path:
                    print('Refused: use load <checkpoint-path>; state unchanged.',
                          file=stdout)
                    continue
                if self.trade_market_initial is not None:
                    # RE-C668 (3005): only a captured (session-only)
                    # ledger blocks held load; a checkpoint-installed
                    # market (trade_market_initial is None) may load.
                    print('Refused: captured trade ledger is session-only and '
                          'cannot be checkpoint-loaded; state unchanged.',
                          file=stdout)
                    continue
                try:
                    if getattr(self, 'walk_mode', False):
                        hinted = placed_checkpoint.document_profile(
                            placed_checkpoint.read_payload(path))
                        if (hinted not in (
                                placed_checkpoint.WALKER_COMPANION_PROFILE,
                                placed_checkpoint.FAREWELL_WALK_PROFILE,
                                placed_checkpoint.JOURNEY_WALK_PROFILE,
                                placed_checkpoint.JOURNEY_INTERIOR_PROFILE,
                                placed_checkpoint.JOURNEY_RETURN_PROFILE,
                                placed_checkpoint.PALACE_CAVE_WALK_PROFILE,
                                placed_checkpoint.POST_AUDIENCE_PROFILE,
                                placed_checkpoint.L33_P333_PROFILE,
                                placed_checkpoint.WALK_TRADE_PURCHASE_PROFILE,
                                placed_checkpoint.WALK_TRADE_SPEAKER_PROFILE,
                                placed_checkpoint.P344_CLOSED_PROFILE)
                                and self.walk_companion_context() is None):
                            self.walk_require_commander('load')
                    profile = placed_checkpoint.document_profile(
                        placed_checkpoint.read_payload(path))
                    if profile == placed_checkpoint.WALKER_OWNER_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the walker-position profile requires --walk')
                        committed = self.walk_load_position(path)
                    elif profile == placed_checkpoint.WALKER_COMPANION_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the walker companion profile requires --walk')
                        committed = self.walk_load_companion_position(path)
                    elif profile == placed_checkpoint.FAREWELL_WALK_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the farewell walker profile requires --walk')
                        committed = self.walk_load_position(path)
                    elif profile in (placed_checkpoint.JOURNEY_WALK_PROFILE,
                                     placed_checkpoint.JOURNEY_INTERIOR_PROFILE,
                                     placed_checkpoint.JOURNEY_RETURN_PROFILE):
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the journey walker profile requires --walk')
                        committed = self.walk_load_journey_position(path)
                    elif profile == placed_checkpoint.GUARDIAN_WALK_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the guardian walker profile requires --walk')
                        committed = self.walk_load_guardian_position(path)
                    elif profile == placed_checkpoint.PALACE_CAVE_WALK_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the palace cave request profile requires --walk')
                        committed = self.walk_load_palace_cave_position(path)
                    elif profile == placed_checkpoint.POST_AUDIENCE_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the post-audience request profile requires --walk')
                        committed = self.walk_load_post_audience_position(path)
                    elif profile == placed_checkpoint.L33_P333_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the closed L3_3 P333 profile requires --walk')
                        committed = self.walk_load_l33_p333_position(path)
                    elif profile == placed_checkpoint.P344_CLOSED_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the completed P344 L3_2 profile requires --walk')
                        committed = self.walk_load_p344_closed_position(path)
                    elif profile == placed_checkpoint.WALK_TRADE_PURCHASE_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the walk trade profile requires --walk')
                        committed = self.walk_load_walk_trade_position(path)
                    elif profile == placed_checkpoint.WALK_TRADE_SPEAKER_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the walk trade speaker profile requires --walk')
                        committed = self.walk_load_walk_trade_speaker_position(path)
                    elif profile == placed_checkpoint.POST_8390_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the post-8390 reward profile requires --walk')
                        committed = self.walk_load_post_8390_position(path)
                    elif profile == placed_checkpoint.POST_7651_PROFILE:
                        if not getattr(self, 'walk_mode', False):
                            raise PlacedSessionRefused(
                                'the post-7651 request profile requires --walk')
                        committed = self.walk_load_post_7651_position(path)
                    elif profile == placed_checkpoint.COMMANDER_CLOSE_PROFILE:
                        committed = self.walk_load_commander_close_position(path)
                    else:
                        committed = self.resume(
                            path, preparation=(self.prepare_walk_geometry
                                              if getattr(self, 'walk_mode', False)
                                              else None))
                        if (getattr(self, 'walk_mode', False)
                                and self.entry_point is not None):
                            self.walk_resume_layout()
                except (OSError, ValueError, PlacedSessionRefused,
                        placed_checkpoint.PlacedCheckpointError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                    continue
                print('Resumed committed: %s.'
                      % (', '.join('%s=%g' % item
                                   for item in sorted(committed.items())) or 'none'),
                      file=stdout)
                continue
            if folded == 'restart':
                try:
                    outcome = (self.walk_restart() if getattr(self, 'walk_mode', False)
                               else self.restart())
                except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                    print('Refused: restart source read failed: %s; state unchanged.'
                          % exc, file=stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    if getattr(self, 'walk_mode', False):
                        print('Restarted at the declared outside walk start; no page '
                              'was published (checkpoint file untouched).',
                              file=stdout)
                        print(outcome, file=stdout)
                    elif self.view is not None:
                        print('Restarted at %s %s (fresh PORT_ONLY progress; the '
                              'checkpoint file is untouched).'
                              % (self.level, self.target), file=stdout)
                        self._print_page(stdout)
                    else:
                        print('Restarted at %s %s; no page was published (%s).'
                              % (self.level, self.target,
                                 (self.closed_view or {}).get('kind', 'unknown')),
                              file=stdout)
                continue
            if folded == 'exits':
                try:
                    self.print_exits(stdout)
                except (OSError, KeyError, ValueError) as exc:
                    print('Refused: exit source read failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'travel' or folded.startswith('travel '):
                parts = command.split()
                if len(parts) not in (2, 3):
                    print('Refused: use travel <target-level> [<script-name>]; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    entry = (self.walk_travel(*parts[1:])
                             if getattr(self, 'walk_mode', False)
                             else self.travel_to(*parts[1:]))
                except (OSError, KeyError, ValueError) as exc:
                    print('Refused: travel source read failed: %s; state unchanged.'
                          % exc, file=stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    print('Travelled to %s entry=%s x=%d y=%d direction=%d '
                          'script=%s (PORT_ONLY; entry is not an actor).'
                          % (self.level, entry['name'], entry['x'], entry['y'],
                             entry['direction'], entry['script_name']),
                          file=stdout)
                    if getattr(self, 'walk_mode', False):
                        print(self.walk_status(), file=stdout)
                continue
            if folded == 'speakers':
                try:
                    self.print_speakers(stdout)
                except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                    print('Refused: speaker source read failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'speaker' or folded.startswith('speaker '):
                if getattr(self, 'walk_mode', False):
                    print('Refused: walk mode resolves the nearest packaged speaker '
                          'from player position; remote speaker selection is '
                          'disabled; state unchanged.', file=stdout)
                    continue
                try:
                    self.select_speaker_tokens(command.split()[1:])
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    self._print_page(stdout)
                continue
            if folded == 'owners':
                try:
                    self.print_owners(stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                except (ItemTemplateError, OSError, KeyError, ValueError,
                        PakError) as exc:
                    print('Refused: owners source read failed: %s; '
                          'state unchanged.' % exc, file=stdout)
                continue
            if folded == 'atlas':
                try:
                    self.print_atlas(stdout)
                except (OSError, KeyError, ValueError, PakError) as exc:
                    print('Refused: atlas source read failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'inventory':
                try:
                    self.print_inventory(stdout)
                except (ItemTemplateError, OSError, KeyError, ValueError, PakError) as exc:
                    print('Refused: inventory source read failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded.startswith('item '):
                parts = command.split()
                if len(parts) != 3:
                    print('Refused: use item <kind> <reference>; state unchanged.',
                          file=stdout)
                    continue
                try:
                    kind = int(parts[1], 10)
                    reference = int(parts[2], 10)
                except ValueError:
                    print('Refused: item kind and reference must be unsigned integers; '
                          'state unchanged.', file=stdout)
                    continue
                if (kind < 0 or kind > 0xffffffff
                        or reference < 0 or reference > 0xffffffff):
                    print('Refused: item kind and reference must be unsigned 32-bit '
                          'integers; state unchanged.', file=stdout)
                    continue
                try:
                    self.print_item_detail(kind, reference, stdout)
                except (ItemTemplateError, OSError, KeyError, ValueError, PakError) as exc:
                    print('Refused: item detail source read failed: %s; state unchanged.'
                          % exc, file=stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if folded == 'trade-bind' or folded.startswith('trade-bind '):
                path = command[len('trade-bind'):].strip()
                generation_level = None
                generation_seed = None
                generation_merchant = 'gryn'
                if len(path) >= 2 and path[0] == path[-1] \
                        and path[0] in ('"', "'"):
                    path = path[1:-1]
                elif path:
                    parts = path.split()
                    if len(parts) in (3, 4):
                        try:
                            generation_level = int(parts[1], 10)
                            generation_seed = int(parts[2], 10)
                        except ValueError:
                            parts = []
                        if parts and len(parts) == 4:
                            if parts[3] in MERCHANT_REGISTRY:
                                generation_merchant = parts[3]
                            else:
                                parts = []
                        path = parts[0] if parts else ''
                    elif len(parts) == 1:
                        path = parts[0]
                    elif len(parts) == 2 and parts[1] in MERCHANT_REGISTRY:
                        generation_merchant = parts[1]
                        path = parts[0]
                    else:
                        path = ''
                if not path:
                    print('Refused: use trade-bind <snapshot-path> '
                          '[<level> <seed> [<merchant>] | <merchant>]; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    snapshot_path = placed_checkpoint.resolve_path(path)
                    from replay.save_merchant import load_trade_snapshot
                    self.attach_trade_snapshot(load_trade_snapshot(
                        snapshot_path,
                        generation_level=generation_level,
                        generation_seed=generation_seed,
                        generation_merchant=generation_merchant))
                except (PlacedSessionRefused, TradeSnapshotError, OSError,
                        ValueError, KeyError, TypeError) as exc:
                    print('Refused: trade bind failed: %s; state unchanged.'
                          % exc, file=stdout)
                    continue
                generated = 'generated_first_entry' in dict(
                    self.trade_market.provenance)
                print('Bound %s %s ledger: revision=%d merchant=%s '
                      'buyer_wallet=%d seller_wallet=%d%s.'
                      % (('generated' if generated else 'captured'),
                         'Gryn' if self.trade_market.merchant_person_id
                         == TRADE_MERCHANT_PERSON_ID else 'merchant',
                         self.trade_market.revision,
                         self.trade_market.merchant_person_id,
                         self.trade_market.buyer.money,
                         self.trade_market.seller.money,
                         ' (seller wallet approximate)' if generated else ''),
                      file=stdout)
                continue
            if folded == 'trade-state':
                if len(command.split()) != 1:
                    print('Refused: use trade-state with no argument; state '
                          'unchanged.', file=stdout)
                    continue
                try:
                    self.print_trade_state(stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if (folded == 'trade-quote'
                    or folded.startswith('trade-quote ')):
                parts = command.split()
                if (len(parts) != 2 or not parts[1].isascii()
                        or not parts[1].isdigit() or len(parts[1]) > 10):
                    print('Refused: use trade-quote <captured-instance-id> as an '
                          'unsigned 32-bit id; state unchanged.', file=stdout)
                    continue
                instance_id = int(parts[1], 10)
                if instance_id > 0xffffffff:
                    print('Refused: captured instance id exceeds unsigned 32-bit; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    self.print_trade_quote(instance_id, stdout)
                except (PlacedSessionRefused, TradeSnapshotError, OSError,
                        ValueError, KeyError, TypeError, PakError) as exc:
                    print('Refused: trade quote failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'trade-buy' or folded.startswith('trade-buy '):
                parts = command.split()
                if (len(parts) != 2 or not parts[1].isascii()
                        or not parts[1].isdigit() or len(parts[1]) > 10):
                    print('Refused: use trade-buy <captured-instance-id> as an '
                          'unsigned 32-bit id; state unchanged.', file=stdout)
                    continue
                instance_id = int(parts[1], 10)
                if instance_id > 0xffffffff:
                    print('Refused: captured instance id exceeds unsigned 32-bit; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    self.buy_trade_instance(instance_id, stdout)
                except (PlacedSessionRefused, TradeSnapshotError, OSError,
                        ValueError, KeyError, TypeError, PakError) as exc:
                    print('Refused: trade purchase failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'trade-sell' or folded.startswith('trade-sell '):
                parts = command.split()
                if (len(parts) != 2 or not parts[1].isascii()
                        or not parts[1].isdigit() or len(parts[1]) > 10):
                    print('Refused: use trade-sell <captured-instance-id> as an '
                          'unsigned 32-bit id; state unchanged.', file=stdout)
                    continue
                instance_id = int(parts[1], 10)
                if instance_id > 0xffffffff:
                    print('Refused: captured instance id exceeds unsigned 32-bit; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    self.sell_trade_instance(instance_id, stdout)
                except (PlacedSessionRefused, TradeSnapshotError, OSError,
                        ValueError, KeyError, TypeError, PakError) as exc:
                    print('Refused: trade sale failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'trade-find' or folded.startswith('trade-find '):
                parts = command.split()
                if len(parts) != 2:
                    print('Refused: use trade-find <technical-key> (one exact '
                          'case-sensitive id); state unchanged.', file=stdout)
                    continue
                try:
                    self.print_trade_find(parts[1], stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    print('Refused: trade exact-key lookup failed: %s; state '
                          'unchanged.' % exc, file=stdout)
                continue
            if folded == 'trade-page' or folded.startswith('trade-page '):
                parts = command.split()
                if len(parts) != 2:
                    print('Refused: use trade-page <n> (1..N as shown in the preview); '
                          'state unchanged.', file=stdout)
                    continue
                if not (parts[1].isascii() and parts[1].isdigit()):
                    print('Refused: trade-page needs a 1-based integer; state '
                          'unchanged.', file=stdout)
                    continue
                try:
                    self.print_trade_page(int(parts[1], 10), stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    print('Refused: trade page failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'trade-row' or folded.startswith('trade-row '):
                parts = command.split()
                if len(parts) != 2:
                    print('Refused: use trade-row <n> (the 1-based ordinal '
                          'shown in the preview); state unchanged.', file=stdout)
                    continue
                # Match PlacedSession.select_ordinal: a unicode digit such
                # as '\u00b2' passes str.isdigit() but int() rejects it, and the
                # ValueError would escape the whole command loop.
                if not (parts[1].isascii() and parts[1].isdigit()):
                    print('Refused: trade-row needs a 1-based integer ordinal; '
                          'state unchanged.', file=stdout)
                    continue
                # The detail reads preview state, so a source or state failure
                # must refuse at this boundary like every other command
                # instead of escaping the whole loop (the C181 lesson).
                try:
                    self.print_trade_row(int(parts[1], 10), stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    print('Refused: trade row detail failed: %s; state '
                          'unchanged.' % exc, file=stdout)
                continue
            if folded == 'party' or folded.startswith('party '):
                if folded != 'party':
                    print('Refused: party takes no arguments; state unchanged.',
                          file=stdout)
                    continue
                # The readout touches stored policy state, so a source or state
                # failure must refuse at this boundary like every other command
                # instead of escaping the command loop.
                try:
                    self.print_party(stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                except (OSError, ValueError, KeyError) as exc:
                    print('Refused: party readout failed: %s; state unchanged.'
                          % exc, file=stdout)
                continue
            if folded == 'walk' or folded.startswith('walk '):
                if not getattr(self, 'walk_mode', False):
                    print('Refused: walk is available only with --walk; state unchanged.',
                          file=stdout)
                    continue
                parts = command.split()
                if len(parts) not in (3, 4):
                    print('Refused: use walk <dx> <dy> [count] with count 1..256; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    dx, dy = int(parts[1], 10), int(parts[2], 10)
                    count = 1 if len(parts) == 3 else int(parts[3], 10)
                except ValueError:
                    print('Refused: use walk <dx> <dy> [count] with decimal integers; '
                          'state unchanged.', file=stdout)
                    continue
                if dx not in (-1, 0, 1) or dy not in (-1, 0, 1) or (dx == 0 and dy == 0):
                    print('Refused: walk dx/dy must be -1,0,1 and nonzero; state unchanged.',
                          file=stdout)
                    continue
                if count < 1 or count > 256:
                    print('Refused: walk count must be between 1 and 256; state unchanged.',
                          file=stdout)
                    continue
                try:
                    status = self.walk_run(dx, dy, count)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    print(status, file=stdout)
                continue
            if folded == 'door' or folded.startswith('door '):
                if not getattr(self, 'walk_mode', False):
                    print('Refused: door is available only with --walk; '
                          'state unchanged.', file=stdout)
                    continue
                parts = command.split()
                if len(parts) != 2:
                    print('Refused: use door <door-name>; state unchanged.',
                          file=stdout)
                    continue
                try:
                    status = self.walk_door(parts[1])
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    print(status, file=stdout)
                continue
            if folded == 'exit-point' or folded.startswith('exit-point '):
                if not getattr(self, 'walk_mode', False):
                    print('Refused: exit-point is available only with --walk; '
                          'state unchanged.', file=stdout)
                    continue
                parts = command.split()
                if len(parts) != 4:
                    print('Refused: use exit-point <script-name> <x> <y>; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    x, y = int(parts[2]), int(parts[3])
                    point = self.exit_point(parts[1], x, y)
                except (PlacedSessionRefused, OSError, KeyError, ValueError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                    continue
                domain = point['domain']
                print('Exit point: script=%s resource=%s point=%s local=%s '
                      'status=%s pixel=%s active=%d bbox=%s target=%s entry=%s '
                      'PORT_ONLY strict-interior/fill-key policy; no mouse/'
                      'native hover parity'
                      % (parts[1], domain['resource'], point['point'],
                         point['local'], point['status'],
                         point.get('pixel_index'), domain['active_pixels'],
                         domain['active_bbox'], point['target_level'],
                         point['entry']), file=stdout)
                continue
            if folded == 'exit-select' or folded.startswith('exit-select '):
                if not getattr(self, 'walk_mode', False):
                    print('Refused: exit-select is available only with --walk; '
                          'state unchanged.', file=stdout)
                    continue
                parts = command.split()
                if len(parts) != 4:
                    print('Refused: use exit-select <script-name> <x> <y>; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    self.walk_exit_select(parts[1], int(parts[2]),
                                          int(parts[3]), stdout)
                except (OSError, KeyError, ValueError) as exc:
                    print('Refused: exit-select source/preparation failed: %s; '
                          'state unchanged.' % exc, file=stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if folded == 'exit-go' or folded.startswith('exit-go '):
                if not getattr(self, 'walk_mode', False):
                    print('Refused: exit-go is available only with --walk; '
                          'state unchanged.', file=stdout)
                    continue
                parts = command.split()
                if len(parts) != 2:
                    print('Refused: use exit-go <script-name>; state unchanged.',
                          file=stdout)
                    continue
                try:
                    self.walk_exit_go(parts[1], stdout)
                except PlacedSessionWalkedRefused as exc:
                    print('Refused: %s' % exc, file=stdout)
                except (PlacedSessionRefused, OSError, KeyError, ValueError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if folded == 'go' or folded.startswith('go '):
                if not getattr(self, 'walk_mode', False):
                    print('Refused: go is available only with --walk; state unchanged.',
                          file=stdout)
                    continue
                parts = command.split()
                if len(parts) == 3:
                    try:
                        gx, gy = int(parts[1]), int(parts[2])
                    except ValueError:
                        print('Refused: use go <speaker-id> or go <x> <y>; '
                              'state unchanged.', file=stdout)
                        continue
                    try:
                        self.walk_go_at(gx, gy, stdout)
                    except PlacedSessionRefused as exc:
                        print('Refused: %s; state unchanged.' % exc, file=stdout)
                    continue
                if len(parts) != 2:
                    print('Refused: use go <speaker-id> or go <x> <y>; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    self.walk_go(parts[1], stdout)
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if folded == 'route' or folded.startswith('route '):
                if not getattr(self, 'walk_mode', False):
                    print('Refused: route is available only with --walk; state unchanged.',
                          file=stdout)
                    continue
                parts = command.split()
                if len(parts) == 3:
                    try:
                        gx, gy = int(parts[1]), int(parts[2])
                    except ValueError:
                        print('Refused: use route <speaker-id> or route <x> <y>; '
                              'state unchanged.', file=stdout)
                        continue
                    try:
                        body = self.walk_route_at(gx, gy)
                    except PlacedSessionRefused as exc:
                        print('Refused: %s; state unchanged.' % exc, file=stdout)
                    else:
                        print(body, file=stdout)
                    continue
                if len(parts) != 2:
                    print('Refused: use route <speaker-id> or route <x> <y>; '
                          'state unchanged.', file=stdout)
                    continue
                try:
                    body = self.walk_route(parts[1])
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    print(body, file=stdout)
                continue
            if folded == 'map' or folded.startswith('map '):
                if not getattr(self, 'walk_mode', False):
                    print('Refused: map is available only with --walk; state unchanged.',
                          file=stdout)
                    continue
                if folded != 'map':
                    print('Refused: map takes no arguments; state unchanged.',
                          file=stdout)
                    continue
                try:
                    body = self.walk_map()
                except (PlacedSessionRefused, IndexError, ValueError) as exc:
                    print('Refused: map source failure: %s; state unchanged.' % exc,
                          file=stdout)
                else:
                    print(body, file=stdout)
                continue
            if folded == 'status':
                if not getattr(self, 'walk_mode', False):
                    print('Refused: status walker is available only with --walk; '
                          'state unchanged.', file=stdout)
                    continue
                print(self.walk_status(), file=stdout)
                continue
            if folded == 'source-change':
                if os.environ.get('ZLATO2RE_TEST_SOURCE_ISOLATION') != '1':
                    print('Refused: source-change is not available; state '
                          'unchanged.', file=stdout)
                    continue
                os.environ['ZLATO2RE_TEST_SOURCE_FAULT'] = 'missing'
                print('Source change injected after admission: %s'
                      % json.dumps(getattr(self, 'source_snapshot', None),
                                   sort_keys=True, ensure_ascii=False),
                      file=stdout)
                continue
            if folded == 'inspect':
                self.print_inspect(stdout)
                continue
            if folded == 'dismiss' and getattr(self, 'world_map_mode', False):
                self.world_map_mode = False
                self.world_map_view = None
                print('World map dismissed: local scene and Player retained; '
                      'paid progress unchanged.', file=stdout)
                continue
            if folded == 'dismiss':
                try:
                    self.dismiss()
                except PlacedSessionRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    print('Dismissed; the page is closed.', file=stdout)
                continue
            if folded == 'open':
                try:
                    opened = (self.walk_open() if getattr(self, 'walk_mode', False)
                              else self.open())
                except (DialogueEntryError, UnsupportedDialogueScript,
                        PlacedSessionRefused, OSError, KeyError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                    continue
                if opened is None or self.view is None:
                    kind = (opened or {}).get('kind', 'unknown')
                    print('Closed without a page (%s).' % kind, file=stdout)
                else:
                    self._print_page(stdout)
                continue
            try:
                key = int(command, 10)
            except ValueError:
                print('Refused: unknown command or reply key; state unchanged.',
                      file=stdout)
                continue
            if key <= 0 or key > 0xffffffff:
                print('Refused: reply key is outside the supported unsigned '
                      '32-bit range; state unchanged.', file=stdout)
                continue
            try:
                result = self.choose(key)
            except (DialogueEntryError, UnsupportedDialogueScript,
                    PlacedSessionRefused, OSError, KeyError) as exc:
                print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            self._print_reply_result(result, stdout)


    def walk_save_l33_p333_position(self, target):
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('schema28 save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        entry = self.entry_point or {}
        if (self.level.casefold() != 'l3_3'
                or tuple(self.target) != (173, 152)
                or entry.get('name') != 'L3_3_e_L3_1'
                or entry.get('x') != 157 or entry.get('y') != 38
                or entry.get('direction') != 5
                or entry.get('source_level', '').casefold() != 'l3_1'
                or entry.get('script_name') != 'tg_exit_L3_3.scr'
                or entry.get('target_level', '').casefold() != 'l3_3'):
            raise PlacedSessionRefused(
                'schema28 save requires the exact reached L3_3 P333 boundary')
        if self.hero_owner or self.script_owners or self.quest_requests:
            raise PlacedSessionRefused(
                'schema28 refuses an owner/script/request population')
        x, y = self.walker.x, self.walker.y
        from sef_text import level_inhabitants as _li28
        _rows28 = _li28(self.levels, 'l3_3')
        _t28 = [r for r in _rows28 if tuple(r[1]) == (173, 152)]
        _ok28 = (len(_t28) == 1
                 and (x // 12, y // 9) in self._walk_goal_cells(
                     _rows28, _t28[0]))
        if not _ok28 or self.walker.blocked(x, y):
            raise PlacedSessionRefused(
                'schema28 save requires the exact reached P333 footprint')
        identity = dict(self.identity())
        identity.update({'level': 'l3_3', 'target': [173, 152],
                         'area_key': 'L3_1', 'seed': 12345,
                         'entry_point': dict(entry)})
        origin = {'level': 'l3_1', 'target': [194, 64], 'area_key': 'L3_1',
                  'seed': 12345, 'start': [2208, 576]}
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        continuation = None
        if (getattr(self, 'reentry_context_armed', False)
                and getattr(self, 'reentry_context', None)
                == placed_checkpoint.L33_P333_P344_CONTINUATION['context']):
            continuation = placed_checkpoint.L33_P333_P344_CONTINUATION
        _actual_walker = dict(placed_checkpoint.L33_P333_WALKER)
        _actual_walker.update({'x': x, 'y': y})
        return placed_checkpoint.save_l33_p333_checkpoint(
            target, identity, self.committed, {}, _actual_walker,
            origin, [], blobs, self.session_values(),
            self.owner_evaluation_digest(), items, sdb,
            continuation=continuation)

    def walk_load_l33_p333_position(self, path, payload=None, startup=False):
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if placed_checkpoint.document_profile(payload) != (
                placed_checkpoint.L33_P333_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the closed L3_3 P333 profile')
        stored = placed_checkpoint.read_l33_p333_identity(payload)
        identity = dict(stored['identity'])
        if not (self.level.casefold() == 'l3_3'
                and tuple(self.target) == (173, 152)):
            raise PlacedSessionRefused(
                'schema28 load requires the exact L3_3 P333 context')
        items, sdb = self._owner_paks()
        blobs = self.journey_walk_resource_blobs(identity)
        try:
            committed, owner, script_owners, requests, walker, origin = (
                placed_checkpoint.decode_l33_p333_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.owner_evaluation_digest(), items, sdb))
        except placed_checkpoint.PlacedCheckpointError as exc:
            raise PlacedSessionRefused(
                'schema28 checkpoint refused: %s' % exc) from exc
        continuation = placed_checkpoint.read_l33_p333_continuation(payload)
        if continuation is None:
            self.reentry_context = None
            self.reentry_context_armed = False
        else:
            self.reentry_context = dict(continuation['context'])
            self.reentry_context_armed = True
        from scene_render import Player as _Player, load_scene
        if startup:
            scene = load_scene(self.levels, 'l3_3', self.levels,
                               self.scripts, None)
        else:
            scene = self.walk_scene
        prepared = _Player(scene, walker['x'], walker['y'])
        if prepared.blocked(walker['x'], walker['y']):
            raise PlacedSessionRefused(
                'schema28 walker position is blocked or outside the frame')
        origin_scene = getattr(self, 'walk_origin_scene', None)
        if origin_scene is None:
            origin_scene = load_scene(self.levels, 'l3_1', self.levels,
                                      self.scripts, None)
        self.level = 'l3_3'
        self.target = [173, 152]
        self.area_key = 'L3_1'
        self.entry_point = dict(identity['entry_point'])
        self.walk_mode = True
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_origin_scene = origin_scene
        self.walk_start = [int(value) for value in origin['start']]
        self.hero_owner = None
        self.committed = committed
        self.script_owners = dict(script_owners)
        self.quest_requests = [dict(request) for request in requests]
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': origin['level'], 'target': tuple(origin['target']),
            'area_key': origin['area_key'], 'seed': origin['seed']}
        self._journey_origin_start = tuple(origin['start'])
        return committed


    def _p344_closed_member_sha(self):
        member = placed_checkpoint.P344_CLOSED_MEMBER
        if member not in self.scripts.by_name:
            raise PlacedSessionRefused(
                'schema32 requires the pinned P344 dialogue member')
        return hashlib.sha256(self.scripts.read(member)).hexdigest()

    def walk_save_p344_closed_position(self, target):
        if not getattr(self, 'walk_mode', False):
            raise PlacedSessionRefused('schema32 save requires --walk')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss it first')
        entry = self.entry_point or {}
        if (self.level.casefold() != 'l3_2'
                or tuple(self.target) != (110, 85)
                or entry != placed_checkpoint.P344_CLOSED_ENTRY
                or self.walker.x != 1254 or self.walker.y != 826
                or self.walker.blocked(self.walker.x, self.walker.y)):
            raise PlacedSessionRefused(
                'schema32 save requires the exact completed P344 L3_2 boundary')
        if (self.hero_owner or self.script_owners or self.quest_requests
                or getattr(self, 'reentry_context', None) is not None
                or getattr(self, 'reentry_context_armed', False)):
            raise PlacedSessionRefused(
                'schema32 refuses owner/script/request or pending P344 context')
        committed = dict(self.committed)
        if committed != placed_checkpoint.P344_CLOSED_COMMITTED:
            raise PlacedSessionRefused(
                'schema32 committed state is not the exact completed P344 map')
        return placed_checkpoint.save_p344_closed_checkpoint(
            target, dict(placed_checkpoint.P344_CLOSED_IDENTITY), dict(entry),
            committed, {'x': self.walker.x, 'y': self.walker.y,
                        'step': getattr(self.walker, 'STEP', 12)},
            self._p344_closed_member_sha())

    def walk_load_p344_closed_position(self, path, payload=None, startup=False):
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(path)
        if (placed_checkpoint.document_profile(payload)
                != placed_checkpoint.P344_CLOSED_PROFILE):
            raise PlacedSessionRefused(
                'checkpoint is not the completed P344 L3_2 profile')
        if (self.level.casefold() != 'l3_2'
                or tuple(self.target) != (110, 85)):
            raise PlacedSessionRefused(
                'schema32 load requires the exact completed L3_2 P344 context')
        stored = placed_checkpoint.read_p344_closed_identity(payload)
        committed, identity, entry, walker = (
            placed_checkpoint.decode_p344_closed_checkpoint(
                payload, self._p344_closed_member_sha()))
        from scene_render import Player as _Player, load_scene
        scene = (load_scene(self.levels, 'l3_2', self.levels, self.scripts,
                            None) if startup else self.walk_scene)
        prepared = _Player(scene, walker['x'], walker['y'], native=True)
        if prepared.blocked(walker['x'], walker['y']):
            raise PlacedSessionRefused(
                'schema32 saved player position is blocked or outside frame')
        self.level = 'l3_2'
        self.target = [110, 85]
        self.area_key = 'L3_1'
        self.entry_point = dict(entry)
        self.walk_mode = True
        self.walk_scene = scene
        self.walker = prepared
        self._apply_walker_doors(walker)
        self.walk_start = [walker['x'], walker['y']]
        self.hero_owner = None
        self.committed = committed
        self.script_owners = {}
        self.quest_requests = []
        self.reentry_context = None
        self.reentry_context_armed = False
        self.calculated_quests = None
        self.calculated_diary = None
        self.calculated_diary_rows = ()
        self.checkpoint_path = path
        self.resumed = True
        self.closed_view = None
        self.last_reply = None
        self.published = None
        self.last_clear_header = None
        self.trade_preview = None
        from interaction import DialoguePresentation
        from placed_session import DialogueDelivery
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(self.delivery.generation, False)
        self.invocation_identity = {
            'level': identity['level'], 'target': tuple(identity['target']),
            'area_key': identity['area_key'], 'seed': identity['seed']}
        self._journey_origin_start = (walker['x'], walker['y'])
        return committed

def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Foreground-free PORT_ONLY placed-dialogue line consumer.')
    parser.add_argument('--level', default=None)
    parser.add_argument('--x', type=int, default=None)
    parser.add_argument('--y', type=int, default=None)
    parser.add_argument('--area-key', default=None)
    parser.add_argument('--checkpoint-path', default=None,
                        help='project-local path an explicit save writes')
    parser.add_argument('--sdb-pak', default=None,
                        help='optional project-local sdb.pak for fault injection')
    parser.add_argument('--scripts-pak', default=None,
                        help='optional project-local scripts.pak for fault injection')
    parser.add_argument('--resume-checkpoint', default=None,
                        help='consume this checkpoint before publishing any page')
    parser.add_argument('--trade-snapshot', default=None,
                        help='arm the bounded merchant ledger to bind '
                             'automatically at its closed trade boundary')
    parser.add_argument('--trade-generation-level', type=int, default=None,
                        help='generate the armed snapshot stock at first '
                             'entry with this merchant level (requires '
                             '--trade-snapshot on a .sav without the chunk)')
    parser.add_argument('--trade-generation-seed', type=int, default=None,
                        help='MsvcRand seed for --trade-generation-level')
    parser.add_argument('--trade-generation-merchant',
                        choices=tuple(MERCHANT_REGISTRY), default='gryn',
                        help='merchant identity for generated or '
                             'save-derived .sav snapshots (default gryn)')
    parser.add_argument('--walk', action='store_true',
                        help='opt-in PORT_ONLY walking/proximity mode')
    args = parser.parse_args(argv)
    if args.trade_snapshot and args.resume_checkpoint:
        parser.error('--trade-snapshot cannot be combined with --resume-checkpoint')
    if ((args.trade_generation_level is None)
            != (args.trade_generation_seed is None)):
        parser.error('--trade-generation-level and --trade-generation-seed '
                     'must be given together')
    if ((args.trade_generation_level is not None
            or args.trade_generation_seed is not None)
            and not args.trade_snapshot):
        parser.error('--trade-generation-level/--trade-generation-seed '
                     'require --trade-snapshot')
    if (args.trade_generation_merchant != 'gryn'
            and not args.trade_snapshot):
        parser.error('--trade-generation-merchant requires '
                     '--trade-snapshot')
    explicit_context = any(
        value is not None for value in
        (args.level, args.x, args.y, args.area_key))
    level = DEFAULT_LEVEL if args.level is None else args.level
    x = DEFAULT_TARGET[0] if args.x is None else args.x
    y = DEFAULT_TARGET[1] if args.y is None else args.y
    area_key = 'RL_5' if args.area_key is None else args.area_key
    if args.resume_checkpoint and not explicit_context:
        try:
            payload = placed_checkpoint.read_payload(args.resume_checkpoint)
            profile = placed_checkpoint.document_profile(payload)
            if profile == placed_checkpoint.FAREWELL_PROFILE:
                stored = placed_checkpoint.read_farewell_identity(payload)
            elif profile == placed_checkpoint.FAREWELL_WALK_PROFILE:
                stored = placed_checkpoint.read_farewell_walk_identity(payload)
            elif profile == placed_checkpoint.JOURNEY_WALK_PROFILE:
                stored = placed_checkpoint.read_journey_walk_identity(payload)['identity']
            elif profile in (placed_checkpoint.JOURNEY_INTERIOR_PROFILE,
                             placed_checkpoint.JOURNEY_RETURN_PROFILE):
                stored = placed_checkpoint.read_journey_walk_identity(
                    payload,
                    **placed_checkpoint.journey_trio(profile))['identity']
            elif profile == placed_checkpoint.GUARDIAN_WALK_PROFILE:
                stored = placed_checkpoint.read_guardian_walk_identity(payload)['identity']
            elif profile == placed_checkpoint.RETURNED_JOURNEY_PROFILE:
                stored = placed_checkpoint.read_returned_journey_identity(payload)['identity']
            elif profile == placed_checkpoint.PALACE_CAVE_WALK_PROFILE:
                stored = placed_checkpoint.read_palace_cave_walk_identity(
                    payload)['identity']
            elif profile == placed_checkpoint.POST_AUDIENCE_PROFILE:
                stored = placed_checkpoint.read_post_audience_identity(
                    payload)['identity']
            elif profile == placed_checkpoint.L33_P333_PROFILE:
                stored = placed_checkpoint.read_l33_p333_identity(
                    payload)['identity']
            elif profile == placed_checkpoint.P344_CLOSED_PROFILE:
                stored = placed_checkpoint.read_p344_closed_identity(
                    payload)['identity']
            elif profile == placed_checkpoint.POST_8390_PROFILE:
                stored = placed_checkpoint.read_post_8390_identity(
                    payload)['identity']
            elif profile == placed_checkpoint.POST_7651_PROFILE:
                stored = placed_checkpoint.read_post_7651_identity(
                    payload)['identity']
            elif profile == placed_checkpoint.COMMANDER_CLOSE_PROFILE:
                stored = placed_checkpoint.read_commander_close_identity(
                    payload)['identity']
            elif profile == placed_checkpoint.TRADE_PURCHASE_PROFILE:
                stored = placed_checkpoint.read_trade_purchase_identity(payload)
            elif profile == placed_checkpoint.WALK_TRADE_PURCHASE_PROFILE:
                stored = placed_checkpoint.read_walk_trade_identity(payload)
            elif profile == placed_checkpoint.WALK_TRADE_SPEAKER_PROFILE:
                stored = placed_checkpoint.read_walk_trade_speaker_identity(payload)
            else:
                stored = None
            if stored is not None:
                level = stored['level']
                x, y = stored['target']
                area_key = stored['area_key']
        except (OSError, ValueError, placed_checkpoint.PlacedCheckpointError):
            pass
    if args.resume_checkpoint and not explicit_context and args.walk:
        try:
            payload = placed_checkpoint.read_payload(args.resume_checkpoint)
            profile = placed_checkpoint.document_profile(payload)
            if profile in (placed_checkpoint.FAREWELL_WALK_PROFILE,
                           placed_checkpoint.JOURNEY_WALK_PROFILE,
                           placed_checkpoint.PALACE_CAVE_WALK_PROFILE,
                           placed_checkpoint.POST_AUDIENCE_PROFILE,
                           placed_checkpoint.POST_8390_PROFILE,
                           placed_checkpoint.POST_7651_PROFILE,
                           placed_checkpoint.COMMANDER_CLOSE_PROFILE):
                adopted = None
            elif profile == placed_checkpoint.WALKER_COMPANION_PROFILE:
                adopted = placed_checkpoint.read_walker_companion_position(payload)
            else:
                adopted = placed_checkpoint.read_walker_position(payload)
        except (OSError, ValueError, placed_checkpoint.PlacedCheckpointError):
            adopted = None
        if adopted is not None:
            level = adopted['level']
            x, y = adopted['target']
    try:
        session = PlacedTerminalSession(
            level, (x, y), area_key=area_key,
            sdb_pak=None if args.sdb_pak is None else _ReloadingPak(args.sdb_pak),
            scripts_pak=None if args.scripts_pak is None else _ReloadingPak(args.scripts_pak))
        session.checkpoint_path = args.checkpoint_path
        if args.trade_snapshot:
            snapshot_path = placed_checkpoint.resolve_path(args.trade_snapshot)
            from replay.save_merchant import load_trade_snapshot
            session.arm_trade_snapshot(load_trade_snapshot(
                snapshot_path,
                generation_level=args.trade_generation_level,
                generation_seed=args.trade_generation_seed,
                generation_merchant=args.trade_generation_merchant))
    except (OSError, ValueError, KeyError, DialogueEntryError,
            PlacedSessionRefused, placed_checkpoint.PlacedCheckpointError) as exc:
        print('Placed terminal refused: %s' % exc, file=sys.stderr)
        return 2
    resumed_walk = False
    if args.resume_checkpoint:
        try:
            payload = placed_checkpoint.read_payload(args.resume_checkpoint)
            walker_profile = (placed_checkpoint.document_profile(payload)
                              in (placed_checkpoint.WALKER_OWNER_PROFILE,
                                  placed_checkpoint.WALKER_COMPANION_PROFILE,
                                  placed_checkpoint.FAREWELL_WALK_PROFILE,
                                  placed_checkpoint.JOURNEY_WALK_PROFILE,
                                  placed_checkpoint.JOURNEY_INTERIOR_PROFILE,
                                  placed_checkpoint.JOURNEY_RETURN_PROFILE,
                                  placed_checkpoint.GUARDIAN_WALK_PROFILE,
                                  placed_checkpoint.RETURNED_JOURNEY_PROFILE,
                                  placed_checkpoint.PALACE_CAVE_WALK_PROFILE,
                                  placed_checkpoint.POST_AUDIENCE_PROFILE,
                                  placed_checkpoint.POST_8390_PROFILE,
                                  placed_checkpoint.L33_P333_PROFILE,
                                  placed_checkpoint.P344_CLOSED_PROFILE,
                                  placed_checkpoint.POST_7651_PROFILE,
                                  placed_checkpoint.WALK_TRADE_PURCHASE_PROFILE,
                                  placed_checkpoint.WALK_TRADE_SPEAKER_PROFILE,
                                  placed_checkpoint.COMMANDER_CLOSE_PROFILE))
            if walker_profile:
                if not args.walk:
                    raise PlacedSessionRefused(
                        'the walker-position profile requires --walk')
                profile = placed_checkpoint.document_profile(payload)
                if profile == placed_checkpoint.PALACE_CAVE_WALK_PROFILE:
                    session.walk_load_palace_cave_position(
                        args.resume_checkpoint, startup=True)
                elif profile == placed_checkpoint.POST_AUDIENCE_PROFILE:
                    session.walk_load_post_audience_position(
                        args.resume_checkpoint, startup=True)
                elif profile == placed_checkpoint.L33_P333_PROFILE:
                    session.walk_load_l33_p333_position(
                        args.resume_checkpoint, startup=True)
                elif profile == placed_checkpoint.P344_CLOSED_PROFILE:
                    session.walk_load_p344_closed_position(
                        args.resume_checkpoint, startup=True)
                elif profile == placed_checkpoint.POST_8390_PROFILE:
                    session.walk_load_post_8390_position(
                        args.resume_checkpoint, startup=True)
                elif profile == placed_checkpoint.POST_7651_PROFILE:
                    session.walk_enable()
                    session.walk_load_post_7651_position(
                        args.resume_checkpoint, startup=True)
                elif profile == placed_checkpoint.COMMANDER_CLOSE_PROFILE:
                    session.walk_enable()
                    session.walk_load_commander_close_position(
                        args.resume_checkpoint, startup=True)
                elif profile == placed_checkpoint.WALK_TRADE_PURCHASE_PROFILE:
                    session.walk_adopt_walk_trade_entry(args.resume_checkpoint)
                    session.walk_enable()
                    session.walk_load_walk_trade_position(args.resume_checkpoint)
                elif profile == placed_checkpoint.WALK_TRADE_SPEAKER_PROFILE:
                    session.walk_adopt_walk_trade_entry(args.resume_checkpoint)
                    session.walk_enable()
                    session.walk_load_walk_trade_speaker_position(args.resume_checkpoint)
                else:
                    if profile in (
                            placed_checkpoint.JOURNEY_WALK_PROFILE,
                            placed_checkpoint.JOURNEY_INTERIOR_PROFILE,
                            placed_checkpoint.JOURNEY_RETURN_PROFILE,
                            placed_checkpoint.GUARDIAN_WALK_PROFILE,
                            placed_checkpoint.RETURNED_JOURNEY_PROFILE):
                        session.walk_adopt_journey_entry(args.resume_checkpoint)
                    session.walk_enable()
                    if profile == placed_checkpoint.WALKER_COMPANION_PROFILE:
                        session.walk_load_companion_position(args.resume_checkpoint, startup=True)
                    elif profile == placed_checkpoint.WALK_TRADE_PURCHASE_PROFILE:
                        session.walk_load_walk_trade_position(args.resume_checkpoint)
                    elif profile == placed_checkpoint.WALK_TRADE_SPEAKER_PROFILE:
                        session.walk_load_walk_trade_speaker_position(args.resume_checkpoint)
                    elif profile in (placed_checkpoint.JOURNEY_WALK_PROFILE,
                                     placed_checkpoint.JOURNEY_INTERIOR_PROFILE,
                                     placed_checkpoint.JOURNEY_RETURN_PROFILE):
                        session.walk_load_journey_position(args.resume_checkpoint)
                    elif profile == placed_checkpoint.GUARDIAN_WALK_PROFILE:
                        session.walk_load_guardian_position(args.resume_checkpoint)
                    elif profile == placed_checkpoint.RETURNED_JOURNEY_PROFILE:
                        session.walk_load_returned_journey_position(
                            args.resume_checkpoint)
                    else:
                        session.walk_load_position(args.resume_checkpoint)
                resumed_walk = True
            else:
                session.resume(
                    args.resume_checkpoint,
                    preparation=(session.prepare_walk_geometry if args.walk else None))
        except (OSError, ValueError, PlacedSessionRefused,
                placed_checkpoint.PlacedCheckpointError) as exc:
            # Strict: a refused resume publishes nothing and does not fall back
            # to the fresh startup page.
            print('Placed terminal refused resume: %s' % exc, file=sys.stderr)
            return 2
        if not explicit_context:
            # An omitted-context checkpoint-only launch establishes its fresh
            # invocation from the strict resumed placement, before auto-open.
            # A journey document instead keeps its stored l1_3 Restart origin.
            journey = (args.walk and placed_checkpoint.document_profile(payload)
                       in (placed_checkpoint.JOURNEY_WALK_PROFILE,
                           placed_checkpoint.JOURNEY_INTERIOR_PROFILE,
                           placed_checkpoint.JOURNEY_RETURN_PROFILE,
                           placed_checkpoint.PALACE_CAVE_WALK_PROFILE,
                           placed_checkpoint.POST_7651_PROFILE,
                           placed_checkpoint.COMMANDER_CLOSE_PROFILE))
            if not journey:
                session.adopt_resumed_invocation()
    if args.walk and not resumed_walk:
        try:
            session.walk_enable()
        except (PlacedSessionRefused, DialogueEntryError, OSError, KeyError,
                ValueError) as exc:
            print('Placed terminal refused walk mode: %s' % exc, file=sys.stderr)
            return 2
    return session.run()


if __name__ == '__main__':
    raise SystemExit(main())
