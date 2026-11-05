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
    open              re-open the target (source-derived reentry)
    help / quit       help, or close the session (EOF also exits cleanly)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_REPLAY = os.path.dirname(os.path.abspath(__file__))
if _REPLAY not in sys.path:
    sys.path.insert(0, _REPLAY)

from dialogue_delivery import DialogueDelivery  # noqa: E402
from dialogue_entry import (DialogueEntryError,  # noqa: E402
                            configured_area_save_inputs, level_person_names)
from interaction import DialoguePresentation  # noqa: E402
from host_data import pak_data_dir  # noqa: E402
import input_play  # noqa: E402
from pak_reader import Pak  # noqa: E402
import placed_dialogue  # noqa: E402

DEFAULT_LEVEL = 'l93_4'
DEFAULT_TARGET = (103, 122)
POLICY = ('PORT_ONLY calculated placed dialogue; the packaged page, replies, '
          'carried variables and text are real. Native actor admission, '
          'proximity, movement, timing, audio and native RNG are not claimed.')


class PlacedTerminalRefused(RuntimeError):
    """A command the live session cannot perform; published state is unchanged."""


class PlacedTerminalSession:
    """One placed conversation with its committed overrides and publication."""

    def __init__(self, level=DEFAULT_LEVEL, target=DEFAULT_TARGET,
                 area_key='RL_5', pak_dir=None, publish=None,
                 scripts_pak=None, levels_pak=None):
        if 'tkinter' in sys.modules:
            raise ValueError(
                'the placed terminal refuses a process that has imported Tk')
        data = pak_dir or pak_data_dir()
        self.level = level
        self.target = tuple(target)
        self.levels = levels_pak or Pak(os.path.join(data, 'levels.pak'))
        # The paks are injectable so a test can prove the missing-source refusal
        # without touching the configured archives.
        self.scripts = scripts_pak or Pak(os.path.join(data, 'scripts.pak'))
        _sdb, self.texts = input_play.dialogue_phrase_texts()
        self.rows, self.counts = configured_area_save_inputs(area_key)
        self.session = input_play.placed_session_inputs(area_key)
        self.persons = level_person_names(self.levels)
        self.seed = input_play.PORT_ONLY_RANDOM_SEED
        self.presentation = DialoguePresentation(None)
        self.delivery = DialogueDelivery(0, True)
        self.view = None
        self.committed = {}            # carried overrides, accepted transitions only
        self.closed_view = None
        self.last_reply = None
        self.published = None          # (phrase_key, reply_keys) after publication
        self.last_clear_header = None  # the Client-shaped retirement record
        self.publish = publish or placed_dialogue.present_placed_dialogue

    # -- source / identity -------------------------------------------------
    def identity(self):
        person = None
        if self.view is not None:
            person = self.view.get('person_id')
        return {
            'level': self.level,
            'target': list(self.target),
            'area_key': 'RL_5',
            'seed': self.seed,
            'person_id': person,
            'policy': POLICY,
        }

    # -- evaluation (private) ---------------------------------------------
    def _evaluate(self, overrides):
        """Evaluate a page privately; nothing published or committed here."""
        return placed_dialogue.open_placed_dialogue(
            self.levels, self.scripts, self.texts, self.level, self.target,
            self.rows,
            person_parameters={'REPUTATION': float(
                {name: value for name, value, _flags in self.rows}['slava'])},
            item_counts=self.counts,
            state_overrides=overrides or None,
            **self.session)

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
            raise PlacedTerminalRefused('publication failed: %s' % exc)
        # Only after the publication succeeded do the live handles move.
        self.presentation = candidate_presentation
        self.delivery = next_delivery
        self.published = (candidate.get('phrase_key'),
                          tuple(candidate.get('reply_keys') or ()))
        return candidate

    # -- commands ----------------------------------------------------------
    def open(self):
        if self.view is not None:
            raise PlacedTerminalRefused('a page is already open')
        candidate = self._evaluate(dict(self.committed))
        if candidate is None:
            # No page AND no effects: the graph ended without anything to show.
            self.closed_view = {'kind': 'closed_without_page'}
            self._retire()
            return self.closed_view
        if candidate.get('kind') == 'placed_close':
            self.closed_view = candidate
            self._commit(candidate)
            self._retire()
            return candidate
        self.view = self._publish(candidate)
        self.closed_view = None
        return self.view

    def choose(self, key):
        if self.view is None:
            raise PlacedTerminalRefused('no page is open')
        offered = list(self.view['reply_keys'])
        if key not in offered:
            raise PlacedTerminalRefused(
                'reply %s is not offered (offered: %s)'
                % (key, ', '.join(str(k) for k in offered)))
        reentry = placed_dialogue.choose_placed_reply(self.view, key)
        candidate = self._evaluate(reentry)
        committed_before = dict(self.committed)
        try:
            if candidate is None:
                self.closed_view = {'kind': 'closed_without_page'}
                self.view = None
                self._retire()
                self.last_reply = key
                return self.closed_view
            if candidate.get('kind') == 'placed_close':
                self.closed_view = candidate
                self._commit(candidate)
                self._retire()
                self.view = None
                self.published = None
                self.last_reply = key
                return candidate
            published = self._publish(candidate)
            # A page transition can carry its own writes; they are accepted
            # effects of this transition, so they are committed HERE, once,
            # rather than only when some later reply happens to close.
            self._commit(published)
            self.view = published
            self.last_reply = key
            return published
        except Exception:
            # The transaction failed: restore exactly what was published and
            # committed, then let the caller refuse.
            self.committed = committed_before
            raise

    def _commit(self, view):
        """Apply the reply's returned writes ONCE to the live session."""
        for name, value in view.get('state_writes') or ():
            self.committed[name] = value

    def _retire(self, dismissed=False):
        """Retire the shared delivery/presentation for the finished page.

        Without this the delivery stays `active` after a close or a dismissal,
        and the next publication would claim a continuation of a conversation
        that already ended.
        """
        try:
            if dismissed:
                self.delivery, clear = self.delivery.dismiss_port_only()
            else:
                self.delivery, clear = self.delivery.close()
            # The clear header is part of the evidence: it is the Client-shaped
            # retirement record, not a value to throw away.
            self.last_clear_header = clear
        except ValueError:
            self.last_clear_header = None   # already inactive
        self.published = None

    def dismiss(self):
        if self.view is None:
            raise PlacedTerminalRefused('no page is open')
        self.view = None
        self._retire(dismissed=True)
        # A dismissal is not a close: the previous close kind must not linger in
        # `inspect` as if the current state were still closed by a reply.
        self.closed_view = None
        return 'dismissed'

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
        print('Replies: %s' % ', '.join(str(k) for k in view['reply_keys']),
              file=stream)

    def print_inspect(self, stream):
        print(json.dumps({
            'identity': self.identity(),
            'page': None if self.view is None else self.view['phrase_key'],
            'replies': [] if self.view is None else list(self.view['reply_keys']),
            'committed_overrides': self.committed,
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

    def print_help(self, stream):
        print('Commands: a reply key shown on the page, open, dismiss, inspect, '
              'help, quit. EOF closes the session.', file=stream)
        print('Dismiss closes the open page; open re-evaluates the target from '
              'the packaged source.', file=stream)

    # -- loop --------------------------------------------------------------
    def run(self, stdin=None, stdout=None):
        stdin = sys.stdin if stdin is None else stdin
        stdout = sys.stdout if stdout is None else stdout
        print('Admission: %s' % POLICY, file=stdout)
        print('argv=%r pid=%d level=%s target=%s seed=%d'
              % (sys.argv, os.getpid(), self.level, list(self.target),
                 self.seed), file=stdout)
        self.print_help(stdout)
        # Ordinary start: open the target's page straight away.
        try:
            opened = self.open()
        except (DialogueEntryError, PlacedTerminalRefused, OSError, KeyError) as exc:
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
            if folded == 'inspect':
                self.print_inspect(stdout)
                continue
            if folded == 'dismiss':
                try:
                    self.dismiss()
                except PlacedTerminalRefused as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    print('Dismissed; the page is closed.', file=stdout)
                continue
            if folded == 'open':
                try:
                    opened = self.open()
                except (DialogueEntryError, PlacedTerminalRefused, OSError,
                        KeyError) as exc:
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
            except (DialogueEntryError, PlacedTerminalRefused, OSError,
                    KeyError) as exc:
                print('Refused: %s; state unchanged.' % exc, file=stdout)
                continue
            if result is None:
                print('Closed without a page (closed_without_page); the shared '
                      'delivery is retired.', file=stdout)
            elif result.get('kind') == 'placed_close':
                writes = ', '.join('%s=%g' % (name, value)
                                   for name, value in
                                   (result.get('state_writes') or ()))
                print('Closed the conversation%s.'
                      % (('; committed ' + writes) if writes else ''),
                      file=stdout)
            else:
                self._print_page(stdout)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Foreground-free PORT_ONLY placed-dialogue line consumer.')
    parser.add_argument('--level', default=DEFAULT_LEVEL)
    parser.add_argument('--x', type=int, default=DEFAULT_TARGET[0])
    parser.add_argument('--y', type=int, default=DEFAULT_TARGET[1])
    parser.add_argument('--area-key', default='RL_5')
    args = parser.parse_args(argv)
    try:
        session = PlacedTerminalSession(args.level, (args.x, args.y),
                                        area_key=args.area_key)
    except (OSError, ValueError, KeyError, DialogueEntryError) as exc:
        print('Placed terminal refused: %s' % exc, file=sys.stderr)
        return 2
    return session.run()


if __name__ == '__main__':
    raise SystemExit(main())
