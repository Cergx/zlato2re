"""Acceptance checks for the supported Kotar native observation route.

The route records a visual page/reply identification, an owner-row multiset
before and after the selected reply, and explicitly unobserved native facts.
These functions decide whether input gates are met and classify the recorded
result.  They never launch, click or infer an executed reply id or
``Kotar_povtor`` value.
"""
from __future__ import annotations

from collections import Counter

MONEY = (18, 812, 1000)
GRANT = (25, 1019, 1)
INITIAL_BEFORE = [MONEY]
INITIAL_AFTER = [MONEY, GRANT]
REPEAT_BEFORE = [MONEY, GRANT]


def page_input_allowed(page):
    """Return True only for a fully matched logical page and reply row."""
    match = page.get('match') or {}
    text = page.get('text_match') or {}
    blocks = page.get('blocks') or []
    context = page.get('context') or {}
    return bool(
        match.get('match')
        and text.get('match')
        and blocks
        and all(block.get('point') is not None
                and int(block.get('dark_pixels', 0)) >= 20 for block in blocks)
        and int(page.get('border', 0)) >= 100
        and context.get('active') == 1
        and context.get('caller') == 22
    )


def target_input_allowed(gate):
    """Require two stable same-target samples and a closed dialogue."""
    first = gate.get('first') or {}
    second = gate.get('second') or {}
    context = gate.get('context') or {}
    return bool(
        first.get('valid')
        and second.get('valid')
        and first.get('hit') == second.get('hit')
        and first.get('hit') is not None
        and gate.get('stable')
        and gate.get('foreground')
        and context.get('active') == 0
    )


def _rows(record, key):
    return [tuple(row) for row in record.get(key) or []]


def multiset_delta(before, after):
    """Return added/removed rows with multiplicity, not set membership."""
    before_counts = Counter(tuple(row) for row in before)
    after_counts = Counter(tuple(row) for row in after)
    added = sorted((after_counts - before_counts).elements())
    removed = sorted((before_counts - after_counts).elements())
    return added, removed


def _page_identified(route, name):
    info = (route.get(name) or {}).get('info') or {}
    return page_input_allowed(info)

def _classify_observed_only(route):
    """Validate a captured stage0 page without pretending a reply was sent."""
    stage0 = route.get('stage0') or {}
    info = stage0.get('info') or {}
    context = info.get('context') or {}
    required = ('status', 'server_pointer', 'head', 'nodes', 'node_count',
                'keys', 'phrase_key', 'reply_keys', 'max_nodes')
    valid = (
        route.get('stop_reason') == 'first gated page captured; no reply input sent'
        and route.get('events') == []
        and page_input_allowed(info)
        and context.get('status') in {
            'ok', 'empty', 'no_server_context', 'read_error', 'cycle',
            'node_limit',
        }
        and all(key in context for key in required)
    )
    return {
        'verdict': 'OBSERVED_ONLY' if valid else 'REFUSED',
        'reason': ('matched initial Kotar page; no reply input sent' if valid
                   else 'observe-only page/state gate not met'),
        'server_dialog': context,
        'reply_input_sent': bool(route.get('events')),
    }



def route_exit_code(status):
    """Completed owner observations and a validated no-input capture succeed."""
    return 0 if status in (
        'H1_NO_ITEM_DELTA', 'H2_ITEM_DELTA', 'OBSERVED_ONLY',
    ) else 1


def classify_route(route):
    """Return a structured verdict over the recorded route observation.

    ``visual_reply`` is only what the screen showed and the gate selected.
    ``owner_delta`` is only the observed raw/parsed occupied-row change.
    ``executed_reply_id`` and ``Kotar_povtor`` remain UNOBSERVED regardless of
    the owner result.
    """
    if route.get('status') == 'OBSERVED_ONLY':
        return _classify_observed_only(route)

    initial = {
        'accepted': False,
        'before': _rows(route, 'owner_before'),
        'after': _rows(route.get('closed') or {}, 'owner_rows'),
        'added': _rows(route.get('closed') or {}, 'added'),
        'removed': _rows(route.get('closed') or {}, 'removed'),
    }
    initial['accepted'] = (
        initial['before'] == INITIAL_BEFORE
        and initial['after'] == INITIAL_AFTER
        and initial['added'] == [GRANT]
        and initial['removed'] == []
        and (route.get('closed') or {}).get('context', {}).get('active') == 0
        and int((route.get('closed') or {}).get('border', 100)) < 100
    )

    closed = route.get('repeat_closed') or {}
    closed_rows = _rows(closed, 'owner_rows')
    closed_rows_2 = _rows(closed, 'owner_rows_2') if 'owner_rows_2' in closed else None
    repeat = {
        'page_identified': _page_identified(route, 'repeat'),
        'owner_before': _rows(route, 'owner_pre_repeat'),
        'owner_after': closed_rows,
        'added': _rows(closed, 'added'),
        'removed': _rows(closed, 'removed'),
        'closed_inactive': (
            closed.get('context', {}).get('active') == 0
            and int(closed.get('border', 100)) < 100
            and closed.get('stable') is not False
            and (closed_rows_2 is None or closed_rows_2 == closed_rows)
        ),
    }
    repeat['owner_delta'] = {
        'added': repeat['added'],
        'removed': repeat['removed'],
    }
    repeat['visual_reply'] = {
        'page_matched': repeat['page_identified'],
        'row': (((route.get('repeat') or {}).get('info') or {}).get('blocks')
                or [{}])[0].get('y'),
        'point': (((route.get('repeat') or {}).get('info') or {}).get('blocks')
                  or [{}])[0].get('point'),
    }
    repeat['executed_reply_id'] = 'UNOBSERVED'
    repeat['Kotar_povtor'] = 'UNOBSERVED'

    if not initial['accepted']:
        return {'verdict': 'REFUSED', 'reason': 'initial grant owner/context mismatch',
                'initial': initial, 'repeat': repeat,
                'visual_reply': repeat['visual_reply'],
                'owner_delta': repeat['owner_delta'],
                'executed_reply_id': 'UNOBSERVED',
                'Kotar_povtor': 'UNOBSERVED'}
    if not repeat['page_identified']:
        return {'verdict': 'REFUSED', 'reason': 'repeat page/reply gate not met',
                'initial': initial, 'repeat': repeat,
                'visual_reply': repeat['visual_reply'],
                'owner_delta': repeat['owner_delta'],
                'executed_reply_id': 'UNOBSERVED',
                'Kotar_povtor': 'UNOBSERVED'}
    if (repeat['owner_before'] != REPEAT_BEFORE
            or not repeat['closed_inactive']):
        return {'verdict': 'REFUSED', 'reason': 'repeat owner/close gate not met',
                'initial': initial, 'repeat': repeat,
                'visual_reply': repeat['visual_reply'],
                'owner_delta': repeat['owner_delta'],
                'executed_reply_id': 'UNOBSERVED',
                'Kotar_povtor': 'UNOBSERVED'}
    same = (repeat['owner_before'] == repeat['owner_after']
            and not repeat['added'] and not repeat['removed'])
    return {
        'verdict': 'H1_NO_ITEM_DELTA' if same else 'H2_ITEM_DELTA',
        'initial': initial,
        'repeat': repeat,
        'visual_reply': repeat['visual_reply'],
        'owner_delta': repeat['owner_delta'],
        'executed_reply_id': 'UNOBSERVED',
        'Kotar_povtor': 'UNOBSERVED',
    }
