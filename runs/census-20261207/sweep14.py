"""Per-pair quest solving for the 19 state-gated NoDialoguePage pairs:
singles 1-8, pairs 0-6, triples 0-3 (nvars<=5 only). Bounded, offline."""
import os, re, sys, json, itertools
sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_reader import read_cs
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.pak_reader import Pak

PP = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
placement = {k: set(v) for k, v in json.load(open('runs/census-20261207/level_placement.json', encoding='utf-8')).items()}
KW = dict(item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set(), level_persons=placement)

base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
dead = json.load(open('runs/census-20261207/pair_full_dead.json', encoding='utf-8'))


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
for member, pairs in sorted(dead.items()):
    nodes = read_cs(pak.read(member))['nodes']
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    zeros = {v: 0 for v in names - {'LastPhrase', 'LastAnswer', 'result', 'item'}}
    uniq = sorted({(lp, la) for lp, la in pairs})
    print(member.split('\\')[-1][:45], 'pairs:', len(uniq), 'nvars:', len(zeros))
    memres = {}
    for lp, la in uniq:
        st0 = dict(zeros); st0['LastPhrase'] = lp; st0['LastAnswer'] = la
        if attempt(nodes, st0):
            memres['%d/%d' % (lp, la)] = ('ZERO',); continue
        found = None
        for var in sorted(zeros):
            for val in range(1, 9):
                st = dict(zeros); st[var] = val
                st['LastPhrase'] = lp; st['LastAnswer'] = la
                r = attempt(nodes, st)
                if r: found = ('S', var, val, r[0], r[1]); break
            if found: break
        if not found:
            for a, b in itertools.combinations(sorted(zeros), 2):
                for va in range(7):
                    for vb in range(7):
                        if va == 0 and vb == 0: continue
                        st = dict(zeros); st[a] = va; st[b] = vb
                        st['LastPhrase'] = lp; st['LastAnswer'] = la
                        r = attempt(nodes, st)
                        if r: found = ('P', a, va, b, vb, r[0], r[1]); break
                    if found: break
                if found: break
        if not found and len(zeros) <= 5:
            for a, b, c in itertools.combinations(sorted(zeros), 3):
                for va in range(4):
                    for vb in range(4):
                        for vc in range(4):
                            if va == vb == vc == 0: continue
                            st = dict(zeros); st[a] = va; st[b] = vb; st[c] = vc
                            st['LastPhrase'] = lp; st['LastAnswer'] = la
                            r = attempt(nodes, st)
                            if r: found = ('T', a, va, b, vb, c, vc, r[0], r[1]); break
                        if found: break
                    if found: break
                if found: break
        memres['%d/%d' % (lp, la)] = found
        print('  ', '%d/%d' % (lp, la), '->', found if found else 'STILL DEAD')
    out[member] = memres
json.dump(out, open('runs/census-20261207/pair_gated_solved.json', 'w', encoding='utf-8'), indent=1, default=str)
