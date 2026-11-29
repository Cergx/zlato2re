"""Non-UI calculated Kotar progression shared by its consumers."""
from dataclasses import dataclass

from dialogue_delivery import DialogueDelivery
from game_clock import GameClock
from quest_registration import DiaryRegistrations, QuestCatalog, QuestRegistrations, decode_descriptor


@dataclass(frozen=True)
class KotarCloseTransition:
    admission_phase: str
    delivery: DialogueDelivery
    close_header: bytes
    clock: GameClock
    quests: QuestRegistrations
    current_person_owner: object
    script_state: dict


def prepare_calculated_kotar_close(*, admission, delivery, calculated, clock,
                                   quests, catalog, tick_ms):
    """Prepare close-side progression atomically, before any UI/cache commit."""
    if admission not in ('initial', 'retained_repeat'):
        raise ValueError('calculated Kotar close has an unsupported admission')
    if not isinstance(delivery, DialogueDelivery) or delivery.active is not True:
        raise ValueError('calculated Kotar close requires an active delivery')
    if not isinstance(clock, GameClock):
        raise ValueError('calculated Kotar close requires the session clock')
    if not isinstance(quests, QuestRegistrations):
        raise ValueError('calculated Kotar close requires session quest state')
    if not isinstance(catalog, QuestCatalog):
        raise ValueError('calculated Kotar close requires the quest catalog')
    if (not isinstance(calculated, dict)
            or calculated.get('close_requested') is not True
            or calculated.get('keys') != []
            or not isinstance(calculated.get('script_state'), dict)
            or 'current_person_owner' not in calculated
            or not isinstance(calculated.get('deferred_commands'), (tuple, list))):
        raise ValueError('calculated Kotar close result is incomplete or not terminal')

    next_delivery, close_header = delivery.close()
    next_clock = clock.update(tick_ms)
    next_quests = quests.enqueue(
        calculated['deferred_commands'], catalog, next_clock)
    phase = ('closed_initial' if admission == 'initial' else 'closed_repeat')
    return KotarCloseTransition(
        phase, next_delivery, close_header, next_clock, next_quests,
        calculated['current_person_owner'], calculated['script_state'])


def drain_calculated_quest_registrations(quests, diary):
    """Consume one complete supported quest batch into the same session diary."""
    if not isinstance(quests, QuestRegistrations):
        raise ValueError('calculated Kotar quest state is unavailable')
    if not isinstance(diary, DiaryRegistrations):
        raise ValueError('calculated Kotar diary state is unavailable')
    count = quests.notification_count
    if not count:
        return quests, diary, ()
    next_quests, notifications = quests.consume()
    if len(notifications) > count:
        raise ValueError('calculated Kotar quest fill exceeds its count query')
    # A stage-first batch allocates Server registration state from a child
    # record. Child headers for a root the Client never admitted are not
    admitted = []
    known_roots = {root.key for root in diary.roots}
    for note in notifications:
        key = decode_descriptor(note.descriptor)[0]
        if note.date_words is None and key not in known_roots:
            continue
        admitted.append(note)
        known_roots.add(key)
    next_diary = diary.receive(admitted)
    return next_quests, next_diary, notifications
