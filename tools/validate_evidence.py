"""Validator for zlato2re evidence.

Beyond JSON well-formedness, this asserts the CONSISTENCY INVARIANTS that have been
violated repeatedly across iterations: supersession claims must not survive beside the
text they contradict, and tallies must be pinned so a matcher that silently drops
records fails here instead of producing a plausible smaller number.

Run before every commit:  python tools/validate_evidence.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EV = ROOT / 'evidence'
STATE = ROOT / 'AUTONOMOUS_RE_STATE.md'
SHAPE = 'host-reassembly-buffer-20261003.json'
TOTAL_LEAVES = 24

failures = []


def check(cond, msg):
    if not cond:
        failures.append(msg)


files = sorted(EV.glob('*.json'))
parsed = {}


def _no_dup_pairs(pairs):
    """Reject duplicate keys in the SAME object.

    json.loads silently keeps the LAST value for a repeated key, so a block appended
    instead of replaced parses cleanly while a human grep hits two contradicting copies
    and the winner depends on file order. This class of edit defect has recurred several
    times, so it fails here rather than resolving by luck.
    """
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise ValueError(f'duplicate key {k!r} in the same JSON object')
        seen[k] = v
    return seen
for f in files:
    try:
        parsed[f.name] = json.loads(f.read_text(encoding='utf-8'), object_pairs_hook=_no_dup_pairs)
    except Exception as e:
        failures.append(f'{f.name}: invalid JSON: {e}')

if SHAPE in parsed:
    root = parsed[SHAPE].get('message_dispatcher', {})
    shape = root.get('leaf_shape_classification', {})

    # 1. shape tally: every leaf in exactly one kind
    res = shape.get('results', {})
    if res:
        listed = {}
        for kind, v in res.items():
            if isinstance(v, dict):
                for t in v.get('types', []) or []:
                    listed.setdefault(t, []).append(kind)
        dupes = {t: k for t, k in listed.items() if len(k) > 1}
        check(not dupes, f'shape kinds overlap (a type must appear in exactly one kind): {dupes}')
        check(len(listed) == TOTAL_LEAVES,
              f'shape tally covers {len(listed)} types, expected {TOTAL_LEAVES}')
        for kind, v in res.items():
            if isinstance(v, dict) and v.get('types'):
                check(v.get('count') == len(v['types']),
                      f'{kind}: count {v.get("count")} != len(types) {len(v["types"])}')

    # 1b. singleton slot table pinned - it regressed 11 -> 19 once because the
    #     matcher keyed on one register name and silently dropped other vtable calls.
    sc = shape.get('singleton_0x46D858_scope', {})
    tbl = sc.get('slot_interface_table', {})
    pv = tbl.get('pinned_values', {})
    if tbl and pv:
        slots = tbl.get('slots', [])
        got_types = sorted({t for e in slots for t in e.get('types', [])})
        check(len(slots) == pv.get('distinct_slots_in_leaf_bodies'),
              f'slot table has {len(slots)} rows, pinned at '
              f'{pv.get("distinct_slots_in_leaf_bodies")}')
        check(len(got_types) == pv.get('message_types_reaching_the_singleton'),
              f'slot table covers {len(got_types)} types, pinned at '
              f'{pv.get("message_types_reaching_the_singleton")}')
        check(got_types == pv.get('types'), 'pinned type list does not match the table rows')
        check(all('return_used' in e and 'args' in e for e in slots),
              'every slot row must record args and return_used (the interface, not just a count)')
        check('SCOPE' in tbl, 'the slot table must state its scope (leaf bodies only, not the full interface)')
        ref = sc.get('referencing_leaves', {})
        if ref:
            check(ref.get('count') == pv.get('message_types_reaching_the_singleton'),
                  f"referencing_leaves.count={ref.get('count')} disagrees with the pinned figure")

    # 2. no surviving "length-prefixed" claim ABOUT type 20 unless it negates/supersedes
    if (EV / SHAPE).exists():
        blob = (EV / SHAPE).read_text(encoding='utf-8')
        for m in re.finditer(r'[^"]*length-prefixed[^"]*', blob, re.I):
            frag = m.group(0)
            low = frag.lower()
            if 'type 20' in low or '0x411554' in low:
                ok = any(k in low for k in ('not length-prefixed', 'recorded as', 'was wrong',
                                            'superseded', 'fixed-size'))
                check(ok, f'type 20 still described as length-prefixed: ...{frag[-110:]}')

    # 3. superseded tallies must not survive anywhere in the state file
    if STATE.exists():
        EXEMPT = ('validate_evidence', 'SUPERSEDED', 'validator-example', 'CLAIM')
        for line in STATE.read_text(encoding='utf-8').split('\n'):
            if any(e in line for e in EXEMPT) or line.lstrip().startswith(('>', '#')):
                continue
            if re.search(r'\b(?:19 FIXED|FIXED 19)\b', line):
                failures.append(f'state asserts stale FIXED=19: {line.strip()[:140]}')
            if re.search(r'\b(?:5 ARRAY_SERVER|ARRAY_SERVER 5)\b', line):
                failures.append(f'state asserts stale ARRAY_SERVER=5: {line.strip()[:140]}')
            if re.search(r'\b10 of 24\b|\b11 (?:distinct )?vtable slots\b', line):
                failures.append(f'state carries a superseded singleton count: {line.strip()[:140]}')

# 4. STATE FILE LOSS GUARD. A state-edit script once consumed every following bullet
#    while scanning forward over lines starting with '- ', deleting 64 lessons in one
#    pass. Assert against git that no lesson recorded in the committed version is
#    missing now. This is the same discipline as check 1b: verify a count, don't sample.
if STATE.exists():
    import subprocess
    pat = r'Method lesson (\d+)'
    now = {int(x) for x in re.findall(pat, STATE.read_text(encoding='utf-8'))}
    try:
        committed = subprocess.run(
            ['git', 'show', 'HEAD:AUTONOMOUS_RE_STATE.md'],
            capture_output=True, text=True, encoding='utf-8', check=True,
            cwd=str(ROOT), timeout=20).stdout
    except Exception as exc:
        failures.append(f'cannot verify committed state lessons: {exc}')
        committed = ''
    if committed:
        was = {int(x) for x in re.findall(pat, committed)}
        lost = sorted(was - now)
        check(not lost,
              f'state file LOST lessons present in the committed version: {lost} '
              f'- restore with: git checkout -- AUTONOMOUS_RE_STATE.md')

    # 4b. monotonic high-water mark. The git comparison above only protects the
    #     pre-commit window; once a lossy edit is committed, HEAD contains the loss
    #     and the comparison passes forever. These counters live in the evidence
    #     file, only ever increase, and anchor the check independently of git.
    integ = parsed[SHAPE].get('state_integrity', {})
    if integ:
        hwm = integ.get('state_max_lesson')
        hwc = integ.get('state_lesson_count')
        if hwm is not None:
            check(max(now, default=0) >= hwm,
                  f'state max lesson {max(now, default=0)} is below the recorded high-water mark {hwm} '
                  f'- lessons were lost; restore from git or raise a NEW evidence file (never lower the mark)')
        if hwc is not None:
            check(len(now) >= hwc,
                  f'state has {len(now)} lessons, below the recorded high-water count {hwc} - lessons were lost')

    # The loop's ITERATION counter must never move backwards. Per-iteration update
    # scripts each bump it by one, so folding a bump into a later script silently
    # under-reports. Nothing else catches this, which is why it is checked here.
    m_iter = re.search(r'^Iteration:\s*(\d+)', STATE.read_text(encoding='utf-8'), re.M)
    check(m_iter is not None, "state file has no 'Iteration: N' header")
    if m_iter:
        cur_iter = int(m_iter.group(1))
        marks = [p['state_integrity']['recorded_at_iteration']
                 for p in parsed.values()
                 if isinstance(p.get('state_integrity'), dict)
                 and isinstance(p['state_integrity'].get('recorded_at_iteration'), int)]
        if marks:
            check(cur_iter >= max(marks),
                  f'state iteration {cur_iter} is below the recorded iteration high-water '
                  f'{max(marks)} - the counter moved backwards; never lower it')
            # Monotonicity alone cannot catch a counter that is merely too low, which
            # happened five times. The header should EQUAL the mark this iteration wrote.
            check(cur_iter == max(marks),
                  f'state header counter {cur_iter} does not match the recorded header '
                  f'high-water {max(marks)} - stale, or written by hand')

print(f'evidence files: {len(files)}')
print(f'failures: {len(failures)}')
for f in failures:
    print('  FAIL:', f)
sys.exit(1 if failures else 0)