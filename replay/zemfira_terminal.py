"""Foreground-free line consumer for the admitted calculated Zemfira D143 route.

Run with ``python -m replay.zemfira_terminal``. This is a bounded PORT_ONLY
consumer; it supports only explicit project-local RL_5 checkpoint saves and
fresh-process resumes, not native save or actor/reply behavior.
"""
import argparse
import copy
import json
import os
import sys

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_REPLAY = os.path.dirname(os.path.abspath(__file__))
if _REPLAY not in sys.path:
    sys.path.insert(0, _REPLAY)

from dialogue_delivery import DialogueDelivery
from dialogue_entry import (
    ZEMFIRA_DIALOGUE_MEMBER, ZEMFIRA_LEVEL, ZEMFIRA_PARTY_FLAG,
    ZEMFIRA_PERSON_ID, ZEMFIRA_RESOURCE, authored_dialogue,
    configured_area_save_rows, verify_ally_cross_reference,
    zemfira_entry_state, zemfira_target_hit, zemfira_target_marker,
)
from host_data import pak_data_dir
from interaction import DialoguePresentation
from pak_reader import Pak
from party import (
    ADD_TO_HERO_PARTY_NAME, REMOVE_FROM_HERO_PARTY_NAME,
    admitted_hero_party, native_party_result, AllyPolicyState,
    POLICY_CODES, POLICY_COMMAND, POLICY_NAMES,
)
from ground_movement import GroundMovement
import input_play

# These are the only published reply edges in this consumer. Other authored
# rows remain visible as source text, but are deliberately not offered.
_DO_NOT_FIGHT_CODE = POLICY_CODES['CMD_ALLY_DO_NOT_FIGHT']
_ALL_TARGET_CODE = POLICY_CODES['CMD_ALLY_ALL_TARGET']
_ORDER_REPLY_CODES = {
    4443: _ALL_TARGET_CODE,
    4462: _DO_NOT_FIGHT_CODE,
}
_ORDER_PAGE_CODES = {
    9741: _ALL_TARGET_CODE,
    4512: _DO_NOT_FIGHT_CODE,
}
_SUPPORTED_POLICY_COMMANDS = {
    code: {
        'command_id': POLICY_COMMAND,
        'person': ZEMFIRA_PERSON_ID,
        'policy': POLICY_NAMES[code],
    }
    for code in (_DO_NOT_FIGHT_CODE, _ALL_TARGET_CODE)
}
_EXPECTED_REPLIES = {
    886: (892, 6645, 4391),
    899: (900,),
    15090: (15088,),
    4394: (4443, 4462, 4502),
    4512: (568,),
    9741: (568,),
}
_OFFERED_REPLIES = {
    886: (6645, 4391),
    899: (900,),
    15090: (15088,),
    4394: (4443, 4462, 4502),
    4512: (568,),
    9741: (568,),
}
_DEFAULT_CHECKPOINT_PATH = os.path.join(
    _REPO, 'runs', 'port-checkpoints', 'zemfira-rl5-v1.json')

# Kept as module-level call edges so a bounded connection-only acceptance can
# disconnect and restore the exact shared producer without replacing it.
_calculated_zemfira_page = input_play._calculated_zemfira_page
apply_zemfira_branch = input_play.apply_zemfira_branch


