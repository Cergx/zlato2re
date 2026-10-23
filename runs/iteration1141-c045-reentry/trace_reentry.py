from __future__ import annotations

import hashlib
import json
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path

if ROOT != Path(resolve_host_path('project_root', must_exist=True)).resolve():
    raise RuntimeError('analysis path differs from configured project_root')
sys.path.insert(0, str(ROOT / 'replay'))
from cs_reader import read_cs
from dialogue_key import DialogueResolver
from host_data import pak_data_dir
from pak_reader import Pak

KEY = r'l1_1\l1_1.p387_poison_plotnik.d387.age'
MEMBER = r'scripts\dialogs\l1_1\l1_1.p387_poison_plotnik.d387.age.cs'
PAK_SHA256 = '25c2cf44dc3b45b6a1cc5cf0ff768efa9b4b76032fa590bc99018e6daa5aab46'
MEMBER_SHA256 = '39e23094eb6facf472eb54ac5b443d130fdef80a221c593b7fc9a68b73f34809'
OUT = assert_writable_target(ROOT / 'runs' / 'iteration1141-c045-reentry' / 'trace_sensitivity.json')

D_SAY = 0x01000004
D_ANSWER = 0x01000006
D_CLOSE = 0x01000005
RS_TEST_PERSON_HAS_ITEM = 0x05000000
RS_PERSON_REMOVE_ITEM = 0x05000005
RS_PERSON_ADD_ITEM = 0x05000004


def link(nodes, node, offset):
    value = node.dword.get(offset)
    if value in (None, 0):
        return None
    if isinstance(value, tuple) and len(value) == 2 and value[0] == 'node':
        index = value[1]
        if isinstance(index, int) and 0 <= index < len(nodes):
            return index
    raise ValueError('unresolved/out-of-range node link %r at +0x%x' % (value, offset))


def atom(node):
    if node.tag in (22, 23) and isinstance(node.s, bytes):
        return node.s.decode('cp1251')
    if node.tag in (24, 48):
        return node.f64
    return None


def predicate(nodes, index, state, active=None):
    active = set() if active is None else active
    if index in active:
        raise ValueError('cyclic expression at node %d' % index)
    active.add(index)
    try:
        node = nodes[index]
        left_i, right_i = link(nodes, node, 0x10), link(nodes, node, 0x14)
        if left_i is None or right_i is None:
            raise ValueError('incomplete predicate at node %d' % index)
        if node.tag == 2:
            left = predicate(nodes, left_i, state, active)
            right = predicate(nodes, right_i, state, active)
            return False if left is False or right is False else (True if left is right is True else None)
        if node.tag == 0:
            left = predicate(nodes, left_i, state, active)
            right = predicate(nodes, right_i, state, active)
            return True if left is True or right is True else (False if left is right is False else None)
        if node.tag not in (7, 10, 11):
            raise ValueError('unsupported predicate tag %d at node %d' % (node.tag, index))
        left_node, right_node = nodes[left_i], nodes[right_i]
        name, expected = atom(left_node), atom(right_node)
        actual = state.get(name)
        if not isinstance(name, str) or actual is None or expected is None:
            return None
        if node.tag == 7:
            return actual == expected
        return actual > expected if node.tag == 10 else actual < expected
    finally:
        active.remove(index)


def call_data(nodes, node):
    left_i, right_i = link(nodes, node, 0x10), link(nodes, node, 0x14)
    if left_i is None or right_i is None:
        raise ValueError('incomplete tag-50 node')
    left, right = nodes[left_i], nodes[right_i]
    target = atom(left)
    if left.tag != 23 or right.tag != 48:
        return target, None, []
    command = int(right.f64)
    args = []
    for offset in (0x18, 0x1c, 0x20):
        arg_i = link(nodes, right, offset)
        args.append(atom(nodes[arg_i]) if arg_i is not None else None)
    return target, command, args


