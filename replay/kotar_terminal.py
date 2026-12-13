"""Foreground-free line consumer for the admitted calculated L1_3 Kotar session.

Run with ``python -m replay.kotar_terminal``. This is PORT_ONLY calculated
play; it does not admit a native actor or claim native reply/audio semantics.
"""
import argparse
import os
import sys
import time

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_REPLAY = os.path.dirname(os.path.abspath(__file__))
if _REPLAY not in sys.path:
    sys.path.insert(0, _REPLAY)

import item_catalog

from dialogue_delivery import DialogueDelivery
from game_clock import GameClock
from hero_record import read_hero_sheet
from life_regen import LifeRegen
from host_data import pak_data_dir
from input_play import (
    _anchor_calculated_kotar_page, _calculated_kotar_early_farewell_choice,
    _calculated_kotar_farewell_choice, _calculated_kotar_page,
    _calculated_retained_kotar_repeat, _initial_kotar_page,
    _kotar_checkpoint_candidate, _kotar_checkpoint_resource_blobs,
    _kotar_initial_dismissal_ready, _kotar_initial_reentry_ready,
    _kotar_initial_world_inputs, _kotar_native_anchor_records,
    _kotar_script_nodes, _observed_kotar_pages, _project_output_dir)
from interaction import DialoguePresentation
import kotar_checkpoint
from kotar_checkpoint import KotarSessionCheckpoint, save_checkpoint
from inventory import bind_fresh_hero_current_owner, initialize_fresh_hero_inventory
from kotar_session import (
    drain_calculated_quest_registrations, prepare_calculated_kotar_close)
from pak_reader import Pak
from inventory import (CurrentInventory, CurrentItem,
                       parse_tag4_item_record)
from quest_registration import DiaryRegistrations, QuestCatalog, QuestRegistrations

_LEVEL = 'l1_3'
_REST_HOURS = ('1', '3', '6', '12', '24')
_DEFAULT_CHECKPOINT_PATH = os.path.join(
    _REPO, 'runs', 'port-checkpoints', 'kotar-l1_3-v1.json')

_NATIVE_L1_3_VARIABLES = (
    'L1_Svetlograd_n1_GetWeapon',
    'Kotar_povtor',
    'L23_IvlisHome_HelpIvlis',
    'L1_Svetlograd_s1_MainQuest',
)


def read_native_l1_3_state(path, expected_sha256=None):
    """Validate only the reader-proven L1_3 fields; publish no session."""
    import hashlib
    import save_reader

    with open(_project_output_dir(path), 'rb') as handle:
        raw = handle.read()
    digest = hashlib.sha256(raw).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ValueError('native save SHA256 does not match the provenance record')
    header = save_reader.load_header(raw)
    magic, world = save_reader.load_world(raw)
    if magic != b'BT_SCRN' or not world:
        raise ValueError('native save lacks the BT_SCRN world container')
    if save_reader.load_info_area_key(world).casefold() != 'l1_3':
        raise ValueError('native save is not the supported L1_3 area')
    _count, rows = save_reader.load_vars(world)
    declared = dict((name, (value, raw_value))
                    for name, value, raw_value in rows)
    missing = [name for name in _NATIVE_L1_3_VARIABLES
               if name not in declared]
    if missing:
        raise ValueError('native save lacks required variable(s): %s'
                         % ', '.join(missing))
    life = save_reader.load_hero_root_state(world).current_life
    # Equipment modifier rows feed the native c304 maximum-LIFE bound
    # (identity rows would cap an equipped hero at 63 instead of the
    # live-observed 80 for slot1; the admitted L1_3 hero is naked, 21
    # either way). Same slice adapter the combat model uses.
    from replay.slice_inputs import applicable_for, hero_slice_inputs
    slice_inputs = hero_slice_inputs(raw)
    life_regen = LifeRegen.from_sheet(
        read_hero_sheet(world), life=life,
        modifier_rows=slice_inputs['modifier_rows'],
        applicable=applicable_for(slice_inputs))
    wallet = save_reader.load_hero_wallet(world)
    if declared['Kotar_povtor'][0] != 1.0:
        raise ValueError('native save lacks the supported Kotar closed-initial phase')
    phase = 'closed_initial'
    repeat_supported = declared['L1_Svetlograd_s1_MainQuest'][0] == 1.0
    return {
        'sha256': digest,
        'header': header,
        'area_key': 'l1_3',
        'script_state': dict((name, declared[name][0])
                             for name in _NATIVE_L1_3_VARIABLES),
        'life': life,
        'life_regen': life_regen,
        'wallet': wallet,
        'phase': phase,
        'repeat_supported': repeat_supported,
        'omitted': ('actor position', 'clock', 'dialogue page', 'RNG',
                    'world state', 'all unlisted saved variables'),
    }


def _tick_ms():
    return int(time.monotonic() * 1000) & 0xffffffff