class ZemfiraTerminalSession:
    """One configured RL_5 source/session projection, without a GUI or native save."""

    def __init__(self, checkpoint_path=None, resume_checkpoint_path=None):
        if 'tkinter' in sys.modules:
            raise ValueError('Zemfira terminal refuses a process that imported Tk')

        if checkpoint_path is None:
            checkpoint_path = (
                resume_checkpoint_path or _DEFAULT_CHECKPOINT_PATH)
        self.checkpoint_path = input_play._project_output_dir(checkpoint_path)
        resume_path = (
            input_play._project_output_dir(resume_checkpoint_path)
            if resume_checkpoint_path is not None else None)

        data = pak_data_dir()
        self.levels = Pak(os.path.join(data, 'levels.pak'))
        self.scripts = Pak(os.path.join(data, 'scripts.pak'))
        self.sdb = Pak(os.path.join(data, 'sdb.pak'))
        binding = authored_dialogue(self.levels, self.scripts)
        if (binding.get('person_id') != ZEMFIRA_PERSON_ID
                or binding.get('appearance_resource') != ZEMFIRA_RESOURCE
                or binding.get('dialogue_member') != ZEMFIRA_DIALOGUE_MEMBER):
            raise ValueError('configured level person does not bind the admitted D143 graph')
        verify_ally_cross_reference(self.scripts)
        self.hero_party_members = admitted_hero_party(
            self.levels, ZEMFIRA_LEVEL, ZEMFIRA_PERSON_ID).members
        self.zemfira_session_state = None
        self.zemfira_policies = None
        self.zemfira_policy_result = None
        self.zemfira_decisions = None
        self.delivery = None
        self.presentation = DialoguePresentation(None)
        self.page = None
        self.offered_keys = ()
        self.save_rows = None
        self.entry_count = 0
        self._reentry_kind = None
        self._resume_boundary = False
        self.resumed = False
        self.movement = GroundMovement(use_native_occupancy=True)
        self._follow_ground_band_height = min(
            630, self.movement.scenario['viewport_extent'][1])
        self._movement_now_ms = 0

        if resume_path is None:
            self._enter(initial=True)
        else:
            self._restore_checkpoint(resume_path)

    @staticmethod
    def _checkpoint_reentry_kind(party_members, session_overrides,
                                 policies, policy_flags):
        members = tuple(party_members)
        if members not in ((), (ZEMFIRA_PERSON_ID,)):
            raise ValueError('checkpoint roster is outside the supported boundary')
        policy_state = dict(policies)
        flag_state = dict(policy_flags)
        policy_code = policy_state.get(ZEMFIRA_PERSON_ID)
        if (policy_state != {ZEMFIRA_PERSON_ID: policy_code}
                or policy_code not in (_DO_NOT_FIGHT_CODE, _ALL_TARGET_CODE)):
            raise ValueError('checkpoint must retain a supported named ally order')
        if policy_code == _DO_NOT_FIGHT_CODE:
            if flag_state != {ZEMFIRA_PERSON_ID: 1}:
                raise ValueError('code-0 checkpoint must retain its supported flag 1')
        elif flag_state not in ({}, {ZEMFIRA_PERSON_ID: 1}):
            raise ValueError('code-1 checkpoint may retain only supported flag 1')

        overrides = dict(session_overrides)
        if not overrides:
            if members != (ZEMFIRA_PERSON_ID,):
                raise ValueError('checkpoint roster is outside the supported boundary')
            return 'authored_return'
        if (set(overrides) == {'L23_zevfira_povtor'}
                and type(overrides['L23_zevfira_povtor']) is float
                and overrides['L23_zevfira_povtor'] == 4.0):
            if members:
                raise ValueError('checkpoint roster is outside the supported boundary')
            return 'party_repeat'
        if (set(overrides) == {
                'L23_zevfira_povtor', ZEMFIRA_PARTY_FLAG}
                and type(overrides['L23_zevfira_povtor']) is float
                and overrides['L23_zevfira_povtor'] == 4.0
                and type(overrides[ZEMFIRA_PARTY_FLAG]) is float
                and overrides[ZEMFIRA_PARTY_FLAG] == 2.0):
            return 'party_repeat'
        if (set(overrides) in ({'L23_zevfira_povtor'},
                               {'L23_zevfira_povtor', ZEMFIRA_PARTY_FLAG})
                and type(overrides['L23_zevfira_povtor']) is float
                and overrides['L23_zevfira_povtor'] == 10.0
                and (ZEMFIRA_PARTY_FLAG not in overrides
                     or (type(overrides[ZEMFIRA_PARTY_FLAG]) is float
                         and overrides[ZEMFIRA_PARTY_FLAG] == 2.0))):
            if members != (ZEMFIRA_PERSON_ID,):
                raise ValueError('checkpoint roster is outside the supported boundary')
            return 'reunion'
        raise ValueError('checkpoint overrides are outside the supported close boundaries')

    def _checkpoint_candidate(self, path):
        from rl5_checkpoint import load_checkpoint

        restored = load_checkpoint(
            path,
            lambda: input_play._rl5_checkpoint_resource_blobs(
                self.movement.native_snapshot_id))
        configured_members = admitted_hero_party(
            self.levels, ZEMFIRA_LEVEL, ZEMFIRA_PERSON_ID).members
        if (len(configured_members) != 1
                or tuple(restored.party_members)
                not in ((), configured_members)):
            raise ValueError('checkpoint roster differs from the admitted RL_5 roster')
        reentry_kind = self._checkpoint_reentry_kind(
            restored.party_members, restored.session_overrides,
            restored.policies, restored.policy_flags)
        rows = configured_area_save_rows('RL_5')
        if (zemfira_entry_state(rows)[ZEMFIRA_PARTY_FLAG]
                != native_party_result(configured_members)):
            raise ValueError('configured party flag disagrees with the admitted roster')
        candidate_movement = GroundMovement(use_native_occupancy=True)
        candidate_movement.restore_position(
            restored.world_position, restored.float_world, restored.camera,
            restored.heading, restored.camera_follow_enabled)
        if (tuple(candidate_movement.controlled.world_position)
                != tuple(restored.world_position)
                or tuple(candidate_movement.controlled.float_world)
                != tuple(restored.float_world)
                or tuple(candidate_movement.current_cell) != tuple(restored.cell)
                or tuple(candidate_movement.camera) != tuple(restored.camera)
                or candidate_movement.heading != restored.heading
                or candidate_movement.camera_follow_enabled
                is not restored.camera_follow_enabled):
            raise ValueError('movement restore did not apply the complete checkpoint position')
        policies = AllyPolicyState(
            dict(restored.policies), dict(restored.policy_flags))
        # Re-derive live-only derivations from the RESTORED state, exactly as
        # the production branch step does: no command just ran, so no result
        # is retained; member decisions are re-evaluated from stored policy.
        # Idempotent for supported boundaries (code0 flag is already 1;
        # code1 evaluation is a no-op).
        decisions = {}
        for person in tuple(restored.party_members):
            policies = policies.evaluate(person)
            readback = policies.readback(person)
            if readback.get('decision_supported'):
                decisions[person] = readback['decision']
        return {
            'movement': candidate_movement,
            'party_members': tuple(restored.party_members),
            'session_overrides': dict(restored.session_overrides),
            'policies': policies,
            'policy_result': None,
            'decisions': decisions,
            'save_rows': rows,
            'reentry_kind': reentry_kind,
        }

    def _apply_checkpoint(self, candidate):
        self.movement = candidate['movement']
        self.hero_party_members = candidate['party_members']
        self.zemfira_session_state = candidate['session_overrides']
        self.zemfira_policies = candidate['policies']
        self.zemfira_policy_result = candidate['policy_result']
        self.zemfira_decisions = candidate['decisions']
        self.save_rows = candidate['save_rows']
        self.delivery = DialogueDelivery(0, False)
        self.presentation = DialoguePresentation(None)
        self.page = None
        self.offered_keys = ()
        self.entry_count = 0
        self._movement_now_ms = 0
        self._reentry_kind = candidate['reentry_kind']
        self._resume_boundary = True
        self.resumed = True

    def _restore_checkpoint(self, path):
        self._apply_checkpoint(self._checkpoint_candidate(path))


    def _checkpoint_session(self):
        if (self.page is not None or self.delivery is None
                or self.delivery.active or not self.presentation.closed):
            raise ValueError('checkpoint requires closed dialogue')
        if (self.movement.moving or self.movement.turning
                or self.movement.route_error is not None):
            raise ValueError('checkpoint requires settled movement')

        policies = {}
        flags = {}
        stored = self.zemfira_policies
        if stored is not None:
            if not isinstance(stored, AllyPolicyState):
                raise ValueError('checkpoint ally state has an unsupported representation')
            # Read the named member even while removed; never filter retained
            # policy or state-flag data through the current roster.
            code = stored.policy_of(ZEMFIRA_PERSON_ID)
            flag = stored.flag_of(ZEMFIRA_PERSON_ID)
            if code is not None:
                policies[ZEMFIRA_PERSON_ID] = int(code)
            if flag is not None:
                flags[ZEMFIRA_PERSON_ID] = int(flag)

        session = {
            'camera': tuple(int(value) for value in self.movement.camera),
            'world_position': tuple(
                int(value) for value in self.movement.controlled.world_position),
            'float_world': tuple(self.movement.controlled.float_world),
            'cell': tuple(int(value) for value in self.movement.current_cell),
            'heading': int(self.movement.heading),
            'camera_follow_enabled': self.movement.camera_follow_enabled,
            'party_members': list(self.hero_party_members or ()),
            'session_overrides': dict(self.zemfira_session_state or {}),
            'policies': policies,
            'policy_flags': flags,
        }
        reentry_kind = self._checkpoint_reentry_kind(
            session['party_members'], session['session_overrides'],
            session['policies'], session['policy_flags'])
        if reentry_kind != self._reentry_kind:
            raise ValueError('checkpoint requires a supported source-close boundary')
        return session

    def _save_checkpoint(self, stream):
        before = self.snapshot()
        try:
            session = self._checkpoint_session()
            from rl5_checkpoint import save_checkpoint
            blobs = input_play._rl5_checkpoint_resource_blobs(
                self.movement.native_snapshot_id)
            path = input_play._project_output_dir(self.checkpoint_path)
            length = save_checkpoint(path, session, blobs)
        except (OSError, ValueError, KeyError) as error:
            detail = ('state unchanged' if self.snapshot() == before else
                      'state changed unexpectedly')
            print('Checkpoint refused: not saved (%s); %s.' % (error, detail),
                  file=stream)
            return False
        print('Saved %d-byte calculated RL_5 session to %s '
              '(PORT_ONLY; not a native save).' % (length, path), file=stream)
        return True

    def _restart_session(self, command, stream):
        """Prepare the configured fresh RL_5 session privately, publish atomically.

        RE-C096. All fallible fresh inputs, the initial source page/text/effect
        validation and the fresh lifecycle are prepared on private candidates;
        the live session is published only once complete. Old mutable objects
        are never carried into the new run: policy/flags/overrides, reentry,
        resume, driver-clock and route diagnostics are cleared, and fresh page
        and delivery/presentation generations agree. Restart is not Load: it
        never reads the checkpoint file.
        """
        before = self.snapshot()
        if len(command.split()) != 1:
            detail = ('restart state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Refused: restart takes no argument; %s.' % detail, file=stream)
            return False
        if (self.page is not None or self.delivery is None
                or self.delivery.active or not self.presentation.closed):
            detail = ('restart state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Refused: restart requires a closed dialogue page; %s.' % detail,
                  file=stream)
            return False
        if (self.movement.moving or self.movement.turning
                or self.movement.route_error is not None):
            detail = ('restart state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Refused: restart requires settled movement; %s.' % detail,
                  file=stream)
            return False
        try:
            data = input_play._rl5_fresh_restart_data(
                'rl_5', self.movement.native_snapshot_id,
                (self.levels, self.scripts, self.sdb), self.movement)
        except (OSError, ValueError, KeyError) as error:
            detail = ('restart state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Restart refused: fresh session not prepared (%s); %s.'
                  % (error, detail), file=stream)
            return False
        # RE-C096 r2: run the whole fresh entry on a private scratch sibling
        # through the same `_enter` contract as startup; the live session is
        # untouched until the complete fresh page/lifecycle is ready, then a
        # single non-fallible transplant publishes it. No rollback needed.
        scratch = copy.copy(self)
        scratch.movement = data['movement']
        scratch.delivery = DialogueDelivery(0, False)
        scratch.presentation = data['dialogue_presentation']
        scratch.page = None
        scratch.offered_keys = ()
        scratch.entry_count = 0
        scratch.resumed = False
        scratch._reentry_kind = None
        scratch._resume_boundary = False
        scratch._movement_now_ms = 0
        scratch.save_rows = None
        scratch._commit_effect_candidate(dict(data['session_fields']))
        try:
            scratch._enter(initial=True, stream=None)
        except (OSError, ValueError, KeyError) as error:
            detail = ('restart state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Restart refused: fresh initial page not published (%s); %s.'
                  % (error, detail), file=stream)
            return False
        self.movement = scratch.movement
        self._commit_effect_candidate(scratch._effect_candidate())
        self.save_rows = scratch.save_rows
        self.delivery = scratch.delivery
        self.presentation = scratch.presentation
        self.page = scratch.page
        self.offered_keys = scratch.offered_keys
        self.entry_count = scratch.entry_count
        self.resumed = False
        self._reentry_kind = scratch._reentry_kind
        self._resume_boundary = scratch._resume_boundary
        self._movement_now_ms = 0
        print('Restarted the configured calculated RL_5 session '
              '(PORT_ONLY; not a native New Game).', file=stream)
        self._print_page(stream)
        return True

    def _load_checkpoint(self, command, stream):
        before = self.snapshot()
        words = command.split()
        if len(words) != 1:
            detail = ('load state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Refused: load takes no path argument; it reloads the '
                  'configured checkpoint path; %s.' % detail, file=stream)
            return False
        if (self.page is not None or self.delivery is None
                or self.delivery.active or not self.presentation.closed):
            detail = ('load state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Refused: load requires a closed dialogue page; %s.' % detail,
                  file=stream)
            return False
        if (self.movement.moving or self.movement.turning
                or self.movement.route_error is not None):
            detail = ('load state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Refused: load requires settled movement; %s.' % detail,
                  file=stream)
            return False
        try:
            candidate = self._checkpoint_candidate(self.checkpoint_path)
        except (OSError, ValueError, KeyError) as error:
            detail = ('load state changed unexpectedly' if self.snapshot() != before
                      else 'state unchanged')
            print('Checkpoint load refused: not loaded (%s); %s.' % (error, detail),
                  file=stream)
            return False
        self._apply_checkpoint(candidate)
        print('Loaded calculated RL_5 session from %s '
              '(PORT_ONLY; not a native load).' % self.checkpoint_path,
              file=stream)
        return True


    def _effect_candidate(self):
        return {
            'zemfira_session_state': self.zemfira_session_state,
            'hero_party_members': self.hero_party_members,
            'zemfira_policies': self.zemfira_policies,
            'zemfira_policy_result': self.zemfira_policy_result,
            'zemfira_decisions': self.zemfira_decisions,
        }

    def _commit_effect_candidate(self, candidate):
        self.zemfira_session_state = candidate['zemfira_session_state']
        self.hero_party_members = candidate['hero_party_members']
        self.zemfira_policies = candidate['zemfira_policies']
        self.zemfira_policy_result = candidate['zemfira_policy_result']
        self.zemfira_decisions = candidate['zemfira_decisions']

    def _copy_presentation(self):
        copied = DialoguePresentation(
            self.presentation.cached_id, self.presentation.content)
        copied.mirror_id = self.presentation.mirror_id
        copied.unsupported = self.presentation.unsupported
        return copied

    @staticmethod
    def _party_signature(calculated):
        return tuple((command.get('command_id'), command.get('person'),
                      command.get('result'))
                     for command in calculated.get('party_commands', ()))

    @staticmethod
    def _writes_signature(calculated):
        return tuple((name, value)
                     for name, value in calculated.get('state_writes', ()))

    @staticmethod
    def _has_supported_policy_command(calculated, expected_code):
        expected = _SUPPORTED_POLICY_COMMANDS.get(expected_code)
        return (expected is not None
                and tuple(calculated.get('policy_commands', ())) == (expected,))

    @classmethod
    def _require_bounded_effects(cls, calculated, expected_policy_code=None):
        policies = tuple(calculated.get('policy_commands', ()))
        if (calculated.get('item_commands')
                or calculated.get('deferred_commands')
                or (policies and (
                    expected_policy_code is None
                    or not cls._has_supported_policy_command(
                        calculated, expected_policy_code)))):
            raise ValueError('dialogue branch leaves the bounded party route')
        if calculated.get('audio_playbacks'):
            raise ValueError('audio playback is outside the terminal consumer')

    @classmethod
    def _published_page(cls, calculated):
        if calculated.get('source') != 'CSCRIPT_CALCULATED':
            raise ValueError('dialogue page is not generated from the packaged CScript')
        keys = calculated.get('keys')
        if not isinstance(keys, (list, tuple)) or not keys:
            raise ValueError('calculated dialogue page has no authored phrase key')
        phrase = keys[0]
        expected_policy_code = _ORDER_PAGE_CODES.get(phrase)
        cls._require_bounded_effects(calculated, expected_policy_code)
        if (expected_policy_code is not None
                and not cls._has_supported_policy_command(
                    calculated, expected_policy_code)):
            raise ValueError('authored order page lacks its supported policy command')
        replies = tuple(keys[1:])
        if replies != _EXPECTED_REPLIES.get(phrase):
            raise ValueError('calculated dialogue page is outside the admitted route')
        if tuple(calculated.get('display_keys', ())) != tuple(keys):
            raise ValueError('calculated dialogue display keys do not match the source page')
        if tuple(calculated.get('selectable_keys', ())) != replies:
            raise ValueError('calculated dialogue selectable keys do not match its source rows')
        if (len(calculated.get('source_lines', ())) != len(keys)
                or len(calculated.get('lines', ())) != len(keys)
                or any(not isinstance(line, str)
                       for line in calculated.get('source_lines', ()))
                or any(not isinstance(line, str)
                       for line in calculated.get('lines', ()))):
            raise ValueError('calculated dialogue text does not resolve one-to-one')
        offered = _OFFERED_REPLIES[phrase]
        if any(key not in replies for key in offered):
            raise ValueError('bounded route offers a reply absent from the current page')
        return {**calculated, 'offered_keys': offered}

    def _validate_entry_effects(self, page, initial, reentry_kind=None):
        calculated = page
        if calculated.get('close_requested'):
            raise ValueError('dialogue entry unexpectedly requested close')
        phrase = calculated['keys'][0]
        if initial:
            expected_writes = ()
            expected_party = ()
        elif reentry_kind in ('authored_return', 'reunion') and phrase == 886:
            expected_writes = ()
            expected_party = ()
        elif reentry_kind == 'party_repeat' and phrase == 15090:
            expected_writes = ((ZEMFIRA_PARTY_FLAG, 2.0),)
            expected_party = ((ADD_TO_HERO_PARTY_NAME, ZEMFIRA_PERSON_ID,
                               native_party_result((ZEMFIRA_PERSON_ID,))),)
        else:
            raise ValueError('re-entry page differs from its supported close route')
        if self._writes_signature(calculated) != expected_writes:
            raise ValueError('dialogue entry writes exceed its admitted effect')
        if self._party_signature(calculated) != expected_party:
            raise ValueError('dialogue entry party effect differs from its admitted result')

    def _enter(self, initial=False, stream=None):
        if self.page is not None or (self.delivery is not None and self.delivery.active):
            raise ValueError('re-entry requires a closed dialogue; state unchanged')
        reentry_kind = self._reentry_kind
        if not initial:
            if self.entry_count < 1 and not self._resume_boundary:
                raise ValueError('re-entry requires a prior admitted page')
            if reentry_kind not in ('authored_return', 'party_repeat',
                                    'reunion'):
                raise ValueError('re-entry requires a supported source close')
            if (reentry_kind == 'party_repeat'
                    and (self.zemfira_session_state or {}).get(
                        'L23_zevfira_povtor') != 4.0):
                raise ValueError('party re-entry requires the session repeat value 4.0')

        rows = configured_area_save_rows('RL_5')
        entry_state = zemfira_entry_state(rows)
        if initial and entry_state[ZEMFIRA_PARTY_FLAG] != native_party_result(
                self.hero_party_members):
            raise ValueError('configured party flag disagrees with the admitted roster')
        calculated = _calculated_zemfira_page(
            self.scripts, self.sdb, rows, last_phrase=0.0,
            state_overrides=self.zemfira_session_state,
            party_members=self.hero_party_members or ())
        page = self._published_page(calculated)
        self._validate_entry_effects(page, initial, reentry_kind)

        # Prepare effects, generation and presentation on private candidates;
        # only publish after every source/format/effect/delivery check succeeds.
        candidate = self._effect_candidate()
        apply_zemfira_branch(candidate, calculated)
        delivery = DialogueDelivery(0, True)
        next_delivery, header = delivery.page(page['keys'][0], page['keys'][1:])
        presentation = self._copy_presentation()
        if presentation.receive(header, lambda _record: page) != 'DISPLAYED':
            raise ValueError('calculated Zemfira entry page was not displayed')

        self._commit_effect_candidate(candidate)
        self.delivery = next_delivery
        self.presentation = presentation
        self.page = page
        self.offered_keys = page['offered_keys']
        self.save_rows = rows
        self.entry_count += 1
        self._resume_boundary = False
        if reentry_kind in ('authored_return', 'reunion'):
            self._reentry_kind = None
        if stream is not None:
            self._print_page(stream)

    def _validate_reply_result(self, selected, calculated):
        expected_policy_code = _ORDER_REPLY_CODES.get(selected)
        self._require_bounded_effects(
            calculated, expected_policy_code=expected_policy_code)
        keys = tuple(calculated.get('keys', ()))
        if selected == 6645:
            if (calculated.get('close_requested')
                    or keys != (899, 900)
                    or self._writes_signature(calculated)
                    or self._party_signature(calculated)):
                raise ValueError('topic 6645 did not produce the admitted 899 page')
            return 'page'
        if selected == 4391:
            if (calculated.get('close_requested')
                    or keys != (4394, 4443, 4462, 4502)
                    or self._writes_signature(calculated)
                    or self._party_signature(calculated)):
                raise ValueError('reply 4391 did not produce the admitted 4394 page')
            return 'page'
        if selected == 4443:
            if (tuple(self.page['keys']) != (4394, 4443, 4462, 4502)
                    or calculated.get('close_requested')
                    or keys != (9741, 568)
                    or self._writes_signature(calculated)
                    or self._party_signature(calculated)
                    or not self._has_supported_policy_command(
                        calculated, _ALL_TARGET_CODE)):
                raise ValueError('reply 4443 did not produce its bounded policy page')
            return 'page'
        if selected == 4462:
            if (tuple(self.page['keys']) != (4394, 4443, 4462, 4502)
                    or calculated.get('close_requested')
                    or keys != (4512, 568)
                    or self._writes_signature(calculated)
                    or self._party_signature(calculated)
                    or not self._has_supported_policy_command(
                        calculated, _DO_NOT_FIGHT_CODE)):
                raise ValueError('reply 4462 did not produce its authored acknowledgement')
            return 'page'
        if selected == 568:
            if (tuple(self.page['keys']) not in ((9741, 568), (4512, 568))
                    or not calculated.get('close_requested')
                    or keys
                    or self._writes_signature(calculated)
                    or self._party_signature(calculated)):
                raise ValueError('reply 568 did not produce the admitted source close')
            return 'close'
        if selected == 4502:
            if (tuple(self.page['keys']) != (4394, 4443, 4462, 4502)
                    or not calculated.get('close_requested')
                    or keys
                    or self._writes_signature(calculated)
                    or self._party_signature(calculated)):
                raise ValueError('reply 4502 did not produce the authored no-effect close')
            return 'close'
        if selected == 900:
            expected_writes = (('L23_zevfira_povtor', 4.0),)
            expected_party = ((REMOVE_FROM_HERO_PARTY_NAME, ZEMFIRA_PERSON_ID,
                               native_party_result(())),)
            if (not calculated.get('close_requested')
                    or keys
                    or self._writes_signature(calculated) != expected_writes
                    or self._party_signature(calculated) != expected_party):
                raise ValueError('reply 900 did not produce the admitted remove/write/close result')
            return 'close'
        if selected == 15088:
            expected_writes = (('L23_zevfira_povtor', 10.0),)
            if (tuple(self.page['keys']) != (15090, 15088)
                    or not calculated.get('close_requested')
                    or keys
                    or self._writes_signature(calculated) != expected_writes
                    or self._party_signature(calculated)):
                raise ValueError('reply 15088 did not produce the admitted reunion write/close result')
            return 'close'
        raise ValueError('selected reply is outside the bounded dialogue route')

    @staticmethod
    def _validate_applied_policy(candidate, previous_policy_state, expected_code):
        stored = candidate.get('zemfira_policies')
        if (not isinstance(stored, AllyPolicyState)
                or stored is previous_policy_state):
            raise ValueError('shared ally-policy effect did not update stored state')
        person = ZEMFIRA_PERSON_ID
        previous_flag = (previous_policy_state.flag_of(person)
                         if isinstance(previous_policy_state, AllyPolicyState)
                         else None)
        expected_flag = (1 if expected_code == _DO_NOT_FIGHT_CODE
                         else previous_flag)
        expected_readback = ('NO_POLICY' if expected_code == _DO_NOT_FIGHT_CODE
                             else 'POLICY_SET')
        expected_name = POLICY_NAMES[expected_code]
        expected_decision = ('FLEE' if expected_code == _DO_NOT_FIGHT_CODE
                             else None)
        readback = stored.readback(person)
        if (stored.flag_of(person) != expected_flag
                or readback.get('readback') != expected_readback
                or readback.get('policy_code') != expected_code
                or readback.get('policy_name') != expected_name
                or readback.get('state_flag') != expected_flag
                or readback.get('decision') != expected_decision
                or readback.get('decision_supported')
                is not (expected_code == _DO_NOT_FIGHT_CODE)):
            raise ValueError('stored ally-policy reader did not confirm the bounded order')
        decisions = candidate.get('zemfira_decisions') or {}
        if expected_decision is not None:
            if decisions.get(person) != expected_decision:
                raise ValueError(
                    'stored ally-policy decision differs from its supported result')
        elif person in decisions:
            raise ValueError(
                'stored ally-policy decision differs from its supported result')

    def _choose(self, row, stream):
        if (self.page is None or self.delivery is None or not self.delivery.active
                or self.presentation.closed):
            print('Refused: no active selectable dialogue page; state unchanged.',
                  file=stream)
            return
        replies = tuple(self.page['keys'][1:])
        if type(row) is not int or row < 1 or row > len(replies):
            print('Refused: row is not present on the current page; state unchanged.',
                  file=stream)
            return
        selected = replies[row - 1]
        if selected not in self.offered_keys:
            print('Refused: current row is outside the bounded supported route; '
                  'state unchanged.', file=stream)
            return

        try:
            calculated = _calculated_zemfira_page(
                self.scripts, self.sdb, self.save_rows,
                last_phrase=self.page['keys'][0], last_answer=selected,
                state_overrides=self.zemfira_session_state,
                party_members=self.hero_party_members or ())
            transition = self._validate_reply_result(selected, calculated)
            candidate = self._effect_candidate()
            previous_policy_state = candidate['zemfira_policies']
            if transition == 'close':
                next_delivery, header = self.delivery.close()
                presentation = self._copy_presentation()
                if presentation.receive(header, lambda _record: None) != 'CLEARED':
                    raise ValueError('calculated Zemfira close did not clear the presentation')
                next_page = None
                next_offered = ()
            else:
                next_page = self._published_page(calculated)
                next_delivery, header = self.delivery.page(
                    next_page['keys'][0], next_page['keys'][1:])
                presentation = self._copy_presentation()
                if presentation.receive(
                        header, lambda _record: next_page) != 'DISPLAYED':
                    raise ValueError('calculated Zemfira page was not displayed')
                next_offered = next_page['offered_keys']
            # This is the shared Tk/terminal effect producer. It stages all
            # branch writes before it updates only the private candidate.
            apply_zemfira_branch(candidate, calculated)
            if selected in _ORDER_REPLY_CODES:
                self._validate_applied_policy(
                    candidate, previous_policy_state,
                    _ORDER_REPLY_CODES[selected])
        except (OSError, ValueError, KeyError) as error:
            print('Refused: %s; state unchanged.' % error, file=stream)
            return

        self._commit_effect_candidate(candidate)
        self.delivery = next_delivery
        self.presentation = presentation
        self.page = next_page
        self.offered_keys = next_offered
        if transition == 'close':
            if selected == 900:
                self._reentry_kind = 'party_repeat'
            elif selected == 15088:
                self._reentry_kind = 'reunion'
            else:
                self._reentry_kind = 'authored_return'
        print('Applied generated reply 0x%X (PORT_ONLY calculated).' % selected,
              file=stream)
        if self.page is None:
            print('Session settled: reply 0x%X closed the calculated page; '
                  'native close parity is not claimed.' % selected, file=stream)
        else:
            self._print_page(stream)

    def _dismiss(self, stream):
        if (self.page is None or self.delivery is None or not self.delivery.active
                or self.presentation.closed):
            print('Refused: no active page to dismiss; state unchanged.', file=stream)
            return
        try:
            next_delivery, header = self.delivery.dismiss_port_only()
            presentation = self._copy_presentation()
            if presentation.receive(header, lambda _record: None) != 'CLEARED':
                raise ValueError('PORT_ONLY dismissal did not clear the presentation')
        except (OSError, ValueError, KeyError) as error:
            print('Refused: %s; state unchanged.' % error, file=stream)
            return
        self.delivery = next_delivery
        self.presentation = presentation
        self.page = None
        self.offered_keys = ()
        print('Page dismissed by explicit PORT_ONLY policy; native close behavior '
              'is unknown.', file=stream)

    def _policy_inspection(self):
        stored = self.zemfira_policies
        reader_state = (stored if isinstance(stored, AllyPolicyState)
                        else AllyPolicyState())
        code = reader_state.policy_of(ZEMFIRA_PERSON_ID)
        return {
            'person': ZEMFIRA_PERSON_ID,
            'status': 'stored' if code is not None else 'unknown',
            'active_in_roster': ZEMFIRA_PERSON_ID in tuple(
                self.hero_party_members or ()),
            'policy_code': code,
            'policy_name': POLICY_NAMES.get(code) if code is not None else None,
            'state_flag': reader_state.flag_of(ZEMFIRA_PERSON_ID),
            'readback': reader_state.readback(ZEMFIRA_PERSON_ID),
        }

    def _movement_snapshot(self):
        mover = self.movement
        return {
            'controlled_entity_id': mover.controlled.entity_id,
            'world_position': mover.controlled.world_position,
            'float_world': mover.controlled.float_world,
            'current_cell': mover.current_cell,
            'next_cell': mover.next_cell,
            'destination': mover.destination,
            'route': tuple(mover.route),
            'route_index': mover.route_index,
            'intermediate_target': mover.intermediate_target,
            'velocity': mover.velocity,
            'moving': mover.moving,
            'turning': mover.turning,
            'heading': mover.heading,
            'tick_ms': mover.tick_ms,
            'tick_clock': mover.tick_clock,
            'driver_clock_ms': self._movement_now_ms,
            'camera': mover.camera,
            'camera_follow_enabled': mover.camera_follow_enabled,
            'route_retry': mover.route_retry,
            'turn_target': mover._turn_target,
            'turn_sign': mover._turn_sign,
            'next_world': mover._next_world,
            'stop_world': mover._stop_world,
            'cell_pending': mover._cell_pending,
            'snapshot_id': (
                (mover.native_snapshot_id or
                 'movement759-distinct-detour-command')
                if mover.use_native_occupancy else None),
        }


    def snapshot(self):
        page = self.page or {}
        content = self.presentation.content
        rows = self.save_rows or {}
        return {
            'session_state': (None if self.zemfira_session_state is None else
                              dict(self.zemfira_session_state)),
            'party_members': tuple(self.hero_party_members or ()),
            'policy_state': self._policy_inspection(),
            'policy_result': (None if self.zemfira_policy_result is None else
                              dict(self.zemfira_policy_result)),
            'decisions': dict(self.zemfira_decisions or {}),
            'movement': self._movement_snapshot(),
            'save_inputs': {
                'L23_zevfira_povtor': rows.get('L23_zevfira_povtor'),
                ZEMFIRA_PARTY_FLAG: rows.get(ZEMFIRA_PARTY_FLAG),
            },
            'entry_count': self.entry_count,
            'reentry_kind': self._reentry_kind,
            'delivery': (None if self.delivery is None else {
                'generation': self.delivery.generation,
                'active': self.delivery.active,
            }),
            'presentation': {
                'cached_id': self.presentation.cached_id,
                'mirror_id': self.presentation.mirror_id,
                'closed': self.presentation.closed,
                'content': copy.deepcopy(content),
                'content_keys': (tuple(content.get('keys', ()))
                                 if isinstance(content, dict) else ()),
                'unsupported': self.presentation.unsupported,
            },
            'page': copy.deepcopy(self.page),
            'page_keys': tuple(page.get('keys', ())),
            'page_source_lines': tuple(page.get('source_lines', ())),
            'page_lines': tuple(page.get('lines', ())),
            'page_selectable_keys': tuple(page.get('selectable_keys', ())),
            'offered_keys': tuple(self.offered_keys),
        }

    def _print_help(self, stream):
        print('Commands: a current offered row, inspect, talk <viewport-x> '
              '<viewport-y>, dismiss, walk <viewport-x> <viewport-y>, '
              'pan <dx> <dy>, follow on|off, save, load, restart, help, quit.', file=stream)
        print('walk uses unscaled viewport pixels and requires a closed dialogue; '
              'it synchronously advances the captured mover.', file=stream)
        print('pan uses signed unscaled viewport/world-pixel deltas. follow is '
              'opt-in, uses the unobscured min(630, viewport height) band, and '
              'manual pan disables it. Camera commands require a closed dialogue.',
              file=stream)
        print('talk uses unscaled current-camera coordinates, requires a closed, '
              'settled supported boundary, and hits only the current PORT_ONLY '
              'marker; dismiss is explicitly PORT_ONLY.', file=stream)
        print('Use save explicitly at a supported settled close; quit/EOF never save.',
              file=stream)
        print('Use load explicitly at a closed, settled boundary to replace the '
              'live session with the configured checkpoint path; failures keep '
              'the old session unchanged.', file=stream)
        print('Use restart explicitly at a closed, settled boundary to replace the '
              'live session with the configured fresh session (PORT_ONLY; never '
              'reads the checkpoint); failures keep the old session unchanged.', file=stream)
        print('Checkpoint path: %s (PORT_ONLY; not a native save).' %
              self.checkpoint_path, file=stream)
        print('Audio is disabled.', file=stream)

    def _print_page(self, stream):
        page = self.page
        print('PORT_ONLY / CALCULATED Zemfira D143; audio disabled.', file=stream)
        print('Speaker label: %s (authored level label; native speaker attribution '
              'is not claimed).' % page['speaker'], file=stream)
        print('Phrase 0x%X: %s' % (page['keys'][0], page['lines'][0]), file=stream)
        for row, (key, text) in enumerate(
                zip(page['keys'][1:], page['lines'][1:]), 1):
            kind = (' [calculated PORT_ONLY choice]'
                    if key in self.offered_keys else
                    ' [not offered: outside the bounded supported route]')
            print('%d) %s [reply 0x%X]%s' % (row, text, key, kind), file=stream)
        print('Name source: %s; raw source lines are retained separately.' %
              page.get('hero_name_source', 'unavailable'), file=stream)
        print('Enter a current offered row, or inspect/talk/dismiss after close; '
              'walk/pan/follow require a closed dialogue; help/quit.', file=stream)

    def _print_inspection(self, stream):
        session = self.zemfira_session_state or {}
        print('Inspection: current calculated session; read-only.', file=stream)
        print('Persisted RL_5 inputs: L23_zevfira_povtor=%r, HeroHasParty=%r.' % (
            self.save_rows.get('L23_zevfira_povtor'),
            self.save_rows.get(ZEMFIRA_PARTY_FLAG)), file=stream)
        print('Session overrides: %s.' % dict(sorted(session.items())), file=stream)
        print('Session L23_zevfira_povtor=%s; HeroHasParty=%s.' % (
            session.get('L23_zevfira_povtor', '<not overridden>'),
            session.get(ZEMFIRA_PARTY_FLAG, '<not overridden>')), file=stream)
        members = tuple(self.hero_party_members or ())
        print('Admitted party roster: %s (companion count %d).' % (
            ', '.join(members) if members else 'empty', len(members)), file=stream)
        print('Stored policy/readback: %s.' % json.dumps(
            self._policy_inspection(), ensure_ascii=False, sort_keys=True),
              file=stream)
        print('Movement (read-only): %s.' % json.dumps(
            self._movement_snapshot(), ensure_ascii=False, sort_keys=True),
              file=stream)
        print('Target marker (PORT_ONLY; derived from current camera): %s.' %
              json.dumps(
                  zemfira_target_marker(self.movement.camera),
                  ensure_ascii=False, sort_keys=True), file=stream)
        print('Movement diagnostic (not gameplay state): %s.' %
              (self.movement.route_error or 'none'), file=stream)
        print('Delivery: active=%s generation=%s; presentation closed=%s '
              'cached_id=%s mirror_id=%s.' % (
                  self.delivery.active if self.delivery else None,
                  self.delivery.generation if self.delivery else None,
                  self.presentation.closed, self.presentation.cached_id,
                  self.presentation.mirror_id), file=stream)
        if self.page is None:
            print('Current page: none; offered keys: none.', file=stream)
        else:
            print('Current page keys: %s; calculated selectable keys: %s; '
                  'offered keys: %s.' % (
                      tuple(self.page['keys']),
                      tuple(self.page.get('selectable_keys', ())),
                      tuple(self.offered_keys)), file=stream)

        page = self.page
        page_payload = (None if page is None else {
            'keys': tuple(page.get('keys', ())),
            'source_lines': tuple(page.get('source_lines', ())),
            'presented_lines': tuple(page.get('lines', ())),
            'offered_keys': tuple(self.offered_keys),
        })
        print('Current page payload: %s' % json.dumps(
            page_payload, ensure_ascii=False, sort_keys=True), file=stream)

    def _refuse_talk_command(self, before, reason, stream):
        detail = ('state unchanged' if self.snapshot() == before else
                  'state changed unexpectedly')
        print('Refused: %s; %s.' % (reason, detail), file=stream)

    def _talk(self, command, stream):
        before = self.snapshot()
        parts = command.split()
        if len(parts) != 3 or parts[0].casefold() != 'talk':
            self._refuse_talk_command(
                before, 'use "talk <viewport-x> <viewport-y>"', stream)
            return

        coordinates = []
        for token in parts[1:]:
            digits = token[1:] if token[:1] in ('-', '+') else token
            if (not token.isascii() or len(token) > 11
                    or not digits or not digits.isdecimal()):
                self._refuse_talk_command(
                    before, 'talk coordinates must be signed decimal integers',
                    stream)
                return
            coordinates.append(int(token, 10))

        x, y = coordinates
        width, height = self.movement.scenario['viewport_extent']
        if not (0 <= x < width and 0 <= y < height):
            self._refuse_talk_command(
                before, 'coordinates outside the captured %dx%d viewport'
                % (width, height), stream)
            return
        if (self.page is not None or self.delivery is None
                or self.delivery.active or not self.presentation.closed
                or self.movement.moving or self.movement.turning
                or self.movement.route_error is not None):
            self._refuse_talk_command(
                before, 'talk requires a closed, settled supported boundary',
                stream)
            return
        try:
            hit = zemfira_target_hit(x, y, self.movement.camera)
        except (OSError, ValueError, KeyError) as error:
            self._refuse_talk_command(
                before, 'current target check failed (%s)' % error, stream)
            return
        if not hit:
            self._refuse_talk_command(
                before, 'point misses the current target marker', stream)
            return
        try:
            self._enter(stream=stream)
        except (OSError, ValueError, KeyError) as error:
            self._refuse_talk_command(
                before, 'target entry failed (%s)' % error, stream)

    def _refuse_camera_command(self, before, reason, stream):
        detail = ('state unchanged' if self.snapshot() == before else
                  'state changed unexpectedly')
        print('Refused: %s; %s.' % (reason, detail), file=stream)

    def _camera_command(self, command, stream):
        before = self.snapshot()
        if (self.page is not None
                or (self.delivery is not None and self.delivery.active)
                or not self.presentation.closed):
            self._refuse_camera_command(
                before, 'camera command requires a closed dialogue page', stream)
            return

        parts = command.split()
        kind = parts[0].casefold()
        if kind == 'pan':
            if len(parts) != 3:
                self._refuse_camera_command(
                    before, 'use "pan <dx> <dy>" with signed decimal pixel deltas',
                    stream)
                return
            deltas = []
            for token in parts[1:]:
                digits = token[1:] if token[:1] in ('-', '+') else token
                if (not token.isascii() or len(token) > 11
                        or not digits or not digits.isdecimal()):
                    self._refuse_camera_command(
                        before, 'pan deltas must be signed decimal integers',
                        stream)
                    return
                deltas.append(int(token, 10))
            try:
                self.movement.pan_camera(*deltas)
            except (OSError, ValueError, KeyError) as error:
                self._refuse_camera_command(
                    before, 'camera command failed (%s)' % error, stream)
                return
        else:
            if (len(parts) != 2
                    or parts[1].casefold() not in ('on', 'off')):
                self._refuse_camera_command(
                    before, 'use "follow on" or "follow off"', stream)
                return
            enabled = parts[1].casefold() == 'on'
            try:
                self.movement.set_camera_follow(
                    enabled, self._follow_ground_band_height)
            except (OSError, ValueError, KeyError) as error:
                self._refuse_camera_command(
                    before, 'camera command failed (%s)' % error, stream)
                return

        movement = self._movement_snapshot()
        print('Camera command complete (PORT_ONLY): camera=%s; follow=%s; '
              'state_changed=%s.' % (
                  movement['camera'],
                  'on' if movement['camera_follow_enabled'] else 'off',
                  self.snapshot() != before), file=stream)

    def _walk(self, command, stream):
        if (self.page is not None
                or (self.delivery is not None and self.delivery.active)
                or not self.presentation.closed):
            print('Refused: movement requires a closed dialogue page; '
                  'state unchanged.', file=stream)
            return
        parts = command.split()
        if len(parts) != 3 or parts[0].casefold() != 'walk':
            print('Refused: use "walk <viewport-x> <viewport-y>"; '
                  'state unchanged.', file=stream)
            return
        coordinates = []
        for token in parts[1:]:
            digits = token[1:] if token[:1] in ('-', '+') else token
            if (not token.isascii() or len(token) > 11
                    or not digits or not digits.isdecimal()):
                print('Refused: walk coordinates must be signed decimal '
                      'integers; state unchanged.', file=stream)
                return
            coordinates.append(int(token, 10))

        x, y = coordinates
        width, height = self.movement.scenario['viewport_extent']
        inside_viewport = 0 <= x < width and 0 <= y < height
        command_before = self._movement_snapshot()
        try:
            accepted = self.movement.command_screen(
                x, y, self._movement_now_ms)
        except (OSError, ValueError, KeyError) as error:
            changed = self._movement_snapshot() != command_before
            detail = ('movement state changed unexpectedly' if changed
                      else 'state unchanged')
            print('Refused: movement command failed (%s); %s.' %
                  (error, detail), file=stream)
            return
        command_after = self._movement_snapshot()
        if not accepted:
            if command_after != command_before:
                print('Refused: movement API changed state unexpectedly; '
                      'state retained as observed, no arrival claimed.',
                      file=stream)
            else:
                reason = (
                    'coordinates outside the captured %dx%d viewport'
                    % (width, height) if not inside_viewport else
                    self.movement.route_error or
                    'captured movement inputs reject this destination')
                print('Refused: %s; movement state unchanged.' % reason,
                      file=stream)
            return
        if command_after == command_before:
            print('No walk started: command already targets the current cell; '
                  'movement unchanged, no arrival claimed.', file=stream)
            return

        target = self.movement.destination
        if not self.movement.moving and not self.movement.turning:
            print('No walk needed: entity %d already occupies %s; '
                  'no arrival claimed.' %
                  (self.movement.controlled.entity_id,
                   self.movement.current_cell), file=stream)
            return

        start_float = self.movement.controlled.float_world
        intermediate = None
        for _ in range(10000):
            self._movement_now_ms += 16
            self.movement.advance(self._movement_now_ms)
            self.movement.update_camera_follow(
                self._follow_ground_band_height)
            if (intermediate is None and self.movement.moving
                    and self.movement.controlled.float_world != start_float):
                intermediate = self._movement_snapshot()
            if not self.movement.moving and not self.movement.turning:
                break
        else:
            print('Walk did not settle within the bounded synchronous advance; '
                  'movement state retained, no arrival claimed.', file=stream)
            return

        if (self.movement.current_cell != tuple(target)
                or self.movement.route_error is not None):
            print('Walk stopped before the requested destination; '
                  'movement state retained, no arrival claimed.', file=stream)
            return
        if intermediate is None:
            print('Walk intermediate state: not observed.', file=stream)
        else:
            print('Walk intermediate state (PORT_ONLY): %s' % json.dumps(
                intermediate, ensure_ascii=False, sort_keys=True), file=stream)
        print('Walk settled arrival (PORT_ONLY): %s' % json.dumps(
            self._movement_snapshot(), ensure_ascii=False, sort_keys=True),
              file=stream)

    def run(self, stdin=None, stdout=None):
        stdin = sys.stdin if stdin is None else stdin
        stdout = sys.stdout if stdout is None else stdout
        print('Admission: configured RL_5 save, packaged Zemfira D143 and party '
              'input; movement is selected HERO projection ID 1, not the '
              'Zemfira/speaker.', file=stdout)
        print('PORT_ONLY calculated session; no Tk, audio, game process or native '
              'save writes.', file=stdout)
        if self.resumed:
            print('Checkpoint resumed at a fresh closed boundary; delivery, '
                  'entry counter, movement tick clock and route diagnostics start '
                  'fresh.', file=stdout)
        self._print_help(stdout)
        if self.page is not None:
            self._print_page(stdout)

        while True:
            stdout.write('choice> ' if self.page is not None else 'session> ')
            stdout.flush()
            raw = stdin.readline()
            if raw == '':
                print('EOF: no further choice or command; no implicit checkpoint '
                      'save performed.', file=stdout)
                return 0
            command = raw.strip()
            if not command:
                print('Refused: enter a command or current row number.', file=stdout)
            elif command.casefold() in ('quit', 'exit'):
                print('Session closed; no implicit checkpoint save performed.',
                      file=stdout)
                return 0
            elif command.casefold() == 'help':
                self._print_help(stdout)
            elif command.casefold() == 'inspect':
                self._print_inspection(stdout)
            elif command.casefold() == 'dismiss':
                self._dismiss(stdout)
            elif command.casefold() == 'save':
                self._save_checkpoint(stdout)
            elif command.split(maxsplit=1)[0].casefold() == 'load':
                self._load_checkpoint(command, stdout)
            elif command.split(maxsplit=1)[0].casefold() == 'restart':
                self._restart_session(command, stdout)
            elif command.split(maxsplit=1)[0].casefold() == 'walk':
                self._walk(command, stdout)
            elif command.split(maxsplit=1)[0].casefold() in ('pan', 'follow'):
                self._camera_command(command, stdout)
            elif command.split(maxsplit=1)[0].casefold() == 'talk':
                self._talk(command, stdout)
            elif command.isascii() and command.isdecimal() and len(command) <= 10:
                self._choose(int(command, 10), stdout)
            else:
                print('Refused: unknown command; state unchanged.', file=stdout)

def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Foreground-free PORT_ONLY calculated Zemfira D143 consumer.')
    parser.add_argument(
        '--checkpoint-path', default=None,
        help='project-local destination for explicit saves (default: %s)'
             % _DEFAULT_CHECKPOINT_PATH)
    parser.add_argument(
        '--resume-checkpoint',
        help='resume a validated settled PORT_ONLY RL_5 checkpoint')
    args = parser.parse_args(argv)
    checkpoint_path = args.checkpoint_path
    if checkpoint_path is None:
        checkpoint_path = args.resume_checkpoint or _DEFAULT_CHECKPOINT_PATH
    try:
        session = ZemfiraTerminalSession(
            checkpoint_path=checkpoint_path,
            resume_checkpoint_path=args.resume_checkpoint)
    except (OSError, ValueError, KeyError) as error:
        print('Zemfira terminal refused: %s' % error, file=sys.stderr)
        return 2
    return session.run()


if __name__ == '__main__':
    raise SystemExit(main())
