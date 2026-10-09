"""CORPUS CONFORMANCE (not a differential) - with COVERAGE assertions.

A pass count is not a contract check: an earlier version reported 782/782 while
`level` was silently never parsed. Success here requires every recovered key to be
populated in every file, so a future omission fails loudly instead of passing.
"""
import collections
import pathlib
import sys

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'replay'))
from person_script import NESTED_BLOCKS, OFFSETS, parse_person

ROOT = PROJECT_ROOT / 'runtime' / 'disposable' / 'pak' / 'extracted'
files = [f for f in sorted(ROOT.rglob('*.scr')) if 'persons' in str(f).lower()]

REQUIRED_KEYS = [k for k in OFFSETS]          # all 13 recovered scalar keys
assert len(REQUIRED_KEYS) == 13, 'expected 13 recovered keys, got %d' % len(REQUIRED_KEYS)

ok = 0
failed = []
missing_coverage = collections.defaultdict(list)
block_counts = collections.Counter()

for f in files:
    raw = f.read_bytes()
    try:
        p = parse_person(raw)
    except Exception as e:
        failed.append((f.name, '%s: %s' % (type(e).__name__, e)))
        continue
    ok += 1
    if not p.res_name:
        missing_coverage['res_name'].append(f.name)
    for k in REQUIRED_KEYS:
        if p.scalars.get(k) is None:
            missing_coverage[k].append(f.name)
    for t in p.blocks:
        block_counts[t] += 1

print('CORPUS CONFORMANCE (not a differential)')
print('files         : %d' % len(files))
print('parse success : %d / %d' % (ok, len(files)))
print('parse failures: %d' % len(failed))
for n, e in failed[:5]:
    print('    %s  %s' % (n, e))
print()
print('KEY COVERAGE (the contract check that parse-completion does not give):')
gaps = 0
for k in ['res_name'] + REQUIRED_KEYS:
    n = len(files) - len(missing_coverage.get(k, ()))
    okk = not missing_coverage.get(k)
    if not okk:
        gaps += 1
    print('    %-18s %4d / %d  %s' % (k, n, len(files), 'complete' if okk else 'MISSING'))
print()
print('nested blocks observed: %s' % (dict(block_counts) or 'none'))
print()
print('LIMITATIONS of this pass:')
print('  - nested block internals are NOT parsed (all are :empty in this corpus)')
print('  - malformed-input and error semantics are NOT exercised')
print('  - no native implementation ran here -> NOT a differential')

# fail loudly rather than reporting a green line that hides an omission
if failed:
    raise SystemExit('FAIL: %d file(s) failed to parse' % len(failed))
if gaps:
    for k, v in missing_coverage.items():
        print('FAIL: %s missing in %d file(s), e.g. %s' % (k, len(v), v[:3]))
    raise SystemExit('FAIL: %d key(s) not fully populated - coverage gap' % gaps)
print('\nALL %d FILES: every recovered key populated.' % len(files))