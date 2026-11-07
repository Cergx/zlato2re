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


def play_placed_audio(view, player):
    """Play every `D_PlaySound` reference a placed view recorded.

    The placed path recorded these references from the first cycle onward but had
    no consumer: the Kotar route already plays them through `DareAudioBackend`.
    This is the same call, so a placed page speaks instead of only listing its
    references. A view without audio returns an empty tuple; a player that cannot
    resolve a reference raises `AudioPlaybackError`, which the caller must show
    rather than swallow, because a missing voice line is not a silent success.
    """
    if not view:
        return ()
    playbacks = []
    for reference in view.get('audio_commands') or ():
        playbacks.append(player.play_dialogue_ref(reference))
    return tuple(playbacks)


def placed_effect_caption(commands, counts, carried=None):
    """One caption line for the item moves a placed reply recorded.

    The Hero's own moves are named with their item and amount and with the count
    the consumer now reports; a move naming another person is named as that
    person's, because its inventory is not the Hero's. `carried` adds the native
    carried total when the caller has computed it. No moves and no carried total
    -> empty text.
    """
    if not commands:
        return ''
    hero = []
    others = []
    for command in commands:
        name = command.get('reference')
        amount = command.get('amount')
        direction = command.get('direction', 'in')
        sign = '+' if direction == 'in' else '-'
        if command.get('person') == 'Hero':
            hero.append((name, '%s %s%g' % (name, sign, amount)))
        else:
            others.append('%s %s%g to %s'
                          % (name, sign, amount, command.get('person')))
    parts = []
    if hero:
        parts.append('Placed dialogue item effects applied to the Hero: %s'
                     % ', '.join(text for _name, text in hero))
        if counts is not None:
            counts_text = ', '.join('%s now %g' % (name, counts[name])
                                    for name, _text in hero if name in counts)
            if counts_text:
                parts.append('(%s)' % counts_text)
    if others:
        parts.append('Other owners in the same reply: %s' % ', '.join(others))
    if carried is not None:
        parts.append('Carried weight: %d native unit(s) (%.1f kg)'
                     % (carried, carried / 10.0))
    return '. '.join(parts) + '.'


