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
prev = json.load(open('runs/census-20261207/gate_keys2.json'))
targets = [m for m, f in prev.items() if not f]
print('targets:', len(targets))
for member in sorted(set(targets)):
    nodes = read_cs(pak.read(member))['nodes']
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    names = sorted(names - {'LastPhrase', 'LastAnswer', 'result', 'item'})
    found = None
    combos = []
    for v in names:
        for x in range(11): combos.append([(v, float(x))])
    for a, b in itertools.combinations(names, 2):
        for x in range(4):
            for y in range(4): combos.append([(a, float(x)), (b, float(y))])
    if len(names) == 3:
        for x in range(3):
            for y in range(3):
                for z in range(3): combos.append([(names[0], float(x)), (names[1], float(y)), (names[2], float(z))])
    for c in combos:
        try:
            st = {'LastPhrase': 0, 'LastAnswer': -1}
            for v, x in c: st[v] = x
            r = evaluate_supported_dialogue(nodes, st, **kw())
            found = (dict(c), r['phrase_key'], list(r['reply_keys']))
            break
        except Exception:
            pass
    short = member.split('\\')[-1][:44]
    print('%-46s %s' % (short, ({k[:24]: v for k, v in found[0].items()}, found[1]) if found else 'STILL-GATED ' + str(names)))
