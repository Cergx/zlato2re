"""Packaged walk-admission producer (PORT_ONLY).

The terminal's walk mode currently starts from hand-picked anchors. This
module answers a narrower, falsifiable question for each exercised context:
is there an exact packaged incoming entry whose cell is accepted by the
current Player footprint and from which the target speaker is reachable?

It does not implement native landing, occupancy or a nearby-cell adjustment.
An entry that is blocked under the port footprint stays blocked; an absent or
unreachable row is reported rather than replaced by a manual anchor.
"""
from collections import deque


EXERCISED = (
    # (context, level, speaker id, packaged origin note)
    ('fresh-l10-1-commander', 'l10_1', 'L2_1.P540_Turbernian_Commander',
     None, 'fresh start has no incoming packaged edge'),
    ('fresh-l1-3-kotar', 'l1_3', 'L1_3.P1_Kotar',
     'points:0', 'new-game packaged entrance 0'),
    ('l10-2-p552', 'l10_2', 'L10.P552_Debtor',
     'l10_1', 'journey arrival from l10_1'),
    ('l10-2-p543', 'l10_2', 'L10.P543_Anarchists_Agent',
     'l10_1', 'P543 transfer arrival from l10_1'),
    ('l2-2-1-zemfira', 'l2_2_1', 'L2_1.P143_Zemfira',
     'l2_1', 'companion boundary arrival from l2_1'),
    ('l2-1-p55', 'l2_1', 'L2_1.P55_Korchma_Trader1',
     'l2_2_1', 'resource-browse arrival from l2_2_1'),
)

REACH = 6
SEARCH_LIMIT = 65536


def _goal(rows, speaker_id):
    from placed_dialogue import nearest_placed_person
    from dialogue_entry import DialogueEntryError

    def goal(x, y):
        try:
            row = nearest_placed_person(rows, (x // 12, y // 9), REACH)
        except DialogueEntryError:
            return False
        return row is not None and row[0] == speaker_id
    return goal


def _search(player, goal):
    """(reachable, steps, visited, limit) for one accepted start."""
    from scene_render import Player
    start = (player.x, player.y)
    if player.blocked(*start):
        return False, None, 0, False
    if goal(*start):
        return True, 0, 1, False
    parent = {start: None}
    queue = deque([start])
    limit = False
    end = None
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            nxt = (x + dx * Player.STEP, y + dy * Player.STEP)
            if nxt in parent:
                continue
            if len(parent) >= SEARCH_LIMIT:
                limit = True
                break
            if player.blocked(*nxt):
                continue
            parent[nxt] = (x, y)
            if goal(*nxt):
                end = nxt
                break
            queue.append(nxt)
        if end is not None or limit:
            break
    if end is None:
        return False, None, len(parent), limit
    steps = 0
    node = end
    while parent[node] is not None:
        steps += 1
        node = parent[node]
    return True, steps, len(parent), False


def _entry_rows(levels_pak, scripts_pak, level, speaker, origin):
    from travel import destination_entry_point, load_exits
    from scene_render import PERSON_UNIT, Player, load_scene
    from sef_text import level_inhabitants

    from travel import entry_point
    scene = load_scene(levels_pak, level, levels_pak, scripts_pak, None)
    rows = level_inhabitants(levels_pak, level)
    out = []
    if origin.startswith('points:'):
        candidates = [(origin[len('points:'):], 'fresh', '')]
    else:
        edges, _ = load_exits(levels_pak)
        candidates = [(edge.entry, edge.source_level, edge.script_name)
                      for edge in edges
                      if edge.target_level.casefold() == level.casefold()
                      and edge.source_level.casefold() == origin.casefold()]
    for name, source, script in candidates:
        record = {'source_level': source, 'script': script,
                  'entry': name, 'target_level': level}
        entry = entry_point(levels_pak, level, name)
        if entry is None:
            record.update(status='NO_ENTRY')
            out.append(record)
            continue
        record.update(x=entry.x, y=entry.y, direction=entry.direction)
        player = Player(scene, entry.x * PERSON_UNIT[0] + PERSON_UNIT[0] // 2,
                        entry.y * PERSON_UNIT[1] + PERSON_UNIT[1] // 2)
        if player.blocked(player.x, player.y):
            record.update(status='ENTRY_BLOCKED')
            out.append(record)
            continue
        reachable, steps, visited, limit = _search(
            player, _goal(rows, speaker))
        record.update(status=('PACKAGED' if reachable else
                              'LIMIT' if limit else 'UNREACHABLE'),
                      steps=steps, visited=visited)
        out.append(record)
    return out


def producer_rows(levels_pak, scripts_pak):
    """One row per exercised context, including every incoming candidate."""
    out = []
    for context, level, speaker, origin, note in EXERCISED:
        entries = (_entry_rows(levels_pak, scripts_pak, level, speaker, origin)
                   if origin else [])
        for record in entries:
            record['speaker'] = speaker
        packaged = [r for r in entries if r['status'] == 'PACKAGED']
        best = min(packaged, key=lambda r: r['steps']) if packaged else None
        out.append({
            'context': context,
            'level': level,
            'speaker': speaker,
            'origin': origin,
            'note': note,
            'verdict': 'PACKAGED' if best else 'ABSENT',
            'best': best,
            'entries': entries,
        })
    return out


def format_table(rows):
    lines = ['context\tlevel\tspeaker\torigin\tverdict\tentry\tsource\tscript\txy\tsteps']
    for row in rows:
        best = row['best'] or {}
        xy = ('%s,%s' % (best.get('x'), best.get('y'))
              if best else '-')
        lines.append('\t'.join((
            row['context'], row['level'], row['speaker'], row['origin'] or '-',
            row['verdict'],
            best.get('entry', '-'), best.get('source_level', '-'),
            best.get('script', '-'), xy,
            str(best.get('steps', '-')))))
    return '\n'.join(lines)


def main(argv=None):
    import argparse
    import json
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from pak_reader import Pak

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--levels', required=True)
    parser.add_argument('--scripts', required=True)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    rows = producer_rows(Pak(args.levels), Pak(args.scripts))
    if args.json:
        print(json.dumps(rows, indent=2, sort_keys=True))
    else:
        print(format_table(rows))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
