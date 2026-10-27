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

from dialogue_delivery import DialogueDelivery
from game_clock import GameClock
from host_data import pak_data_dir
from input_play import (
    _anchor_calculated_kotar_page, _calculated_kotar_early_farewell_choice,
    _calculated_kotar_farewell_choice, _calculated_kotar_page,
    _calculated_retained_kotar_repeat, _initial_kotar_page,
    _kotar_initial_world_inputs, _kotar_native_anchor_records,
    _kotar_script_nodes, _observed_kotar_pages)
from inventory import bind_fresh_hero_current_owner, initialize_fresh_hero_inventory
from kotar_session import (
    drain_calculated_quest_registrations, prepare_calculated_kotar_close)
from pak_reader import Pak
from quest_registration import DiaryRegistrations, QuestCatalog, QuestRegistrations

_LEVEL = 'l1_3'


def _tick_ms():
    return int(time.monotonic() * 1000) & 0xffffffff


class KotarTerminalSession:
    """One packaged-source Kotar run, including its owner and Journal state."""

    def __init__(self):
        if 'tkinter' in sys.modules:
            raise ValueError('terminal Kotar refuses a process that has imported Tk')

        data = pak_data_dir()
        self.levels = Pak(os.path.join(data, 'levels.pak'))
        self.scripts = Pak(os.path.join(data, 'scripts.pak'))
        self.sdb = Pak(os.path.join(data, 'sdb.pak'))
        self.items = Pak(os.path.join(data, 'items.pak'))
        self.nodes = _kotar_script_nodes(self.levels, self.scripts, _LEVEL)
        self.anchors = _kotar_native_anchor_records(
            _observed_kotar_pages(self.levels, self.sdb, _LEVEL))
        self.catalog = QuestCatalog.from_pak(self.sdb)
        self.current_person_owner = bind_fresh_hero_current_owner(
            initialize_fresh_hero_inventory(
                self.scripts, self.sdb, self.items, world_level=0, rng_seed=1))
        self.clock = GameClock.fresh(tick_ms=_tick_ms())
        self.quests = QuestRegistrations()
        self.diary = DiaryRegistrations()
        self.script_state = _kotar_initial_world_inputs(self.scripts)
        self.admission = 'initial'
        self.phase = 'initial'
        self.page = None

        calculated = _initial_kotar_page(
            self.levels, self.sdb, _LEVEL, self.nodes, self.script_state,
            audio_player=None, current_person_owner=self.current_person_owner,
            items_pak=self.items)
        self.page, self.delivery = self._prepare_page(
            calculated, DialogueDelivery(0, True))
        self.script_state = calculated['script_state']
        self.current_person_owner = calculated['current_person_owner']

    def _prepare_page(self, calculated, delivery, retained_repeat=False):
        if retained_repeat:
            page = calculated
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
        # The anchor controls supported rows; terminal wording always comes from
        # the active compiled calculation, never captured screenshot text.
        return ({**page, 'lines': [line_by_key[key] for key in display_keys]},
                delivery.page(calculated['keys'][0], calculated['keys'][1:])[0])

    def _print_help(self, stream):
        print('Commands: a selectable row number, inspect, journal, help, quit.',
              file=stream)
        print('After the initial close, repeat starts the one supported retained repeat.',
              file=stream)
        print('All dialogue and state are PORT_ONLY/calculated; audio is disabled.',
              file=stream)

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
                print('  %d / %d / %d' % (
                    item.kind, item.item_reference, item.amount), file=stream)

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
        transition = prepare_calculated_kotar_close(
            admission=self.admission, delivery=self.delivery,
            calculated=calculated, clock=self.clock, quests=self.quests,
            catalog=self.catalog, tick_ms=_tick_ms())
        quests, diary, notifications = drain_calculated_quest_registrations(
            transition.quests, self.diary)
        if quests.pending or quests.roots != diary.roots:
            raise ValueError('Kotar terminal close did not settle its Journal registrations')

        self.delivery = transition.delivery
        self.clock = transition.clock
        self.quests = quests
        self.diary = diary
        self.current_person_owner = transition.current_person_owner
        self.script_state = transition.script_state
        self.phase = transition.admission_phase
        self.page = None
        print('Session settled: %s (PORT_ONLY calculated); %d registrations drained.' % (
            self.phase, len(notifications)), file=stream)

    def _choose(self, row, stream):
        if self.page is None or self.phase not in ('initial', 'retained_repeat'):
            print('Refused: no active selectable dialogue page.', file=stream)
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

        page, delivery = self._prepare_page(calculated, self.delivery)
        self.page = page
        self.delivery = delivery
        self.script_state = calculated['script_state']
        self.current_person_owner = calculated['current_person_owner']
        self._print_page(stream)

    def _start_repeat(self, stream):
        if (self.phase != 'closed_initial' or self.delivery.active
                or self.quests.pending or self.quests.roots != self.diary.roots):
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
            calculated, DialogueDelivery(0, True), retained_repeat=True)
        self.admission = 'retained_repeat'
        self.phase = 'retained_repeat'
        self.page = page
        self.delivery = delivery
        self.script_state = calculated['script_state']
        self.current_person_owner = calculated['current_person_owner']
        self._print_page(stream)

    def run(self, stdin=None, stdout=None):
        stdin = sys.stdin if stdin is None else stdin
        stdout = sys.stdout if stdout is None else stdout
        print('Admission: PORT_ONLY calculated L1_3 Kotar; no native actor or reply claim.',
              file=stdout)
        print('Audio disabled. No save is written.', file=stdout)
        self._print_help(stdout)
        self._print_page(stdout)

        while True:
            prompt = 'choice> ' if self.page is not None else 'session> '
            stdout.write(prompt)
            stdout.flush()
            raw = stdin.readline()
            if raw == '':
                print('EOF: no further choice or command; session not saved.', file=stdout)
                return 0
            command = raw.strip()
            if not command:
                print('Refused: enter a command or current row number.', file=stdout)
            elif command.casefold() in ('quit', 'exit'):
                print('Session closed; no save was written.', file=stdout)
                return 0
            elif command.casefold() == 'help':
                self._print_help(stdout)
            elif command.casefold() == 'inspect':
                self._print_owner(stdout)
                self._print_journal(stdout)
            elif command.casefold() == 'journal':
                self._print_journal(stdout)
            elif command.casefold() == 'repeat':
                try:
                    self._start_repeat(stdout)
                except (OSError, ValueError, KeyError) as error:
                    print('Refused: %s; state unchanged.' % error, file=stdout)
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
    parser.parse_args(argv)
    try:
        session = KotarTerminalSession()
    except (OSError, ValueError, KeyError) as error:
        print('Kotar terminal refused: %s' % error, file=sys.stderr)
        return 2
    return session.run()


if __name__ == '__main__':
    raise SystemExit(main())
