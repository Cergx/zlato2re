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
import json
import os
import sys
import time
from pathlib import Path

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
import placed_checkpoint  # noqa: E402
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
        self.text_blobs = {}
        try:
            member = 'sdb\\dialogs\\dialogsphrases.sdb'
            self.text_blobs[member] = _sdb.read(member)
        except Exception:                          # noqa: BLE001
            self.text_blobs = {}
        self.rows, self.counts = configured_area_save_inputs(area_key)
        self.area_key = area_key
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
        self.checkpoint_path = None
        self.resumed = False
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
        blobs = {
            level_member: self.levels.read(level_member),
            entry_key: self.scripts.read(entry_key),
        }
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

    def save_blobs(self, area_key):
        """The configured save this session evaluates against."""
        from automation.host_paths import resolve_host_path
        from save_browser import configured_save_slots

        matches = [slot for slot in configured_save_slots()
                   if slot.saved_area_key == area_key]
        if len(matches) != 1:
            raise PlacedTerminalRefused(
                'expected one configured %s save, found %d'
                % (area_key, len(matches)))
        path = (resolve_host_path('authoritative_zlato2', must_exist=True)
                / 'Saves' / matches[0].file_name)
        return {'Saves\\' + matches[0].file_name: path.read_bytes()}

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

    GUARDIAN_PROFILE = {'level': 'l93_4', 'target': (103, 122), 'area_key': 'RL_5'}

    def _require_guardian_profile(self):
        """The checkpoint profile supports exactly one packaged target.

        Anything else refuses: the document's fields (its identity and the
        resource members) are only meaningful for this person.
        """
        if (self.level != self.GUARDIAN_PROFILE['level']
                or tuple(self.target) != self.GUARDIAN_PROFILE['target']
                or self.area_key != self.GUARDIAN_PROFILE['area_key']):
            raise PlacedTerminalRefused(
                'the progress checkpoint supports only %s at %s in %s, not %s at %s in %s'
                % (self.GUARDIAN_PROFILE['level'],
                   list(self.GUARDIAN_PROFILE['target']),
                   self.GUARDIAN_PROFILE['area_key'],
                   self.level, list(self.target), self.area_key))

    def save(self, path=None):
        """Explicit save at a CLOSED boundary; refuses on an active page."""
        if self.view is not None:
            raise PlacedTerminalRefused(
                'cannot save while a page is open; dismiss or answer it first')
        self._require_guardian_profile()
        target = path or self.checkpoint_path
        if not target:
            raise PlacedTerminalRefused('no checkpoint path was selected')
        # The checkpoint is project-local output: it must resolve inside the
        # project root and outside every immutable input root.
        target = input_play._project_output_dir(target)
        size = placed_checkpoint.save_checkpoint(
            target, self.identity(), self.committed, self.resource_blobs(),
            self.session_values(), evaluation_digest=self.evaluation_digest())
        self.checkpoint_path = target
        return {'path': os.path.abspath(target), 'bytes': size,
                'committed': dict(self.committed)}

    def resume(self, path):
        """Strict resume BEFORE any page is published."""
        self._require_guardian_profile()
        path = input_play._project_output_dir(path)
        payload = Path(path).read_bytes()
        committed = placed_checkpoint.decode_checkpoint(
            payload, self.identity(), self.resource_blobs(),
            self.session_values(), evaluation_digest=self.evaluation_digest())
        # Only after a complete validation does the live state move.
        self.committed = committed
        self.checkpoint_path = path
        self.resumed = True
        return committed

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
            'identity': self.present_identity(),
            'checkpoint_identity': self.identity(),
            'resumed': self.resumed,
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
              'save, load <path>, help, quit. EOF closes the session.',
              file=stream)
        print('save writes only at a closed boundary; quit/EOF never autosave.',
              file=stream)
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
            if folded == 'save':
                try:
                    saved = self.save()
                except (PlacedTerminalRefused, placed_checkpoint.PlacedCheckpointError,
                        OSError, ValueError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                else:
                    print('Saved %d bytes to %s (committed: %s).'
                          % (saved['bytes'], saved['path'],
                             ', '.join('%s=%g' % item
                                       for item in sorted(saved['committed'].items()))
                             or 'none'), file=stdout)
                continue
            if folded.startswith('load'):
                parts = command.split()
                path = parts[1] if len(parts) == 2 else None
                if path is None:
                    print('Refused: use load <checkpoint-path>; state unchanged.',
                          file=stdout)
                    continue
                try:
                    committed = self.resume(path)
                except (OSError, ValueError,
                        placed_checkpoint.PlacedCheckpointError) as exc:
                    print('Refused: %s; state unchanged.' % exc, file=stdout)
                    continue
                print('Resumed committed: %s.'
                      % (', '.join('%s=%g' % item
                                   for item in sorted(committed.items())) or 'none'),
                      file=stdout)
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
    parser.add_argument('--checkpoint-path', default=None,
                        help='project-local path an explicit save writes')
    parser.add_argument('--resume-checkpoint', default=None,
                        help='consume this checkpoint before publishing any page')
    args = parser.parse_args(argv)
    try:
        session = PlacedTerminalSession(args.level, (args.x, args.y),
                                        area_key=args.area_key)
        session.checkpoint_path = args.checkpoint_path
    except (OSError, ValueError, KeyError, DialogueEntryError) as exc:
        print('Placed terminal refused: %s' % exc, file=sys.stderr)
        return 2
    if args.resume_checkpoint:
        try:
            session.resume(args.resume_checkpoint)
        except (OSError, ValueError,
                placed_checkpoint.PlacedCheckpointError) as exc:
            # Strict: a refused resume publishes nothing and does not fall back
            # to the fresh startup page.
            print('Placed terminal refused resume: %s' % exc, file=sys.stderr)
            return 2
    return session.run()


if __name__ == '__main__':
    raise SystemExit(main())
