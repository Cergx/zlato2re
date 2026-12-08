"""Dead-pair tail: non-state inputs (INT/REPUTATION sweeps) then triples 0-4
then wide singles 9-20. Bounded: only still-dead pairs from pair_dead_pairs."""
import os, re, sys, json, itertools
sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_reader import read_cs
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.pak_reader import Pak

PP = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
KW = dict(item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set())

base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
prev = json.load(open('runs/census-20261207/pair_dead_pairs.json', encoding='utf-8'))


def attempt(nodes, st, pp):
    st = dict(st)
    for _ in range(6):
        try:
            r = evaluate_supported_dialogue(nodes, dict(st), person_parameters=dict(pp), **KW)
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
        found = None
        st0 = dict(zeros); st0['LastPhrase'] = lp; st0['LastAnswer'] = la
        for iv in list(range(1, 21)):
            pp = dict(PP); pp['INTELLIGENCE'] = iv
            r = attempt(nodes, st0, pp)
            if r: found = ('INT', iv, r[0], r[1]); break
        if not found:
            for rv in range(0, 11):
                pp = dict(PP); pp['REPUTATION'] = rv
                r = attempt(nodes, st0, pp)
                if r: found = ('REP', rv, r[0], r[1]); break
        if not found:
            for a, b, c in itertools.combinations(sorted(zeros), 3):
                for va in range(5):
                    for vb in range(5):
                        for vc in range(5):
                            if va == vb == vc == 0: continue
                            st = dict(zeros); st[a] = va; st[b] = vb; st[c] = vc
                            st['LastPhrase'] = lp; st['LastAnswer'] = la
                            r = attempt(nodes, st, PP)
                            if r: found = ('TRI', a, va, b, vb, c, vc, r[0], r[1]); break
                        if found: break
                    if found: break
                if found: break
        if not found:
            for var in sorted(zeros):
                for val in range(9, 21):
                    st = dict(zeros); st[var] = val
                    st['LastPhrase'] = lp; st['LastAnswer'] = la
                    r = attempt(nodes, st, PP)
                    if r: found = ('WIDE', var, val, r[0], r[1]); break
                if found: break
        memres[key] = found
        print('  ', key, '->', found if found else 'STILL DEAD')
    out[member] = memres
json.dump(out, open('runs/census-20261207/pair_dead_tail.json', 'w', encoding='utf-8'), indent=1)
