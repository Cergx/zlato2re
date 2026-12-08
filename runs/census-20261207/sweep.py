import sys, os, json; sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.cs_reader import read_cs
from replay.pak_reader import Pak
base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
pp = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
res = json.load(open('runs/census-20261207/residual.json'))['residual']
gated = sorted(m for m, v in res.items() if v.startswith('NoDialoguePage'))
print('gated:', len(gated))
KW = dict(person_parameters=dict(pp), item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set())
out = {}
for member in gated:
    nodes = read_cs(pak.read(member))['nodes']
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    names -= {'LastPhrase', 'LastAnswer', 'result', 'item'}
    keys = []
    for var in sorted(names):
        try:
            r = evaluate_supported_dialogue(nodes, {'LastPhrase': 0, 'LastAnswer': -1, var: 1.0}, **{k: (dict(v) if isinstance(v, dict) else (set(v) if isinstance(v, set) else v)) for k, v in KW.items()})
            keys.append((var, r['phrase_key'], list(r['reply_keys'])))
        except Exception:
            pass
    out[member] = {'nvars': len(names), 'keys': keys}
    short = member.split('\\')[-1][:44]
    print('%-46s vars=%d keys=%s' % (short, len(names), [(k[0].split('.')[-1][:28], k[1]) for k in keys][:4]))
json.dump(out, open('runs/census-20261207/gate_keys.json', 'w'), ensure_ascii=False, indent=1)