def page_results(nodes, initial, item_count):
    queue = deque([(0, dict(initial), None, [], [], [])])
    finished = []
    seen = set()
    while queue:
        pc, state, phrase, replies, visited, query_nodes = queue.popleft()
        key = (pc, tuple(sorted(state.items())), phrase, tuple(replies), tuple(query_nodes))
        if key in seen:
            continue
        seen.add(key)
        if len(visited) > len(nodes):
            finished.append({'stop': 'step_limit', 'visited': visited, 'queries': query_nodes})
            continue
        if pc in visited:
            finished.append({'stop': 'cycle', 'visited': visited, 'queries': query_nodes})
            continue
        visited = visited + [pc]
        node = nodes[pc]
        if node.tag == 49:
            nxt = link(nodes, node, 0x0c)
            if nxt is not None:
                queue.append((nxt, state, phrase, replies, visited, query_nodes))
            else:
                finished.append({'stop': 'end', 'phrase': phrase, 'replies': replies,
                                 'visited': visited, 'queries': query_nodes})
            continue
        if node.tag in (0, 2, 7, 10, 11):
            result = predicate(nodes, pc, state)
            offsets = (0x0c, 0x08) if result is None else ((0x0c,) if result else (0x08,))
            for offset in offsets:
                nxt = link(nodes, node, offset)
                if nxt is not None:
                    queue.append((nxt, dict(state), phrase, list(replies), visited, list(query_nodes)))
                else:
                    finished.append({'stop': 'null_branch', 'predicate': pc,
                                     'visited': visited, 'queries': query_nodes})
            continue
        if node.tag == 50:
            target, command, args = call_data(nodes, node)
            then, otherwise = link(nodes, node, 0x0c), link(nodes, node, 0x08)
            nexts = tuple(dict.fromkeys(x for x in (then, otherwise) if x is not None))
            if command is None:
                rhs_i = link(nodes, node, 0x14)
                rhs = nodes[rhs_i]
                if rhs.tag == 24 and target is not None:
                    state[target] = rhs.f64
                for nxt in nexts:
                    queue.append((nxt, dict(state), phrase, list(replies), visited, list(query_nodes)))
                continue
            if command == D_SAY:
                if phrase is not None:
                    finished.append({'stop': 'next_phrase', 'phrase': phrase,
                                     'replies': replies, 'next_phrase': args[0],
                                     'visited': visited, 'queries': query_nodes})
                    continue
                phrase = args[0]
            elif command == D_ANSWER:
                replies = replies + [args[0]]
            elif command == D_CLOSE:
                finished.append({'stop': 'close', 'phrase': phrase, 'replies': replies,
                                 'visited': visited, 'queries': query_nodes})
                continue
            elif command == RS_TEST_PERSON_HAS_ITEM:
                if args[:2] != ['Hero', 'QST_1_0_4'] or target != 'item':
                    finished.append({'stop': 'unsupported_item_query', 'node': pc,
                                     'args': args, 'visited': visited, 'queries': query_nodes})
                    continue
                state['item'] = 1.0 if item_count > 0 else 0.0
                query_nodes = query_nodes + [pc]
            elif command in (RS_PERSON_REMOVE_ITEM, RS_PERSON_ADD_ITEM):
                finished.append({'stop': 'item_mutation', 'node': pc, 'command': command,
                                 'args': args, 'phrase': phrase, 'replies': replies,
                                 'visited': visited, 'queries': query_nodes})
                continue
            else:
                # Other call results are unknown. Preserve their control-flow
                # possibilities instead of assuming success/failure semantics.
                if target is not None:
                    state[target] = None
            for nxt in nexts:
                queue.append((nxt, dict(state), phrase, list(replies), visited, list(query_nodes)))
            if not nexts:
                finished.append({'stop': 'null_command_edge', 'node': pc,
                                 'visited': visited, 'queries': query_nodes})
            continue
        finished.append({'stop': 'unsupported_tag', 'node': pc, 'tag': node.tag,
                         'visited': visited, 'queries': query_nodes})
    return finished


pak = Pak(str(Path(pak_data_dir()) / 'scripts.pak'))
if hashlib.sha256(pak.data).hexdigest() != PAK_SHA256:
    raise RuntimeError('scripts.pak identity changed')
resolver = DialogueResolver(pak)
member, resolution = resolver.resolve(KEY)
if member is None or member.casefold() != MEMBER.casefold():
    raise RuntimeError('resolver mismatch: %r via %r' % (member, resolution))
