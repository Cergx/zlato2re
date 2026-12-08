import sys, os, re, json
sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.cs_reader import read_cs
from replay.pak_reader import Pak
base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
pp = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
members = sorted(m for m in pak.by_name if m.endswith('.cs'))
print('graphs:', len(members))
ok, residual = {}, {}
for member in members:
    nodes = read_cs(pak.read(member))['nodes']
    st = {'LastPhrase': 0, 'LastAnswer': -1}
    extra = {}
    for _ in range(13):
        try:
            r = evaluate_supported_dialogue(nodes, dict(st, **extra), person_parameters=dict(pp), item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set())
            ok[member] = (r['phrase_key'], list(r['reply_keys']))
            break
        except Exception as ex:
            m = re.search(r"'([^']+)'", str(ex))
            if type(ex).__name__ in ('UnsupportedDialogueScript',) and m and ('absent' in str(ex) or 'no ' in str(ex) or 'source' in str(ex)):
                extra[m.group(1)] = 0
            else:
                residual[member] = '%s: %s' % (type(ex).__name__, str(ex)[:80])
                break
    else:
        residual[member] = 'retries exhausted: %s' % sorted(extra)
print('entry-ok:', len(ok))
from collections import Counter
print(Counter(v.split(':')[0] for v in residual.values()))
json.dump({'ok': len(ok), 'residual': residual}, open('runs/census-20261207/residual.json','w'), ensure_ascii=False, indent=1)
for m, v in sorted(residual.items()): print(' ', m.split('\\')[-1][:50], '||', v[:70])