def view_effects(page):
    """The recorded effects of one evaluated page, in the view's own shape.

    The evaluator publishes `policy_commands` (the trade-panel request),
    `item_commands` (authored item moves), `party_commands` (party changes),
    `audio_commands` (the `D_PlaySound` references), `deferred_commands` (the
    quest-stage requests) and `tribe_relations` (the recorded
    `RS_SetTribesRelation` effects); a viewer that dropped them would show a page
    whose side effects vanished. Each list is returned as a tuple so a view cannot be mutated
    by a consumer.
    """
    policy = page.get('policy_commands') or ()
    try:
        from cs_dialogue import RS_ALLY_CMD as _ALLY
    except ImportError:  # pragma: no cover - the evaluator always ships it
        _ALLY = 0x0400000A
    return {'ally_policy_commands': tuple(
                command for command in policy
                if isinstance(command, dict)
                and command.get('command_id') == _ALLY),
        'trade_panel_requested': any(
            isinstance(command, dict) and command.get('effect') == 'trade-panel'
            for command in policy),
        'tribe_relations': tuple(command for command in policy
                                 if isinstance(command, dict)
                                 and command.get('effect') == 'set-tribes-relation'),
        'person_parameters_set': tuple(command for command in policy
                                       if isinstance(command, dict)
                                       and command.get('effect') == 'set-person-parameter'),
        'item_commands': tuple(command for command in
                               (page.get('item_commands') or ())
                               if isinstance(command, dict)),
        'party_commands': tuple(command for command in
                                (page.get('party_commands') or ())
                                if isinstance(command, dict)),
        'audio_commands': tuple(reference for reference in
                                (page.get('audio_commands') or ())
                                if isinstance(reference, str)),
        'deferred_commands': tuple(command for command in
                                   (page.get('deferred_commands') or ())
                                   if isinstance(command, dict)),
        'state_writes': tuple((name, value) for name, value in
                              (page.get('state_writes') or ())
                              if isinstance(name, str)),
    }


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
    effects = view_effects(page)
    return {
        'kind': 'placed_dialogue',
        'trade_panel_requested': effects['trade_panel_requested'],
        'inventory_reference': level_entry.get('inventory_reference'),
        'position': list(level_entry['position']),
        'ally_policy_commands': effects['ally_policy_commands'],
        'tribe_relations': effects['tribe_relations'],
        'person_parameters_set': effects['person_parameters_set'],
        'item_commands': effects['item_commands'],
        'party_commands': effects['party_commands'],
        'audio_commands': effects['audio_commands'],
        'deferred_commands': effects['deferred_commands'],
        'state_writes': effects['state_writes'],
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


def open_placed_dialogue_at(levels_pak, scripts_pak, texts, level, position,
                           save_rows, max_distance=6, **session):
    """The page of the placed person nearest the viewer, or None when nobody is.

    This is what the viewer's key calls: it resolves the target from the level
    record rather than from a constant, so the join keeps working if a level
    moves its people.
    """
    from sef_text import level_inhabitants

    rows = level_inhabitants(levels_pak, level)
    row = nearest_placed_person(rows, position, max_distance=max_distance)
    if row is None:
        return None
    return open_placed_dialogue(levels_pak, scripts_pak, texts, level,
                                tuple(row[1]), save_rows, **session)


def open_placed_dialogue(levels_pak, scripts_pak, texts, level, position,
                         save_rows, person_parameters=None, item_counts=None,
                         level_persons=None, dialog_enabled=None,
                         state_overrides=None, party_members=(),
                         random_seed=None, days_from_beginning=None,
                         hero_sheet_parameters=None, day_night=None,
                         item_grants=None):
    """One placed person's page, ready for the viewer.

    Everything the graph needs is passed explicitly: the caller owns the hero's
    per-actor values and the session table, and nothing is invented here.
    """
    entry = placed_person_entry(levels_pak, scripts_pak, level,
                                position=position)
    page = placed_dialogue_page(scripts_pak, entry, save_rows,
                                hero_sheet_parameters=hero_sheet_parameters,
                                person_parameters=person_parameters,
                                item_counts=item_counts,
                                level_persons=level_persons,
                                dialog_enabled=dialog_enabled,
                                state_overrides=state_overrides,
                                party_members=party_members,
                                random_seed=random_seed,
                                days_from_beginning=days_from_beginning,
                                day_night=day_night,
                                item_grants=item_grants)
    if page['phrase_key'] is None:
        # A reply that ends the conversation can still carry a recorded request;
        # `RS_PassToTradePanel` is the one that matters to the viewer, so a close
        # with that request becomes a view instead of a bare None.
        effects = view_effects(page)
        if not (effects['trade_panel_requested'] or effects['item_commands']
                or effects['party_commands'] or effects['ally_policy_commands']
                or effects['audio_commands']
                or effects['deferred_commands'] or effects['state_writes']
                or effects['tribe_relations']
                or effects['person_parameters_set']):
            return None
        return {
            'kind': 'placed_close',
            'person_id': entry['person_id'],
            'display_name': entry['display_name'],
            'dialogue_member': entry['dialogue_member'],
            # The exact placed person's own SEF inventory stem, carried so a
            # consumer can bind a resource preview to THIS speaker. It is a
            # resource reference, never merchant or stock proof.
            'inventory_reference': entry.get('inventory_reference'),
            'position': list(entry['position']),
            'phrase_key': None,
            'reply_keys': (),
            'selectable_keys': (),
            'speaker': entry['display_name'],
            'lines': (),
            'trade_panel_requested': effects['trade_panel_requested'],
            'ally_policy_commands': effects['ally_policy_commands'],
            'tribe_relations': effects['tribe_relations'],
            'person_parameters_set': effects['person_parameters_set'],
            'item_commands': effects['item_commands'],
            'party_commands': effects['party_commands'],
            'audio_commands': effects['audio_commands'],
            'deferred_commands': effects['deferred_commands'],
            'state_writes': effects['state_writes'],
            'policy': 'PORT_ONLY calculated placed dialogue; the trade request is '
                      'recorded, the native trade window is not modelled.',
        }
    return placed_dialogue_view(entry, page, texts)


def nearest_placed_person(rows, position, max_distance=6):
    """The placed row nearest to `position`, within `max_distance` cells.

    The viewer's join needs a target, and the level record is the target list:
    positions are unique in every level (see the collision census), so the
    nearest row is unambiguous whenever two rows are not the same distance away.
    A tie is refused rather than broken arbitrarily.
    """
    if not isinstance(position, (tuple, list)) or len(position) != 2:
        raise DialogueEntryError('viewer position is not a pair')
    x, y = int(position[0]), int(position[1])
    ranked = []
    for row in rows:
        row_position = tuple(row[1])
        distance = max(abs(row_position[0] - x), abs(row_position[1] - y))
        if distance <= max_distance:
            ranked.append((distance, row))
    if not ranked:
        return None
    ranked.sort(key=lambda item: item[0])
    if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
        raise DialogueEntryError(
            'two placed persons are equally near %r' % (position,))
    return ranked[0][1]


def choose_placed_reply(view, selected_key):
    """The native re-entry variables for a reply of a placed page.

    The reply path sets `LastAnswer`/`LastPhrase`, and the graph's own variable
    writes go through the same native variable manager, so they persist into the
    next evaluation. The evaluator already applied them to its state while
    producing the page (`state[name] = value`); carrying them here is what makes
    the next page see the same values the native would.
    """
    reentry = native_reentry_state(
        (view['phrase_key'],) + tuple(view['reply_keys']), selected_key)
    for name, value in view.get('state_writes') or ():
        reentry.setdefault(name, value)
    return reentry
