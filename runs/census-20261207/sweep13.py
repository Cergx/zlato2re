"""Full pair census: harvest (LastPhrase, LastAnswer) ladder pairs for ALL
555 members, evaluate each at zero quest state (+missing-as-0 retries),
thread producer writes for the dead ones, and report pair coverage."""
import os, re, sys, json
sys.path.insert(0, '.'); sys.path.insert(0, 'replay')
from automation.host_paths import resolve_host_path
from replay.cs_reader import read_cs
from replay.cs_dialogue import (_link, evaluate_supported_dialogue)
from replay.pak_reader import Pak

PP = {'INTELLIGENCE': 10, 'REPUTATION': 5, 'EXPERIENCE': 100, 'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5, 'LUCK': 5, 'PERCEPTION': 5, 'LIFE': 20, 'MAXIMUM LIFE': 20, 'ENERGY': 10}
KW = dict(item_counts={'QST_1_0_1': 1, 'QST_1_0_51': 1, 'MON_1_0_1': 100}, random_seed=1000, day_night=1.0, days_from_beginning=10.0, dialog_enabled={2: 1.0}, item_grants=set())

base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
pak = Pak(os.path.join(base, 'scripts.pak'))
members = sorted(m for m in pak.by_name if m.endswith('.cs'))
print('members:', len(members))


def harvest(nodes):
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
    return pairs


def attempt(nodes, st):
    st = dict(st)
    for _ in range(6):
        try:
            r = evaluate_supported_dialogue(nodes, dict(st), person_parameters=dict(PP), **KW)
            return (r['phrase_key'], list(r['reply_keys']), r.get('state_writes') or ())
        except Exception as ex:
            m = re.search(r"'([^']+)'", str(ex))
            if type(ex).__name__ == 'UnsupportedDialogueScript' and m and ('absent' in str(ex) or 'requires existing' in str(ex)):
                st[m.group(1)] = 0
            else:
                return None
    return None


total_pairs = total_open = 0
dead = {}
for mi, member in enumerate(members):
    nodes = read_cs(pak.read(member))['nodes']
    names = set()
    for n in nodes:
        if n.tag == 23 and isinstance(n.s, bytes):
            try: names.add(n.s.decode('ascii'))
            except Exception: pass
    zeros = {v: 0 for v in names - {'LastPhrase', 'LastAnswer', 'result', 'item'}}
    pairs = harvest(nodes)
    opened = {}
    for lp, la in pairs:
        st = dict(zeros); st['LastPhrase'] = lp; st['LastAnswer'] = la
        r = attempt(nodes, st)
        if r: opened[(lp, la)] = r
    # second chance with producer writes
    still = []
    for lp, la in pairs:
        if (lp, la) in opened: continue
        writes = {}
        for (pa, pb), (ph, rp, wr) in opened.items():
            if ph == lp and la in rp:
                for k2, v2 in wr: writes[k2] = v2
        st = dict(zeros); st.update(writes); st['LastPhrase'] = lp; st['LastAnswer'] = la
        r = attempt(nodes, st)
        if r: opened[(lp, la)] = r
        else: still.append([lp, la])
    total_pairs += len(pairs)
    total_open += len(opened)
    if still: dead[member] = still
    if (mi + 1) % 100 == 0:
        print('... %d members, pairs %d open %d' % (mi + 1, total_pairs, total_open), flush=True)

print('TOTAL pairs=%d open=%d (%.1f%%) dead_members=%d' % (
    total_pairs, total_open, 100.0 * total_open / max(total_pairs, 1), len(dead)))
json.dump(dead, open('runs/census-20261207/pair_full_dead.json', 'w', encoding='utf-8'), indent=1)
json.dump({'pairs': total_pairs, 'open': total_open, 'dead_members': len(dead)},
          open('runs/census-20261207/pair_full_summary.json', 'w', encoding='utf-8'), indent=1)
