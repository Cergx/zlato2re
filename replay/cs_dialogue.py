"""Strict evaluator for the observed l1_3 Kotar dialogue path.

This is intentionally not a general CScript VM. Unsupported node, command,
state, cycle, or record shapes fail closed rather than falling back to captures.
"""

import math


D_SAY = 0x01000004
D_ANSWER = 0x01000006
D_QUEST_COMPLETE = 0x07000000
D_PLAY_SOUND = 0x01000007
SUPPORTED_STATE = frozenset(('LastPhrase', 'LastAnswer', 'Kotar_povtor'))


class UnsupportedDialogueScript(ValueError):
    """The parsed CScript path exceeds the recovered execution subset."""


def _link(nodes, node, offset):
    value = node.dword.get(offset)
    if value is None or value == 0:
        return None
    if not (isinstance(value, tuple) and len(value) == 2 and value[0] == 'node'):
        raise UnsupportedDialogueScript('unresolved node link at +0x%X' % offset)
    index = value[1]
    if not isinstance(index, int) or not 0 <= index < len(nodes):
        raise UnsupportedDialogueScript('node link outside parsed graph: %r' % (index,))
    return index


def _number(node, label):
    try:
        value = float(node.f64)
    except (TypeError, ValueError, OverflowError):
        raise UnsupportedDialogueScript('%s is not numeric' % label)
    if not math.isfinite(value) or not value.is_integer():
        raise UnsupportedDialogueScript('%s is not a finite integer' % label)
    return int(value)


def _name(node):
    if not isinstance(node.s, bytes):
        raise UnsupportedDialogueScript('state name is not a byte string')
    try:
        return node.s.decode('ascii')
    except UnicodeDecodeError as exc:
        raise UnsupportedDialogueScript('state name is not ASCII') from exc


def _argument(nodes, call, offset=0x18):
    arg_index = _link(nodes, call, offset)
    if arg_index is None:
        raise UnsupportedDialogueScript('command has no supported argument')
    if call.dword.get(offset + 4) not in (None, 0):
        raise UnsupportedDialogueScript('command has more than one argument')
    return nodes[arg_index]


