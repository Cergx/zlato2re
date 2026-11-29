"""Calculated storyline/stage registration, not a native packet clone.

794/803/924 establish enable requests and the count/fill admission lifecycle.
925 closes registration/Client header delivery; 926 adds enqueue-time dates.
927 projects the admitted-root RS_QuestComplete writer/consumer transition.
928 adds completion after pending stage enables, including new-stage admission.
Opaque bytes, native world/script invocation and persistence are NOT modeled.
"""
from dataclasses import dataclass, replace

from sdb_text import walk_sdb
from game_clock import journal_date

STORYLINE_ENABLE = 0x07000004
STAGE_ENABLE = 0x07000001
QUEST_COMPLETE = 0x07000000
STAGE_COMPLETE = 0x07000003


class UnsupportedQuestRegistration(ValueError):
    pass


@dataclass(frozen=True)
class QuestCatalog:
    references: dict[str, int]
    text: dict[int, str]

    @classmethod
    def from_pak(cls, pak):
        technical = walk_sdb(pak.read(r'sdb\diary\single_quest_tech.sdb'))
        localized = walk_sdb(pak.read(r'sdb\diary\single_quest_lit.sdb'))
        references = {text.rstrip('\0'): key for key, text in technical}
        text = {key: value.rstrip('\0') for key, value in localized}
        if len(references) != len(technical) or len(text) != len(localized):
            raise ValueError('duplicate quest technical name or localized key')
        return cls(references, text)

    def resolve(self, name):
        try:
            key = self.references[name]
        except (KeyError, TypeError) as error:
            raise UnsupportedQuestRegistration('unknown quest reference') from error
        if not 0 <= key < 0x7ff or key not in self.text:
            raise UnsupportedQuestRegistration('quest key cannot be projected to diary')
        return key


@dataclass(frozen=True)
class QuestRequest:
    key: int
    child_key: int  # -1 is the native root sentinel.
    value_word: int
    flag_word: int
    date_words: tuple[int, int, int]
    end_date_words: tuple[int, int, int] | None = None


@dataclass(frozen=True)
class RegisteredQuest:
    key: int
    value_word: int
    flag_word: int
    selector: int
    date_words: tuple[int, int, int]
    children: tuple[int, ...] = ()
    completed_children: tuple[int, ...] = ()
    end_date_words: tuple[int, int, int] | None = None


@dataclass(frozen=True)
class DiaryRow:
    key: int
    title: str
    descriptions: tuple[str, ...]
    partition_word: int
    date_text: str | None


@dataclass(frozen=True)
class QuestNotification:
    descriptor: int
    date_words: tuple[int, int, int] | None  # Host omits dates for child headers.
    end_date_words: tuple[int, int, int] | None = None


def project_descriptor(key, child_key, value_word, flag_word, selector):
    """The exact host packed header, NOT a complete command0x16 packet."""
    return ((key & 0x7ff) | ((child_key & 0x7ff) << 11)
            | ((selector & 0xff) << 22)
            | (int(bool(value_word)) << 31)
            | (int(bool(flag_word)) << 30))


def decode_descriptor(descriptor):
    """Host 0x411980's five-field projection; no fabricated trailing bytes."""
    child = (descriptor >> 11) & 0x7ff
    return (descriptor & 0x7ff, -1 if child == 0x7ff else child,
            (descriptor >> 31) & 1, (descriptor >> 30) & 1,
            (descriptor >> 22) & 0xff)


