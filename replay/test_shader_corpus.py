"""CORPUS CONFORMANCE over every exact .ssh file (not a differential)."""
import collections
import pathlib
import sys

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'replay'))
from shader_script import parse_shader, BLOCK_NAMES, DEFAULT_MIN_DIST, DEFAULT_MAX_DIST

ROOT = PROJECT_ROOT / 'runtime' / 'disposable' / 'pak' / 'extracted'
FILES = [f for f in sorted(ROOT.rglob('*')) if f.is_file() and f.name.lower().endswith('.ssh')]
assert len(FILES) == 2502, 'canonical .ssh count changed: %d' % len(FILES)

blocks, ok, failed, unknown = collections.Counter(), 0, [], collections.Counter()
defaults_kept = collections.Counter()
variants = collections.Counter()

for f in FILES:
    raw = f.read_bytes()
    try:
        s = parse_shader(raw)
    except Exception as e:
        failed.append((f.name, '%s: %s' % (type(e).__name__, e))); continue
    ok += 1
    blocks[s.block or '<none>'] += 1
    variants[(s.min_dist == DEFAULT_MIN_DIST, s.max_dist == DEFAULT_MAX_DIST,
              s.vol == 1.0, s.eax_factor == 1.0, s.loop == 0)] += 1
    for k in s.unknown_tags:
        unknown[k] += 1
    txt = raw.decode('cp1251', 'replace')
    if 'min_dist' not in txt and s.min_dist == DEFAULT_MIN_DIST: defaults_kept['min_dist'] += 1
    if 'loop' not in txt and s.loop == 0: defaults_kept['loop'] += 1

print('CORPUS CONFORMANCE (not a differential)')
print('files %d | parse %d | failures %d' % (len(FILES), ok, len(failed)))
for n, e in failed[:5]: print('   ', n, e)
print()
print('block headers:', dict(blocks))
print('unknown tags :', dict(unknown) or 'none')
print('seeded-default kept where key absent:', dict(defaults_kept))
print()
if failed: raise SystemExit('FAIL: %d parse failures' % len(failed))
if sum(blocks.values()) != 2502: raise SystemExit('FAIL: block count mismatch')
if unknown: raise SystemExit('FAIL: unmodelled tags present: %s' % dict(unknown))
print('ALL 2502 .ssh FILES PARSED; every tag modelled.')
