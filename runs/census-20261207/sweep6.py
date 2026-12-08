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
members = ['scripts\\dialogs\\l1_1\\l89_3.p15_zazabornaya_bandit1.d15.age.cs',
 'scripts\\dialogs\\l89\\l89_3.p15_zazabornaya_bandit1.d15.age.cs',
 'scripts\\dialogs\\l3_1\\l3_2.p344_marvian_podstrekatel.d344.age.cs',
 'scripts\\dialogs\\l9_1\\l9_3.p456_port_slut.d456.age.cs',
 'scripts\\dialogs\\scen\\l7_2.p175_caravans_city_main_guardian.d175.age.cs',
 'scripts\\dialogs\\scen\\l7_2.p178_top_rebel_leader.d178.age.cs',
 'scripts\\dialogs\\l1_3.p2_kotar_ghost.d2.age.cs',
 'scripts\\dialogs\\zlato_scen2\\l27.p154_alive_big_tree.d154.age.cs']
for member in members:
    nodes = read_cs(pak.read(member))['nodes']
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    names = sorted(names - {'LastPhrase', 'LastAnswer', 'result', 'item'})
    found = None
    combos = []
    for a, b in itertools.combinations(names, 2):
        for x in range(9):
            for y in range(9): combos.append([(a, float(x)), (b, float(y))])
    if len(names) <= 4:
        for t in itertools.combinations(names, 3):
            for x in range(4):
                for y in range(4):
                    for z in range(4): combos.append([(t[0], float(x)), (t[1], float(y)), (t[2], float(z))])
    for c in combos:
        try:
            st = dict({'LastPhrase': 0, 'LastAnswer': -1}, **dict(c))
            r = evaluate_supported_dialogue(nodes, st, **kw())
            found = (dict(c), r['phrase_key'], list(r['reply_keys']))
            break
        except Exception:
            pass
    short = member.split('\\')[-1][:44]
    print('%-46s %s' % (short, ({k[:20]: v for k, v in found[0].items()}, found[1]) if found else ('STILL-GATED', len(names))))
    if found:
        allk = json.load(open('runs/census-20261207/all_keys.json'))
        allk[member] = (found[0], found[1], found[2])
        json.dump(allk, open('runs/census-20261207/all_keys.json', 'w'), ensure_ascii=False, indent=1)
