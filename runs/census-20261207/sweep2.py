import sys, os, json, itertools; sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.cs_reader import read_cs
from replay.pak_reader import Pak
base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
pp = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
KW = dict(person_parameters=dict(pp), item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set())
def kw():
    return {k: (dict(v) if isinstance(v, dict) else (set(v) if isinstance(v, set) else v)) for k, v in KW.items()}
prev = json.load(open('runs/census-20261207/gate_keys.json'))
out = {}
for member, info in sorted(prev.items()):
    if info['keys']: continue
    nodes = read_cs(pak.read(member))['nodes']
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    names -= {'LastPhrase', 'LastAnswer', 'result', 'item'}
    names = sorted(names)
    found = []
    if len(names) <= 4:
        grid = []
        for v in names: grid.append([(v, float(x)) for x in range(6)])
        combos = []
        for v in names:
            for x in range(6): combos.append([(v, float(x))])
        for a, b in itertools.combinations(names, 2):
            for x in range(3):
                for y in range(3): combos.append([(a, float(x)), (b, float(y))])
        seen = set()
        for c in combos:
            key = tuple(sorted(c))
            if key in seen: continue
            seen.add(key)
            try:
                st = {'LastPhrase': 0, 'LastAnswer': -1}
                for v, x in c: st[v] = x
                r = evaluate_supported_dialogue(nodes, st, **kw())
                found.append((dict(c), r['phrase_key'], list(r['reply_keys'])))
                break
            except Exception:
                pass
    out[member] = found[:2]
    short = member.split('\\')[-1][:44]
    print('%-46s %s' % (short, [( {k.split('.')[-1][:20]: v for k, v in f[0].items()}, f[1]) for f in found[:2]] or 'STILL-GATED'))
json.dump(out, open('runs/census-20261207/gate_keys2.json', 'w'), ensure_ascii=False, indent=1)
