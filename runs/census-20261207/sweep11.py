"""Constraint-driven dead-pair solver: walk the zero-state path, collect the
leaf comparisons over quest vars, compute the flipping value from the
operands (== -> const, > -> const+1, < -> const-1), and try singles then
pairs. Reports the minimal opening assignment or STILL DEAD."""
import os, re, sys, json, itertools
sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_reader import read_cs
from replay.cs_dialogue import (_link, _predicate, _operand_value,
                                evaluate_supported_dialogue)
from replay.pak_reader import Pak

PP = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
KW = dict(item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set())
SKIP_VARS = {'LastPhrase', 'LastAnswer', 'result', 'item'}

base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
prev = json.load(open('runs/census-20261207/pair_dead_pairs.json', encoding='utf-8'))


def var_of(node):
    if node.tag == 23 and isinstance(node.s, bytes):
        try: return node.s.decode('ascii')
        except Exception: return None
    return None


def const_of(nodes, node, st):
    try:
        v = _operand_value(nodes, node, st, dict(PP))
    except Exception:
        return None
    return v if isinstance(v, (int, float)) else None


def collect_leaves(nodes, index, st, out, active=None):
    if active is None: active = set()
    if index in active: return
    active.add(index)
    node = nodes[index]
    if node.tag in (0, 2):
        collect_leaves(nodes, _link(nodes, node, 0x10), st, out, active)
        collect_leaves(nodes, _link(nodes, node, 0x14), st, out, active)
    elif node.tag in (6, 7, 8, 10, 11):
        l, r = _link(nodes, node, 0x10), _link(nodes, node, 0x14)
        if l is not None and r is not None:
            out.append((index, node.tag, l, r))
    active.remove(index)


def attempt(nodes, st):
    st = dict(st)
    for _ in range(6):
        try:
            r = evaluate_supported_dialogue(nodes, dict(st), person_parameters=dict(PP), **KW)
            return (r['phrase_key'], list(r['reply_keys']))
        except Exception as ex:
            m = re.search(r"'([^']+)'", str(ex))
            if type(ex).__name__ == 'UnsupportedDialogueScript' and m and ('absent' in str(ex) or 'requires existing' in str(ex)):
                st[m.group(1)] = 0
            else:
                return None
    return None


out = {}
for member, pairs in sorted(prev.items()):
    dead = [k for k, v in pairs.items() if v is None]
    if not dead: continue
    nodes = read_cs(pak.read(member))['nodes']
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    zeros = {v: 0 for v in names - SKIP_VARS}
    print(member.split('\\')[-1][:45], 'dead:', len(dead))
    memres = {}
    for key in dead:
        lp, la = (int(x) for x in key.split('/'))
        st0 = dict(zeros); st0['LastPhrase'] = lp; st0['LastAnswer'] = la
        # walk zero path, collect leaves
        pc = None
        for i, n in enumerate(nodes):
            if n.tag == 7:
                l = _link(nodes, n, 0x10); r = _link(nodes, n, 0x14)
                if l is not None and r is not None and nodes[l].tag == 23 and nodes[l].s == b'LastPhrase' and nodes[r].tag == 24 and int(nodes[r].f64) == lp:
                    pc = _link(nodes, n, 0x0c); break
        leaves = []
        visited = set(); steps = 0
        while pc is not None and steps < 500:
            if pc in visited: break
            visited.add(pc); steps += 1
            node = nodes[pc]
            if node.tag == 49: pc = _link(nodes, node, 0x0c); continue
            if node.tag in (0, 2, 6, 7, 8, 10, 11):
                collect_leaves(nodes, pc, st0, leaves)
                try: v = _predicate(nodes, pc, st0, dict(PP))
                except Exception: break
                pc = _link(nodes, node, 0x0c if v else 0x08); continue
            if node.tag in (48, 50): pc = _link(nodes, node, 0x0c); continue
            break
        # candidate flips from False leaves over quest vars
        cands = []
        seen_vc = set()
        for idx, tag, l, r in leaves:
            try: verdict = _predicate(nodes, idx, st0, dict(PP))
            except Exception: continue
            if verdict: continue
            ln, rn = nodes[l], nodes[r]
            lv, rv = var_of(ln), var_of(rn)
            if tag == 7:
                if lv and lv not in SKIP_VARS and rv is None:
                    c = const_of(nodes, rn, st0)
                    if c is not None and (lv, c) not in seen_vc:
                        seen_vc.add((lv, c)); cands.append((lv, c))
                elif rv and rv not in SKIP_VARS and lv is None:
                    c = const_of(nodes, ln, st0)
                    if c is not None and (rv, c) not in seen_vc:
                        seen_vc.add((rv, c)); cands.append((rv, c))
            elif tag in (10,):
                if lv and lv not in SKIP_VARS and rv is None:
                    c = const_of(nodes, rn, st0)
                    if c is not None: cands.append((lv, c + 1))
            elif tag in (6, 8, 11):
                # first < second
                if lv and lv not in SKIP_VARS and rv is None:
                    c = const_of(nodes, rn, st0)
                    if c is not None: cands.append((lv, c - 1))
                elif rv and rv not in SKIP_VARS and lv is None:
                    c = const_of(nodes, ln, st0)
                    if c is not None: cands.append((rv, c + 1))
        found = None
        for var, val in cands[:40]:
            st = dict(st0); st[var] = val
            r = attempt(nodes, st)
            if r: found = ('SINGLE', var, val, r[0], r[1]); break
        if not found:
            for (v1, c1), (v2, c2) in itertools.combinations(cands[:20], 2):
                if v1 == v2: continue
                st = dict(st0); st[v1] = c1; st[v2] = c2
                r = attempt(nodes, st)
                if r: found = ('PAIR', v1, c1, v2, c2, r[0], r[1]); break
        memres[key] = found
        print('  ', key, 'leaves=%d cands=%d' % (len(leaves), len(cands)), '->', found if found else 'STILL DEAD')
    out[member] = memres
json.dump(out, open('runs/census-20261207/pair_dead_solver.json', 'w', encoding='utf-8'), indent=1)