class KotarTerminalSession:
    """One packaged-source Kotar run, including its owner and Journal state."""

    def __init__(self, checkpoint_path=None, resume_checkpoint_path=None):
        if 'tkinter' in sys.modules:
            raise ValueError('terminal Kotar refuses a process that has imported Tk')

        self.checkpoint_path = (
            _DEFAULT_CHECKPOINT_PATH if checkpoint_path is None
            else checkpoint_path)
        resume_path = (
            _project_output_dir(resume_checkpoint_path)
            if resume_checkpoint_path is not None else None)
        data = pak_data_dir()
        self.levels = Pak(os.path.join(data, 'levels.pak'))
        self.scripts = Pak(os.path.join(data, 'scripts.pak'))
        self.sdb = Pak(os.path.join(data, 'sdb.pak'))
        self.items = Pak(os.path.join(data, 'items.pak'))
        self.nodes = _kotar_script_nodes(self.levels, self.scripts, _LEVEL)
        self.anchors = _kotar_native_anchor_records(
            _observed_kotar_pages(self.levels, self.sdb, _LEVEL))
        self.catalog = QuestCatalog.from_pak(self.sdb)
        self.page = None
        self.dialogue_index = None
        self.resumed = False
        self.life_regen = None

        if resume_path is None:
            self._start_fresh()
            return

        self._apply_checkpoint(_kotar_checkpoint_candidate(resume_path, _tick_ms()))

    def _start_fresh(self):
        self.current_person_owner = bind_fresh_hero_current_owner(
            initialize_fresh_hero_inventory(
                self.scripts, self.sdb, self.items, world_level=0, rng_seed=1))
        self.clock = GameClock.fresh(tick_ms=_tick_ms())
        self.quests = QuestRegistrations()
        self.diary = DiaryRegistrations()
        self.script_state = _kotar_initial_world_inputs(self.scripts)
        self.admission = 'initial'
        self.phase = 'initial'

        calculated = _initial_kotar_page(
            self.levels, self.sdb, _LEVEL, self.nodes, self.script_state,
            audio_player=None, current_person_owner=self.current_person_owner,
            items_pak=self.items)
        presentation = DialoguePresentation(0)
        self.page, self.delivery = self._prepare_page(
            calculated, DialogueDelivery(0, True), presentation=presentation)
        self.dialogue_index = 0
        self.presentation_cached_id = presentation.cached_id
        self.presentation_mirror_id = presentation.mirror_id
        self.script_state = calculated['script_state']
        self.current_person_owner = calculated['current_person_owner']

    def _fresh_candidate(self):
        # Prepare the complete fresh replacement from real configured inputs
        # BEFORE publishing it; nothing live is touched before the caller
        # publishes. Mirrors _start_fresh without mutating the live object.
        # PAKs are re-read from their configured paths per restart so a
        # removed required source fails real candidate preparation instead
        # of hiding behind startup-retained objects.
        data = pak_data_dir()
        levels = Pak(os.path.join(data, 'levels.pak'))
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        sdb = Pak(os.path.join(data, 'sdb.pak'))
        items = Pak(os.path.join(data, 'items.pak'))
        nodes = _kotar_script_nodes(levels, scripts, _LEVEL)
        owner = bind_fresh_hero_current_owner(
            initialize_fresh_hero_inventory(
                scripts, sdb, items, world_level=0, rng_seed=1))
        clock = GameClock.fresh(tick_ms=_tick_ms())
        quests = QuestRegistrations()
        diary = DiaryRegistrations()
        script_state = _kotar_initial_world_inputs(scripts)
        calculated = _initial_kotar_page(
            levels, sdb, _LEVEL, nodes, script_state,
            audio_player=None, current_person_owner=owner,
            items_pak=items)
        presentation = DialoguePresentation(0)
        page, delivery = self._prepare_page(
            calculated, DialogueDelivery(0, True), presentation=presentation)
        return {
            'owner': calculated['current_person_owner'],
            'clock': clock,
            'quests': quests,
            'diary': diary,
            'script_state': calculated['script_state'],
            'page': page,
            'delivery': delivery,
            'presentation_cached_id': presentation.cached_id,
            'presentation_mirror_id': presentation.mirror_id,
        }

    def _native_candidate(self, state):
        """Project only reader-proven wallet fields into a closed-initial session."""
        if state['phase'] != 'closed_initial':
            raise ValueError('native save is not the supported closed-initial phase')
        rows = []
        for saved in state['wallet'].items:
            template = parse_tag4_item_record(
                self.items.read(r'items\data\%d.itm' % saved.item_reference))
            if template['template_id'] != saved.item_reference:
                raise ValueError('native wallet item has no matching packaged template')
            kind, flags, limit = template['unresolved_header']
            if kind != saved.kind or limit < 1:
                raise ValueError('native wallet item template disagrees with the save')
            amount = saved.amount
            while amount:
                chunk = min(amount, limit)
                rows.append(CurrentItem(kind, saved.item_reference, chunk,
                                        flags, limit))
                amount -= chunk
        owner = bind_fresh_hero_current_owner(
            CurrentInventory(tuple(rows), 0, 0))
        delivery = DialogueDelivery(0, False)
        return KotarSessionCheckpoint(
            scene='l1_3', admission_phase='closed_initial',
            current_person_owner=owner,
            script_state=dict(state['script_state']),
            quests=QuestRegistrations(), diary=DiaryRegistrations(),
            clock=GameClock.fresh(tick_ms=_tick_ms()),
            delivery=delivery, presentation_cached_id=0,
            presentation_mirror_id=0)

    def start_native(self, state, stream):
        """Publish a bounded native-fixture session; unsupported fields stay omitted."""
        candidate = self._native_candidate(state)
        self._apply_checkpoint(candidate)
        self.life_regen = state.get('life_regen')
        self.admission = 'native_partial'
        print('Native L1_3 save published as PORT_ONLY partial session: sha256=%s; '
              'phase=%s; omitted=%s.'
              % (state['sha256'], state['phase'], ', '.join(state['omitted'])),
              file=stream)
        return True

    def _restart(self, stream):
        if self.page is not None or self.phase not in (
                'closed_initial', 'closed_repeat'):
            print('Refused: restart requires a settled closed boundary; '
                  'state unchanged.', file=stream)
            return False
        try:
            fresh = self._fresh_candidate()
        except (OSError, ValueError, KeyError) as error:
            print('Refused: fresh scenario failed (%s); state unchanged.'
                  % error, file=stream)
            return False
        self.current_person_owner = fresh['owner']
        self.clock = fresh['clock']
        self.quests = fresh['quests']
        self.diary = fresh['diary']
        self.script_state = fresh['script_state']
        self.page = fresh['page']
        self.dialogue_index = 0
        self.delivery = fresh['delivery']
        # Fresh presentation counters match the fresh delivery generation;
        # loaded presentation attributes must not survive the restart.
        self.presentation_cached_id = fresh['presentation_cached_id']
        self.presentation_mirror_id = fresh['presentation_mirror_id']
        self.admission = 'initial'
        self.phase = 'initial'
        self.resumed = False
        self.life_regen = None
        print('Restarted fresh calculated scenario (PORT_ONLY); the '
              'configured checkpoint path is unchanged and unwritten.',
              file=stream)
        self._print_page(stream)
        return True

    def _apply_checkpoint(self, restored):
        published = kotar_checkpoint.prepare_live_fields(restored)
        self.current_person_owner = published['owner']
        self.clock = published['clock']
        self.quests = published['quests']
        self.diary = published['diary']
        self.script_state = published['script_state']
        self.delivery = published['delivery']
        self.presentation_cached_id = published['presentation_cached_id']
        self.presentation_mirror_id = published['presentation_mirror_id']
        self.phase = published['phase']
        self.admission = published['admission']
        self.page = None
        self.dialogue_index = None
        self.resumed = True
        self.life_regen = None



    def _prepare_page(self, calculated, delivery, retained_repeat=False,
                      presentation=None):
        if retained_repeat:
            page = calculated
            anchor = None
        else:
            page, anchor = _anchor_calculated_kotar_page(
                calculated, self.anchors)
            page, anchor = _calculated_kotar_early_farewell_choice(
                calculated, page, anchor)
            if (page.get('keys') == [0x3B2F, 0x3583]
                    and 0x3583 not in anchor.get('selectable_keys', ())):
                page = _calculated_kotar_farewell_choice(
                    self.levels, self.sdb, _LEVEL, self.nodes, page,
                    items_pak=self.items)

        display_keys = list(page.get('display_keys', page.get('keys', ())))
        line_by_key = dict(zip(calculated.get('keys', ()),
                               calculated.get('lines', ())))
        if (not display_keys or display_keys[0] != calculated['keys'][0]
                or any(key not in line_by_key for key in display_keys)
                or not page.get('selectable_keys')
                or len(display_keys) != len(page.get('lines', ()))):
            raise ValueError('Kotar terminal page lacks exact source-backed choices')

        source_lines = [line_by_key[key] for key in display_keys]
        presented_lines = list(source_lines)
        from dialogue_text import (UnsupportedDialogueToken,
                                   expand_native_lines, token_names)
        if any(token_names(line) for line in source_lines):
            captured_name = (
                anchor.get('captured_player_name') if anchor is not None else None)
            if (not captured_name or not any(
                    captured_name in text
                    for text in anchor.get('visible_text', ()))):
                raise ValueError(
                    'Kotar native anchor lacks its scoped captured display name')
            try:
                presented_lines = expand_native_lines(
                    source_lines, captured_name)
            except UnsupportedDialogueToken as error:
                raise ValueError(
                    'Kotar packaged dialogue text is not expandable: %s'
                    % error) from error

        if presentation is None or presentation.unsupported is not None:
            raise ValueError('Kotar page lacks a supported presentation scope')
        if retained_repeat:
            if not presentation.closed:
                raise ValueError('retained repeat requires a closed presentation')
        elif (delivery.generation != presentation.cached_id
              or delivery.generation != presentation.mirror_id):
            raise ValueError('Kotar page lacks synchronized presentation generations')
        presented_page = {**page, 'source_lines': source_lines,
                          'lines': presented_lines}
        next_delivery, header = delivery.page(
            calculated['keys'][0], calculated['keys'][1:])
        if presentation.receive(
                header, lambda _record: presented_page) != 'DISPLAYED':
            raise ValueError('shared presentation rejected the calculated Kotar page')
        return presented_page, next_delivery

    def _clock_status(self, stream):
        clock = self.clock
        print('Clock: %04u-%02u-%02u %02u:%02u:%02u.%03u (weekday %u) %s.'
              % (clock.year, clock.month, clock.day, clock.hour,
                 clock.minute, clock.second, clock.millisecond,
                 clock.weekday,
                 'running' if clock.active else 'held'), file=stream)

    def _clock_hold(self, stream):
        if not self.clock.active:
            print('Refused: the calculated clock is already held; '
                  'state unchanged.', file=stream)
            return False
        try:
            held = self.clock.hold_at(_tick_ms())
        except (OSError, ValueError) as error:
            print('Refused: clock hold failed (%s); state unchanged.'
                  % error, file=stream)
            return False
        self.clock = held
        self._clock_status(stream)
        return True

    def _clock_resume(self, stream):
        if self.clock.active:
            print('Refused: the calculated clock is already running; '
                  'state unchanged.', file=stream)
            return False
        try:
            resumed = self.clock.start(_tick_ms())
        except (OSError, ValueError) as error:
            print('Refused: clock resume failed (%s); state unchanged.'
                  % error, file=stream)
            return False
        self.clock = resumed
        self._clock_status(stream)
        return True

    def _rest(self, command, stream):
        parts = command.split()
        if len(parts) != 2 or parts[1] not in _REST_HOURS:
            print('Refused: use rest <%s>; state unchanged.'
                  % '|'.join(_REST_HOURS), file=stream)
            return
        if self.phase not in ('closed_initial', 'closed_repeat'):
            print('Refused: rest requires a settled dialogue close; '
                  'state unchanged.', file=stream)
            return
        if not self.clock.active:
            print('Refused: resume the calculated clock before resting; '
                  'state unchanged.', file=stream)
            return
        try:
            rested = self.clock.finish_rest(int(parts[1]), _tick_ms())
        except (OSError, ValueError) as error:
            print('Refused: rest failed (%s); state unchanged.' % error, file=stream)
            return
        self.clock = rested
        self._clock_status(stream)
        if self.life_regen is not None:
            healed = self.life_regen.advance_rest_hours(int(parts[1]))
            if healed > 0:
                print('LIFE regen (PORT_ONLY): +%d (now %d).'
                      % (healed, self.life_regen.life), file=stream)

    def _print_help(self, stream):
        print('Commands: a selectable row number, inspect [owned-reference], '
              'journal, dismiss, reenter, save, load, restart, clock, clock hold, clock resume, '
              'rest <' + '|'.join(_REST_HOURS) + '>, '
              'help, quit.', file=stream)
        print('Dismiss is PORT_ONLY and only available on the unanswered, effect-free initial page; '
              'reenter is available only after that dismissal.', file=stream)
        print('After the initial close, repeat starts the one supported retained repeat.',
              file=stream)
        print('Use save explicitly after a supported close; quit/EOF never autosave.',
              file=stream)
        print('Use load explicitly at a closed boundary to replace the live '
              'session with the configured checkpoint path; failures keep '
              'the old session unchanged.', file=stream)
        print('Use restart explicitly at a settled closed boundary to start '
              'a fresh calculated scenario in the same process; the earned '
              'checkpoint path is never overwritten by restart.', file=stream)
        print('Rest resolves at the nominal calendar deadline after a supported '
              'dialogue close with a running clock (PORT_ONLY).', file=stream)
        print('Checkpoint path: %s' % self.checkpoint_path, file=stream)
        print('All dialogue and state are PORT_ONLY/calculated; audio is disabled.',
              file=stream)

    def _save_checkpoint(self, stream):
        if self.page is not None:
            print('Refused: checkpoint requires closed dialogue; state unchanged.',
                  file=stream)
            return False
        try:
            path = _project_output_dir(self.checkpoint_path)
            updated_clock = self.clock.update(_tick_ms())
            # The terminal owns one nonvisual generation; the closed-profile
            # codec requires both presentation counters to match it.
            # No GUI object or active presentation is synthesized.
            session = KotarSessionCheckpoint(
                _LEVEL, self.phase, self.current_person_owner,
                dict(self.script_state), self.quests, self.diary, updated_clock,
                self.delivery, self.delivery.generation,
                self.delivery.generation)
            references = tuple(sorted({
                item.item_reference
                for item in session.current_person_owner.current_owner.items
            }))
            blobs = _kotar_checkpoint_resource_blobs(
                self.levels, self.scripts, self.sdb, self.items, references)
            length = save_checkpoint(path, session, blobs)
        except (OSError, ValueError, KeyError) as error:
            print('Refused: checkpoint not saved (%s); state unchanged.' % error,
                  file=stream)
            return False
        self.clock = updated_clock
        print('Saved %d-byte calculated Kotar session to %s '
              '(PORT_ONLY; not a native save).' % (length, path), file=stream)
        return True
    def _load_checkpoint(self, command, stream):
        words = command.split()
        if len(words) != 1:
            print('Refused: load takes no path argument; it reloads the '
                  'configured checkpoint path; state unchanged.', file=stream)
            return False
        if self.page is not None:
            print('Refused: load requires a closed dialogue page; '
                  'state unchanged.', file=stream)
            return False
        try:
            path = _project_output_dir(self.checkpoint_path)
            candidate = _kotar_checkpoint_candidate(path, _tick_ms())
            self._apply_checkpoint(candidate)
        except (OSError, ValueError, KeyError) as error:
            print('Checkpoint load refused: not loaded (%s); state unchanged.'
                  % error, file=stream)
            return False
        print('Loaded calculated Kotar session from %s '
              '(PORT_ONLY; not a native load).' % path, file=stream)
        return True


    def _print_page(self, stream):
        page = self.page
        print('PORT_ONLY / CALCULATED Kotar — L1_3; audio disabled.', file=stream)
        print('%s: %s' % (page['speaker'], page['lines'][0]), file=stream)
        selectable = set(page.get('selectable_keys', ()))
        calculated_only = set(page.get('calculated_only_selectable_keys', ()))
        for row, (key, text) in enumerate(
                zip(page['display_keys'][1:], page['lines'][1:]), 1):
            if key in calculated_only:
                kind = ' [calculated PORT_ONLY choice]'
            elif key in selectable:
                kind = ''
            else:
                kind = ' [not selectable]'
            print('%d) %s [reply 0x%X]%s' % (row, text, key, kind), file=stream)
        print('Enter a current selectable row number, or inspect/journal/help/quit.',
              file=stream)

    def _print_owner(self, stream):
        owner = self.current_person_owner
        if owner is None:
            print('Current owner unavailable.', file=stream)
            return
        current = owner.current_owner
        print('Current owner: %s (PORT_ONLY calculated binding).' % owner.person_name,
              file=stream)
        print('Money: %d' % current.money, file=stream)
        print('Item reference 1019 count: %d' % current.count_reference(1019),
              file=stream)
        if not current.items:
            print('Items: none.', file=stream)
        else:
            print('Items (kind/reference/amount):', file=stream)
            for item in current.items:
                try:
                    suffix = self._owned_row_name_suffix(item)
                except (OSError, KeyError, ValueError, AttributeError,
                        TypeError):
                    # The overview is read-only: any naming-producer fault
                    # degrades to the documented unavailable marker rather
                    # than dropping the raw row. BaseException (Keyboard
                    # Interrupt/SystemExit) still propagates.
                    suffix = ' [name unavailable]'
                print('  %d / %d / %d%s' % (
                    item.kind, item.item_reference, item.amount,
                    suffix), file=stream)
        try:
            from inventory import carried_weight
            total_units = carried_weight(current, self.items)
        except (OSError, KeyError, ValueError, AttributeError, TypeError):
            # Unknown aggregate stays explicit; never a silent partial total.
            print('Carried weight: unknown (weight source unavailable).',
                  file=stream)
        else:
            print('Carried weight: %.1f kg (maximum unsupported).'
                  % (total_units / 10.0), file=stream)

    def _owned_row_name_suffix(self, item):
        # Resource-derived name beside the raw row; unavailable names stay
        # explicit and never omit the row or fabricate a human name.
        try:
            display_name = item_catalog.resolve_item_display_name(
                self.sdb, item.kind, item.item_reference)
        except (OSError, KeyError, ValueError):
            return ' [name unavailable]'
        return ' [%s (%s)]' % (
            display_name.text, display_name.evidence_level)

    def _print_owned_item(self, reference, stream):
        owner = self.current_person_owner
        if owner is None:
            print('Refused: current owner unavailable; state unchanged.', file=stream)
            return

        matched = None
        for item in owner.current_owner.items:
            if item.item_reference == reference:
                if matched is not None:
                    print(
                        'Refused: item reference %d is ambiguous in the current owner; '
                        'state unchanged.' % reference, file=stream)
                    return
                matched = item
        if matched is None:
            print(
                'Refused: item reference %d is not present in the current owner; '
                'state unchanged.' % reference, file=stream)
            return

        print('Owned item inspection: PORT_ONLY guarded packaged-resource join.',
              file=stream)
        print('Owned item (kind/reference/amount): %d / %d / %d' % (
            matched.kind, matched.item_reference, matched.amount), file=stream)

        detail = None
        detail_failure = None
        try:
            detail = item_catalog.resolve_item_inspection_detail(
                self.sdb, matched.kind, matched.item_reference)
        except (OSError, KeyError) as error:
            detail_failure = 'source/read failure: %s' % error
        except ValueError as error:
            detail_failure = 'guarded resolver rejected detail: %s' % error

        display_name = detail.name if detail is not None else None
        name_failure = None
        if display_name is None:
            try:
                display_name = item_catalog.resolve_item_display_name(
                    self.sdb, matched.kind, matched.item_reference)
            except (OSError, KeyError) as error:
                name_failure = 'source/read failure: %s' % error
            except ValueError as error:
                name_failure = 'guarded resolver rejected name: %s' % error

        if display_name is None:
            print('Name unavailable: %s.' % name_failure, file=stream)
        else:
            print('Name: %s (%s).' % (
                display_name.text, display_name.evidence_level), file=stream)

        if detail is None:
            print('Description unavailable: %s.' % detail_failure, file=stream)
        else:
            print('Description: %s' % detail.description, file=stream)

        if display_name is None:
            return
        try:
            weight = item_catalog.resolve_item_weight(
                self.items, matched.item_reference)
        except (OSError, KeyError) as error:
            print('Weight unavailable: source/read failure: %s.' % error,
                  file=stream)
            return
        except ValueError as error:
            print('Weight unavailable: guarded resolver rejected record: %s.' %
                  error, file=stream)
            return
        if weight.raw_units == 0:
            return
        try:
            weight_line = item_catalog.resolve_item_weight_line(self.sdb, weight)
        except (OSError, KeyError) as error:
            print('Weight unavailable: source/read failure: %s.' % error,
                  file=stream)
        except ValueError as error:
            print('Weight unavailable: guarded resolver rejected template: %s.' %
                  error, file=stream)
        else:
            print(weight_line, file=stream)

    def _print_journal(self, stream):
        rows = self.diary.storyline_rows(self.catalog)
        print('Journal: this calculated session.', file=stream)
        if not rows:
            print('No registered Journal rows.', file=stream)
            return
        for row in rows:
            print('  key %d | %s | %s | value %d' % (
                row.key, row.date_text or 'date unavailable', row.title,
                row.partition_word), file=stream)
            for description in row.descriptions:
                print('    %s' % description, file=stream)

    def _close(self, calculated, stream):
        presentation = self._dialogue_presentation()
        if (self.page is None or self.delivery is None
                or not self.delivery.active or presentation.closed
                or presentation.unsupported is not None
                or presentation.content is not self.page
                or self.page.get('current_person_owner') is not self.current_person_owner
                or self.delivery.generation != presentation.cached_id
                or self.delivery.generation != presentation.mirror_id):
            raise ValueError('Kotar close lacks a synchronized active presentation')
        transition = prepare_calculated_kotar_close(
            admission=self.admission, delivery=self.delivery,
            calculated=calculated, clock=self.clock, quests=self.quests,
            catalog=self.catalog, tick_ms=_tick_ms())
        quests, diary, notifications = drain_calculated_quest_registrations(
            transition.quests, self.diary)
        if quests.pending or quests.roots != diary.roots:
            raise ValueError('Kotar terminal close did not settle its Journal registrations')
        if presentation.receive(
                transition.close_header, lambda _record: None) != 'CLEARED':
            raise ValueError('shared presentation did not clear the Kotar page')
        self.delivery = transition.delivery
        self.presentation_cached_id = presentation.cached_id
        self.presentation_mirror_id = presentation.mirror_id
        self.clock = transition.clock
        self.quests = quests
        self.diary = diary
        self.current_person_owner = transition.current_person_owner
        self.script_state = transition.script_state
        self.phase = transition.admission_phase
        self.page = None
        self.dialogue_index = None
        print('Session settled: %s (PORT_ONLY calculated); %d registrations drained.' % (
            self.phase, len(notifications)), file=stream)
    def _choose(self, row, stream):
        if self.page is None or self.phase not in ('initial', 'retained_repeat'):
            print('Refused: no active selectable dialogue page.', file=stream)
            return
        presentation = self._dialogue_presentation()
        if (self.delivery is None or not self.delivery.active
                or presentation.closed or presentation.unsupported is not None
                or presentation.content is not self.page
                or self.page.get('current_person_owner') is not self.current_person_owner
                or self.delivery.generation != presentation.cached_id
                or self.delivery.generation != presentation.mirror_id):
            print('Refused: current dialogue presentation is not synchronized; '
                  'state unchanged.', file=stream)
            return
        display_keys = self.page.get('display_keys', ())
        if type(row) is not int or row < 1 or row >= len(display_keys):
            print('Refused: row is not present on the current page.', file=stream)
            return
        selected = display_keys[row]
        if selected not in set(self.page.get('selectable_keys', ())):
            print('Refused: current row is not selectable; state unchanged.', file=stream)
            return
        print('Selected generated reply 0x%X (PORT_ONLY).' % selected, file=stream)

        calculated = _calculated_kotar_page(
            self.levels, self.sdb, _LEVEL, self.nodes,
            {**self.page, 'script_state': self.script_state},
            selected_reply_key=selected, audio_player=None,
            current_person_owner=self.current_person_owner,
            items_pak=self.items)
        if calculated['close_requested']:
            self._close(calculated, stream)
            return
        page, delivery = self._prepare_page(
            calculated, self.delivery, presentation=presentation)
        if self.admission == 'initial':
            self.dialogue_index = (self.dialogue_index or 0) + 1
        self.page = page
        self.delivery = delivery
        self.presentation_cached_id = presentation.cached_id
        self.presentation_mirror_id = presentation.mirror_id
        self.script_state = calculated['script_state']
        self.current_person_owner = calculated['current_person_owner']
        self._print_page(stream)
    def _start_repeat(self, stream):
        presentation = self._dialogue_presentation()
        if (self.phase != 'closed_initial' or self.delivery.active
                or self.quests.pending or self.quests.roots != self.diary.roots
                or not presentation.closed or presentation.unsupported is not None
                or self.delivery.generation != presentation.cached_id
                or self.delivery.generation != presentation.mirror_id):
            print('Refused: the supported settled repeat is unavailable; state unchanged.',
                  file=stream)
            return
        retained = dict(self.script_state)
        retained.update({'LastPhrase': 0, 'LastAnswer': 0})
        calculated = _calculated_retained_kotar_repeat(
            self.levels, self.sdb, _LEVEL, self.nodes, retained,
            audio_player=None, current_person_owner=self.current_person_owner,
            items_pak=self.items)
        page, delivery = self._prepare_page(
            calculated, DialogueDelivery(0, True), retained_repeat=True,
            presentation=presentation)
        self.admission = 'retained_repeat'
        self.dialogue_index = None
        self.phase = 'retained_repeat'
        self.page = page
        self.delivery = delivery
        self.presentation_cached_id = presentation.cached_id
        self.presentation_mirror_id = presentation.mirror_id
        self.script_state = calculated['script_state']
        self.current_person_owner = calculated['current_person_owner']
        self._print_page(stream)

    def _dialogue_guard_state(self):
        page = self.page
        return {
            'done': self.phase in ('closed_initial', 'closed_repeat'),
            'scene_changed': False,
            'walking': False,
            'dialogue_admission': self.admission,
            'dialogue_index': self.dialogue_index,
            'dialogue_page_kind': (
                'calculated' if page is not None
                and page.get('source') == 'CSCRIPT_CALCULATED' else None),
            'dialogue_reply_selected': (
                page is not None and page.get('selected_reply_key') is not None),
            'dialogue_page': page,
            'dialogue_delivery': self.delivery,
            'current_person_owner': self.current_person_owner,
        }

    def _dialogue_presentation(self):
        presentation = DialoguePresentation(
            self.presentation_cached_id, self.page)
        presentation.mirror_id = self.presentation_mirror_id
        return presentation

    def _dismiss(self, stream):
        state = self._dialogue_guard_state()
        presentation = self._dialogue_presentation()
        if not _kotar_initial_dismissal_ready(
                _LEVEL, state, presentation):
            print('Refused: dismiss needs the unanswered initial page; state unchanged.',
                  file=stream)
            return False
        snapshot = (
            self.current_person_owner, self.script_state, self.quests,
            self.diary, self.clock, self.delivery, self.admission,
            self.phase, self.page, self.dialogue_index,
            self.presentation_cached_id, self.presentation_mirror_id)
        try:
            next_delivery, header = self.delivery.dismiss_port_only()
            if presentation.receive(header, lambda _record: None) != 'CLEARED':
                raise ValueError('shared presentation did not clear the initial page')
        except (OSError, ValueError, KeyError, ConnectionError) as error:
            print('Refused: dismiss failed (%s); state unchanged.' % error, file=stream)
            return False
        self.delivery = next_delivery
        self.presentation_cached_id = presentation.cached_id
        self.presentation_mirror_id = presentation.mirror_id
        self.admission = 'dismissed_initial'
        self.page = None
        self.dialogue_index = None
        assert (self.current_person_owner, self.script_state, self.quests,
                self.diary, self.clock) == snapshot[:5], (
                    'dismiss mutated progression state')
        print(
            'Dismissed unanswered initial Kotar page (PORT_ONLY); '
            'owner/script/quest/diary/clock unchanged.', file=stream)
        return True

    def _reenter(self, stream):
        state = self._dialogue_guard_state()
        presentation = self._dialogue_presentation()
        if not _kotar_initial_reentry_ready(
                _LEVEL, state, presentation):
            print('Refused: reenter needs the dismissed-initial boundary; state unchanged.',
                  file=stream)
            return False
        try:
            calculated = _initial_kotar_page(
                self.levels, self.sdb, _LEVEL, self.nodes, self.script_state,
                audio_player=None, current_person_owner=self.current_person_owner,
                items_pak=self.items)
            if (calculated['current_person_owner'] is not self.current_person_owner
                    or calculated['script_state'] != self.script_state):
                raise ValueError('source reentry changed retained owner or script inputs')
            page, delivery = self._prepare_page(
                calculated, DialogueDelivery(self.delivery.generation, True),
                presentation=presentation)
        except (OSError, ValueError, KeyError) as error:
            print('Refused: %s; state unchanged.' % error, file=stream)
            return False
        self.page = page
        self.delivery = delivery
        self.presentation_cached_id = presentation.cached_id
        self.presentation_mirror_id = presentation.mirror_id
        self.script_state = calculated['script_state']
        self.current_person_owner = calculated['current_person_owner']
        self.admission = 'initial'
        self.dialogue_index = 0
        self._print_page(stream)
        return True


    def run(self, stdin=None, stdout=None):
        stdin = sys.stdin if stdin is None else stdin
        stdout = sys.stdout if stdout is None else stdout
        print('Admission: PORT_ONLY calculated L1_3 Kotar; no native actor or reply claim.',
              file=stdout)
        if self.resumed:
            print('Restored settled phase: %s.' % self.phase, file=stdout)
        print('Audio disabled. Only explicit save writes a checkpoint; quit/EOF never autosaves.',
              file=stdout)
        self._print_help(stdout)
        if self.page is not None:
            self._print_page(stdout)

        while True:
            prompt = 'choice> ' if self.page is not None else 'session> '
            stdout.write(prompt)
            stdout.flush()
            raw = stdin.readline()
            if raw == '':
                print('EOF: no further choice or command; no autosave performed.',
                      file=stdout)
                return 0
            command = raw.strip()
            if not command:
                print('Refused: enter a command or current row number.', file=stdout)
            elif command.casefold() in ('quit', 'exit'):
                print('Session closed; no autosave performed.', file=stdout)
                return 0
            elif command.casefold() == 'help':
                self._print_help(stdout)
            elif command.casefold() == 'inspect':
                self._print_owner(stdout)
                self._print_journal(stdout)
            elif command.split(maxsplit=1)[0].casefold() == 'inspect':
                parts = command.split()
                if (len(parts) == 2 and parts[1].isascii()
                        and parts[1].isdecimal() and len(parts[1]) <= 10):
                    reference = int(parts[1], 10)
                    if reference <= 0xffffffff:
                        self._print_owned_item(reference, stdout)
                    else:
                        print(
                            'Refused: owned-reference is outside the supported '
                            'unsigned 32-bit range; state unchanged.', file=stdout)
                else:
                    print(
                        'Refused: use inspect alone or inspect <owned-reference>; '
                        'state unchanged.', file=stdout)
            elif command.casefold() == 'journal':
                self._print_journal(stdout)
            elif command.casefold() == 'clock':
                self._clock_status(stdout)
            elif command.casefold() == 'clock hold':
                self._clock_hold(stdout)
            elif command.casefold() == 'clock resume':
                self._clock_resume(stdout)
            elif command.split(maxsplit=1)[0].casefold() == 'rest':
                self._rest(command, stdout)
            elif command.casefold() == 'save':
                self._save_checkpoint(stdout)
            elif command.split(maxsplit=1)[0].casefold() == 'load':
                self._load_checkpoint(command, stdout)
            elif command.casefold() == 'repeat':
                try:
                    self._start_repeat(stdout)
                except (OSError, ValueError, KeyError) as error:
                    print('Refused: %s; state unchanged.' % error, file=stdout)
            elif command.casefold() == 'dismiss':
                self._dismiss(stdout)
            elif command.casefold() == 'reenter':
                self._reenter(stdout)
            elif command.casefold() == 'restart':
                self._restart(stdout)
            else:
                try:
                    row = int(command, 10)
                except ValueError:
                    print('Refused: unknown command; state unchanged.', file=stdout)
                    continue
                try:
                    self._choose(row, stdout)
                except (OSError, ValueError, KeyError) as error:
                    print('Refused: %s; state unchanged.' % error, file=stdout)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Foreground-free PORT_ONLY calculated L1_3 Kotar line consumer.')
    parser.add_argument(
        '--checkpoint-path', default=None,
        help='project-local destination for explicit saves (default: %s)'
             % _DEFAULT_CHECKPOINT_PATH)
    parser.add_argument(
        '--resume-checkpoint',
        help='resume a validated settled PORT_ONLY Kotar checkpoint')
    parser.add_argument(
        '--native-save',
        help='validate a pinned native L1_3 save without publishing a session')
    parser.add_argument(
        '--play-native-save',
        help='publish a bounded closed-initial session from a pinned native L1_3 save')
    args = parser.parse_args(argv)
    if args.native_save is not None:
        try:
            state = read_native_l1_3_state(args.native_save)
        except (OSError, ValueError, KeyError) as error:
            print('Kotar terminal refused native save: %s' % error,
                  file=sys.stderr)
            return 2
        print('Native L1_3 save admitted as validation-only (PORT_ONLY): '
              'sha256=%s phase=%s vars=%s wallet=%s; omitted=%s; no session '
              'published and no native parity claimed.'
              % (state['sha256'], state['phase'], state['script_state'],
                 state['wallet'], ', '.join(state['omitted'])))
        return 0
    if args.play_native_save is not None:
        try:
            state = read_native_l1_3_state(args.play_native_save)
            session = KotarTerminalSession()
            session.start_native(state, sys.stdout)
        except (OSError, ValueError, KeyError) as error:
            print('Kotar terminal refused native play: %s' % error,
                  file=sys.stderr)
            return 2
        return session.run()
    checkpoint_path = args.checkpoint_path
    if checkpoint_path is None:
        checkpoint_path = args.resume_checkpoint or _DEFAULT_CHECKPOINT_PATH
    try:
        session = KotarTerminalSession(
            checkpoint_path=checkpoint_path,
            resume_checkpoint_path=args.resume_checkpoint)
    except (OSError, ValueError, KeyError) as error:
        print('Kotar terminal refused: %s' % error, file=sys.stderr)
        return 2
    return session.run()


if __name__ == '__main__':
    raise SystemExit(main())
