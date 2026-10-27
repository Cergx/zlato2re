"""Foreground-free line consumer for the admitted calculated Zemfira D143 route.

Run with ``python -m replay.zemfira_terminal``. This is a bounded PORT_ONLY
consumer; it does not admit a native actor/reply, play audio, or persist state.
"""
import argparse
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
    zemfira_entry_state,
)
from host_data import pak_data_dir
from interaction import DialoguePresentation
from pak_reader import Pak
from party import (
    ADD_TO_HERO_PARTY_NAME, REMOVE_FROM_HERO_PARTY_NAME,
    admitted_hero_party, native_party_result,
)
import input_play

# These are the only published reply edges in this consumer. Other authored
# rows remain visible as source text, but are deliberately not offered.
_EXPECTED_REPLIES = {
    886: (892, 6645, 4391),
    899: (900,),
    15090: (15088,),
}
_OFFERED_REPLIES = {
    886: (6645,),
    899: (900,),
    15090: (),
}

# Kept as module-level call edges so a bounded connection-only acceptance can
# disconnect and restore the exact shared producer without replacing it.
_calculated_zemfira_page = input_play._calculated_zemfira_page
apply_zemfira_branch = input_play.apply_zemfira_branch


class ZemfiraTerminalSession:
    """One configured RL_5 source/session projection, without a GUI or save."""

    def __init__(self):
        if 'tkinter' in sys.modules:
            raise ValueError('Zemfira terminal refuses a process that imported Tk')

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
        self._enter(initial=True)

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
    def _require_bounded_effects(calculated):
        if (calculated.get('item_commands')
                or calculated.get('policy_commands')
                or calculated.get('deferred_commands')):
            raise ValueError('dialogue branch leaves the bounded party route')
        if calculated.get('audio_playbacks'):
            raise ValueError('audio playback is outside the terminal consumer')

    @classmethod
    def _published_page(cls, calculated):
        cls._require_bounded_effects(calculated)
        if calculated.get('source') != 'CSCRIPT_CALCULATED':
            raise ValueError('dialogue page is not generated from the packaged CScript')
        keys = calculated.get('keys')
        if not isinstance(keys, (list, tuple)) or not keys:
            raise ValueError('calculated dialogue page has no authored phrase key')
        phrase = keys[0]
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

    def _validate_entry_effects(self, page, initial):
        calculated = page
        if calculated.get('close_requested'):
            raise ValueError('dialogue entry unexpectedly requested close')
        phrase = calculated['keys'][0]
        if initial:
            expected_writes = ()
            expected_party = ()
        elif phrase == 15090:
            expected_writes = ((ZEMFIRA_PARTY_FLAG, 2.0),)
            expected_party = ((ADD_TO_HERO_PARTY_NAME, ZEMFIRA_PERSON_ID,
                               native_party_result((ZEMFIRA_PERSON_ID,))),)
        else:
            raise ValueError('only the initial and admitted party re-entry pages are supported')
        if self._writes_signature(calculated) != expected_writes:
            raise ValueError('dialogue entry writes exceed its admitted effect')
        if self._party_signature(calculated) != expected_party:
            raise ValueError('dialogue entry party effect differs from its admitted result')

    def _enter(self, initial=False, stream=None):
        if self.page is not None or (self.delivery is not None and self.delivery.active):
            raise ValueError('re-entry requires a closed dialogue; state unchanged')
        if not initial:
            if (self.entry_count < 1
                    or (self.zemfira_session_state or {}).get(
                        'L23_zevfira_povtor') != 4.0):
                raise ValueError('the supported re-entry requires the session repeat value 4.0')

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
        self._validate_entry_effects(page, initial)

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
        if stream is not None:
            self._print_page(stream)

    def _validate_reply_result(self, selected, calculated):
        self._require_bounded_effects(calculated)
        if selected == 6645:
            if (calculated.get('close_requested')
                    or tuple(calculated.get('keys', ())) != (899, 900)
                    or self._writes_signature(calculated)
                    or self._party_signature(calculated)):
                raise ValueError('topic 6645 did not produce the admitted 899 page')
            return 'page'
        if selected == 900:
            expected_writes = (('L23_zevfira_povtor', 4.0),)
            expected_party = ((REMOVE_FROM_HERO_PARTY_NAME, ZEMFIRA_PERSON_ID,
                               native_party_result(())),)
            if (not calculated.get('close_requested')
                    or tuple(calculated.get('keys', ()))
                    or self._writes_signature(calculated) != expected_writes
                    or self._party_signature(calculated) != expected_party):
                raise ValueError('reply 900 did not produce the admitted remove/write/close result')
            return 'close'
        raise ValueError('selected reply is outside the bounded topic→900 route')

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
        except (OSError, ValueError, KeyError) as error:
            print('Refused: %s; state unchanged.' % error, file=stream)
            return

        self._commit_effect_candidate(candidate)
        self.delivery = next_delivery
        self.presentation = presentation
        self.page = next_page
        self.offered_keys = next_offered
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

    def snapshot(self):
        page = self.page or {}
        content = self.presentation.content
        rows = self.save_rows or {}
        return {
            'session_state': (None if self.zemfira_session_state is None else
                              dict(self.zemfira_session_state)),
            'party_members': tuple(self.hero_party_members or ()),
            'policy_state': repr(self.zemfira_policies),
            'policy_result': repr(self.zemfira_policy_result),
            'decisions': dict(self.zemfira_decisions or {}),
            'save_inputs': {
                'L23_zevfira_povtor': rows.get('L23_zevfira_povtor'),
                ZEMFIRA_PARTY_FLAG: rows.get(ZEMFIRA_PARTY_FLAG),
            },
            'entry_count': self.entry_count,
            'delivery': (None if self.delivery is None else {
                'generation': self.delivery.generation,
                'active': self.delivery.active,
            }),
            'presentation': {
                'cached_id': self.presentation.cached_id,
                'mirror_id': self.presentation.mirror_id,
                'closed': self.presentation.closed,
                'content_keys': (tuple(content.get('keys', ()))
                                 if isinstance(content, dict) else ()),
                'unsupported': self.presentation.unsupported,
            },
            'page_keys': tuple(page.get('keys', ())),
            'page_source_lines': tuple(page.get('source_lines', ())),
            'page_lines': tuple(page.get('lines', ())),
            'page_selectable_keys': tuple(page.get('selectable_keys', ())),
            'offered_keys': tuple(self.offered_keys),
        }

    def _print_help(self, stream):
        print('Commands: a current offered row number, inspect, reenter, dismiss, '
              'help, quit.', file=stream)
        print('reenter is available only after the supported 900 session write; '
              'dismiss is explicitly PORT_ONLY.', file=stream)
        print('Audio is disabled. Quit and EOF do not save or persist this session.',
              file=stream)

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
        print('Enter a current offered row, or inspect/reenter/dismiss/help/quit.',
              file=stream)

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

    def run(self, stdin=None, stdout=None):
        stdin = sys.stdin if stdin is None else stdin
        stdout = sys.stdout if stdout is None else stdout
        print('Admission: configured RL_5 save, packaged Zemfira D143 and admitted '
              'party record; no native actor/reply claim.', file=stdout)
        print('PORT_ONLY calculated session; no Tk, audio, game process or save writes.',
              file=stdout)
        self._print_help(stdout)
        self._print_page(stdout)

        while True:
            stdout.write('choice> ' if self.page is not None else 'session> ')
            stdout.flush()
            raw = stdin.readline()
            if raw == '':
                print('EOF: no further choice or command; no persistence performed.',
                      file=stdout)
                return 0
            command = raw.strip()
            if not command:
                print('Refused: enter a command or current row number.', file=stdout)
            elif command.casefold() in ('quit', 'exit'):
                print('Session closed; no persistence performed.', file=stdout)
                return 0
            elif command.casefold() == 'help':
                self._print_help(stdout)
            elif command.casefold() == 'inspect':
                self._print_inspection(stdout)
            elif command.casefold() == 'dismiss':
                self._dismiss(stdout)
            elif command.casefold() == 'reenter':
                try:
                    self._enter(stream=stdout)
                except (OSError, ValueError, KeyError) as error:
                    print('Refused: %s; state unchanged.' % error, file=stdout)
            elif command.isascii() and command.isdecimal() and len(command) <= 10:
                self._choose(int(command, 10), stdout)
            else:
                print('Refused: unknown command; state unchanged.', file=stdout)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Foreground-free PORT_ONLY calculated Zemfira D143 consumer.')
    parser.parse_args(argv)
    try:
        session = ZemfiraTerminalSession()
    except (OSError, ValueError, KeyError) as error:
        print('Zemfira terminal refused: %s' % error, file=sys.stderr)
        return 2
    return session.run()


if __name__ == '__main__':
    raise SystemExit(main())
