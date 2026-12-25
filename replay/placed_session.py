"""Shared PORT_ONLY placed dialogue session and persistence."""
from __future__ import annotations

import json
import math
from contextlib import contextmanager
import os
import sys

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_REPLAY = os.path.dirname(os.path.abspath(__file__))
if _REPLAY not in sys.path:
    sys.path.insert(0, _REPLAY)

from dialogue_delivery import DialogueDelivery  # noqa: E402
from dialogue_entry import (DialogueEntryError,  # noqa: E402
                            configured_area_hero_skills,
                            configured_area_save_inputs,
                            kotar_initial_world_inputs, level_person_names,
                            placed_person_entry)
from hero_attributes import (ATTRIBUTE_TAGS, HeroAttributesError,  # noqa: E402
                             read_hero_attributes)
from interaction import DialoguePresentation  # noqa: E402
from host_data import pak_data_dir  # noqa: E402
from inventory import (bind_fresh_hero_current_owner,  # noqa: E402
                       initialize_fresh_hero_inventory,
                       apply_person_item_moves, technical_item_references)
from pak_reader import Pak, shared_pak  # noqa: E402
from party import (AllyPolicyState, HeroParty, PartyError, UnsupportedPolicy,
                   admitted_party, apply_policy_command, native_party_result,
                   party_size)
from sef_text import level_inhabitants  # noqa: E402
from travel import (destination_entry_point, exits_from,  # noqa: E402
                    geometry_parent_level, load_exits)
import placed_checkpoint  # noqa: E402
import placed_dialogue  # noqa: E402
from quest_registration import (DiaryRegistrations, QuestCatalog,  # noqa: E402
                                QuestRegistrations)
DEFAULT_LEVEL = 'l93_4'
DEFAULT_TARGET = (103, 122)
# The one nonwalking LoadArea destination whose area is packaged only as a
# single-player SEF (no levels\lvl\l10_1_4.lvl).  The tuple is
# (source level, script, target level, entry) -> exact entry/placement source.
SEF_ONLY_TRAVEL = {
    ('l10_2', 'tg_exit_L10_1_4.scr', 'l10_1_4', 'L10_1_4_e_L10_2'): {
        'entry': ('L10_1_4_e_L10_2', 52, 60, 0),
        'sef': 'levels\\single\\l10_1_4\\l10_1_4.sef',
        'person': 'L10.P551_Debted_Woman',
        'position': (29, 40),
        'scr_dialog': 'l10_1\\l10.p551_debted_woman.d551.age',
        'dialogue_member': ('scripts\\dialogs\\l10_1\\'
                            'l10.p551_debted_woman.d551.age.cs'),
    },
}
POLICY = ('PORT_ONLY calculated placed dialogue; the packaged page, replies, '
          'carried variables and text are real. Native actor admission, '
          'proximity, movement, timing, audio and native RNG are not claimed.')


def dialogue_phrase_texts(sdb_pak=None):
    """The phrase table the placed overlay draws, opening the sdb pak if needed.

    The PORT_ONLY l93_4 bootstrap calls `play` without an `sdb_pak`, so the
    placed-dialogue key raised AttributeError on a None pak until the lazy open
    below was added — found by sending the real `p` key to the real viewer
    window, not by a unit test. Returns the pak that was used (or opened) and the
    keyed text so the caller can keep both.
    """
    from pak_reader import Pak
    from sdb_text import walk_sdb

    if sdb_pak is None:
        sdb_pak = Pak(os.path.join(pak_data_dir(), 'sdb.pak'))
    texts = dict(walk_sdb(sdb_pak.read(r'sdb\dialogs\dialogsphrases.sdb')))
    return sdb_pak, texts

PORT_ONLY_RANDOM_SEED = 12345
"""The seed the placed-corpus measurements use, declared as PORT_ONLY.

The native seed lives in the runtime thread block and is not recoverable from a
save, so the viewer cannot read it. Every corpus pin in this project (352 pages /
857 entry half, 269/338/0/0 reply half, 205 carried writes, ...) was measured with
this value, so the live viewer uses it too and therefore answers what the corpus
answers. It is a port convention, not a native value.
"""


def placed_session_inputs(area_key='RL_5'):
    """`configured_session_inputs` plus the declared PORT_ONLY seed.

    Without a seed every RNG reply refuses in the live viewer (`no random stream
    source`), which the 1637 live run observed on the l93_4 guardian's reply 568.
    """
    from dialogue_entry import configured_session_inputs

    return configured_session_inputs(area_key,
                                     random_seed=PORT_ONLY_RANDOM_SEED)



class PlacedSessionRefused(RuntimeError):
    """A command the live session cannot perform; published state is unchanged."""


class PlacedSessionWalkedRefused(PlacedSessionRefused):
    """A refusal after the command already moved the live walker."""