def evaluate_supported_dialogue(nodes, initial_state):
    """Calculate dialogue output, local writes, and D_PlaySound references.

    QuestComplete requests are retained as deferred command records with an
    explicitly unresolved native effect. D_PlaySound references are collected
    as port actions; the caller may route them to an audio backend. This does
    not establish native mixing, spatial parameters, or the Server/Client
    command handoff.

    Supported control flow: tag-49 continuation, tag-7 equality branches,
    and tag-50 wrappers with convergent continuations. D_Say/D_Answer output
    and the observed Kotar_povtor assignment are calculated. The graph's first
    node is the supported entry point.
    """
    if not nodes or not isinstance(initial_state, dict):
        raise UnsupportedDialogueScript('missing graph or dialogue state')
    state = dict(initial_state)
    for key in ('LastPhrase', 'LastAnswer'):
        if key not in state or not isinstance(state[key], (int, float)) or not math.isfinite(state[key]):
            raise UnsupportedDialogueScript('missing finite %s state' % key)
    pc = 0
    visited = set()
    phrase_key = None
    reply_keys = []
    audio_commands = []
    state_writes = []
    deferred_commands = []

    while pc is not None:
        if pc in visited:
            raise UnsupportedDialogueScript('cycle before dialogue record end')
        visited.add(pc)
        if len(visited) > len(nodes):
            raise UnsupportedDialogueScript('step limit exceeded')
        node = nodes[pc]

        if node.tag == 49:
            pc = _link(nodes, node, 0x0C)
            continue

        if node.tag == 7:
            left_index = _link(nodes, node, 0x10)
            right_index = _link(nodes, node, 0x14)
            if left_index is None or right_index is None:
                raise UnsupportedDialogueScript('incomplete equality predicate')
            left, right = nodes[left_index], nodes[right_index]
            if left.tag != 23 or right.tag != 24:
                raise UnsupportedDialogueScript('unsupported predicate operands')
            name = _name(left)
            if name not in SUPPORTED_STATE or name not in state:
                raise UnsupportedDialogueScript('unsupported or absent state variable %r' % name)
            expected = right.f64
            actual = state[name]
            if not isinstance(expected, (int, float)) or not math.isfinite(expected):
                raise UnsupportedDialogueScript('predicate constant is not finite')
            pc = _link(nodes, node, 0x0C if actual == expected else 0x08)
            continue

        if node.tag == 50:
            left_index = _link(nodes, node, 0x10)
            right_index = _link(nodes, node, 0x14)
            true_next = _link(nodes, node, 0x0C)
            false_next = _link(nodes, node, 0x08)
            if true_next != false_next:
                raise UnsupportedDialogueScript('non-convergent tag-50 continuation')
            if left_index is None or right_index is None:
                raise UnsupportedDialogueScript('incomplete tag-50 operation')
            left, right = nodes[left_index], nodes[right_index]
            if left.tag == 23 and right.tag == 24:
                name = _name(left)
                if name != 'Kotar_povtor':
                    raise UnsupportedDialogueScript('unsupported state write %r' % name)
                value = right.f64
                if not isinstance(value, (int, float)) or not math.isfinite(value):
                    raise UnsupportedDialogueScript('state-write value is not finite')
                state[name] = value
                state_writes.append((name, value))
            elif left.tag == 23 and right.tag == 48:
                name = _name(left)
                if name != 'result':
                    raise UnsupportedDialogueScript('unsupported call result target %r' % name)
                command = _number(right, 'command ID')
                arg = _argument(nodes, right)
                if command == D_SAY:
                    if arg.tag != 24:
                        raise UnsupportedDialogueScript('D_Say argument is not numeric')
                    key = _number(arg, 'D_Say key')
                    if phrase_key is not None:
                        return _result(phrase_key, reply_keys, state, audio_commands, state_writes, deferred_commands, visited)
                    phrase_key = key
                elif command == D_ANSWER:
                    if phrase_key is None or arg.tag != 24:
                        raise UnsupportedDialogueScript('D_Answer before D_Say or nonnumeric key')
                    reply_keys.append(_number(arg, 'D_Answer key'))
                elif command == D_PLAY_SOUND:
                    if arg.tag != 22 or not isinstance(arg.s, bytes):
                        raise UnsupportedDialogueScript('D_PlaySound argument is not a string')
                    try:
                        reference = arg.s.decode('ascii')
                    except UnicodeDecodeError as exc:
                        raise UnsupportedDialogueScript('D_PlaySound reference is not ASCII') from exc
                    if not reference:
                        raise UnsupportedDialogueScript('D_PlaySound reference is empty')
                    audio_commands.append(reference)
                elif command == D_QUEST_COMPLETE:
                    if arg.tag != 22 or not isinstance(arg.s, bytes):
                        raise UnsupportedDialogueScript('RS_QuestComplete argument is not a byte string')
                    try:
                        quest_reference = arg.s.decode('ascii')
                    except UnicodeDecodeError as exc:
                        raise UnsupportedDialogueScript('RS_QuestComplete reference is not ASCII') from exc
                    if not quest_reference:
                        raise UnsupportedDialogueScript('RS_QuestComplete reference is empty')
                    deferred_commands.append({
                        'command_id': command,
                        'reference': quest_reference,
                        'effect': 'UNRESOLVED_NATIVE_QUEST_EFFECT',
                    })
                else:
                    raise UnsupportedDialogueScript('unsupported command 0x%08X' % command)
            else:
                raise UnsupportedDialogueScript('unsupported tag-50 operation %d/%d' % (left.tag, right.tag))
            pc = true_next
            continue

        raise UnsupportedDialogueScript('unsupported node tag %d at %d' % (node.tag, pc))

    if phrase_key is None:
        raise UnsupportedDialogueScript('path produced no D_Say phrase')
    return _result(phrase_key, reply_keys, state, audio_commands, state_writes, deferred_commands, visited)


def _result(phrase_key, reply_keys, state, audio_commands, state_writes, deferred_commands, visited):
    return {
        'phrase_key': phrase_key,
        'reply_keys': tuple(reply_keys),
        'state': state,
        'audio_commands': tuple(audio_commands),
        'state_writes': tuple(state_writes),
        'deferred_commands': tuple(deferred_commands),
        'visited_nodes': len(visited),
    }