@dataclass(frozen=True)
class QuestRegistrations:
    roots: tuple[RegisteredQuest, ...] = ()
    pending: tuple[QuestRequest, ...] = ()

    @property
    def notification_count(self):
        # Native NULL-buffer query counts occupied requests, not capacity.
        return len(self.pending)

    def enqueue(self, commands, catalog, clock):
        requests = []
        known = {root.key for root in self.roots}
        known.update(request.key for request in self.pending
                     if request.child_key == -1)
        date_words = clock.snapshot()[:3]
        admitted = {root.key: root for root in self.roots}
        for command in commands:
            kind = command.get('command_id')
            if kind not in (STORYLINE_ENABLE, STAGE_ENABLE, QUEST_COMPLETE, STAGE_COMPLETE):
                raise UnsupportedQuestRegistration('unsupported quest command')
            key = catalog.resolve(command.get('reference'))
            if kind in (QUEST_COMPLETE, STAGE_COMPLETE):
                if kind == QUEST_COMPLETE:
                    if key not in admitted:
                        raise UnsupportedQuestRegistration('completion requires an admitted root')
                    root = admitted[key]
                    preceding = tuple(r for r in self.pending + tuple(requests) if r.key == key)
                    if any(r.child_key == -1 for r in preceding):
                        raise UnsupportedQuestRegistration('completion with a pending root is unsupported')
                    children = tuple(QuestRequest(key, child, 1, 0xffffffff, root.date_words)
                                     for child in root.children
                                     if child not in root.completed_children)
                    requests.extend(children)
                    # Native second pass copies the same-root pending snapshot,
                    # including earlier enables, changing only their status to1.
                    snapshot = tuple(r for r in self.pending + tuple(requests) if r.key == key)
                    requests.extend(replace(r, value_word=1) for r in snapshot)
                    requests.append(QuestRequest(
                        key, -1, 1, root.flag_word, root.date_words, date_words))
                else:
                    child = catalog.resolve(command.get('stage_reference'))
                    requests.append(QuestRequest(key, child, 1, 0xffffffff, date_words))
            elif kind == STORYLINE_ENABLE:
                # Existing-root enable export leaves an opaque selector in the
                # native output. Do not guess it from the stored root ordinal.
                if key in known or len(known) >= 256:
                    raise UnsupportedQuestRegistration('existing/full root enable export is unsupported')
                known.add(key)
                requests.append(QuestRequest(key, -1, 0, 1, date_words))
            else:
                child = catalog.resolve(command.get('stage_reference'))
                if key not in known:
                    if len(known) >= 256:
                        raise UnsupportedQuestRegistration('fixed native root capacity exceeded')
                    known.add(key)
                requests.append(QuestRequest(key, child, 0, 0xffffffff, date_words))
        return replace(self, pending=self.pending + tuple(requests))

    def consume(self):
        """The supported buffer-fill registration projection, atomically."""
        roots = {root.key: root for root in self.roots}
        notifications = []
        for request in self.pending:
            if request.child_key == -1:
                if request.value_word:
                    root = roots[request.key]
                    roots[request.key] = replace(
                        root, value_word=request.value_word,
                        flag_word=request.flag_word,
                        end_date_words=request.end_date_words)
                    # Actual drain enumerates all roots AFTER setting status.
                    selector = 0x1ff - sum(bool(r.value_word) for r in roots.values())
                    roots[request.key] = replace(roots[request.key], selector=selector)
                else:
                    selector = 0xff - len(roots)
                    root = RegisteredQuest(
                        request.key, request.value_word, request.flag_word, selector,
                        request.date_words)
                    roots[request.key] = root
            else:
                # PORT_ONLY neutral child selector; native template extras are opaque.
                selector = 0
                root = roots.get(request.key)
                if root is None:
                    # Source-bound stage enable allocates an absent root from
                    # the child record at drain time. Completion with no root
                    # remains a no-op.
                    if request.value_word:
                        continue
                    if len(roots) >= 256:
                        raise UnsupportedQuestRegistration('fixed native root capacity exceeded')
                    root = RegisteredQuest(
                        request.key, 0, 0, 0xff - len(roots),
                        request.date_words)
                    roots[request.key] = root
                if request.value_word:
                    if request.child_key not in root.children:
                        continue  # Native missing-child status1 is ignored.
                    if request.child_key not in root.completed_children:
                        roots[request.key] = replace(
                            root, completed_children=root.completed_children + (request.child_key,))
                else:
                    if request.child_key not in root.children:
                        if len(root.children) >= 15:
                            raise UnsupportedQuestRegistration('fixed native root block capacity exceeded')
                        root = replace(root, children=root.children + (request.child_key,))
                    roots[request.key] = replace(
                        root, completed_children=tuple(c for c in root.completed_children
                                                       if c != request.child_key))
            descriptor = project_descriptor(
                request.key, request.child_key, request.value_word,
                request.flag_word, selector)
            year, month, day = request.date_words
            end = request.end_date_words
            projected_end = ((end[0] & 0xffff, end[1] & 0xff, end[2] & 0xff)
                             if end is not None else None)
            notifications.append(QuestNotification(
                descriptor,
                (year & 0xffff, month & 0xff, day & 0xff)
                if request.child_key == -1 else None,
                projected_end))
        return QuestRegistrations(tuple(roots.values()), ()), tuple(notifications)


@dataclass(frozen=True)
class DiaryRegistrations:
    """Client-side header/date projection from calculated notifications."""
    roots: tuple[RegisteredQuest, ...] = ()

    def receive(self, notifications):
        roots = {root.key: root for root in self.roots}
        for notification in notifications:
            key, child, value, flag, selector = decode_descriptor(notification.descriptor)
            if child == -1:
                if notification.date_words is None:
                    raise UnsupportedQuestRegistration('root notification requires date metadata')
                if key in roots:
                    if value != 1 or notification.end_date_words is None:
                        raise UnsupportedQuestRegistration('unsupported diary root update')
                    roots[key] = replace(
                        roots[key], value_word=value, flag_word=flag, selector=selector,
                        date_words=notification.date_words,
                        end_date_words=notification.end_date_words)
                else:
                    roots[key] = RegisteredQuest(
                        key, value, flag, selector, notification.date_words,
                        end_date_words=notification.end_date_words)
            else:
                if key not in roots:
                    raise UnsupportedQuestRegistration('child-first diary delivery is unsupported')
                root = roots[key]
                if value:
                    if child not in root.children:
                        raise UnsupportedQuestRegistration('unknown diary completion child')
                    if child not in root.completed_children:
                        roots[key] = replace(
                            root, completed_children=root.completed_children + (child,))
                else:
                    if child not in root.children:
                        root = replace(root, children=root.children + (child,))
                    roots[key] = replace(root, completed_children=tuple(
                        c for c in root.completed_children if c != child))
        return DiaryRegistrations(tuple(roots.values()))

    def storyline_rows(self, catalog):
        rows = []
        for root in self.roots:
            # These are decoded native header fields, not semantic labels.
            if root.flag_word:
                rows.append(DiaryRow(
                    root.key, catalog.text[root.key],
                    tuple(catalog.text[child] for child in root.children),
                    root.value_word,
                    (journal_date(root.end_date_words) if root.end_date_words is not None else None)
                    if root.value_word else journal_date(root.date_words)))
        return tuple(rows)
