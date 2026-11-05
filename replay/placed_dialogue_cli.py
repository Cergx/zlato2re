"""Foreground-free placed-dialogue CLI: the whole page/reply lifecycle, no Tk.

The viewer needs a window, a foreground and a keyboard, which makes it a poor
place to check the *dialogue* contract. This module drives the same packaged
functions through a small explicit state machine and prints one JSON line per
transition, so a script or a test can follow open -> reply -> re-entry ->
refusal -> retry -> dismiss -> quit without any input at all.

It is the PORT's behaviour, not the native game's: the packaged page, the reply
graph and the carried variables are real, the window is not.

    python replay/placed_dialogue_cli.py --level l93_4 --x 103 --y 122 \
        --reply 568 --script open,reply,reopen,bad,retry,dismiss

States:
    new       -> open()  -> open
    open      -> reply(KEY) -> open (page) | closed (placed_close)
    closed    -> open()  -> open   (re-entry, same person)
    any       -> bad(KEY) -> refused (unknown reply key, nothing changes)
    any       -> dismiss() -> dismissed
    any       -> quit()   -> quit
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import input_play  # noqa: E402
import placed_dialogue  # noqa: E402
from dialogue_entry import (configured_area_save_inputs,  # noqa: E402
                           level_person_names)
from pak_reader import Pak  # noqa: E402

_UNSET = object()


class PlacedDialogueStateError(RuntimeError):
    """The requested action does not apply in the current state."""


class PlacedSession:
    """One placed conversation, driven explicitly.

    Nothing here invents a value: the save rows, the level person table, the
    hero sheet, the item grants and the declared seed all come from
    `input_play.placed_session_inputs`, the same source the viewer uses.
    """

    def __init__(self, level, position, area_key='RL_5', pak_dir=None,
                 levels_pak=None, scripts_pak=None, texts=None):
        data = pak_dir or input_play.pak_data_dir()
        self.level = level
        self.position = tuple(position)
        self.levels = levels_pak or Pak(os.path.join(data, 'levels.pak'))
        self.scripts = scripts_pak or Pak(os.path.join(data, 'scripts.pak'))
        if texts is None:
            _sdb, texts = input_play.dialogue_phrase_texts()
        self.texts = texts
        self.rows, self.counts = configured_area_save_inputs(area_key)
        self.session = input_play.placed_session_inputs(area_key)
        self.persons = level_person_names(self.levels)
        self.state = 'new'
        self.view = None
        self.closed_view = None
        self.carried = {}

    # -- actions ---------------------------------------------------------
    def open(self):
        if self.state not in ('new', 'closed', 'dismissed'):
            raise PlacedDialogueStateError(
                'cannot open from state %r' % self.state)
        view = self._page(self.carried or None)
        if view is None:
            # No page AND no effects: the graph ended without producing anything
            # to show. That is a close, not a refusal — `open_placed_dialogue`
            # only returns None for that case (an unreachable person raises).
            self.closed_view = {'kind': 'closed_without_page'}
            self.view = None
            self.state = 'closed'
            return self.closed_view
        if view.get('kind') == 'placed_close':
            # Re-entry can END the conversation: the graph evaluates straight to
            # a close (phrase_key None, no replies). That is a real outcome, not
            # an empty page, so the session reports it as closed.
            self.closed_view = view
            self.view = None
            self.state = 'closed'
            return view
        self.view = view
        self.state = 'open'
        return view

    def reply(self, key):
        if self.state != 'open':
            raise PlacedDialogueStateError(
                'cannot reply from state %r' % self.state)
        keys = list(self.view['reply_keys'])
        if key not in keys:
            # A refusal must not mutate anything: the state and the carried
            # variables stay exactly as they were.
            raise PlacedDialogueStateError(
                'reply %s is not offered (offered: %s)'
                % (key, ', '.join(str(k) for k in keys)))
        reentry = placed_dialogue.choose_placed_reply(self.view, key)
        nxt = self._page(reentry)
        if nxt is None:
            self.closed_view = {'kind': 'closed_without_page'}
            self.view = None
            self.state = 'closed'
            return self.closed_view
        self.closed_view = nxt if nxt.get('kind') == 'placed_close' else None
        if nxt.get('kind') == 'placed_close':
            self.view = None
            self.state = 'closed'
        else:
            self.view = nxt
            self.state = 'open'
        return nxt

    def dismiss(self):
        if self.state != 'open':
            raise PlacedDialogueStateError(
                'cannot dismiss from state %r' % self.state)
        self.view = None
        self.state = 'dismissed'
        return 'dismissed'

    def quit(self):
        self.view = None
        self.state = 'quit'
        return 'quit'

    # -- helpers ---------------------------------------------------------
    def _page(self, overrides):
        self.carried = dict(overrides or {})
        view = placed_dialogue.open_placed_dialogue(
            self.levels, self.scripts, self.texts, self.level, self.position,
            self.rows,
            person_parameters={'REPUTATION': float(
                {name: value for name, value, _flags in self.rows}['slava'])},
            item_counts=self.counts, state_overrides=overrides or None,
            **self.session)
        return view


def _serialise(state, view, event):
    if view is None:
        return {'event': event, 'state': state}
    return {'event': event, 'state': state,
            'kind': view.get('kind'),
            'phrase_key': view.get('phrase_key'),
            'reply_keys': list(view.get('reply_keys') or ()),
            'state_writes': [list(w) for w in view.get('state_writes') or ()],
            'tribe_relations': len(view.get('tribe_relations') or ()),
            'item_commands': len(view.get('item_commands') or ())}


def run_script(session, steps, emit=print):
    for step in steps:
        if step == 'open':
            view = session.open()
            emit(json.dumps(_serialise(session.state, view, 'open'),
                            ensure_ascii=False))
        elif step.startswith('reply:'):
            view = session.reply(int(step.split(':', 1)[1]))
            emit(json.dumps(_serialise(session.state, view, step),
                            ensure_ascii=False))
        elif step.startswith('bad:'):
            try:
                session.reply(int(step.split(':', 1)[1]))
            except PlacedDialogueStateError as exc:
                emit(json.dumps({'event': step, 'state': session.state,
                                 'refused': str(exc)}, ensure_ascii=False))
            else:
                emit(json.dumps({'event': step, 'state': session.state,
                                 'refused': None}, ensure_ascii=False))
        elif step == 'reopen':
            view = session.open()
            emit(json.dumps(_serialise(session.state, view, 'reopen'),
                            ensure_ascii=False))
        elif step == 'dismiss':
            emit(json.dumps({'event': 'dismiss', 'state': session.dismiss()},
                            ensure_ascii=False))
        elif step == 'quit':
            emit(json.dumps({'event': 'quit', 'state': session.quit()},
                            ensure_ascii=False))
        else:
            raise PlacedDialogueStateError('unknown step %r' % step)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--level', default='l93_4')
    parser.add_argument('--x', type=int, default=103)
    parser.add_argument('--y', type=int, default=122)
    parser.add_argument('--area-key', default='RL_5')
    parser.add_argument('--reply', type=int, default=568,
                        help='the reply used by the default script')
    parser.add_argument('--out', default=None,
                        help='write the event transcript as JSON to this path')
    parser.add_argument('--script', default=None,
                        help='comma separated steps; default walks the full '
                             'lifecycle with --reply')
    args = parser.parse_args(argv)
    steps = (args.script.split(',') if args.script else
             ['open', 'bad:%d' % (args.reply + 1),
              'reply:%d' % args.reply, 'reopen', 'quit'])
    session = PlacedSession(args.level, (args.x, args.y),
                            area_key=args.area_key)
    events = []
    sink = print
    if args.out:
        def sink(line):                       # noqa: E306 - keep stdout behaviour
            print(line)
            events.append(json.loads(line))
    run_script(session, steps, emit=sink)
    if args.out:
        Path(args.out).write_text(
            json.dumps({'steps': steps, 'events': events,
                        'final_state': session.state},
                       indent=1, ensure_ascii=False), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
