"""Pair-seeding sweep: open residual NoDialoguePage graphs via their own
(LastPhrase, LastAnswer) continuation pairs instead of the 0/-1 default.

Continuation-only graphs have no fresh-entry branch; the ladder keys are
phrase IDs (12xxx-16xxx), so value sweeps at 0/-1 can never open them.
Missing state vars are retried as 0 (bounded), like the census.
"""
import os, re, sys, json
sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_reader import read_cs
from replay.cs_dialogue import _link, evaluate_supported_dialogue
from replay.pak_reader import Pak

PP = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
KW = dict(item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set())

base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
residual = json.load(open('runs/census-20261207/residual.json', encoding='utf-8'))['residual']
opened, still = {}, {}
for member in sorted(residual):
    nodes = read_cs(pak.read(member))['nodes']
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    zeros = {v: 0 for v in names - {'LastPhrase', 'LastAnswer', 'result', 'item'}}
    pairs = []
    for i, n in enumerate(nodes):
        if n.tag != 7: continue
        l = _link(nodes, n, 0x10); r = _link(nodes, n, 0x14)
        if l is None or r is None or nodes[l].tag != 23 or nodes[l].s != b'LastPhrase' or nodes[r].tag != 24:
            continue
        key = int(nodes[r].f64)
        if key == 0: continue
        t = _link(nodes, n, 0x0c); ans = None; seen = 0
        while t is not None and seen < 6:
            m = nodes[t]
            if m.tag == 7:
                l2 = _link(nodes, m, 0x10); r2 = _link(nodes, m, 0x14)
                if l2 is not None and nodes[l2].tag == 23 and nodes[l2].s == b'LastAnswer' and r2 is not None:
                    ans = int(nodes[r2].f64); break
            t = _link(nodes, m, 0x0c); seen += 1
        if ans is not None: pairs.append((key, ans))
    hits = []
    extra = {}
    for lp, la in pairs:
        st = dict(zeros); st.update(extra); st['LastPhrase'] = lp; st['LastAnswer'] = la
        for _ in range(6):
            try:
                r = evaluate_supported_dialogue(nodes, dict(st), person_parameters=dict(PP), **KW)
                hits.append((lp, la, r['phrase_key'], list(r['reply_keys'])))
                break
            except Exception as ex:
                m = re.search(r"'([^']+)'", str(ex))
                if type(ex).__name__ == 'UnsupportedDialogueScript' and m and ('absent' in str(ex) or 'requires existing' in str(ex)):
                    st[m.group(1)] = 0; extra[m.group(1)] = 0
                else:
                    break
    if hits: opened[member] = hits
    else: still[member] = residual[member]
    print(('OPEN %d/%d ' % (len(hits), len(pairs))) + member.split('\\')[-1][:60])

print('opened members:', len(opened), 'still:', len(still))
json.dump({m: [[lp, la, ph, rp] for lp, la, ph, rp in h] for m, h in opened.items()},
          open('runs/census-20261207/pair_opened.json', 'w', encoding='utf-8'), indent=1)
json.dump(still, open('runs/census-20261207/pair_still.json', 'w', encoding='utf-8'), indent=1)
