"""Entry-path tracer: walk the PC dispatch of a gated graph with a given state.

Reuses the evaluator's own _link/_predicate so every decision is the real
one. Logs pc/tag/decision until a D_Say (tag 48 command 32/0x20?), close
request, dead end, or error. Goal: name the killing branch + the variable
that would flip it for d2/d154-class gates.
"""
import os
import sys
sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_reader import read_cs
from replay.cs_dialogue import (_link, _predicate, D_SAY, D_CLOSE_DIALOG,
                                _number)
from replay.pak_reader import Pak

PP = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}


def load_graph(graph_name):
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'scripts.pak'))
    return read_cs(pak.read(graph_name))['nodes']


def trace(graph_name, state, person_parameters, limit=60):
    nodes = load_graph(graph_name)
    pc = 0
    visited = set()
    steps = []
    while pc is not None and len(steps) < limit:
        if pc in visited:
            steps.append((pc, None, 'CYCLE'))
            break
        visited.add(pc)
        node = nodes[pc]
        tag = node.tag
        if tag == 49:
            nxt = _link(nodes, node, 0x0C)
            steps.append((pc, tag, 'link->%s' % nxt))
            pc = nxt
            continue
        if tag in (0, 2, 6, 7, 8, 10, 11):
            try:
                verdict = _predicate(nodes, pc, state, person_parameters)
            except Exception as ex:
                steps.append((pc, tag, 'PRED-ERR %s: %s' % (type(ex).__name__, str(ex)[:80])))
                break
            nxt = _link(nodes, node, 0x0C if verdict else 0x08)
            steps.append((pc, tag, 'pred=%s -> %s' % (verdict, nxt)))
            pc = nxt
            continue
        if tag == 48 and node.f64 is not None:
            try:
                cmd = _number(node, 'command ID')
            except Exception:
                cmd = None
            steps.append((pc, tag, 'CMD %s' % cmd))
            if cmd in (D_SAY, D_CLOSE_DIALOG):
                break
            # commands continue via 0x0C like the evaluator
            nxt = _link(nodes, node, 0x0C)
            pc = nxt
            continue
        if tag == 50:
            steps.append((pc, tag, 'tag50-op'))
            nxt = _link(nodes, node, 0x0C)
            pc = nxt
            continue
        steps.append((pc, tag, 'OTHER fwd=%s' % _link(nodes, node, 0x0C)))
        pc = _link(nodes, node, 0x0C)
    return steps


if __name__ == '__main__':
    name = sys.argv[1]
    steps = trace(name, {'LastPhrase': 0, 'LastAnswer': -1}, dict(PP))
    for pc, tag, what in steps:
        print('%4d tag=%2s %s' % (pc, tag, what))
