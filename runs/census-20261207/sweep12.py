"""Branch-exploring solver: DFS from the pair's ladder node, forking both ways
at single-leaf quest predicates (LastPhrase/LastAnswer/person leaves follow
their fixed verdict). Records the constraint set of the first path reaching
a D_Say; solves ==/>/< constraints to a minimal assignment. Compounds with
quest vars are followed at zero (recorded complex) to bound the search."""
import os, re, sys, json
sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_reader import read_cs
from replay.cs_dialogue import (_link, _predicate, _operand_value, D_SAY,
                                _number, evaluate_supported_dialogue)
from replay.pak_reader import Pak

PP = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
KW = dict(item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set())
FIXED = {'LastPhrase', 'LastAnswer'}

base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
prev = json.load(open('runs/census-20261207/pair_dead_pairs.json', encoding='utf-8'))


def var_of(node):
    if node.tag == 23 and isinstance(node.s, bytes):
        try: return node.s.decode('ascii')
        except Exception: return None
    return None


def leaf_info(nodes, idx, st):
    """Single-leaf quest comparison or None. Returns (var, op, const)."""
    node = nodes[idx]
    if node.tag not in (6, 7, 8, 10, 11): return None
    l, r = _link(nodes, node, 0x10), _link(nodes, node, 0x14)
    if l is None or r is None: return None
    ln, rn = nodes[l], nodes[r]
    lv, rv = var_of(ln), var_of(rn)
    try:
        if lv and lv not in FIXED and (rv is None or rv in FIXED or True):
            c = _operand_value(nodes, rn, st, dict(PP))
            if isinstance(c, (int, float)) and (rv is None or rv in FIXED):
                return (lv, node.tag, c, True)
        if rv and rv not in FIXED and (lv is None or lv in FIXED):
            c = _operand_value(nodes, ln, st, dict(PP))
            if isinstance(c, (int, float)) and (lv is None or lv in FIXED):
                return (rv, node.tag, c, False)
    except Exception:
        return None
    return None


def solve(constraints):
    """constraints: list of (var, tag, const, var_first, need_true). Minimal dict or None on conflict."""
    assign = {}
    for var, tag, const, first, need in constraints:
        if tag == 7:
            val = const if need else (const + 1)
        elif tag == 10:  # actual > expected
            if first: val = (const + 1) if need else const
            else: val = (const - 1) if need else const
        else:  # 6/8/11: first < second
            if first: val = (const - 1) if need else const
            else: val = (const + 1) if need else const
        if var in assign and assign[var] != val:
            return None
        assign[var] = val
    return assign


def dfs(nodes, pc, st, constraints, budget):
    """Returns (constraints, say_pc) or None. Mutates budget[0]."""
    visited = set()
    while pc is not None:
        if budget[0] <= 0: return None
        budget[0] -= 1
        if pc in visited: return None
        visited.add(pc)
        node = nodes[pc]
        if node.tag == 49:
            pc = _link(nodes, node, 0x0c); continue
        if node.tag == 48 and node.f64 is not None:
            try:
                if _number(node, 'command ID') == D_SAY:
                    return (constraints, pc)
            except Exception:
                pass
            pc = _link(nodes, node, 0x0c); continue
        if node.tag == 50:
            pc = _link(nodes, node, 0x0c); continue
        if node.tag in (0, 2, 6, 7, 8, 10, 11):
            info = leaf_info(nodes, pc, st)
            if info is None:
                try: v = _predicate(nodes, pc, st, dict(PP))
                except Exception: return None
                pc = _link(nodes, node, 0x0c if v else 0x08); continue
            var, tag, const, first = info
            for need in (True, False):
                nxt = _link(nodes, node, 0x0c if need else 0x08)
                r = dfs(nodes, nxt, st, constraints + [(var, tag, const, first, need)], budget)
                if r is not None: return r
            return None
        return None
    return None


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
    zeros = {v: 0 for v in names - {'LastPhrase', 'LastAnswer', 'result', 'item'}}
    print(member.split('\\')[-1][:45], 'dead:', len(dead))
    memres = {}
    for key in dead:
        lp, la = (int(x) for x in key.split('/'))
        st0 = dict(zeros); st0['LastPhrase'] = lp; st0['LastAnswer'] = la
        pc = None
        for i, n in enumerate(nodes):
            if n.tag == 7:
                l = _link(nodes, n, 0x10); r = _link(nodes, n, 0x14)
                if l is not None and r is not None and nodes[l].tag == 23 and nodes[l].s == b'LastPhrase' and nodes[r].tag == 24 and int(nodes[r].f64) == lp:
                    pc = _link(nodes, n, 0x0c); break
        budget = [4000]
        r = dfs(nodes, pc, st0, [], budget) if pc is not None else None
        found = None
        if r is not None:
            constraints, say_pc = r
            assign = solve(constraints)
            if assign is not None:
                st = dict(st0); st.update(assign)
                res = attempt(nodes, st)
                if res: found = (assign, say_pc, res[0], res[1])
        memres[key] = (found if found else ('NO-PATH' if r is None else 'CONFLICT'))
        print('  ', key, '->', memres[key])
    out[member] = memres
json.dump(out, open('runs/census-20261207/pair_dead_dfs.json', 'w', encoding='utf-8'), indent=1, default=str)
