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
def attempt(nodes, st):
    try:
        r = evaluate_supported_dialogue(nodes, dict({'LastPhrase': 0, 'LastAnswer': -1}, **st), **kw())
        return (r['phrase_key'], list(r['reply_keys']))
    except Exception:
        return None
# d2: triples over 7 vars + intel 5/10
m2 = 'scripts\\dialogs\\l1_3.p2_kotar_ghost.d2.age.cs'
n2 = read_cs(pak.read(m2))['nodes']
names2 = ['Kotar_povtor', 'L06_MarvCapital_ActivateShera', 'L06_MarvCapital_s1_GetAmulet', 'L1_Svetlograd_n1_GetWeapon', 'L1_Svetlograd_s1_MainQuest', 'L23_IvlisHome_HelpIvlis', 'intel']
found = None
for trio in itertools.combinations(names2, 3):
    for x in range(3):
        for y in range(3):
            for z in range(3):
                st = {trio[0]: float(x), trio[1]: float(y), trio[2]: float(z)}
                for iv in ([5.0, 10.0] if 'intel' not in st else [None]):
                    if iv is not None: st['intel'] = iv
                    r = attempt(n2, st)
                    if r: found = (dict(st), r); break
                if found: break
            if found: break
        if found: break
    if found: break
print('d2:', found if found else 'STILL-GATED')
# d154: slava wide x GetBraslet
m4 = 'scripts\\dialogs\\zlato_scen2\\l27.p154_alive_big_tree.d154.age.cs'
n4 = read_cs(pak.read(m4))['nodes']
found4 = None
for sv in (0.0, 1.0, 5.0, 10.0, 20.0, 50.0, 100.0):
    for gb in range(4):
        for pv in range(3):
            st = {'slava': sv, 'L2_Korchma_GetBraslet': float(gb), 'L24_GreatTree_povtor': float(pv)}
            r = attempt(n4, st)
            if r: found4 = (dict(st), r); break
        if found4: break
    if found4: break
print('d154:', found4 if found4 else 'STILL-GATED')
