"""Placed-person dialogue for the viewer: any NPC, through the shared entry.

This is the consumer the port was missing. It takes a level and a position, uses
`dialogue_entry.placed_person_entry` to name the authored member,
`dialogue_entry.placed_dialogue_page` to calculate the page, and publishes it
through the SAME native presentation machinery the Zemfira route uses
(`DialogueDelivery` generation headers and `DialoguePresentation.receive`). A
reply selection then goes through `native_reentry_state`, so the second NPC's
loop is the same loop, not a parallel one.

The page is a PORT_ONLY viewer content object; it claims no native actor
admission, delivery timing or audio.
"""
import os
import sys

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
_REPLAY = os.path.join(_REPO, 'replay')
if _REPLAY not in sys.path:
    sys.path.insert(0, _REPLAY)

from dialogue_delivery import DialogueDelivery
from dialogue_entry import (DialogueEntryError, native_reentry_state,
                            placed_dialogue_page, placed_person_entry)


def placed_dialogue_view(level_entry, page, texts):
    """Viewer content for one calculated placed page.

    `texts` maps a phrase key to the game's own text; a key without text fails
    closed rather than displaying a placeholder, so the viewer can never show a
    page the game does not carry.
    """
    phrase = texts.get(page['phrase_key'])
    if phrase is None or not phrase.strip():
        raise DialogueEntryError('page phrase has no packaged text')
    lines = [phrase.strip()]
    replies = list(page['reply_keys'])
    for number, key in enumerate(replies, 1):
        text = texts.get(key)
        if text is None or not text.strip():
            raise DialogueEntryError('reply %d has no packaged text' % number)
        lines.append('%d. %s' % (number, text.strip()))
    return {
        'kind': 'placed_dialogue',
        'person_id': level_entry['person_id'],
        'display_name': level_entry['display_name'],
        'dialogue_member': level_entry['dialogue_member'],
        'phrase_key': page['phrase_key'],
        'reply_keys': replies,
        'selectable_keys': replies,
        'speaker': level_entry['display_name'],
        'lines': lines,
        'policy': 'PORT_ONLY calculated placed dialogue; no native actor '
                  'admission, delivery timing or audio is claimed.',
    }


def present_placed_dialogue(presentation, delivery, view):
    """Publish a placed-dialogue view through the native presentation path.

    Returns the next delivery and the presentation result, exactly as the
    Zemfira route does, so both NPCs share one publishing mechanism.
    """
    next_delivery, header = delivery.page(view['phrase_key'],
                                          tuple(view['reply_keys']))
    result = presentation.receive(header, lambda _record: view)
    if result not in ('DISPLAYED', 'UNCHANGED'):
        raise DialogueEntryError('viewer cache rejected the placed page: %s'
                                 % result)
    return next_delivery, result


def open_placed_dialogue(levels_pak, scripts_pak, texts, level, position,
                         save_rows, person_parameters=None, item_counts=None,
                         level_persons=None, dialog_enabled=None,
                         state_overrides=None, party_members=()):
    """One placed person's page, ready for the viewer.

    Everything the graph needs is passed explicitly: the caller owns the hero's
    per-actor values and the session table, and nothing is invented here.
    """
    entry = placed_person_entry(levels_pak, scripts_pak, level,
                                position=position)
    page = placed_dialogue_page(scripts_pak, entry, save_rows,
                                person_parameters=person_parameters,
                                item_counts=item_counts,
                                level_persons=level_persons,
                                dialog_enabled=dialog_enabled,
                                state_overrides=state_overrides,
                                party_members=party_members)
    return placed_dialogue_view(entry, page, texts)


def choose_placed_reply(view, selected_key):
    """The native re-entry variables for a reply of a placed page."""
    return native_reentry_state((view['phrase_key'],) + tuple(view['reply_keys']),
                                selected_key)