class PlacedSession:
    """One placed conversation with its committed overrides and publication."""

    def __init__(self, level=DEFAULT_LEVEL, target=DEFAULT_TARGET,
                 area_key='RL_5', pak_dir=None, publish=None,
                 scripts_pak=None, levels_pak=None, sdb_pak=None,
                 items_pak=None, source_snapshot=None):
        data = pak_dir or pak_data_dir()
        self.level = level
        self.target = tuple(target)
        self.levels = levels_pak or shared_pak(os.path.join(data, 'levels.pak'))
        # The paks are injectable so a test can prove the missing-source refusal
        # without touching the configured archives.
        self.scripts = scripts_pak or shared_pak(os.path.join(data, 'scripts.pak'))
        self.sdb = sdb_pak
        self.items = items_pak
        _sdb, self.texts = dialogue_phrase_texts()
        self.text_blobs = {}
        try:
            member = 'sdb\\dialogs\\dialogsphrases.sdb'
            self.text_blobs[member] = _sdb.read(member)
        except Exception:                          # noqa: BLE001
            self.text_blobs = {}
        self._save_dir = None
        if source_snapshot is None:
            from dialogue_entry import configured_source_snapshot
            from dialogue_entry import DialogueEntryError
            try:
                source_snapshot = configured_source_snapshot(
                    area_key, random_seed=PORT_ONLY_RANDOM_SEED)
            except (DialogueEntryError, OSError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'configured source snapshot unavailable: %s' % exc) from exc
        if source_snapshot is not None:
            required = ('identity', 'file_name', 'rows', 'counts', 'session')
            if any(key not in source_snapshot for key in required):
                raise PlacedSessionRefused(
                    'incomplete configured source snapshot')
            import copy
            self.rows = copy.deepcopy(source_snapshot['rows'])
            self.counts = copy.deepcopy(source_snapshot['counts'])
            self.session = copy.deepcopy(source_snapshot['session'])
            self._hero_skills = source_snapshot.get('hero_skills')
            self.source_snapshot = {
                key: copy.deepcopy(source_snapshot[key])
                for key in ('identity', 'derived_identity', 'save_identity',
                            'file_name') if key in source_snapshot}
        else:
            self.rows, self.counts = configured_area_save_inputs(area_key)
            try:
                self._hero_skills = configured_area_hero_skills(area_key)
            except Exception:
                self._hero_skills = None
            self.session = placed_session_inputs(area_key)
            self.source_snapshot = None
        self.area_key = area_key
        self.persons = level_person_names(self.levels)
        # The live companion roster is the level's source-backed admission, not
        # a configured save value: a level with no 'party\' person has no
        # roster authority and a party command there refuses.
        self.party = admitted_party(self.levels, level)
        self.policy_state = AllyPolicyState()
        self.policy_result = None
        # The native-shaped result of the last accepted party command.
        self.party_result = None
        self.seed = PORT_ONLY_RANDOM_SEED
        # The invocation identity is what an explicit restart returns to; it is
        # captured before resume/travel/selection can change the live values.
        self.invocation_identity = {'level': level, 'target': tuple(target),
                                    'area_key': area_key,
                                    'seed': PORT_ONLY_RANDOM_SEED}
        # The calculated Hero owner is created lazily: a page with no item
        # command never opens items.pak/sdb.pak, so a missing optional source
        # cannot change the existing page/refusal behavior.
        self.hero_owner = None
        # Ordered non-Hero item moves this run applied, person -> item -> amount.
        # The native inventories are actor state the port does not model; this
        # ledger is exactly the packaged moves the run executed.
        self.script_owners = {}
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(0, True)
        self.view = None
        self.committed = {}            # carried overrides, accepted transitions only
        self.quest_requests = []       # deferred quest/stage requests, committed once
        self.closed_view = None
        # RE-C668 r2 (3007): (target, reply-or-None) of the conversation
        # most recently CLOSED at its speaker. Set only on a close at the
        # then-current target, cleared when a page opens or is dismissed;
        # a stale last_reply from another speaker never qualifies.
        self._speaker_close = None
        # The person-bound, read-only inventory-RESOURCE preview of the last
        # closed trade request. Derived from packaged sources only; cleared
        # wherever the closed view is cleared so it cannot migrate to another
        # speaker, level or reset.
        self.trade_preview = None
        # A captured one-merchant exchange ledger is deliberately session-only:
        # ordinary checkpoints do not encode the seller side or instance IDs.
        self.trade_market_initial = None
        self.trade_market = None
        self.trade_receipt = None
        # A CLI-armed captured ledger binds automatically at the first closed
        # trade boundary whose scene and merchant identity match it.
        self.trade_snapshot_pending = None
        self.trade_auto_bound = False
        self.trade_auto_bind_refusal = None
        self.last_reply = None
        self.published = None          # (phrase_key, reply_keys) after publication
        self.last_clear_header = None  # the Client-shaped retirement record
        self.entry_point = None          # last packaged WD_LoadArea entry input
        self.checkpoint_path = None
        self.resumed = False
        # A travel-aware journey document may re-place the session at another
        # level, so only a consumer that can represent that opts in.
        self.allow_journey = False
        self.publish = publish or placed_dialogue.present_placed_dialogue

    # -- source / identity -------------------------------------------------
    def present_identity(self):
        person = None
        if self.view is not None:
            person = self.view.get('person_id')
        return {
            'level': self.level,
            'target': list(self.target),
            'area_key': 'RL_5',
            'seed': self.seed,
            'person_id': person,
            'entry_point': self.entry_point,
            'policy': POLICY,
        }

    # -- calculated Hero owner --------------------------------------------
    def party_members_input(self):
        """The live roster as the evaluator's explicit party input."""
        return tuple(self.party.members) if self.party is not None else ()

    def party_readout(self):
        """The player-readable live roster; read-only and evaluator-free."""
        if self.party is None:
            # No roster authority here, so current MEMBERSHIP is unknown. Stored
            # orders are still known state and must not disappear from the
            # readout: they are reported as inactive, with membership declared
            # unavailable rather than assumed empty or assumed current.
            stored = [
                {'person': person,
                 'policy_code': self.policy_state.policy_of(person),
                 'state_flag': self.policy_state.flag_of(person),
                 'active': False}
                for person in sorted(self.policy_state.stored()['policies'])
                if self.policy_state.policy_of(person) is not None]
            return {'authority': 'unavailable', 'level': self.level,
                    'members': None, 'companions': None, 'total': None,
                    'result': self.party_result,
                    'membership': 'unavailable', 'retained': stored}
        members = list(self.party.members)
        policies = [self.policy_state.readback(member) for member in members]
        # Stored orders survive for members who are no longer in the roster (the
        # authored removal keeps the noncurrent order). They are reported here as
        # explicitly NONCURRENT diagnostics: the same stored map, never cleared or
        # migrated, and never presented as an active companion.
        current = set(members)
        retained = [
            {'person': person,
             'policy_code': self.policy_state.policy_of(person),
             'state_flag': self.policy_state.flag_of(person),
             'active': False}
            for person in sorted(self.policy_state.stored()['policies'])
            if person not in current
            and self.policy_state.policy_of(person) is not None]
        return {'authority': 'available', 'level': self.level,
                'members': members, 'companions': len(members),
                'total': 1 + len(members), 'result': self.party_result,
                'policies': policies, 'retained': retained}

    def party_json(self):
        return None if self.party is None else {
            'members': list(self.party.members),
            'size': party_size(self.party.members),
        }

    def _apply_party(self, candidate):
        """The roster after the candidate's authored party commands.

        Commands are applied in authored order to a copy; a result that does
        not match the native 4-minus-size rule, an unknown command, or a
        command on a level without roster authority refuses the whole
        transition before anything live moves.
        """
        commands = tuple(candidate.get('party_commands') or ())
        if not commands:
            return self.party, self.party_result
        if self.party is None:
            raise PlacedSessionRefused(
                'the live party roster is not source-backed at %s' % self.level)
        roster = self.party
        result = None
        for command in commands:
            if not isinstance(command, dict):
                raise PlacedSessionRefused('party command is not an object')
            try:
                roster, changed = roster.apply(command)
            except PartyError as exc:
                raise PlacedSessionRefused(str(exc)) from exc
            result = command.get('result')
            if result is not None:
                expected = native_party_result(roster.members)
                if not isinstance(result, (int, float)) or isinstance(result, bool):
                    raise PlacedSessionRefused('party command result is not a number')
                if float(result) != expected:
                    raise PlacedSessionRefused(
                        'party command result %r does not match the live roster %r'
                        % (result, expected))
                result = float(result)
        return roster, result

    def _owner_init(self):
        if self.hero_owner is not None:
            return self.hero_owner
        if self.sdb is None:
            self.sdb = shared_pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        if self.items is None:
            self.items = shared_pak(os.path.join(pak_data_dir(), 'items.pak'))
        return bind_fresh_hero_current_owner(
            initialize_fresh_hero_inventory(
                self.scripts, self.sdb, self.items,
                world_level=0, rng_seed=self.seed))

    def _apply_policy(self, candidate):
        """The ally-policy state after the candidate's authored orders.

        Commands are applied to a copy through the existing native-backed
        model; an absent roster, a nonmember name or an unknown policy refuses
        the whole transition before any live handle moves.
        """
        commands = tuple(candidate.get('ally_policy_commands') or ())
        if not commands:
            return self.policy_state, self.policy_result
        if self.party is None:
            raise PlacedSessionRefused(
                'the live party roster is not source-backed at %s' % self.level)
        state = self.policy_state
        result = self.policy_result
        members = self.party.members
        for command in commands:
            if not isinstance(command, dict):
                raise PlacedSessionRefused('ally policy command is not an object')
            try:
                state, result = apply_policy_command(
                    members, state, command.get('policy'),
                    person=command.get('person'))
            except UnsupportedPolicy as exc:
                raise PlacedSessionRefused(str(exc)) from exc
        return state, result

    @staticmethod
    def _packaged_text_table(sdb_pak, member, shape):
        """One packaged keyed text table, decoded once.

        Mirrors `packaged_item_name`/`packaged_item_description`: a key with
        more than one record, or a record that shapes to blank, is absent from
        the returned map, so a duplicate never resolves by file order.
        """
        from sdb_text import walk_sdb_auto
        records, _key = walk_sdb_auto(sdb_pak.read(member))
        seen, duplicated = {}, set()
        for key, text in records:
            shaped = shape(text)
            if key in seen:
                duplicated.add(key)
            seen[key] = shaped
        return {key: value for key, value in seen.items()
                if key not in duplicated and value}

    def _after_trade_preview_published(self):
        """Subclass hook fired after a trade preview is installed."""
        return None

    def _trade_preview(self, candidate):
        """The read-only inventory resource bound to THIS page's placed person.

        The chain is exact: the evaluated page's own `person_id` and its SEF
        `inventory_reference` decide the packaged `.inv` member, and rows are
        labelled through the existing technical-name and item-text sources.
        A page with no person-bound reference refuses; nothing is inferred from
        a nearest or first inventory, and no row is called stock, a price or a
        quantity.
        """
        person = candidate.get('person_id')
        reference = candidate.get('inventory_reference')
        if not person:
            raise PlacedSessionRefused(
                'the trade request has no placed person identity')
        if not reference:
            raise PlacedSessionRefused(
                'placed person %s carries no SEF inventory reference; '
                'no resource preview is published' % person)
        from ui_panel import load_sef_inventory_rows
        try:
            member, items = load_sef_inventory_rows(self.scripts, reference)
        except KeyError:
            raise PlacedSessionRefused(
                'placed person %s inventory resource %r is not packaged'
                % (person, reference)) from None
        _items_pak, sdb = self._owner_paks()
        from inventory import technical_item_references
        references = technical_item_references(
            sdb.read(r'sdb\items\tech_names.sdb'))
        # The per-UID helpers decode the whole table on EVERY call, which costs
        # ~30 s for a 417-row resource. Decode each table once and reproduce the
        # same contract: exactly one non-blank record, otherwise None.
        names = self._packaged_text_table(
            sdb, r'sdb\items\lit_names.sdb', str.strip)
        descriptions = self._packaged_text_table(
            sdb, r'sdb\items\descriptions.sdb', lambda text: text.rstrip('\r\n'))
        rows = []
        for item in items:
            identifier = item.get('id')
            numbers = list(item.get('nums') or ())
            item_reference = references.get(identifier)
            name = (names.get(item_reference)
                    if item_reference is not None else None)
            description = (descriptions.get(item_reference)
                           if item_reference is not None else None)
            rows.append({'id': identifier,
                         'item_reference': item_reference,
                         'packaged_name': name,
                         'packaged_description': description,
                         'raw_numbers': numbers})
        return {
            'person_id': person,
            'display_name': candidate.get('display_name'),
            'position': list(candidate.get('position') or ()),
            'inventory_reference': reference,
            'resource_member': member,
            'rows': rows,
            'policy': ('PORT_ONLY read-only inventory RESOURCE of this exact '
                       'placed person. Not merchant identity, owned or current '
                       'stock, price or quantity; numeric tuples are raw.'),
        }

    def _owners_after_item_commands(self, candidate):
        """Calculate the private Hero owner and script-owner ledger; no install.

        A packaged reply may move items between the Hero and a named script
        person in one result. Every command is validated before any state is
        built, and the pair is returned only after the whole set is supported;
        the caller installs both edges together.
        """
        commands = (candidate or {}).get('item_commands') or ()
        if not commands:
            return self.hero_owner, dict(self.script_owners)
        # Deferred quest/stage requests are committed by the same close
        # transition after this preparation, so they can share an authored
        # reward move. Audio is unclaimed (policy) and dropped on
        # publication, so voiced grants publish with the sound dropped.
        # The remaining families change live consumers outside
        # that transaction and stay refused.
        unsupported = ('trade_panel_requested', 'party_commands',
                       'tribe_relations', 'person_parameters_set')
        if any((candidate or {}).get(key) for key in unsupported):
            raise PlacedSessionRefused(
                'mixed item and unsupported effect families; no partial publication')
        # A resumed post-8390 document already carries the Commander reward.
        # Replaying reply 7646 is a supported continuation, not a second grant.
        # Bind the exact authored reward command emitted on page 8390 so an
        # unrelated additive Hero item effect is never suppressed.
        post_reward = (
            getattr(self, 'resumed', False)
            and (self.last_reply in placed_checkpoint.POST_8390_BRANCHES
                 or self.last_reply in placed_checkpoint.POST_8390_TERMINAL)
            and candidate.get('phrase_key') == 8390
            and candidate.get('dialogue_member') == (
                'scripts\\dialogs\\l10_1\\'
                'l10.p540_turbernian_commander.d540.age.cs')
            and len(commands) == 1)
        reward_command = commands[0] if post_reward else None
        if reward_command is not None and not (
                isinstance(reward_command, dict)
                and reward_command.get('command_id') == 83886084
                and reward_command.get('person') == 'Hero'
                and reward_command.get('reference') == 'SWR_1_02_1'
                and reward_command.get('amount') == 1.0
                and reward_command.get('direction') == 'in'
                and not reward_command.get('source')):
            post_reward = False
        hero_counts = {}
        if post_reward and self.hero_owner is not None:
            for item in self.hero_owner.current_owner.items:
                hero_counts[item.item_reference] = (
                    hero_counts.get(item.item_reference, 0) + item.amount)
        owner = self.hero_owner
        hero_commands = []
        ledger = {person: dict(rows) for person, rows in self.script_owners.items()}
        try:
            names = self._technical_items()
            _items, sdb = self._owner_paks()
            technical_by_name = technical_item_references(
                sdb.read(r'sdb\items\tech_names.sdb'))
        except (OSError, KeyError, ValueError) as exc:
            raise PlacedSessionRefused(
                'item owner preparation refused: %s' % exc) from exc
        for command in commands:
            if not isinstance(command, dict):
                raise PlacedSessionRefused(
                    'unsupported item effect shape; no partial publication')
            person = command.get('person')
            reference = command.get('reference')
            direction = command.get('direction', 'in')
            amount = command.get('amount')
            if not isinstance(person, str) or not person:
                raise PlacedSessionRefused(
                    'item effect has no supported person name; no partial publication')
            if not isinstance(reference, str) or not reference:
                raise PlacedSessionRefused(
                    'item effect has no supported item name; no partial publication')
            if direction not in ('in', 'out'):
                raise PlacedSessionRefused(
                    'item effect direction is unsupported; no partial publication')
            if (not isinstance(amount, (int, float)) or isinstance(amount, bool)
                    or not math.isfinite(amount) or amount < 0):
                raise PlacedSessionRefused(
                    'item effect amount is unsupported; no partial publication')
            canonical = names.get(reference.upper())
            if canonical is None:
                raise PlacedSessionRefused(
                    'item effect reference %r is not packaged; no partial publication'
                    % reference)
            if (post_reward and person == 'Hero' and direction == 'in'
                    and not command.get('source')
                    and hero_counts.get(technical_by_name.get(canonical), 0)
                    >= amount):
                continue
            if person == 'Hero':
                source = command.get('source')
                if source and source != 'Hero':
                    source_rows = ledger.get(source, {})
                    available = source_rows.get(canonical, 0)
                    if available < amount:
                        raise PlacedSessionRefused(
                            'authored item source %r has insufficient %s; no partial publication'
                            % (source, canonical))
                    remaining = available - amount
                    if remaining > 0:
                        source_rows[canonical] = remaining
                    else:
                        source_rows.pop(canonical, None)
                        if not source_rows:
                            ledger.pop(source, None)
                hero_commands.append(dict(command, reference=canonical))
                continue
            source = command.get('source')
            rows = ledger.setdefault(person, {})
            moved = rows.get(canonical, 0) + (
                amount if direction == 'in' else -amount)
            if moved > 0:
                rows[canonical] = moved
            else:
                rows.pop(canonical, None)
            if source and source != person:
                source_rows = ledger.get(source, {})
                available = source_rows.get(canonical, 0)
                if available < amount:
                    raise PlacedSessionRefused(
                        'authored item source %r has insufficient %s; no partial publication'
                        % (source, canonical))
                remaining = available - amount
                if remaining > 0:
                    source_rows[canonical] = remaining
                else:
                    source_rows.pop(canonical, None)
                    if not source_rows:
                        ledger.pop(source, None)
            if not rows:
                ledger.pop(person, None)
        if hero_commands:
            try:
                owner = apply_person_item_moves(
                    self._owner_init(), hero_commands, self.sdb, self.items)
            except (OSError, KeyError, ValueError) as exc:
                # Keep the native/source refusal name, but make it a named
                # terminal refusal and leave the live owner exactly where it was.
                raise PlacedSessionRefused(
                    'item owner preparation refused: %s' % exc) from exc
        return owner, ledger

    def _technical_items(self):
        """The packaged technical item names, upper-case key -> canonical."""
        items, sdb = self._owner_paks()
        references = technical_item_references(
            sdb.read(r'sdb\items\tech_names.sdb'))
        return {name.upper(): name for name in references}

    def _owner_json(self):
        owner = self.hero_owner
        if owner is None:
            return None
        names = {}
        try:
            if self.sdb is not None:
                names = {reference: name for name, reference in
                         technical_item_references(
                             self.sdb.read(r'sdb\items\tech_names.sdb')).items()}
        except Exception:                          # noqa: BLE001
            names = {}
        return {
            'person_name': owner.person_name,
            'provenance': ('calculated fresh Hero owner from '
                           r'scripts\inventory\hero_items.inv; '
                           'PORT_ONLY seed=%d' % self.seed),
            'world_level': owner.current_owner.world_level,
            'rng_state_after_fill': owner.current_owner.rng_state_after_fill,
            'items': [
                {'kind_u32': item.kind,
                 'item_reference': item.item_reference,
                 'technical_name': names.get(item.item_reference),
                 'amount': item.amount,
                 'raw_flags': item.raw_flags,
                 'stack_limit': item.stack_limit}
                for item in owner.current_owner.items
            ],
        }

    def _live_item_counts(self):
        """Derive supported Hero queries from the live owner, not save counts."""
        if self.hero_owner is None:
            return self.counts
        items, sdb = self._owner_paks()
        try:
            references = technical_item_references(
                sdb.read(r'sdb\items\tech_names.sdb'))
        except (KeyError, OSError, ValueError) as exc:
            raise PlacedSessionRefused(
                'live Hero item-count source refused: %s' % exc) from exc
        names = {reference: name for name, reference in references.items()}
        counts = {}
        for item in self.hero_owner.current_owner.items:
            name = names.get(item.item_reference)
            if name is None:
                raise PlacedSessionRefused(
                    'live Hero item reference %d has no technical name'
                    % item.item_reference)
            counts[name.upper()] = counts.get(name.upper(), 0) + item.amount
        return counts

    # -- evaluation (private) ---------------------------------------------
    def _evaluate(self, overrides):
        """Evaluate a page privately; nothing published or committed here."""
        live = dict(overrides or {})
        if (not live and not self.resumed and self.view is None
                and self.closed_view is None and self.last_reply is None
                and self.level.casefold() == 'l1_3'
                and self.target == (284, 68)):
            # A fresh l1_3 opening starts from the packaged declarations, not
            # from the configured save's later Kotar values. Native FUN_140017E0
            # registers these kind0 ints before the first dialogue evaluation;
            # with the saved values the port opened the death monologue
            # (10443/13617) instead of the native morning page (16546/13649).
            live.update(kotar_initial_world_inputs(self.scripts))
        session = self.session
        if (not live and not self.resumed and self.view is None
                and self.closed_view is None and self.last_reply is None
                and self.level.casefold() == 'l1_3'
                and self.target == (207, 44)):
            # Native slot0 observation 945/946 and packaged graph 939 bind
            # the first equipment-request opening. The fresh Hero's sheet is
            # the packaged hero.scr Default block, never the configured save
            # sheet; read_hero_attributes fails closed before publication.
            live.update({'LastPhrase': 0, 'LastAnswer': 0,
                         'L1_Svetlograd_n1_GetWeapon': 0})
            try:
                fresh = read_hero_attributes(self.scripts)
            except HeroAttributesError as exc:
                raise PlacedSessionRefused(
                    'fresh Hero packaged attributes refused: %s' % exc) from exc
            if any(not isinstance(fresh.get(tag), int)
                   or isinstance(fresh[tag], bool) for tag in ATTRIBUTE_TAGS):
                raise PlacedSessionRefused(
                    'fresh Hero packaged attribute sheet is incomplete')
            session = dict(self.session)
            session['hero_sheet_parameters'] = {
                tag.upper(): float(fresh[tag]) for tag in ATTRIBUTE_TAGS}
        if self.party is not None and 'HeroHasParty' not in live:
            # The native reads the roster count; the configured save value is
            # only the initial positive control, not the live authority.
            live['HeroHasParty'] = float(party_size(self.party.members))
        parameters = {'REPUTATION': float(
            {name: value for name, value, _flags in self.rows}['slava'])}
        if self._hero_skills is not None:
            parameters['REPUTATION_SKILLS'] = self._hero_skills
        return placed_dialogue.open_placed_dialogue(
            self.levels, self.scripts, self.texts, self.level, self.target,
            self.rows,
            person_parameters=parameters,
            item_counts=self._live_item_counts(),
            state_overrides=live or None,
            party_members=self.party_members_input(),
            **session)

    # -- publication (transactional) --------------------------------------
    def _publish(self, candidate):
        """Publish a candidate; on failure nothing published changes."""
        if candidate is None or candidate.get('kind') != 'placed_dialogue':
            return None
        # A finished conversation's delivery is retired; a NEW page starts a new
        # active generation. The candidate is built LOCALLY: a publication that
        # then fails must not have touched the live delivery at all.
        live_delivery = self.delivery
        if not live_delivery.active:
            live_delivery = DialogueDelivery(live_delivery.generation, True)
        # Publish into a CANDIDATE presentation/delivery so a failure cannot
        # leave the live ones half-updated.
        candidate_presentation = DialoguePresentation(self.presentation.cached_id,
                                                      self.presentation.content)
        try:
            next_delivery, _result = self.publish(
                candidate_presentation, live_delivery, candidate)
        except Exception as exc:                   # noqa: BLE001
            # The publication edge is a boundary: whatever it raises becomes a
            # named refusal, and the live presentation/delivery never moved.
            raise PlacedSessionRefused('publication failed: %s' % exc)
        # Only after the publication succeeded do the live handles move.
        self.presentation = candidate_presentation
        self.delivery = next_delivery
        self.published = (candidate.get('phrase_key'),
                          tuple(candidate.get('reply_keys') or ()))
        return candidate

    def p551_resource_blobs(self):
        """The finite packaged members the l10_1_4 request page depends on.

        The l10_1_4 area is packaged as a single-player SEF (it has no
        `levels\\lvl\\*.lvl` member), so the generic level-level blob cannot be
        used here; binding the exact SEF is the equivalent source identity.
        """
        entry_key = None
        candidate = self._evaluate(dict(self.committed))
        if candidate is not None:
            entry_key = candidate.get('dialogue_member')
        if not entry_key:
            from dialogue_entry import placed_person_entry
            entry = placed_person_entry(self.levels, self.scripts, self.level,
                                        position=self.target)
            entry_key = entry['dialogue_member']
        sef_member = 'levels\\single\\%s\\%s.sef' % (self.level, self.level)
        if sef_member not in self.levels.by_name:
            raise PlacedSessionRefused(
                'the exact %s level source is not packaged' % self.level)
        blobs = {sef_member: self.levels.read(sef_member),
                 entry_key: self.scripts.read(entry_key)}
        blobs.update(self.save_blobs(self.area_key))
        blobs.update(self.text_blobs)
        return blobs

    # -- checkpoint identity ----------------------------------------------
    def resource_blobs(self):
        """The finite packaged members a placed page actually depends on."""
        entry_key = None
        candidate = self._evaluate(dict(self.committed))
        if candidate is not None:
            entry_key = candidate.get('dialogue_member')
        if not entry_key:
            # Without a page the member is still derivable from the level record.
            from dialogue_entry import placed_person_entry
            entry = placed_person_entry(self.levels, self.scripts, self.level,
                                        position=self.target)
            entry_key = entry['dialogue_member']
        name = self.level + '.lvl'
        level_member = 'levels\\lvl\\%s' % name
        if level_member not in self.levels.by_name:
            # Sub-area without its own .lvl member (e.g. l4_2_2 inside
            # l4_2): bind the parent level blob as the consumed source.
            parent_member = ('levels\\lvl\\%s.lvl'
                             % geometry_parent_level(self.level, self.levels))
            if parent_member in self.levels.by_name:
                level_member = parent_member
        blobs = {
            level_member: self.levels.read(level_member),
            entry_key: self.scripts.read(entry_key),
        }
        if self.party is not None:
            # The admission that produced the live roster is a consumed source:
            # a checkpoint made against a different level SEF must not resume.
            for prefix in ('levels\\single\\', 'levels\\multiplayer\\'):
                member = prefix + self.level + '\\' + self.level + '.sef'
                if member in self.levels.by_name:
                    blobs[member] = self.levels.read(member)
                    break
        # The configured SAVE feeds the evaluation rows (REPUTATION and the item
        # counts), so a checkpoint made against a different save must not resume.
        blobs.update(self.save_blobs(self.area_key))
        # The authored TEXT is part of what the page means: a different
        # phrase table must not resume into different words.
        blobs.update(self.text_blobs)
        return blobs

    def evaluation_digest(self):
        """A finite digest of the packaged grant census the evaluation reads.

        `item_grants` comes from `scripts.pak`; hashing the whole package would
        be neither finite nor necessary, so the sorted grant tuples are digested
        instead — a different census changes this value.
        """
        import hashlib

        grants = sorted(tuple(str(part) for part in grant)
                        for grant in (self.session.get('item_grants') or ()))
        payload = json.dumps(grants, ensure_ascii=False).encode('utf-8')
        return hashlib.sha256(payload).hexdigest()

    def companion_evaluation_digest(self):
        """Bind every consumed evaluator input, not only the admitted roster.

        The guardian digest bound the item-grant census and the admitted party;
        the companion evaluator also consumes the configured Hero sheet and the
        level-person table, so those are bound here too (the same inputs the
        owner profile already binds).
        """
        import hashlib

        grants = sorted(tuple(str(part) for part in grant)
                        for grant in (self.session.get('item_grants') or ()))
        source = admitted_party(self.levels, self.level)
        admitted = [] if source is None else sorted(source.members)
        hero = self.session.get('hero_sheet_parameters') or {}
        hero_items = sorted((str(name), float(value))
                            for name, value in hero.items())
        level_persons = self.session.get('level_persons') or {}
        levels = sorted((str(level), sorted(str(person) for person in persons))
                        for level, persons in level_persons.items())
        payload = json.dumps({'item_grants': grants, 'admitted_party': admitted,
                              'hero_sheet_parameters': hero_items,
                              'level_persons': levels},
                             ensure_ascii=False, sort_keys=True).encode('utf-8')
        return hashlib.sha256(payload).hexdigest()

    def owner_evaluation_digest(self):
        """Bind the full consumed session inputs for the owner profile.

        The guardian digest is deliberately unchanged; this profile additionally
        binds the configured Hero sheet and level-person table that feed the
        evaluator, not only the packaged item-grant census.
        """
        import hashlib

        grants = sorted(tuple(str(part) for part in grant)
                        for grant in (self.session.get('item_grants') or ()))
        hero = self.session.get('hero_sheet_parameters') or {}
        hero_items = sorted((str(name), float(value))
                            for name, value in hero.items())
        level_persons = self.session.get('level_persons') or {}
        levels = sorted((str(level), sorted(str(person) for person in persons))
                        for level, persons in level_persons.items())
        payload = json.dumps({'item_grants': grants,
                              'hero_sheet_parameters': hero_items,
                              'level_persons': levels},
                             ensure_ascii=False, sort_keys=True).encode('utf-8')
        return hashlib.sha256(payload).hexdigest()

    def save_blobs(self, area_key):
        """The configured save this session evaluates against."""
        from automation.host_paths import resolve_host_path
        from save_browser import configured_save_slots

        import hashlib
        slots = (configured_save_slots() if self._save_dir is None
                 else configured_save_slots(self._save_dir))
        matches = [slot for slot in slots if slot.saved_area_key == area_key]
        if len(matches) != 1:
            raise PlacedSessionRefused(
                'expected one configured %s save, found %d'
                % (area_key, len(matches)))
        directory = self._save_dir or (
            resolve_host_path('authoritative_zlato2', must_exist=True) / 'Saves')
        name = matches[0].file_name
        payload = (directory / name).read_bytes()
        if self.source_snapshot and area_key == self.area_key and (
                name != self.source_snapshot['file_name']
                or hashlib.sha256(payload).hexdigest() != self.source_snapshot['identity']):
            raise PlacedSessionRefused('configured save changed since session creation')
        return {'Saves\\' + name: payload}

    @contextmanager
    def _checkpoint_source(self, payload):
        """Switch all evaluator inputs together; roll back a refused load."""
        from automation.host_paths import resolve_host_path
        from dialogue_entry import configured_source_snapshot

        resources = placed_checkpoint.checkpoint_resources(payload)
        name = self.source_snapshot['file_name']
        member = 'Saves\\' + name
        if member not in resources or resources[member] == self.source_snapshot['identity']:
            yield resources
            return
        # Resolve the area in a trusted directory, never a document-supplied path.
        directory = (resolve_host_path('project_root') / 'runtime' / 'disposable'
                     / 'base' / 'game' / 'Saves') if self._save_dir is None else None
        try:
            snapshot = configured_source_snapshot(
                self.area_key, random_seed=self.seed, save_dir=directory)
        except (DialogueEntryError, OSError, ValueError) as exc:
            raise PlacedSessionRefused('checkpoint save unavailable: %s' % exc) from exc
        if snapshot['file_name'] != name or snapshot['identity'] != resources[member]:
            raise placed_checkpoint.PlacedCheckpointError(
                'checkpoint resource identity does not match the configured sources')
        previous = self._save_dir, self.source_snapshot, self.rows, self.counts, self.session
        self._save_dir = directory
        self.rows = snapshot.pop('rows')
        self.counts = snapshot.pop('counts')
        self.session = snapshot.pop('session')
        self.source_snapshot = snapshot
        accepted = False
        try:
            yield resources
            accepted = True
        finally:
            if not accepted:
                (self._save_dir, self.source_snapshot, self.rows,
                 self.counts, self.session) = previous

    def identity(self):
        return {'level': self.level, 'target': list(self.target),
                'area_key': self.area_key, 'seed': self.seed}

    def session_values(self):
        """The session numbers that change what the page says."""
        return {
            'day_night': self.session.get('day_night'),
            'days_from_beginning': self.session.get('days_from_beginning'),
            'dialog_enabled': dict(self.session.get('dialog_enabled') or {}),
            'seed': self.seed,
        }

    COMPANION_PROFILE = {'level': 'l2_2_1', 'target': (110, 63), 'area_key': 'RL_5'}
    ORDERED_JOURNEY_POINT = {'level': 'l2_1', 'target': (233, 155),
                             'area_key': 'RL_5'}
    GUARDIAN_PROFILE = {'level': 'l93_4', 'target': (103, 122), 'area_key': 'RL_5'}
    PALACE_CAVE_PROFILE = {'level': 'l21_2', 'target': (325, 322),
                           'area_key': 'RL_5'}
    OWNER_PROFILE = {'level': 'l10_1', 'target': (210, 125), 'area_key': 'RL_5'}
    P551_PROFILE = {'level': 'l10_1_4', 'target': (29, 40), 'area_key': 'RL_5'}
    SCALAR_RETURN_PROFILE = {'level': 'l2_1', 'target': (233, 155),
                             'area_key': 'RL_5'}

    def _owner_paks(self):
        if self.sdb is None:
            self.sdb = shared_pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        if self.items is None:
            self.items = shared_pak(os.path.join(pak_data_dir(), 'items.pak'))
        return self.items, self.sdb

    def journey_resource_blobs(self, identity):
        """The finite packaged members that place and describe one journey end."""
        level = identity['level']
        target = tuple(identity['target'])
        entry = identity['entry_point']
        record = placed_person_entry(self.levels, self.scripts, level,
                                     position=target)
        level_member = 'levels\\lvl\\%s.lvl' % level
        # The exit script is packaged once per level variant (single/multiplayer);
        # the port does not model that mode, so every exact copy is bound.
        script = entry['script_name'].casefold()
        source = entry['source_level'].casefold()
        members = sorted(name for name in self.levels.by_name
                         if name.casefold().endswith('\\scripts\\' + script)
                         and ('\\' + source + '\\') in name.casefold())
        if not members or len(members) > 4:
            raise PlacedSessionRefused(
                'entry script %s is not finitely packaged for %s'
                % (entry['script_name'], entry['source_level']))
        blobs = {level_member: self.levels.read(level_member),
                 record['dialogue_member']: self.scripts.read(record['dialogue_member'])}
        for member in members:
            blobs[member] = self.levels.read(member)
        blobs.update(self.save_blobs(self.area_key))
        blobs.update(self.text_blobs)
        return blobs

    def debt_repaid_resource_blobs(self, identity):
        """Sources for a closed repaid P552 visit and its carried P551 grant."""
        blobs = self.journey_owner_resource_blobs(identity)
        sef = 'levels\\single\\l10_1_4\\l10_1_4.sef'
        if sef not in self.levels.by_name:
            raise PlacedSessionRefused('the P551 source SEF is not packaged')
        blobs[sef] = self.levels.read(sef)
        from dialogue_entry import placed_person_entry
        record = placed_person_entry(
            self.levels, self.scripts, 'l10_1_4', position=(29, 40))
        if record.get('person_id') != 'L10.P551_Debted_Woman':
            raise PlacedSessionRefused('the P551 placement does not match the source')
        blobs[record['dialogue_member']] = self.scripts.read(
            record['dialogue_member'])
        return blobs

    def joint_return_resource_blobs(self, identity):
        """The finite sources for the joint companion scalar/order return."""
        blobs = self.journey_resource_blobs(identity)
        level = identity['level']
        for prefix in ('levels\\single\\', 'levels\\multiplayer\\'):
            member = prefix + level + '\\' + level + '.sef'
            if member in self.levels.by_name:
                blobs[member] = self.levels.read(member)
                break
        return blobs

    def journey_owner_resource_blobs(self, identity):
        items, sdb = self._owner_paks()
        blobs = self.journey_resource_blobs(identity)
        blobs[r'scripts\inventory\hero_items.inv'] = self.scripts.read(
            r'scripts\inventory\hero_items.inv')
        blobs[r'sdb\items\tech_names.sdb'] = sdb.read(r'sdb\items\tech_names.sdb')
        return blobs

    def reconstructed_journey_identity(self, stored):
        """Named refusal for any packaged-route divergence."""
        try:
            return self._reconstructed_journey_identity(stored)
        except PlacedSessionRefused:
            raise
        except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
            raise PlacedSessionRefused(
                'checkpoint journey context refused: %s' % exc) from exc

    def reconstructed_cave_return_identity(self, stored):
        """Rebuild the exact l10_5->l10_1 Commander return."""
        entry = stored['entry_point']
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

    def reconstructed_l21_2_identity(self, stored):
        """Rebuild the exact l10_5->l21_2 cave edge."""
        entry = stored['entry_point']
        if (stored['level'].casefold() != 'l21_2'
                or list(stored['target']) != [95, 338]
                or entry.get('name') != 'L21_2_e_L10_5'
                or entry.get('x') != 95 or entry.get('y') != 338
                or entry.get('direction') != 0
                or entry.get('source_level', '').casefold() != 'l10_5'
                or entry.get('script_name') != 'tg_exit_L21_2.scr'
                or entry.get('target_level', '').casefold() != 'l21_2'):
            raise PlacedSessionRefused(
                'checkpoint is not the authored L21_2_e_L10_5 visit')
        edges = [edge for edge in exits_from('l10_5', load_exits(self.levels)[0])
                 if edge.target_level.casefold() == 'l21_2']
        if len(edges) != 1:
            raise PlacedSessionRefused(
                'the packaged l10_5 -> l21_2 route is not a single edge')
        edge = edges[0]
        resolved = destination_entry_point(self.levels, edge)
        if (edge.script_name != 'tg_exit_L21_2.scr'
                or edge.entry != 'L21_2_e_L10_5'
                or resolved is None or resolved.name != 'L21_2_e_L10_5'
                or resolved.x != 95 or resolved.y != 338
                or resolved.direction != 0):
            raise PlacedSessionRefused(
                'the packaged l21_2 entry does not match the checkpoint')
        return {'level': 'l21_2', 'target': [95, 338],
                'area_key': self.area_key, 'seed': self.seed,
                'entry_point': {
                    'name': resolved.name, 'x': resolved.x, 'y': resolved.y,
                    'direction': resolved.direction,
                    'source_level': edge.source_level,
                    'script_name': edge.script_name,
                    'target_level': edge.target_level}}

    def reconstructed_l10_5_identity(self, stored):
        """Rebuild the exact l10_1->l10_5 edge without a person at the entry."""
        entry = stored['entry_point']
        if (stored['level'].casefold() != 'l10_5'
                or list(stored['target']) != [90, 126]
                or entry.get('name') != 'L10_5_e_L10_1'
                or entry.get('x') != 90 or entry.get('y') != 126
                or entry.get('direction') != 0
                or entry.get('source_level', '').casefold() != 'l10_1'
                or entry.get('script_name') != 'tg_exit_L10_5.scr'
                or entry.get('target_level', '').casefold() != 'l10_5'):
            raise PlacedSessionRefused(
                'checkpoint is not the authored L10_5_e_L10_1 visit')
        edges = [edge for edge in exits_from('l10_1', load_exits(self.levels)[0])
                 if edge.target_level.casefold() == 'l10_5']
        if len(edges) != 1:
            raise PlacedSessionRefused(
                'the packaged l10_1 -> l10_5 route is not a single edge')
        edge = edges[0]
        resolved = destination_entry_point(self.levels, edge)
        if (edge.script_name != 'tg_exit_L10_5.scr'
                or edge.entry != 'L10_5_e_L10_1'
                or resolved is None or resolved.name != 'L10_5_e_L10_1'
                or resolved.x != 90 or resolved.y != 126
                or resolved.direction != 0):
            raise PlacedSessionRefused(
                'the packaged l10_5 entry does not match the checkpoint')
        return {'level': 'l10_5', 'target': [90, 126],
                'area_key': self.area_key, 'seed': self.seed,
                'entry_point': {
                    'name': resolved.name, 'x': resolved.x, 'y': resolved.y,
                    'direction': resolved.direction,
                    'source_level': edge.source_level,
                    'script_name': edge.script_name,
                    'target_level': edge.target_level}}

    def _reconstructed_journey_identity(self, stored):
        """Rebuild the bounded route from packaged resources, never from strings."""
        level = stored['level']
        target = tuple(stored['target'])
        entry = stored['entry_point']
        if entry['target_level'].casefold() != level.casefold():
            raise PlacedSessionRefused(
                'checkpoint entry targets %s, not its stored level %s'
                % (entry['target_level'], level))
        source = entry['source_level']
        exits = [edge for edge in exits_from(source, load_exits(self.levels)[0])
                 if edge.target_level.casefold() == level.casefold()]
        if len(exits) != 1:
            raise PlacedSessionRefused(
                'the packaged route %s -> %s is not a single supported edge'
                % (source, level))
        edge = exits[0]
        if (edge.source_level.casefold() != source.casefold()
                or edge.script_name.casefold() != entry['script_name'].casefold()
                or edge.entry.casefold() != entry['name'].casefold()):
            raise PlacedSessionRefused(
                'checkpoint travel entry does not match the packaged edge')
        resolved = destination_entry_point(self.levels, edge)
        if resolved is None:
            raise PlacedSessionRefused(
                'packaged entry %s is unavailable' % edge.entry)
        rebuilt = {'name': resolved.name, 'x': resolved.x, 'y': resolved.y,
                   'direction': resolved.direction,
                   'source_level': edge.source_level,
                   'script_name': edge.script_name,
                   'target_level': edge.target_level}
        if rebuilt != entry:
            raise PlacedSessionRefused(
                'checkpoint travel entry does not match the packaged entry')
        placed_person_entry(self.levels, self.scripts, level, position=target)
        return {'level': level, 'target': list(target), 'area_key': self.area_key,
                'seed': self.seed, 'entry_point': rebuilt}

    @staticmethod
    def _companion_state_supported(members, committed):
        """The two authored closed states of the bounded companion route.

        The WHOLE committed block is compared, so an extra override cannot ride
        along beside the one the authored route writes.
        """
        block = dict(committed)
        if members == ():
            return block == {'L23_zevfira_povtor': 4.0}
        # The authored reunion writes HeroHasParty=2.0 together with the repeat
        # flag; the ordered-but-not-yet-removed states commit nothing at all.
        return block in ({}, {'L23_zevfira_povtor': 10.0},
                         {'HeroHasParty': 2.0, 'L23_zevfira_povtor': 10.0},
                         # A rejoin that starts from a RESUMED removal keeps the
                         # file's repeat flag and adds the page's HeroHasParty.
                         {'L23_zevfira_povtor': 4.0, 'HeroHasParty': 2.0})

    def _require_ordered_point(self, identity, point, label):
        """A reader accepts an ordered document only at that form's measured point."""
        if (identity['level'], tuple(identity['target']), identity['area_key']) != \
                (point['level'], point['target'], point['area_key']):
            raise PlacedSessionRefused(
                'the %s ordered checkpoint is bound to %s at %s in %s, not %s at %s in %s'
                % (label, point['level'], list(point['target']), point['area_key'],
                   identity['level'], list(identity['target']), identity['area_key']))

    def _joint_return_state(self):
        """The exact returned companion scalar+order population."""
        if self.entry_point is None:
            return False
        point = placed_checkpoint.JOINT_RETURN_POINT
        if (self.level != point['level'] or tuple(self.target) != tuple(point['target'])
                or self.area_key != point['area_key'] or self.seed != point['seed']):
            return False
        if self.entry_point != placed_checkpoint.JOINT_RETURN_ENTRY:
            return False
        if dict(self.committed) != placed_checkpoint.JOINT_RETURN_COMMITTED:
            return False
        if self.hero_owner is not None or self.party is None:
            return False
        if tuple(self.party.members) != placed_checkpoint.JOINT_RETURN_PARTY:
            return False
        admitted = admitted_party(self.levels, self.level)
        if admitted is None or tuple(admitted.members) != tuple(self.party.members):
            return False
        if self.party_result is not None:
            return False
        stored = self.policy_state.stored()
        if stored.get('flags') != {'L2_1.P143_Zemfira': 1}:
            return False
        if stored.get('policies') not in (
                {'L2_1.P143_Zemfira': 0}, {'L2_1.P143_Zemfira': 1}):
            return False
        if self.script_owners or self.quest_requests:
            return False
        return True

    def _scalar_return_state(self):
        """The exact scalar-only returned P55 state; no fallback or fake owner."""
        if self.entry_point is None:
            return False
        if (self.level != placed_checkpoint.SCALAR_RETURN_POINT['level']
                or tuple(self.target) != tuple(
                    placed_checkpoint.SCALAR_RETURN_POINT['target'])
                or self.area_key != placed_checkpoint.SCALAR_RETURN_POINT['area_key']
                or self.seed != placed_checkpoint.SCALAR_RETURN_POINT['seed']):
            return False
        if self.entry_point != placed_checkpoint.SCALAR_RETURN_ENTRY:
            return False
        if dict(self.committed) != placed_checkpoint.SCALAR_RETURN_COMMITTED:
            return False
        if self.hero_owner is not None or self.party is not None:
            return False
        if self.party_result is not None or self.policy_result is not None:
            return False
        if self.policy_state.has_orders():
            return False
        if self.script_owners or self.quest_requests:
            return False
        return True

    def _checkpoint_profile(self, require_owner=False):
        """Select one explicit profile; a mismatch refuses rather than guessing."""
        market = self.trade_market
        if (market is not None and market.revision >= 1
                and self.trade_receipt is not None):
            from replay.trade_snapshot import MERCHANT_REGISTRY
            merchant_level = next(
                (entry['level'] for entry in MERCHANT_REGISTRY.values()
                 if entry['person_id'] == market.merchant_person_id
                 and tuple(entry['position'])
                 == tuple(market.merchant_position)), None)
            p300_context = (
                self.level.casefold() == 'l4_1'
                and tuple(self.target) == (98, 141)
                and self.area_key == 'L3_1'
                and market.merchant_person_id
                == 'L4_1.P300_Marvian_Trader')
            if (getattr(self, 'walk_mode', False)
                    and merchant_level is not None
                    and self.level.casefold() == merchant_level
                    and self.area_key == 'RL_5'
                    and tuple(self.target)
                    != tuple(market.merchant_position)):
                # RE-C668 (3005): a walking session that bought from a
                # registry merchant in this level, then closed a
                # conversation with another packaged speaker here,
                # checkpoints the speaker context separately from the
                # market owner (schema 35). The writer validates the
                # speaker against packaged placements.
                if require_owner and (self.hero_owner is None
                                      or not self.hero_owner.current_owner.items):
                    raise PlacedSessionRefused(
                        'no earned calculated Hero owner is available to save')
                return 'walk_trade_speaker_purchase'
            if (self.level.casefold() != merchant_level
                    or tuple(self.target) != tuple(market.merchant_position)
                    or (self.area_key != 'RL_5' and not p300_context)):
                raise PlacedSessionRefused(
                    'the trade-purchase checkpoint supports only registry '
                    'merchants at their market position in their level '
                    'in RL_5, not %s at %s in %s'
                    % (self.level, list(self.target), self.area_key))
            if require_owner and (self.hero_owner is None
                                  or not self.hero_owner.current_owner.items):
                raise PlacedSessionRefused(
                    'no earned calculated Hero owner is available to save')
            if getattr(self, 'walk_mode', False):
                return 'walk_trade_purchase'
            return 'trade_purchase'
        if (self.level.casefold() == 'l3_3'
                and tuple(self.target) == (173, 152)
                and str(self.area_key).casefold() == 'l3_1'
                and self.entry_point is not None
                and self.entry_point.get('name') == 'L3_3_e_L3_1'):
            return 'l33_p333'
        if (self.level.casefold() == 'l3_2'
                and tuple(self.target) == (110, 85)
                and self.entry_point is not None
                and self.entry_point.get('name') == 'L3_2_e_L3_1'
                and dict(self.committed) == {
                    'podstrekatel_povtor': 4.0,
                    'shantazhist_povtor': 3.0, 'result': 0.0}
                and getattr(self, 'reentry_context', None) is None):
            return 'p344_closed'
        if (self.level == 'l1_3' and tuple(self.target) == (284, 68)
                and self.area_key == 'RL_5'):
            if self.entry_point is not None:
                raise PlacedSessionRefused(
                    'the farewell checkpoint supports only the direct l1_3 target')
            if require_owner and self.hero_owner is None:
                raise PlacedSessionRefused(
                    'no earned calculated Hero owner is available to save')
            return 'farewell'
        if self.entry_point is not None:
            if self._joint_return_state():
                return 'joint_return'
            if self._scalar_return_state():
                return 'scalar_return'
            if self.policy_state.has_orders():
                # The bound population: authored orders carried across the
                # packaged travel with an ABSENT owner. The roster is either
                # UNKNOWN (None) or KNOWN, never guessed from truthiness.
                if self.hero_owner is not None \
                        and self.hero_owner.current_owner.items:
                    raise PlacedSessionRefused(
                        'the ordered journey records owner absence and cannot '
                        'represent a calculated Hero owner')
                point = (self.level, tuple(self.target), self.area_key)
                population = placed_checkpoint.ordered_population(self.party)
                if self.committed:
                    raise PlacedSessionRefused(
                        'the ordered checkpoint records the closed empty committed '
                        'population and cannot represent %r'
                        % (sorted(self.committed),))
                if point == (self.COMPANION_PROFILE['level'],
                             self.COMPANION_PROFILE['target'],
                             self.COMPANION_PROFILE['area_key']):
                    # The returned form is defined at the admitted roster point.
                    if population is None:
                        raise PlacedSessionRefused(
                            'the ordered return stands at the admitted roster '
                            'point and cannot record an unknown roster')
                    if not population:
                        raise PlacedSessionRefused(
                            'the ordered return records the admitted roster and '
                            'cannot represent a known-empty roster')
                    authority = admitted_party(self.levels,
                                               self.COMPANION_PROFILE['level'])
                    admitted = () if authority is None else tuple(authority.members)
                    if population != admitted:
                        raise PlacedSessionRefused(
                            'the returned journey roster is not the admitted roster')
                    return 'ordered_return'
                if point == (self.ORDERED_JOURNEY_POINT['level'],
                             self.ORDERED_JOURNEY_POINT['target'],
                             self.ORDERED_JOURNEY_POINT['area_key']):
                    # The journey form records an UNKNOWN roster; a KNOWN one,
                    # empty or not, would be silently rewritten as unknown.
                    if population is not None:
                        raise PlacedSessionRefused(
                            'the ordered journey records an unknown roster and '
                            'cannot represent the known roster %r'
                            % (list(population),))
                    return 'ordered_journey'
                raise PlacedSessionRefused(
                    'the ordered checkpoint supports only %s at %s or %s at %s '
                    'in %s, not %s at %s'
                    % (self.ORDERED_JOURNEY_POINT['level'],
                       list(self.ORDERED_JOURNEY_POINT['target']),
                       self.COMPANION_PROFILE['level'],
                       list(self.COMPANION_PROFILE['target']),
                       self.COMPANION_PROFILE['area_key'], self.level,
                       list(self.target)))
            if require_owner and (self.hero_owner is None
                                  or not self.hero_owner.current_owner.items):
                raise PlacedSessionRefused(
                    'no earned calculated Hero owner is available to save')
            if (self.level == 'l1_1' and tuple(self.target) == (38, 51)
                    and self.entry_point.get('name') == 'L1_1_e_L1_2'
                    and self.committed.get('CryindgGuard_povtor') == 3.0):
                return 'guardian_walk'
            palace_entry = placed_checkpoint.PALACE_CAVE_ENTRY
            if (self.level.casefold() == 'l21_2'
                    and tuple(self.target) == (325, 322)
                    and self.entry_point.get('name') == palace_entry['name']
                    and self.entry_point.get('x') == palace_entry['x']
                    and self.entry_point.get('y') == palace_entry['y']
                    and self.entry_point.get('direction')
                    == palace_entry['direction']
                    and self.entry_point.get('source_level', '').casefold()
                    == palace_entry['source_level']
                    and self.entry_point.get('script_name')
                    == palace_entry['script_name']
                    and self.entry_point.get('target_level', '').casefold()
                    == palace_entry['target_level'].casefold()):
                if require_owner and (self.hero_owner is None
                                      or not self.hero_owner.current_owner.items):
                    raise PlacedSessionRefused(
                        'no earned calculated Hero owner is available to save')
                if (set(self.committed)
                        == set(placed_checkpoint.POST_AUDIENCE_COMMITTED)
                        and self.committed.get('L11_Turbern_King_povtor')
                        == 2.0):
                    return 'post_audience'
                return 'palace_cave'
            if (set(self.committed)
                    == set(placed_checkpoint.POST_7651_COMMITTED)
                    and (self.last_reply in placed_checkpoint.POST_8390_BRANCHES
                         or self.last_reply in placed_checkpoint.POST_8390_TERMINAL)
                    and self.hero_owner is not None
                    and sorted((item.item_reference, item.amount)
                               for item in self.hero_owner.current_owner.items)
                    == sorted(placed_checkpoint.POST_8390_OWNER_ROWS)):
                return 'post_8390'
            if (set(self.committed)
                    == set(placed_checkpoint.POST_7651_COMMITTED)
                    and self.committed.get('L11_Turbern_King_povtor') == 2.0
                    and self.committed.get('L12_Colonel_povtor') == 1.0):
                if require_owner and (self.hero_owner is None
                                      or not self.hero_owner.current_owner.items):
                    raise PlacedSessionRefused(
                        'no earned calculated Hero owner is available to save')
                return 'post_7651'
            close_entry = placed_checkpoint.COMMANDER_CLOSE_ENTRY
            if (self.level.casefold() == 'l10_1'
                    and tuple(self.target) in ((210, 125), (14, 142))
                    and self.entry_point.get('name') == close_entry['name']
                    and self.entry_point.get('x') == close_entry['x']
                    and self.entry_point.get('y') == close_entry['y']
                    and self.entry_point.get('direction')
                    == close_entry['direction']
                    and self.entry_point.get('source_level', '').casefold()
                    == close_entry['source_level']
                    and self.entry_point.get('script_name')
                    == close_entry['script_name']
                    and self.entry_point.get('target_level', '').casefold()
                    == close_entry['target_level'].casefold()
                    and set(self.committed)
                    == set(placed_checkpoint.COMMANDER_COMMITTED)
                    and self.committed.get('L12_Colonel_povtor') == 1.0):
                if require_owner and (self.hero_owner is None
                                      or not self.hero_owner.current_owner.items):
                    raise PlacedSessionRefused(
                        'no earned calculated Hero owner is available to save')
                rows = sorted((item.item_reference, item.amount)
                              for item in self.hero_owner.current_owner.items)
                if (self.last_reply in placed_checkpoint.POST_8390_BRANCHES
                        and rows == sorted(
                            placed_checkpoint.POST_8390_OWNER_ROWS)):
                    return 'post_8390'
                if require_owner and (self.hero_owner is None
                                      or not self.hero_owner.current_owner.items):
                    raise PlacedSessionRefused(
                        'no earned calculated Hero owner is available to save')
                return 'commander_close'
            entry = self.entry_point or {}
            debt_entry = placed_checkpoint.DEBT_REPAID_ENTRY
            rows = {(item.item_reference, item.amount)
                    for item in self.hero_owner.current_owner.items} \
                if self.hero_owner is not None else set()
            ledger = self.script_owners.get('L10.P543_Anarchists_Agent') or {}
            if (not getattr(self, 'walk_mode', False)
                    and getattr(self, 'allow_journey', False)
                    and self.level == 'l10_2'
                    and tuple(self.target) == (247, 129)
                    and (entry.get('name') == debt_entry['name']
                         and entry.get('x') == debt_entry['x']
                         and entry.get('y') == debt_entry['y']
                         and entry.get('direction') == debt_entry['direction']
                         and entry.get('source_level', '').casefold()
                         == debt_entry['source_level']
                         and entry.get('script_name') == debt_entry['script_name']
                         and entry.get('target_level', '').casefold()
                         == debt_entry['target_level'].casefold())
                    and rows == set(placed_checkpoint.DEBT_REPAID_OWNER_ROWS)
                    and set(ledger) == {'MON_1_0_1'}
                    and int(ledger.get('MON_1_0_1', 0)) == 5
                    and dict(self.committed)
                    == placed_checkpoint.DEBT_REPAID_COMMITTED
                    and list(self.quest_requests)
                    == list(placed_checkpoint.P551_REQUESTS)):
                return 'debt_repaid'
            if (self.level == 'l10_2'
                    and self.entry_point.get('name') == 'L10_2_e_L10_1'
                    and self.hero_owner is not None):
                rows = {(item.item_reference, item.amount)
                        for item in self.hero_owner.current_owner.items}
                ledger = self.script_owners.get('L10.P543_Anarchists_Agent') or {}
                if (rows == {(812, 995), (532, 1)}
                        and set(ledger) == {'MON_1_0_1'}
                        and int(ledger['MON_1_0_1']) == 5):
                    # The nonwalking terminal uses the schema5 journey writer;
                    # only the spatial paid profile owns the schema18 walker doc.
                    return ('paid_l10' if getattr(self, 'walk_mode', False)
                            else 'journey')
                return 'journey'
            return 'journey'
        if (self.level == self.COMPANION_PROFILE['level']
                and tuple(self.target) == self.COMPANION_PROFILE['target']
                and self.area_key == self.COMPANION_PROFILE['area_key']):
            if require_owner and self.hero_owner is not None \
                    and self.hero_owner.current_owner.items:
                raise PlacedSessionRefused(
                    'the companion checkpoint cannot represent a calculated Hero owner')
            if self.party is None:
                raise PlacedSessionRefused(
                    'the companion checkpoint needs a source-backed party roster')
            return 'companion'
        if (self.level == self.GUARDIAN_PROFILE['level']
                and tuple(self.target) == self.GUARDIAN_PROFILE['target']
                and self.area_key == self.GUARDIAN_PROFILE['area_key']):
            if require_owner and self.hero_owner is not None                     and self.hero_owner.current_owner.items:
                raise PlacedSessionRefused(
                    'the guardian checkpoint cannot represent a calculated Hero owner')
            return 'guardian'
        if (self.level == self.OWNER_PROFILE['level']
                and tuple(self.target) == self.OWNER_PROFILE['target']
                and self.area_key == self.OWNER_PROFILE['area_key']):
            if require_owner and (self.hero_owner is None
                                  or not self.hero_owner.current_owner.items):
                raise PlacedSessionRefused(
                    'no earned calculated Hero owner is available to save')
            return 'owner'
        if (self.level == self.P551_PROFILE['level']
                and tuple(self.target) == self.P551_PROFILE['target']
                and self.area_key == self.P551_PROFILE['area_key']):
            if self.hero_owner is not None:
                raise PlacedSessionRefused(
                    'the P551 request checkpoint cannot represent a calculated '
                    'Hero owner')
            if self.party is not None and tuple(self.party.members):
                raise PlacedSessionRefused(
                    'the P551 request checkpoint cannot represent a party roster')
            if self.party_result is not None:
                raise PlacedSessionRefused(
                    'the P551 request checkpoint cannot represent a party result')
            if self.policy_state.has_orders():
                raise PlacedSessionRefused(
                    'the P551 request checkpoint cannot represent stored ally orders')
            if self.policy_result is not None:
                raise PlacedSessionRefused(
                    'the P551 request checkpoint cannot represent an ally policy result')
            return 'p551'
        raise PlacedSessionRefused(
            'the progress checkpoint supports only %s at %s and %s at %s in %s, not %s at %s in %s'
            % (self.GUARDIAN_PROFILE['level'],
               list(self.GUARDIAN_PROFILE['target']),
               self.OWNER_PROFILE['level'], list(self.OWNER_PROFILE['target']),
               self.OWNER_PROFILE['area_key'], self.level,
               list(self.target), self.area_key))

    def journey_walk_origin(self):
        """The invocation fresh-start origin a destination Restart returns to."""
        identity = self.invocation_identity
        return {'level': identity['level'],
                'target': list(identity['target']),
                'area_key': identity['area_key'],
                'seed': identity['seed'],
                'start': list(self.walk_start)}

    def journey_walk_resource_blobs(self, identity):
        """Origin farewell sources plus exact destination scene/entry/priest."""
        from dialogue_entry import placed_person_entry
        from placed_checkpoint import JOURNEY_WALK_CONTINUATION

        blobs = dict(self.farewell_walk_resource_blobs())
        level = identity['level'].casefold()
        level_key = 'levels\\lvl\\%s.lvl' % level
        if level_key not in self.levels.by_name:
            # RE-C669 (3009): sub-area interiors bind the parent level
            # geometry (same binding scene_render.load_scene uses).
            from travel import geometry_parent_level
            parent_key = ('levels\\lvl\\%s.lvl'
                          % geometry_parent_level(level, self.levels))
            if parent_key not in self.levels.by_name:
                raise PlacedSessionRefused(
                    'the destination scene %s is not packaged' % level_key)
            level_key = parent_key
        blobs[level_key] = self.levels.read(level_key)
        for prefix in ('levels\\single\\', 'levels\\multiplayer\\'):
            member = prefix + level + '\\' + level + '.sef'
            if member in self.levels.by_name:
                blobs[member] = self.levels.read(member)
                break
        record = placed_person_entry(
            self.levels, self.scripts,
            JOURNEY_WALK_CONTINUATION['level'],
            position=tuple(JOURNEY_WALK_CONTINUATION['target']))
        blobs[record['dialogue_member']] = self.scripts.read(
            record['dialogue_member'])
        script = identity['entry_point']['script_name'].casefold()
        source = identity['entry_point']['source_level'].casefold()
        members = sorted(name for name in self.levels.by_name
                         if name.casefold().endswith('\\scripts\\' + script)
                         and ('\\' + source + '\\') in name.casefold())
        if not members or len(members) > 4:
            raise PlacedSessionRefused(
                'entry script %s is not finitely packaged for %s'
                % (identity['entry_point']['script_name'],
                   identity['entry_point']['source_level']))
        for member in members:
            blobs[member] = self.levels.read(member)
        return blobs

    def cave_return_paid_resource_blobs(self):
        """Exact P543 payer and Commander reader members for a paid return."""
        from dialogue_entry import placed_person_entry

        blobs = {}
        bindings = (('l10_2', (158, 283), 'L10.P543_Anarchists_Agent'),
                    ('l10_1', (210, 125), 'L10.P540_Turbernian_Commander'))
        for level, position, person_id in bindings:
            record = placed_person_entry(
                self.levels, self.scripts, level, position=position)
            if record.get('person_id') != person_id:
                raise PlacedSessionRefused(
                    'paid return source %s does not resolve to %s'
                    % (level, person_id))
            member = record['dialogue_member']
            blobs[member] = self.scripts.read(member)
        return blobs

    def farewell_walk_resource_blobs(self):
        """The farewell sources plus the l1_3 scene admission for spatial saves."""
        blobs = self.farewell_resource_blobs()
        for prefix in ('levels\\single\\', 'levels\\multiplayer\\'):
            member = prefix + 'l1_3\\l1_3.sef'
            if member in self.levels.by_name:
                blobs[member] = self.levels.read(member)
                break
        return blobs

    def farewell_resource_blobs(self):
        """The exact placed dialogue and owner sources for the l1_3 farewell."""
        from dialogue_entry import placed_person_entry

        items, sdb = self._owner_paks()
        record = placed_person_entry(self.levels, self.scripts, 'l1_3',
                                     position=(284, 68))
        blobs = {
            'levels\\lvl\\l1_3.lvl': self.levels.read('levels\\lvl\\l1_3.lvl'),
            record['dialogue_member']: self.scripts.read(record['dialogue_member']),
        }
        blobs.update(self.save_blobs(self.area_key))
        blobs.update(self.text_blobs)
        blobs[r'scripts\inventory\hero_items.inv'] = self.scripts.read(
            r'scripts\inventory\hero_items.inv')
        blobs[r'sdb\items\tech_names.sdb'] = sdb.read(r'sdb\items\tech_names.sdb')
        return blobs

    def owner_resource_blobs(self, readonly=False):
        """Base sources needed to decode this calculated Hero owner."""
        items, sdb = (self._owner_paks_readonly() if readonly
                      else self._owner_paks())
        blobs = self.resource_blobs()
        blobs[r'scripts\inventory\hero_items.inv'] = self.scripts.read(
            r'scripts\inventory\hero_items.inv')
        blobs[r'sdb\items\tech_names.sdb'] = sdb.read(
            r'sdb\items\tech_names.sdb')
        return blobs

    def _companion_orders(self):
        """The stored orders as bounded rows; refuses a partial stored pair."""
        stored = self.policy_state.stored()
        rows = []
        people = sorted(set(stored['policies']) | set(stored['flags']))
        for person in people:
            code = stored['policies'].get(person)
            if code is None and stored['flags'].get(person) is None:
                continue
            flag = stored['flags'].get(person)
            if flag is not None and (not isinstance(flag, int)
                                     or isinstance(flag, bool)):
                raise PlacedSessionRefused(
                    'the stored order of %s carries a non-integer flag' % person)
            if code is not None and (not isinstance(code, int)
                                     or isinstance(code, bool)):
                raise PlacedSessionRefused(
                    'the stored order of %s carries a non-integer policy code' % person)
            # Absent stays absent: None is not the same as an explicit zero.
            # A FLAG-ONLY entry keeps its policy absent instead of coercing None.
            rows.append({'person': person,
                         'policy_code': (None if code is None else int(code)),
                         'state_flag': (None if flag is None else int(flag))})
        return rows

    def _owner_paks_readonly(self):
        """Open the owner paks without replacing the session's live receivers."""
        items = self.items
        if items is None:
            items = shared_pak(os.path.join(pak_data_dir(), 'items.pak'))
        sdb = self.sdb
        if sdb is None:
            sdb = shared_pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        return items, sdb

    def checkpoint_info(self, path=None):
        """Validate and return the CURRENT saved owner document; install nothing.

        The strict decoder is the same one `resume` uses, but its returned owner
        is discarded here: no live owner/committed/path/resumed state moves.
        """
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot inspect a checkpoint while a page is open; dismiss or '
                'answer it first')
        selected = self.checkpoint_path if path is None else path
        if selected is None:
            raise PlacedSessionRefused(
                'there is no current checkpoint path; save one explicitly first')
        context = self._checkpoint_profile(require_owner=False)
        if context == 'p551':
            path = placed_checkpoint.resolve_path(selected)
            payload = placed_checkpoint.read_payload(path)
            profile = placed_checkpoint.document_profile(payload)
            if profile != placed_checkpoint.P551_REQUEST_PROFILE:
                raise placed_checkpoint.PlacedCheckpointError(
                    'checkpoint profile %r is not supported' % profile)
            document, committed, requests = (
                placed_checkpoint.decode_p551_request_checkpoint_info(
                    payload, self.identity(), self.p551_resource_blobs(),
                    self.session_values(), self.evaluation_digest()))
            return {'path': str(path), 'payload': payload,
                    'document': document, 'committed': committed,
                    'requests': requests, 'profile': 'p551'}
        if context == 'companion':
            if not getattr(self, 'walk_mode', False):
                raise PlacedSessionRefused(
                    'the walker companion profile requires --walk for inspection')
            path = placed_checkpoint.resolve_path(selected)
            payload = placed_checkpoint.read_payload(path)
            profile = placed_checkpoint.document_profile(payload)
            if profile != placed_checkpoint.WALKER_COMPANION_PROFILE:
                raise placed_checkpoint.PlacedCheckpointError(
                    'checkpoint profile %r is not supported' % profile)
            admitted = admitted_party(self.levels, self.level)
            admitted_members = () if admitted is None else admitted.members
            committed, members, result, orders, walker = (
                placed_checkpoint.decode_walker_companion_checkpoint(
                    payload, self.identity(), admitted_members,
                    self.resource_blobs(), self.session_values(),
                    self.companion_evaluation_digest()))
            if not self._companion_state_supported(members, committed):
                raise PlacedSessionRefused(
                    'saved companion state is not a supported closed state')
            if walker['level'] != self.level or tuple(walker['target']) != tuple(self.target):
                raise PlacedSessionRefused(
                    'saved walker target does not match this session')
            if tuple(walker['start']) != tuple(self.walk_start):
                raise PlacedSessionRefused(
                    'saved walker origin does not match this session')
            from scene_render import Player
            prepared = Player(
                self.walk_scene,
                *placed_checkpoint.canonical_walker_xy(walker),
                native=True)
            if prepared.blocked(prepared.x, prepared.y):
                raise PlacedSessionRefused(
                    'saved walker position is blocked or outside the frame')
            if not placed_checkpoint.walker_on_lattice(
                    prepared.x, prepared.y, self.walk_start, 'cell'):
                raise PlacedSessionRefused(
                    'saved walker position is off the 12px lattice')
            return {'path': str(path), 'payload': payload,
                    'document': placed_checkpoint._json_loads(payload),
                    'committed': committed, 'members': members,
                    'party_result': result, 'orders': orders, 'walker': walker,
                    'profile': 'walker_companion'}
        if context != 'owner':
            raise PlacedSessionRefused(
                'checkpoint-info supports only the original %s at %s commander '
                'owner context, not %s'
                % (self.OWNER_PROFILE['level'],
                   list(self.OWNER_PROFILE['target']), context))
        path = placed_checkpoint.resolve_path(selected)
        payload = placed_checkpoint.read_payload(path)
        profile = placed_checkpoint.document_profile(payload)
        items, sdb = self._owner_paks_readonly()
        if profile == placed_checkpoint.WALKER_OWNER_PROFILE:
            if not getattr(self, 'walk_mode', False):
                raise PlacedSessionRefused(
                    'the walker-position profile requires --walk for inspection')
            committed, _owner, walker = (
                placed_checkpoint.decode_walker_owner_checkpoint(
                    payload, self.identity(),
                    self.owner_resource_blobs(readonly=True),
                    self.session_values(),
                    evaluation_digest=self.owner_evaluation_digest(),
                    items_pak=items, sdb_pak=sdb))
            if walker['level'] != self.level or tuple(walker['target']) != tuple(self.target):
                raise PlacedSessionRefused(
                    'saved walker target does not match this session')
            if tuple(walker['start']) != tuple(self.walk_start):
                raise PlacedSessionRefused(
                    'saved walker origin does not match this session')
            from scene_render import Player
            prepared = Player(
                self.walk_scene,
                *placed_checkpoint.canonical_walker_xy(walker),
                native=True)
            if prepared.blocked(prepared.x, prepared.y):
                raise PlacedSessionRefused(
                    'saved walker position is blocked or outside the frame')
            if not placed_checkpoint.walker_on_lattice(
                    prepared.x, prepared.y, self.walk_start, 'cell'):
                raise PlacedSessionRefused(
                    'saved walker position is off the 12px lattice')
            document = placed_checkpoint._json_loads(payload)
            return {'path': str(path), 'payload': payload, 'document': document,
                    'committed': committed, 'walker': walker,
                    'profile': 'walker_owner'}
        if profile != placed_checkpoint.OWNER_PROFILE:
            raise placed_checkpoint.PlacedCheckpointError(
                'checkpoint profile %r is not supported' % profile)
        document, committed, _owner = placed_checkpoint.decode_owner_checkpoint_info(
            payload, self.identity(), self.owner_resource_blobs(readonly=True),
            self.session_values(),
            evaluation_digest=self.owner_evaluation_digest(),
            items_pak=items, sdb_pak=sdb)
        return {'path': str(path), 'payload': payload, 'document': document,
                'committed': committed}

    def save(self, path=None):
        """Explicit save at a CLOSED boundary; refuses on an active page."""
        if self.trade_market is not None and (
                self.trade_market.revision == 0 or self.trade_receipt is None):
            raise PlacedSessionRefused(
                'the captured trade ledger is session-only and cannot be saved')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot save while a page is open; dismiss or answer it first')
        profile = self._checkpoint_profile(require_owner=True)
        if profile == 'walk_trade_purchase':
            raise PlacedSessionRefused(
                'the walk trade-purchase checkpoint is written only through '
                'the walking save, which also carries the walker position')
        if self.quest_requests and profile not in ('p551', 'farewell', 'debt_repaid',
                                                   'trade_purchase'):
            raise PlacedSessionRefused(
                'the progress checkpoint does not represent committed quest/stage requests')
        # Schema 8 represents stored companion orders; the owner and journey
        # profiles still cannot, so an order-bearing save refuses there.
        orders = self._companion_orders()
        if orders and profile not in ('companion', 'ordered_journey',
                                      'ordered_return', 'joint_return'):
            raise PlacedSessionRefused(
                'the checkpoint schema does not represent stored ally orders')
        target = path or self.checkpoint_path
        if not target:
            raise PlacedSessionRefused('no checkpoint path was selected')
        if profile == 'debt_repaid':
            identity = dict(self.identity(), entry_point=self.entry_point)
            try:
                blobs = self.debt_repaid_resource_blobs(identity)
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'repaid debt source refused: %s' % exc) from exc
            items, sdb = self._owner_paks()
            size = placed_checkpoint.save_debt_repaid_checkpoint(
                target, identity, self.committed, self.hero_owner,
                self.script_owners, self.quest_requests, blobs,
                self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb)
        elif profile == 'farewell':
            diary = getattr(self, 'calculated_diary', None)
            if diary is None:
                raise PlacedSessionRefused(
                    'the farewell checkpoint needs one installed calculated diary')
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the farewell checkpoint does not represent script-person item moves')
            if self.party is not None or self.party_result is not None \
                    or self.policy_result is not None \
                    or self.policy_state.has_orders():
                raise PlacedSessionRefused(
                    'the farewell checkpoint does not represent party or order state')
            items, sdb = self._owner_paks()
            size = placed_checkpoint.save_farewell_checkpoint(
                target, self.identity(), self.committed, self.hero_owner,
                self.farewell_resource_blobs(), self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb,
                requests=self.quest_requests, diary=diary,
                script_owners=self.script_owners)
        elif profile == 'joint_return':
            identity = dict(self.identity(), entry_point=self.entry_point)
            try:
                blobs = self.joint_return_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'joint scalar/order sources refused: %s' % exc) from exc
            size = placed_checkpoint.save_joint_return_checkpoint(
                target, identity, self.committed, self.party.members,
                self._companion_orders(), blobs, self.session_values(),
                evaluation_digest=self.evaluation_digest())
        elif profile == 'scalar_return':
            identity = dict(self.identity(), entry_point=self.entry_point)
            try:
                blobs = self.journey_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'scalar-return sources refused: %s' % exc) from exc
            size = placed_checkpoint.save_scalar_return_checkpoint(
                target, identity, self.committed, blobs, self.session_values(),
                evaluation_digest=self.evaluation_digest())
        elif profile == 'journey':
            items, sdb = self._owner_paks()
            identity = dict(self.identity(), entry_point=self.entry_point)
            try:
                blobs = self.journey_owner_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'journey sources refused: %s' % exc) from exc
            size = placed_checkpoint.save_journey_checkpoint(
                target, identity, self.committed, self.hero_owner,
                blobs, self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb,
                script_owners=self.script_owners)
        elif profile == 'ordered_return':
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the ordered return does not represent script-person item moves')
            authority = admitted_party(self.levels,
                                       self.COMPANION_PROFILE['level'])
            admitted_members = (() if authority is None
                                else tuple(authority.members))
            identity = dict(self.identity(), entry_point=self.entry_point)
            try:
                blobs = self.journey_owner_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'journey sources refused: %s' % exc) from exc
            size = placed_checkpoint.save_ordered_return_checkpoint(
                target, identity, self.committed, blobs, self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                orders=orders, admitted_members=admitted_members)
        elif profile == 'ordered_journey':
            # Order authority travels with the document: the orders were authored
            # at the companion level, so they are checked against THAT admission
            # source, never against the destination's unknown roster.
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the ordered journey does not represent script-person item moves')
            authority = admitted_party(self.levels,
                                       self.COMPANION_PROFILE['level'])
            admitted_members = (() if authority is None
                                else tuple(authority.members))
            identity = dict(self.identity(), entry_point=self.entry_point)
            try:
                blobs = self.journey_owner_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'journey sources refused: %s' % exc) from exc
            size = placed_checkpoint.save_ordered_journey_checkpoint(
                target, identity, self.committed, blobs, self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                orders=orders, admitted_members=admitted_members)
        elif profile == 'companion':
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the companion checkpoint does not represent script-person item moves')
            if not self._companion_state_supported(tuple(self.party.members),
                                                   self.committed):
                raise PlacedSessionRefused(
                    'the companion progress is not one of the supported closed '
                    'removed or rejoined states')
            # Writer/reader parity: the same domain and coherence checks the
            # decoder applies are applied BEFORE any byte is written.
            result = self.party_result
            if result is not None and float(result) not in (2.0, 3.0):
                raise PlacedSessionRefused(
                    'the companion party result %r is not one of the supported '
                    'authored closings' % result)
            if tuple(self.party.members) == () and result is not None \
                    and float(result) != 3.0:
                raise PlacedSessionRefused(
                    'a removed roster cannot carry the reunion party result')
            if tuple(self.party.members) and float(result or 0.0) == 3.0:
                raise PlacedSessionRefused(
                    'an admitted roster cannot carry the removal party result')
            admitted = admitted_party(self.levels, self.level)
            admitted_members = () if admitted is None else tuple(admitted.members)
            # Writer/reader parity: the decoder accepts only the admitted roster
            # or an empty one, so a partial roster must not be written either.
            saved_members = tuple(self.party.members)
            if saved_members and saved_members != admitted_members:
                raise PlacedSessionRefused(
                    'the saved roster is neither the admitted roster nor empty')
            for row in orders:
                if row['person'] not in admitted_members:
                    raise PlacedSessionRefused(
                        'the stored order of %s names a person who is not an '
                        'admitted member' % row['person'])
            size = placed_checkpoint.save_companion_checkpoint(
                target, self.identity(), self.committed, self.party.members,
                self.party_result, self.resource_blobs(), self.session_values(),
                evaluation_digest=self.companion_evaluation_digest(),
                orders=orders)
        elif profile == 'trade_purchase':
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the trade-purchase checkpoint does not represent script-person '
                    'item moves')
            items, sdb = self._owner_paks()
            size = placed_checkpoint.save_trade_purchase_checkpoint(
                target, self.identity(), self.committed, self.hero_owner,
                self.trade_market, self.trade_receipt, self.quest_requests,
                self.owner_resource_blobs(), self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb)
        elif profile == 'owner':
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the owner checkpoint does not represent script-person item moves')
            items, sdb = self._owner_paks()
            size = placed_checkpoint.save_owner_checkpoint(
                target, self.identity(), self.committed, self.hero_owner,
                self.owner_resource_blobs(), self.session_values(),
                evaluation_digest=self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb)
        elif profile == 'p551':
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the P551 request checkpoint does not represent script-person '
                    'item moves')
            size = placed_checkpoint.save_p551_request_checkpoint(
                target, self.identity(), self.committed, self.quest_requests,
                self.p551_resource_blobs(), self.session_values(),
                evaluation_digest=self.evaluation_digest())
        else:
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the guardian checkpoint does not represent script-person item moves')
            # The path boundary lives in `placed_checkpoint.resolve_path`, so
            # the module cannot be bypassed by calling it directly.
            size = placed_checkpoint.save_checkpoint(
                target, self.identity(), self.committed, self.resource_blobs(),
                self.session_values(), evaluation_digest=self.evaluation_digest())
        self.checkpoint_path = target
        return {'path': os.path.abspath(target), 'bytes': size,
                'committed': dict(self.committed), 'profile': profile}

    def resume(self, path, preparation=None, payload=None):
        """Strict resume BEFORE any page is published."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        if payload is None:
            payload = placed_checkpoint.read_payload(placed_checkpoint.resolve_path(path))
        with self._checkpoint_source(payload):
            return self._resume_dispatch(path, preparation, payload)

    def _resume_dispatch(self, path, preparation, payload):
        """Strict resume BEFORE any page is published."""
        if self.trade_market is not None:
            raise PlacedSessionRefused(
                'the captured trade ledger is session-only and cannot be loaded')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot load while a page is open; dismiss it first')
        path = placed_checkpoint.resolve_path(path)
        profile = placed_checkpoint.document_profile(payload)
        if self.quest_requests and profile not in (
                placed_checkpoint.P551_REQUEST_PROFILE,
                placed_checkpoint.FAREWELL_PROFILE,
                placed_checkpoint.DEBT_REPAID_PROFILE):
            raise PlacedSessionRefused(
                'the live quest/stage requests are not representable by this checkpoint')
        if self.policy_state.has_orders() and profile not in (
                placed_checkpoint.COMPANION_PROFILE,
                placed_checkpoint.ORDERED_JOURNEY_PROFILE,
                placed_checkpoint.ORDERED_RETURN_PROFILE,
                placed_checkpoint.JOINT_RETURN_PROFILE):
            # Only these two schemas represent orders; the other profiles cannot
            # carry the live map, so loading them beside it refuses.
            raise PlacedSessionRefused(
                'the checkpoint schema does not represent stored ally orders')
        if profile == placed_checkpoint.FAREWELL_PROFILE:
            identity = placed_checkpoint.read_farewell_identity(payload)
            items, sdb = self._owner_paks()
            try:
                blobs = self.farewell_resource_blobs()
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'farewell sources refused: %s' % exc) from exc
            try:
                committed, owner, requests, diary = (
                    placed_checkpoint.decode_farewell_checkpoint(
                        payload, identity, blobs, self.session_values(),
                        self.owner_evaluation_digest(), items, sdb))
                catalog = QuestCatalog.from_pak(sdb)
                rows = diary.storyline_rows(catalog)
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'farewell checkpoint refused: %s' % exc) from exc
            except (OSError, KeyError, ValueError, TypeError) as exc:
                raise PlacedSessionRefused(
                    'farewell diary source refused: %s' % exc) from exc
            self.level = identity['level']
            self.target = tuple(identity['target'])
            self.entry_point = None
            self.committed = committed
            self.hero_owner = owner
            self.script_owners = {}
            self.party = None
            self.party_result = None
            self.policy_state = AllyPolicyState()
            self.policy_result = None
            self.quest_requests = list(requests)
            self.calculated_quests = QuestRegistrations(tuple(diary.roots), ())
            self.calculated_diary = diary
            self.calculated_diary_rows = rows
            self._loaded_farewell = True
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
        if profile == placed_checkpoint.JOINT_RETURN_PROFILE:
            if not self.allow_journey:
                raise PlacedSessionRefused(
                    'this consumer cannot load a travel-aware journey checkpoint; '
                    'use the placed terminal')
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the live script-person item moves are not representable by '
                    'the joint scalar/order checkpoint')
            stored = placed_checkpoint.read_joint_return_identity(payload)
            identity = self.reconstructed_journey_identity(stored)
            try:
                blobs = self.joint_return_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'joint scalar/order source refused: %s' % exc) from exc
            try:
                committed, members, orders = (
                    placed_checkpoint.decode_joint_return_checkpoint(
                        payload, identity, blobs, self.session_values(),
                        self.evaluation_digest()))
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'joint scalar/order refused: %s' % exc) from exc
            self.level = identity['level']
            self.target = tuple(identity['target'])
            self.entry_point = identity['entry_point']
            self.committed = committed
            self.hero_owner = None
            self.script_owners = {}
            self.party = HeroParty(tuple(members))
            self.party_result = None
            self.policy_state = AllyPolicyState(
                {entry['person']: entry['policy_code'] for entry in orders
                 if entry['policy_code'] is not None},
                {entry['person']: entry['state_flag'] for entry in orders
                 if entry['state_flag'] is not None})
            self.policy_result = None
            self.quest_requests = []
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
        if profile == placed_checkpoint.ORDERED_RETURN_PROFILE:
            if not self.allow_journey:
                raise PlacedSessionRefused(
                    'this consumer cannot load a travel-aware journey checkpoint; '
                    'use the placed terminal')
            stored = placed_checkpoint.read_ordered_return_identity(payload)
            identity = self.reconstructed_journey_identity(stored)
            # The returned form is bound to the measured returned point on the
            # WRITE side; without the same binding here a valid-source document
            # at another profile's point would be accepted.
            self._require_ordered_point(identity, self.COMPANION_PROFILE,
                                        'returned')
            authority = admitted_party(self.levels,
                                       self.COMPANION_PROFILE['level'])
            admitted_members = (() if authority is None
                                else tuple(authority.members))
            try:
                blobs = self.journey_owner_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'journey source refused: %s' % exc) from exc
            try:
                committed, members, orders = (
                    placed_checkpoint.decode_ordered_return_checkpoint(
                        payload, identity, admitted_members, blobs,
                        self.session_values(), self.owner_evaluation_digest()))
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'ordered return refused: %s' % exc) from exc
            self.level = identity['level']
            self.target = tuple(identity['target'])
            self.entry_point = identity['entry_point']
            self.committed = committed
            self.hero_owner = None
            self.script_owners = {}
            self.party = HeroParty(tuple(members))
            self.party_result = None
            self.policy_state = AllyPolicyState(
                {entry['person']: entry['policy_code'] for entry in orders
                 if entry['policy_code'] is not None},
                {entry['person']: entry['state_flag'] for entry in orders
                 if entry['state_flag'] is not None})
            self.checkpoint_path = path
            self.resumed = True
            self.policy_result = None
            return committed
        if profile == placed_checkpoint.ORDERED_JOURNEY_PROFILE:
            if not self.allow_journey:
                raise PlacedSessionRefused(
                    'this consumer cannot load a travel-aware journey checkpoint; '
                    'use the placed terminal')
            stored = placed_checkpoint.read_ordered_journey_identity(payload)
            identity = self.reconstructed_journey_identity(stored)
            self._require_ordered_point(identity, self.ORDERED_JOURNEY_POINT,
                                        'destination journey')
            authority = admitted_party(self.levels,
                                       self.COMPANION_PROFILE['level'])
            admitted_members = (() if authority is None
                                else tuple(authority.members))
            try:
                blobs = self.journey_owner_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'journey source refused: %s' % exc) from exc
            try:
                committed, orders = placed_checkpoint.decode_ordered_journey_checkpoint(
                    payload, identity, admitted_members, blobs,
                    self.session_values(), self.owner_evaluation_digest())
            except placed_checkpoint.PlacedCheckpointError as exc:
                # The consumer boundary refuses; it never installs a document it
                # could not fully verify.
                raise PlacedSessionRefused(
                    'ordered journey refused: %s' % exc) from exc
            self.level = identity['level']
            self.target = tuple(identity['target'])
            self.entry_point = identity['entry_point']
            self.committed = committed
            # Owner absence and unknown destination membership are installed as
            # they are recorded: no fabricated owner, no invented empty roster.
            self.hero_owner = None
            self.script_owners = {}
            self.party = None
            self.party_result = None
            self.policy_state = AllyPolicyState(
                {entry['person']: entry['policy_code'] for entry in orders
                 if entry['policy_code'] is not None},
                {entry['person']: entry['state_flag'] for entry in orders
                 if entry['state_flag'] is not None})
            self.checkpoint_path = path
            self.resumed = True
            self.policy_result = None
            return committed
        if profile == placed_checkpoint.SCALAR_RETURN_PROFILE:
            if not self.allow_journey:
                raise PlacedSessionRefused(
                    'this consumer cannot load a travel-aware journey checkpoint; '
                    'use the placed terminal')
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the live script-person item moves are not representable by '
                    'the scalar-return checkpoint')
            stored = placed_checkpoint.read_scalar_return_identity(payload)
            identity = self.reconstructed_journey_identity(stored)
            try:
                blobs = self.journey_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'scalar-return source refused: %s' % exc) from exc
            try:
                committed = placed_checkpoint.decode_scalar_return_checkpoint(
                    payload, identity, blobs, self.session_values(),
                    self.evaluation_digest())
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'scalar-return refused: %s' % exc) from exc
            self.level = identity['level']
            self.target = tuple(identity['target'])
            self.entry_point = identity['entry_point']
            self.committed = committed
            self.hero_owner = None
            self.script_owners = {}
            self.party = None
            self.party_result = None
            self.policy_state = AllyPolicyState()
            self.policy_result = None
            self.quest_requests = []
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
        if profile == placed_checkpoint.JOURNEY_PROFILE:
            if not self.allow_journey:
                raise PlacedSessionRefused(
                    'this consumer cannot load a travel-aware journey checkpoint; '
                    'use the placed terminal')
            stored = placed_checkpoint.read_journey_identity(payload)
            identity = self.reconstructed_journey_identity(stored)
            items, sdb = self._owner_paks()
            try:
                blobs = self.journey_owner_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'journey source refused: %s' % exc) from exc
            committed, owner, script_owners = placed_checkpoint.decode_journey_checkpoint(
                payload, identity, blobs,
                self.session_values(), self.owner_evaluation_digest(),
                items_pak=items, sdb_pak=sdb)
            # Validate the consumer's fallible scene/Player preparation BEFORE
            # any live session field moves. The candidate is local until commit;
            # a geometry failure leaves old session fields and staging untouched.
            prepared = None
            if preparation is not None:
                prepared = preparation(identity)
            self.level = identity['level']
            self.target = tuple(identity['target'])
            self.entry_point = identity['entry_point']
            self.committed = committed
            self.hero_owner = owner
            self.script_owners = script_owners
            self.checkpoint_path = path
            self.resumed = True
            # A loaded document is not the page/receipt that preceded it.
            self.view = None
            self.closed_view = None
            self.last_reply = None
            self.published = None
            self.last_clear_header = None
            self.trade_preview = None
            self.presentation = DialoguePresentation(None)
            self.delivery = DialogueDelivery(self.delivery.generation, False)
            self.party_result = None
            self.policy_result = None
            if prepared is not None:
                self._prepared_walk_geometry = prepared
            return committed
        if profile == placed_checkpoint.COMPANION_PROFILE:
            context = self._checkpoint_profile(require_owner=False)
            if context != 'companion':
                raise PlacedSessionRefused(
                    'this checkpoint describes the l2_2_1 companion, but the live '
                    'context is %s' % context)
            admitted = admitted_party(self.levels, self.level)
            admitted_members = () if admitted is None else admitted.members
            committed, members, party_result, orders = (
                placed_checkpoint.decode_companion_checkpoint(
                    payload, self.identity(), admitted_members,
                    self.resource_blobs(), self.session_values(),
                    self.companion_evaluation_digest()))
            if not self._companion_state_supported(members, committed):
                raise placed_checkpoint.PlacedCheckpointError(
                    'checkpoint companion state is not one of the supported closed '
                    'removed or rejoined states')
            self.committed = committed
            self.party = HeroParty(tuple(members))
            self.party_result = party_result
            # The file now represents stored orders, so the load INSTALLS them:
            # a resumed world shows the orders the checkpoint held.
            self.policy_state = AllyPolicyState(
                {entry['person']: entry['policy_code'] for entry in orders
                 if entry['policy_code'] is not None},
                {entry['person']: entry['state_flag'] for entry in orders
                 if entry['state_flag'] is not None})
            self.checkpoint_path = path
            self.resumed = True
            # The loaded maps are the whole represented order state, so a result
            # computed against the replaced live map is stale: retire it instead
            # of publishing an unrelated person's former decision.
            self.policy_result = None
            return committed
        if profile == placed_checkpoint.DEBT_REPAID_PROFILE:
            if not getattr(self, 'allow_journey', False) \
                    or getattr(self, 'walk_mode', False):
                raise PlacedSessionRefused(
                    'a repaid debt checkpoint needs the nonwalking journey consumer')
            stored = placed_checkpoint.read_debt_repaid_identity(payload)
            identity = self.reconstructed_journey_identity(stored['identity'])
            try:
                blobs = self.debt_repaid_resource_blobs(identity)
            except PlacedSessionRefused:
                raise
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'repaid debt source refused: %s' % exc) from exc
            items, sdb = self._owner_paks()
            decoded = placed_checkpoint.decode_debt_repaid_checkpoint(
                payload, identity, blobs, self.session_values(),
                self.owner_evaluation_digest(), items, sdb)
            self.level = identity['level']
            self.target = tuple(identity['target'])
            self.entry_point = dict(identity['entry_point'])
            self.committed = decoded['committed']
            self.hero_owner = decoded['owner']
            self.script_owners = decoded['script_owners']
            self.quest_requests = [dict(row) for row in decoded['requests']]
            self.checkpoint_path = path
            self.resumed = True
            self.view = None
            self.closed_view = None
            self.last_reply = None
            self.published = None
            self.last_clear_header = None
            self.trade_preview = None
            self.presentation = DialoguePresentation(None)
            self.delivery = DialogueDelivery(self.delivery.generation, False)
            self.party_result = None
            self.policy_result = None
            return decoded['committed']
        if profile == placed_checkpoint.P551_REQUEST_PROFILE:
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the live script-person item moves are not representable by '
                    'the P551 request checkpoint')
            context = self._checkpoint_profile(require_owner=False)
            if context != 'p551':
                raise PlacedSessionRefused(
                    'this checkpoint describes the l10_1_4 P551 request state, '
                    'but the live context is %s' % context)
            committed, requests = placed_checkpoint.decode_p551_request_checkpoint(
                payload, self.identity(), self.p551_resource_blobs(),
                self.session_values(), self.evaluation_digest())
            # Only after a complete validation does the live state move.
            self.committed = committed
            self.quest_requests = [dict(request) for request in requests]
            self.checkpoint_path = path
            self.resumed = True
            # The loaded document is a closed request state, not the page that
            # preceded this load: retire the stale closed presentation/receipt.
            self.closed_view = None
            self.last_reply = None
            self.published = None
            self.last_clear_header = None
            self.trade_preview = None
            self.presentation = DialoguePresentation(None)
            self.delivery = DialogueDelivery(self.delivery.generation, False)
            return committed
        if profile == placed_checkpoint.CAVE_RETURN_WALK_PROFILE:
            stored = placed_checkpoint.read_cave_return_walk_identity(payload)
            identity = self.reconstructed_cave_return_identity(
                stored['identity'])
            items, sdb = self._owner_paks()
            blobs = self.journey_walk_resource_blobs(identity)
            paid_blobs = dict(blobs)
            paid_blobs.update(self.cave_return_paid_resource_blobs())
            try:
                committed, owner, script_owners, walker, origin = (
                    placed_checkpoint.decode_cave_return_walk_checkpoint(
                        payload, identity, blobs, self.session_values(),
                        self.owner_evaluation_digest(), items, sdb,
                        paid_resource_blobs=paid_blobs))
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'cave-return checkpoint refused: %s' % exc) from exc
            self.level = 'l10_1'
            self.target = (210, 125)
            self.entry_point = dict(identity['entry_point'])
            self.committed = committed
            self.hero_owner = owner
            self.script_owners = dict(script_owners)
            self.checkpoint_path = path
            self.resumed = True
            self.quest_requests = []
            self.calculated_quests = None
            self.calculated_diary = None
            self.calculated_diary_rows = ()
            self.closed_view = None
            self.last_reply = None
            self.published = None
            self.last_clear_header = None
            self.trade_preview = None
            self.presentation = DialoguePresentation(None)
            self.delivery = DialogueDelivery(self.delivery.generation, False)
            self.party_result = None
            self.policy_result = None
            return committed
        if profile == placed_checkpoint.L21_2_WALK_PROFILE:
            stored = placed_checkpoint.read_l21_2_walk_identity(payload)
            identity = self.reconstructed_l21_2_identity(stored['identity'])
            items, sdb = self._owner_paks()
            blobs = self.journey_walk_resource_blobs(identity)
            try:
                committed, owner, script_owners, walker, origin = (
                    placed_checkpoint.decode_l21_2_walk_checkpoint(
                        payload, identity, blobs, self.session_values(),
                        self.owner_evaluation_digest(), items, sdb))
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'l21_2 checkpoint refused: %s' % exc) from exc
            self.level = 'l21_2'
            self.target = (95, 338)
            self.entry_point = dict(identity['entry_point'])
            self.committed = committed
            self.hero_owner = owner
            self.script_owners = dict(script_owners)
            self.checkpoint_path = path
            self.resumed = True
            self.quest_requests = []
            self.calculated_quests = None
            self.calculated_diary = None
            self.calculated_diary_rows = ()
            self.closed_view = None
            self.last_reply = None
            self.published = None
            self.last_clear_header = None
            self.trade_preview = None
            self.presentation = DialoguePresentation(None)
            self.delivery = DialogueDelivery(self.delivery.generation, False)
            self.party_result = None
            self.policy_result = None
            return committed
        if profile == placed_checkpoint.L10_5_WALK_PROFILE:
            stored = placed_checkpoint.read_l10_5_walk_identity(payload)
            identity = self.reconstructed_l10_5_identity(stored['identity'])
            items, sdb = self._owner_paks()
            blobs = self.journey_walk_resource_blobs(identity)
            try:
                committed, owner, walker, origin = (
                    placed_checkpoint.decode_l10_5_walk_checkpoint(
                        payload, identity, blobs, self.session_values(),
                        self.owner_evaluation_digest(), items, sdb))
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'l10_5 checkpoint refused: %s' % exc) from exc
            self.level = 'l10_5'
            self.target = (90, 126)
            self.entry_point = dict(identity['entry_point'])
            self.committed = committed
            self.hero_owner = owner
            self.script_owners = {}
            self.checkpoint_path = path
            self.resumed = True
            self.quest_requests = []
            self.calculated_quests = None
            self.calculated_diary = None
            self.calculated_diary_rows = ()
            self.closed_view = None
            self.last_reply = None
            self.published = None
            self.last_clear_header = None
            self.trade_preview = None
            self.presentation = DialoguePresentation(None)
            self.delivery = DialogueDelivery(self.delivery.generation, False)
            self.party_result = None
            self.policy_result = None
            return committed
        if profile == placed_checkpoint.TRADE_PURCHASE_PROFILE:
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the live script-person item moves are not representable '
                    'by this checkpoint')
            items, sdb = self._owner_paks()
            try:
                committed, owner, market, receipt, requests = (
                    placed_checkpoint.decode_trade_purchase_checkpoint(
                        payload, self.identity(), self.owner_resource_blobs(),
                        self.session_values(),
                        evaluation_digest=self.owner_evaluation_digest(),
                        items_pak=items, sdb_pak=sdb))
            except placed_checkpoint.PlacedCheckpointError as exc:
                raise PlacedSessionRefused(
                    'trade purchase checkpoint refused: %s' % exc) from exc
            self.hero_owner = owner
            self.committed = committed
            self.quest_requests = list(requests)
            self.trade_market = market
            self.trade_market_initial = None
            self.trade_receipt = receipt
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
        if profile not in (placed_checkpoint.OWNER_PROFILE, placed_checkpoint.PROFILE):
            raise placed_checkpoint.PlacedCheckpointError(
                'checkpoint profile %r is not supported' % profile)
        context = self._checkpoint_profile(require_owner=False)
        owner = None
        if profile == placed_checkpoint.OWNER_PROFILE:
            if context == 'owner':
                if self.script_owners:
                    raise PlacedSessionRefused(
                        'the live script-person item moves are not representable '
                        'by this checkpoint')
                items, sdb = self._owner_paks()
                committed, owner = placed_checkpoint.decode_owner_checkpoint(
                    payload, self.identity(), self.owner_resource_blobs(),
                    self.session_values(),
                    evaluation_digest=self.owner_evaluation_digest(),
                    items_pak=items, sdb_pak=sdb)
            elif context in ('journey', 'paid_l10'):
                # An explicit owner Load may replace the live paid journey: the
                # document names its own l10_1 context, so validate against a
                # sibling context for those packaged sources before moving self.
                stored = placed_checkpoint.read_owner_identity(payload)
                sibling = PlacedSession(
                    level=stored['level'], target=tuple(stored['target']),
                    area_key=stored['area_key'], scripts_pak=self.scripts,
                    levels_pak=self.levels, sdb_pak=self.sdb,
                    items_pak=self.items, publish=self.publish)
                items, sdb = sibling._owner_paks()
                committed, owner = placed_checkpoint.decode_owner_checkpoint(
                    payload, stored, sibling.owner_resource_blobs(),
                    sibling.session_values(),
                    evaluation_digest=sibling.owner_evaluation_digest(),
                    items_pak=items, sdb_pak=sdb)
                self.level = stored['level']
                self.target = tuple(stored['target'])
                self.area_key = stored['area_key']
                self.entry_point = None
                self.rows, self.counts = sibling.rows, sibling.counts
                self.session = sibling.session
                self.source_snapshot = sibling.source_snapshot
                self._save_dir = sibling._save_dir
                self.persons = sibling.persons
                self.party = sibling.party
                self.policy_state = AllyPolicyState()
                self.party_result = None
                self.policy_result = None
                self.quest_requests = []
                self.calculated_quests = None
                self.calculated_diary = None
                self.calculated_diary_rows = ()
                self.script_owners = {}
                self.hero_owner = owner
                self.committed = committed
                self.checkpoint_path = path
                self.resumed = True
                self.view = None
                self.closed_view = None
                self.last_reply = None
                self.published = None
                self.last_clear_header = None
                self.trade_preview = None
                self.presentation = DialoguePresentation(None)
                self.delivery = DialogueDelivery(self.delivery.generation, False)
                return committed
            else:
                raise PlacedSessionRefused(
                    'this checkpoint describes the l10_1 commander owner, but the '
                    'live context is %s' % context)
        else:
            if self.script_owners:
                raise PlacedSessionRefused(
                    'the live script-person item moves are not representable by '
                    'this checkpoint')
            if context != 'guardian':
                raise PlacedSessionRefused(
                    'this checkpoint describes the l93_4 guardian, but the live '
                    'context is %s' % context)
            committed = placed_checkpoint.decode_checkpoint(
                payload, self.identity(), self.resource_blobs(),
                self.session_values(), evaluation_digest=self.evaluation_digest())
        # Only after a complete validation does the live state move.
        if owner is not None:
            self.hero_owner = owner
        self.committed = committed
        self.checkpoint_path = path
        self.resumed = True
        if owner is not None:
            # The loaded owner document is a closed saved state, not the page
            # that preceded this Load: retire the discarded receipt coherently.
            self.closed_view = None
            self.last_reply = None
            self.published = None
            self.last_clear_header = None
            self.trade_preview = None
            self.presentation = DialoguePresentation(None)
            self.delivery = DialogueDelivery(self.delivery.generation, False)
        return committed

    # -- explicit fresh restart -------------------------------------------
    def restart(self, open_page=True):
        """Discard live progress and accept a fresh opening, atomically.

        The fresh candidate is prepared in a sibling session built from the same
        configured sources and publication callable, so nothing live moves until
        the opening has accepted. The invocation identity is the contract: not
        the travelled or resumed one. The checkpoint path and its bytes are
        untouched; this is an explicit PORT_ONLY lifecycle feature, not a native
        New Game.
        """
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot restart while a page is open; dismiss it first')
        identity = self.invocation_identity
        fresh = PlacedSession(
            level=identity['level'], target=identity['target'],
            area_key=self.area_key, scripts_pak=self.scripts,
            levels_pak=self.levels, sdb_pak=self.sdb, items_pak=self.items,
            publish=self.publish)
        if open_page:
            try:
                fresh.open()
            except PlacedSessionRefused as exc:
                raise PlacedSessionRefused('restart refused: %s' % exc) from exc
            except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'restart preparation refused: %s' % exc) from exc
        # Install only after the fresh opening accepted. The checkpoint
        # destination and the consumer profile stay with this live session.
        self.level = fresh.level
        self.target = fresh.target
        self.entry_point = None
        self.last_reply = None
        self.resumed = False
        self.committed = dict(fresh.committed)
        self.quest_requests = list(fresh.quest_requests)
        self.script_owners = {person: dict(rows)
                              for person, rows in fresh.script_owners.items()}
        self.hero_owner = fresh.hero_owner
        self.party = fresh.party
        self.party_result = fresh.party_result
        self.policy_state = fresh.policy_state
        self.policy_result = fresh.policy_result
        self.presentation = fresh.presentation
        self.delivery = fresh.delivery
        self.view = fresh.view
        self.closed_view = fresh.closed_view
        self._speaker_close = getattr(fresh, '_speaker_close', None)
        self.trade_preview = None
        self.trade_market = self.trade_market_initial
        self.trade_receipt = None
        self.trade_auto_bound = False
        self.trade_auto_bind_refusal = None
        self.published = fresh.published
        self.last_clear_header = fresh.last_clear_header
        return self.view if self.view is not None else self.closed_view

    def adopt_resumed_invocation(self):
        """Adopt the strict resumed placement as the explicit fresh invocation.

        Only the production implicit launch may call this, after a successful
        resume. An in-session Load must never rebase the invocation.
        """
        if not self.resumed:
            raise PlacedSessionRefused(
                'no successfully resumed placement is available to adopt')
        self.invocation_identity = {
            'level': self.level, 'target': tuple(self.target),
            'area_key': self.area_key, 'seed': self.seed}

    # -- packaged load-area travel ----------------------------------------
    def _travel_edge(self, target_level, script_name=None):
        """Select the one exact packaged outgoing edge without mutating."""
        want = str(target_level).casefold()
        outgoing = exits_from(self.level, load_exits(self.levels)[0])
        if script_name is None:
            exits = [edge for edge in outgoing
                     if edge.target_level.casefold() == want]
            if not exits:
                raise PlacedSessionRefused(
                    'no packaged outgoing edge from %s to %s'
                    % (self.level, target_level))
        else:
            if not isinstance(script_name, str) or not script_name:
                raise PlacedSessionRefused(
                    'travel script-name needs an exact packaged script token')
            named = [edge for edge in outgoing if edge.script_name == script_name]
            if not named:
                raise PlacedSessionRefused(
                    'no packaged outgoing script %s from %s'
                    % (script_name, self.level))
            exits = [edge for edge in named
                     if edge.target_level.casefold() == want]
            if not exits:
                raise PlacedSessionRefused(
                    'packaged outgoing script %s from %s does not lead to %s'
                    % (script_name, self.level, target_level))
        if len(exits) != 1:
            raise PlacedSessionRefused(
                'multiple packaged outgoing edges from %s to %s%s; ambiguous'
                % (self.level, target_level,
                   '' if script_name is None else ' via ' + script_name))
        return exits[0]

    def travel_to(self, target_level, script_name=None):
        """Set one exact packaged outgoing level/entry, without opening a page.

        `script_name`, when given, is the exact outgoing script token that
        `exits` prints (case-sensitive; no substring or casefold guessing). It
        must name a packaged outgoing edge of THIS level AND that edge must lead
        to `target_level`; both identifiers constrain the one selected edge,
        whose own named destination entry is then used. Without it the
        bare-target semantics are unchanged (a unique edge, else a refusal).
        """
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot travel while a page is open; dismiss it first')
        edge = self._travel_edge(target_level, script_name)
        entry = destination_entry_point(self.levels, edge)
        if entry is None:
            raise PlacedSessionRefused(
                'destination entry %s for %s is unavailable'
                % (edge.entry, edge.target_level))
        level_key = 'levels\\lvl\\' + edge.target_level.casefold() + '.lvl'
        if level_key not in self.levels.by_name:
            contract = SEF_ONLY_TRAVEL.get((
                self.level.casefold(), edge.script_name,
                edge.target_level.casefold(), edge.entry))
            # Walk destinations without their own .lvl member (sub-areas
            # such as l10_1_1 inside l10_1) bind the parent geometry in
            # load_destination_scene; admission to such an edge is already
            # gated by WALK_EDGE_DESTINATIONS in walk_travel.
            # Existence check only (pack resolution happens in the scene
            # binder): dict/rsplit resolution avoids an extra SEF read
            # here, which fault-injection counts on this edge rely on.
            parent_key = ('levels\\lvl\\'
                          + geometry_parent_level(edge.target_level)
                          + '.lvl')
            walk_parent = (getattr(self, 'walk_mode', False)
                           and parent_key in self.levels.by_name)
            if walk_parent:
                pass
            elif contract is not None:
                self._validate_sef_only_travel(edge, entry, contract)
            else:
                raise PlacedSessionRefused(
                    'destination level resource %s is unavailable' % level_key)
        destination_party = admitted_party(self.levels, edge.target_level.casefold())
        # A successful cross-level travel ends the source conversation. Retire
        # the source closed receipt/resource preview through the existing
        # delivery lifecycle; carried owner/committed/request/order progression
        # is NOT part of the presentation and stays untouched.
        leaving = self.level.casefold()
        self._retire()
        self.level = edge.target_level.casefold()
        if (leaving == 'l3_2' and self.level != 'l3_2'
                and getattr(self, 'reentry_context', None) is not None):
            self.reentry_context_armed = True
        self.target = (entry.x, entry.y)
        self.party = destination_party
        self.party_result = None
        self.closed_view = None
        self._speaker_close = None
        self.trade_preview = None
        self.last_reply = None
        self.entry_point = {
            'name': entry.name, 'x': entry.x, 'y': entry.y,
            'direction': entry.direction, 'source_level': edge.source_level,
            'script_name': edge.script_name, 'target_level': edge.target_level,
        }
        return self.entry_point

    def _validate_sef_only_travel(self, edge, entry, contract):
        """Validate the exact SEF-backed nonwalking destination before publication."""
        want = contract['entry']
        got = (entry.name, entry.x, entry.y, entry.direction)
        if got != want:
            raise PlacedSessionRefused(
                'SEF destination entry does not match the authored source')
        sef = contract['sef']
        if sef not in self.levels.by_name:
            raise PlacedSessionRefused(
                'destination SEF resource %s is unavailable' % sef)
        try:
            rows = level_inhabitants(self.levels, 'l10_1_4')
            person = [row for row in rows
                      if row[0] == contract['person']
                      and tuple(row[1]) == contract['position']]
            if len(person) != 1:
                raise PlacedSessionRefused(
                    'destination SEF does not contain the exact %s placement'
                    % contract['person'])
            if (person[0][4] != contract['scr_dialog']
                    or str(person[0][2]).upper() != 'DOWN_RIGHT'):
                raise PlacedSessionRefused(
                    'destination SEF placement does not match the authored source')
            placed = placed_person_entry(
                self.levels, self.scripts, 'l10_1_4',
                position=contract['position'])
        except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
            raise PlacedSessionRefused(
                'SEF destination source refused: %s' % exc) from exc
        if (placed.get('person_id') != contract['person']
                or tuple(placed.get('position') or ()) != contract['position']
                or placed.get('scr_dialog') != contract['scr_dialog']
                or placed.get('dialogue_member') != contract['dialogue_member']):
            raise PlacedSessionRefused(
                'destination SEF placement does not match the authored source')

    # -- same-level speaker selection -------------------------------------
    def _snapshot_transition(self):
        """Retain live handles; prepared transitions replace their effects."""
        snapshot = {
            'level': self.level,
            'target': self.target,
            'entry_point': self.entry_point,
            'view': self.view,
            'closed_view': self.closed_view,
            'trade_preview': self.trade_preview,
            'published': self.published,
            'last_clear_header': self.last_clear_header,
            'presentation': self.presentation,
            'delivery': self.delivery,
            'committed': self.committed,
            'quest_requests': self.quest_requests,
            'hero_owner': self.hero_owner,
            'script_owners': {person: dict(rows)
                              for person, rows in self.script_owners.items()},
            'party': self.party,
            'party_result': self.party_result,
            'policy_state': self.policy_state,
            'policy_result': self.policy_result,
            'last_reply': self.last_reply,
            '_speaker_close': getattr(self, '_speaker_close', None),
            'resumed': self.resumed,
        }
        if hasattr(self, 'calculated_quests'):
            snapshot.update({
                'calculated_quests': self.calculated_quests,
                'calculated_diary': self.calculated_diary,
                'calculated_diary_rows': self.calculated_diary_rows,
            })
        return snapshot

    def _restore_transition(self, snapshot):
        for key, value in snapshot.items():
            setattr(self, key, value)

    def speaker_rows(self):
        """Exact packaged same-level placed speakers and dialogue members."""
        rows = []
        for row in level_inhabitants(self.levels, self.level):
            person_id, placed, _direction, display_name, scr_dialog = row[:5]
            if not scr_dialog:
                continue
            try:
                entry = placed_person_entry(
                    self.levels, self.scripts, self.level,
                    position=tuple(placed))
            except DialogueEntryError:
                # Expected unsupported placement: no supported dialogue member.
                continue
            rows.append({
                'position': list(entry['position']),
                'person_id': entry['person_id'],
                'display_name': entry['display_name'],
                'scr_dialog': entry['scr_dialog'],
                'dialogue_member': entry['dialogue_member'],
            })
        return sorted(rows, key=lambda row: (row['position'], row['person_id']))

    def select_speaker_by_id(self, person_id):
        """Publish the single current-level placement with this exact packaged ID.

        The identity comes from `speaker_rows()` (the same rows `speakers`
        prints); duplicates are refused rather than deduplicated, and the
        publication itself stays in `select_speaker(x, y)`.
        """
        token = str(person_id).strip() if isinstance(person_id, str) else person_id
        if not isinstance(token, str) or not token:
            raise PlacedSessionRefused('speaker <person-id> needs a packaged person ID')
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot select a speaker while a page is open; dismiss it first')
        try:
            rows = self.speaker_rows()
        except (OSError, KeyError, ValueError) as exc:
            raise PlacedSessionRefused(
                'speaker source read failed: %s' % exc) from exc
        matches = [row for row in rows if str(row['person_id']) == token]
        if not matches:
            raise PlacedSessionRefused(
                'no packaged speaker with person id %s at %s'
                % (token, self.level))
        if len(matches) > 1:
            places = ', '.join('(%d,%d)' % tuple(row['position']) for row in matches)
            raise PlacedSessionRefused(
                'person id %s is ambiguous at %s: %d placements %s'
                % (token, self.level, len(matches), places))
        return self.select_speaker(*matches[0]['position'])

    def select_speaker_tokens(self, tokens):
        """One speaker-selection authority for every CLI form.

        `tokens` are the arguments after `speaker`: one token is an exact person
        ID, two are the advanced unsigned coordinates, and any other arity is a
        named refusal. Refusals from either path propagate unchanged.
        """
        parts = list(tokens)
        if len(parts) == 1:
            return self.select_speaker_by_id(parts[0])
        if len(parts) == 2:
            try:
                x = int(parts[0], 10)
                y = int(parts[1], 10)
            except (TypeError, ValueError) as exc:
                raise PlacedSessionRefused(
                    'speaker x and y must be unsigned integers') from exc
            if x < 0 or x > 0xffffffff or y < 0 or y > 0xffffffff:
                raise PlacedSessionRefused(
                    'speaker x and y must be unsigned 32-bit integers')
            return self.select_speaker(x, y)
        raise PlacedSessionRefused(
            'use speaker <person-id> or speaker <x> <y>')

    def select_speaker(self, x, y):
        """Publish one exact same-level speaker as a transactional target."""
        if self.view is not None:
            raise PlacedSessionRefused(
                'cannot select a speaker while a page is open; dismiss it first')
        try:
            placed_person_entry(self.levels, self.scripts, self.level,
                                position=(x, y))
        except (DialogueEntryError, OSError, KeyError, ValueError) as exc:
            raise PlacedSessionRefused(
                'speaker target refused: %s' % exc) from exc
        snapshot = self._snapshot_transition()
        self.target = (x, y)
        try:
            result = self.open()
        except (DialogueEntryError, PlacedSessionRefused, OSError, KeyError,
                ValueError) as exc:
            self._restore_transition(snapshot)
            raise PlacedSessionRefused(
                'speaker transition refused: %s' % exc) from exc
        repeat_close = (isinstance(result, dict)
                        and result.get('kind') == 'placed_close'
                        and result.get('person_id')
                        == 'L3_2.P344_Marvian_Podstrekatel'
                        and dict(result.get('state_writes') or ())
                        == {'podstrekatel_povtor': 4.0}
                        and self.committed.get('podstrekatel_povtor') == 4.0)
        if repeat_close:
            self.reentry_context = None
            self.reentry_context_armed = False
            return result
        if result is None or self.view is None:
            self._restore_transition(snapshot)
            raise PlacedSessionRefused(
                'speaker %d,%d has no supported opening page; state unchanged'
                % (x, y))
        return self.view

    # -- commands ----------------------------------------------------------
    def open(self):
        if self.view is not None:
            raise PlacedSessionRefused('a page is already open')
        evaluation_state = dict(self.committed)
        context = getattr(self, 'reentry_context', None)
        if (getattr(self, 'reentry_context_armed', False)
                and self.level.casefold() == 'l3_2'
                and context == {'LastPhrase': 16871.0, 'LastAnswer': 2803.0,
                                'item': 1.0}
                and evaluation_state.get('podstrekatel_povtor') == 3.0):
            evaluation_state.update(context)
        candidate = self._evaluate(evaluation_state)
        if candidate is None:
            calculated = self._prepare_calculated_close(None, self.quest_requests)
            closed = {'kind': 'closed_without_page'}
            self._retire()
            self.closed_view = closed
            self._speaker_close = (tuple(self.target), None)
            self.trade_preview = None
            self._install_calculated_close(calculated)
            return closed
        party, party_result = self._apply_party(candidate)
        policy_state, policy_result = self._apply_policy(candidate)
        if candidate.get('kind') == 'placed_close':
            committed, requests = self._effects_after(candidate)
            calculated = self._prepare_calculated_close(candidate, requests)
            # Prepared before any live handle moves: a person-bound resource
            # that cannot be resolved refuses the whole transition instead of
            # publishing an unrelated one.
            preview = (self._trade_preview(candidate)
                       if candidate.get('trade_panel_requested') else None)
            self._retire()
            self.committed = committed
            self.quest_requests = requests
            self.party = party
            self.party_result = party_result
            self.policy_state = policy_state
            self.policy_result = policy_result
            self.closed_view = candidate
            self._speaker_close = (tuple(self.target), None)
            self.trade_preview = preview
            self._after_trade_preview_published()
            self._install_calculated_close(calculated)
            return candidate
        if candidate.get('party_commands') or candidate.get('ally_policy_commands'):
            # An entry page may carry the native per-tick roster or ally-order
            # effect, so its effects commit with the publication.
            committed, requests = self._effects_after(candidate)
            preview = (self._trade_preview(candidate)
                       if candidate.get('trade_panel_requested') else None)
            view = self._publish(candidate)
            self.committed = committed
            self.quest_requests = requests
            self.party = party
            self.party_result = party_result
            self.policy_state = policy_state
            self.policy_result = policy_result
            self.view = view
            self.closed_view = None
            self._speaker_close = None
            self.trade_preview = preview
            self._after_trade_preview_published()
            return self.view
        preview = (self._trade_preview(candidate)
                   if candidate.get('trade_panel_requested') else None)
        self.view = self._publish(candidate)
        self.closed_view = None
        self._speaker_close = None
        self.trade_preview = preview
        self._after_trade_preview_published()
        return self.view

    def select_ordinal(self, token):
        """Select a displayed current-page choice by its 1..N ordinal.

        `token` is the ordinary-loop argument (a digit string or an int); the
        mapping comes from the same structured `view['reply_keys']` order the page
        prints, and the selection goes through `choose(key)`. No prose is parsed
        and no key is invented.
        """
        if token is None or isinstance(token, bool):
            raise PlacedSessionRefused(
                'use choose <n> for a displayed current-page choice')
        if isinstance(token, str):
            text = token.strip()
            if not text.isascii() or not text.isdigit():
                raise PlacedSessionRefused(
                    'choose <n> needs a positive integer')
            ordinal = int(text, 10)
        elif isinstance(token, int):
            ordinal = token
        else:
            raise PlacedSessionRefused('choose <n> needs a positive integer')
        if ordinal < 1:
            raise PlacedSessionRefused('choose <n> needs a positive integer')
        if self.view is None:
            raise PlacedSessionRefused('no page is open')
        keys = list(self.view['reply_keys'])
        if ordinal > len(keys):
            raise PlacedSessionRefused(
                'choose %d is outside the current page (1..%d)'
                % (ordinal, len(keys)))
        return self.choose(keys[ordinal - 1])

    def choose(self, key):
        result = self._choose_impl(key)
        log_path = os.environ.get('ZLATO2RE_CHOOSE_LOG')
        if log_path:
            import hashlib
            with open(log_path, 'a', encoding='utf-8') as stream:
                stream.write(json.dumps({
                    'key': key,
                    'result_repr': repr(result),
                    'result_sha256': hashlib.sha256(
                        repr(result).encode('utf-8')).hexdigest(),
                }, ensure_ascii=False) + '\n')
        return result

    def _choose_impl(self, key):
        if self.view is None:
            raise PlacedSessionRefused('no page is open')
        offered = list(self.view['reply_keys'])
        if key not in offered:
            raise PlacedSessionRefused(
                'reply %s is not offered (offered: %s)'
                % (key, ', '.join(str(k) for k in offered)))
        previous_page = dict(self.view)
        reentry = placed_dialogue.choose_placed_reply(self.view, key)
        candidate = self._evaluate(reentry)
        if candidate is None:
            calculated = self._prepare_calculated_close(None, self.quest_requests)
            closed = {'kind': 'closed_without_page'}
            self._retire()
            self.view = None
            self.closed_view = closed
            self._speaker_close = (tuple(self.target), key)
            self.trade_preview = None
            self.last_reply = key
            self._install_calculated_close(calculated)
            return closed
        party, party_result = self._apply_party(candidate)
        policy_state, policy_result = self._apply_policy(candidate)
        # Every fallible effect/owner preparation precedes the publication edge.
        # A refusal therefore leaves the live containers and handles untouched.
        owner, script_owners = self._owners_after_item_commands(candidate)
        committed, requests = self._effects_after(candidate)
        calculated = (self._prepare_calculated_close(candidate, requests)
                      if candidate.get('kind') == 'placed_close' else None)
        preview = (self._trade_preview(candidate)
                   if candidate.get('trade_panel_requested') else None)
        if candidate.get('kind') == 'placed_close':
            self._retire()
            self.view = None
            self.closed_view = candidate
            self._speaker_close = (tuple(self.target), key)
            self.trade_preview = preview
            self._after_trade_preview_published()
        else:
            self.view = self._publish(candidate)
            self._speaker_close = None
            self.trade_preview = preview
            self._after_trade_preview_published()
        self.committed = committed
        self.quest_requests = requests
        self.hero_owner = owner
        self.script_owners = script_owners
        self.party = party
        self.party_result = party_result
        self.policy_state = policy_state
        self.policy_result = policy_result
        self.last_reply = key
        if (candidate.get('kind') == 'placed_close'
                and candidate.get('person_id')
                == 'L3_2.P344_Marvian_Podstrekatel'
                and dict(candidate.get('state_writes') or ())
                == {'podstrekatel_povtor': 3.0}
                and previous_page.get('phrase_key') == 16871
                and key == 2803):
            self.reentry_context = {
                'LastPhrase': 16871.0, 'LastAnswer': 2803.0, 'item': 1.0}
            self.reentry_context_armed = False
        if candidate.get('kind') == 'placed_close':
            self._install_calculated_close(calculated)
        return candidate

    def _prepare_calculated_close(self, view, requests):
        """Pure close-time progression hook; the ordinary base owns none."""
        return None

    def _install_calculated_close(self, prepared):
        """Publish a prepared calculated close only after live state moves."""
        return None

    def _effects_after(self, view):
        """Prepare accepted writes/diagnostics without editing live containers."""
        committed = dict(self.committed)
        requests = list(self.quest_requests)
        for name, value in view.get('state_writes') or ():
            committed[name] = value
        for request in view.get('deferred_commands') or ():
            item = dict(request)
            if item not in requests:
                requests.append(item)
        return committed, requests

    def _retire(self, dismissed=False):
        """Retire the shared delivery/presentation for the finished page.

        Without this the delivery stays `active` after a close or a dismissal,
        and the next publication would claim a continuation of a conversation
        that already ended.
        """
        if not self.delivery.active:
            self.last_clear_header = None
            self.published = None
            return
        if dismissed:
            delivery, clear = self.delivery.dismiss_port_only()
        else:
            delivery, clear = self.delivery.close()
        presentation = DialoguePresentation(
            self.presentation.cached_id, self.presentation.content)
        presentation.mirror_id = self.presentation.mirror_id
        presentation.unsupported = self.presentation.unsupported
        if presentation.receive(clear, lambda _record: None) != 'CLEARED':
            raise PlacedSessionRefused('retirement did not clear the presentation')
        self.delivery = delivery
        self.presentation = presentation
        self.last_clear_header = clear
        self.published = None

    def dismiss(self):
        if self.view is None:
            raise PlacedSessionRefused('no page is open')
        self._retire(dismissed=True)
        self.view = None
        # A dismissal is not a close: the previous close kind must not linger in
        # `inspect` as if the current state were still closed by a reply.
        self.closed_view = None
        self._speaker_close = None
        self.trade_preview = None
        return 'dismissed'