blob = pak.read(member)
member_sha = hashlib.sha256(blob).hexdigest()
if member_sha != MEMBER_SHA256:
    raise RuntimeError('P387 member identity changed')
parsed = read_cs(blob)
nodes = parsed['nodes']
if parsed.get('end') != len(blob) or parsed.get('out_of_range_links') or len(nodes) != 458:
    raise RuntimeError('P387 exact parse closure/control mismatch')

scenarios = [
    ('preaction_entry_positive_control', 0.0, 0.0, 5.0, 0.0),
    ('preaction_item_page_positive_control', 0.0, 0.0, 6.0, 3.0),
    ('post_action_last_phrase_reset_candidate', 0.0, 0.0, 10.0, 3.0),
    ('post_action_last_answer_reset_candidate', 2214.0, 0.0, 10.0, 3.0),
    ('post_action_fresh_phrase_candidate', 0.0, 2215.0, 10.0, 3.0),
    ('post_action_retained_phrase_candidate', 2214.0, 2215.0, 10.0, 3.0),
]
results = []
for name, last_phrase, last_answer, l1_state, plotnik_repeat in scenarios:
    for count in (0, 1):
        initial = {
            'LastPhrase': last_phrase,
            'LastAnswer': last_answer,
            'L1_Svetlograd_n3_GetElexir': l1_state,
            'plotnik_povtor': plotnik_repeat,
            'item': 0.0,
        }
        outcomes = page_results(nodes, initial, count)
        results.append({
            'scenario': name,
            'QST_1_0_4_count_input': count,
            'entry_state': initial,
            'outcomes': outcomes,
            'target_query_nodes_reached': sorted({
                q for outcome in outcomes for q in outcome.get('queries', [])
            }),
        })

by_name = {name: [r for r in results if r['scenario'] == name] for name, *_ in scenarios}
positive_402 = by_name['preaction_entry_positive_control']
positive_350 = by_name['preaction_item_page_positive_control']
if not any(402 in row['target_query_nodes_reached'] for row in positive_402):
    raise RuntimeError('positive control failed node402: ' + json.dumps(positive_402, ensure_ascii=False))
if not any(350 in row['target_query_nodes_reached'] for row in positive_350):
    raise RuntimeError('positive control failed node350: ' + json.dumps(positive_350, ensure_ascii=False))

result = {
    'schema': 1,
    'iteration': 1141,
    'question': 'Can the exact P387 graph reach its QST_1_0_4 presence queries on a later invocation after the authored removal route, keeping other values fixed?',
    'source': {
        'scripts_pak_sha256': PAK_SHA256,
        'resource_key': KEY,
        'member': member,
        'member_sha256': member_sha,
        'resolution': resolution,
        'size': len(blob),
        'parsed_end': parsed['end'],
        'node_count': len(nodes),
        'out_of_range_links': parsed['out_of_range_links'],
        'positive_control_nodes': {'entry_query': 402, 'item_page_query': 350},
    },
    'conditional_post_action_state': {
        'L1_Svetlograd_n3_GetElexir': 10.0,
        'plotnik_povtor': 3.0,
        'LastPhrase_if_retained': 2214.0,
        'LastAnswer': 2215.0,
        'QST_1_0_4_count_after_successful_remove': 0,
        'status': 'source-derived hypothetical state; no ordinary execution observed',
    },
    'method_limits': [
        'This is a branch-level source calculation over the exact P387 graph, not a native or port dialogue execution.',
        'The unknown native rule that initializes or preserves LastPhrase/LastAnswer on ordinary reopen is not inferred; both fresh-phrase and retained-phrase candidates are compared.',
        'Unknown command results are nondeterministic and may fork control flow; unsupported item queries stop a path. Only P387 QST_1_0_4 presence queries are modeled.',
        'QST_1_0_4 count 0 versus 1 is the only ablated input; all listed dialogue and quest values are otherwise identical.',
    ],
    'scenarios': results,
}
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'output': OUT.relative_to(ROOT).as_posix(), 'source': result['source'],
                  'scenario_query_nodes': [
                      (row['scenario'], row['QST_1_0_4_count_input'], row['target_query_nodes_reached'])
                      for row in results
                  ]}, ensure_ascii=False, indent=2))
