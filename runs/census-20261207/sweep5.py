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
res = json.load(open('runs/census-20261207/residual.json'))['residual']
targets = sorted(set(m for m, v in res.items() if v.startswith('retries')))
targets += ['scripts\\dialogs\\l1_3.p2_kotar_ghost.d2.age.cs', 'scripts\\dialogs\\zlato_scen2\\l27.p154_alive_big_tree.d154.age.cs']
out = {}
for member in targets:
    try:
        nodes = read_cs(pak.read(member))['nodes']
    except Exception as ex:
        print(member.split('\\')[-1][:44], 'READ-ERR', str(ex)[:40]); continue
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    names = sorted(names - {'LastPhrase', 'LastAnswer', 'result', 'item'})
    found = None
    combos = []
    for v in names:
        for x in range(9): combos.append([(v, float(x))])
    if len(names) <= 8:
        for a, b in itertools.combinations(names, 2):
            for x in range(4):
                for y in range(4): combos.append([(a, float(x)), (b, float(y))])
    for c in combos:
        try:
            st = dict({'LastPhrase': 0, 'LastAnswer': -1}, **dict(c))
            r = evaluate_supported_dialogue(nodes, st, **kw())
            found = (dict(c), r['phrase_key'], list(r['reply_keys']))
            break
        except Exception:
            pass
    out[member] = found
    short = member.split('\\')[-1][:44]
    print('%-46s %s' % (short, ({k[:22]: v for k, v in found[0].items()}, found[1]) if found else ('STILL-GATED', len(names))))
json.dump({m: v for m, v in out.items() if v}, open('runs/census-20261207/keys3.json', 'w'), ensure_ascii=False, indent=1)
