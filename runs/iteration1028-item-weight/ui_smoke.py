"""Iteration1028 production-Tk item-weight consumer acceptance; no native launch.

Patches the established Iteration959 current-owner consumer smoke (the
Iteration988 detail chain currently cannot patch it: its needle no longer
matches that source) with the Iteration1028 weight acceptance, and runs the
real consumer at the requested scale (argv[1]).

  * the selected 1019 row shows the PACKAGED weight line `Вес: 0.1 кг`;
  * the 812 money row stays the informative control - no weight line;
  * a wrong weight SOURCE makes the observing value check FAIL, and the
    restored production input makes it pass again.
"""
import contextlib
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'),
                str(ROOT / 'runs' / 'iteration1028-item-weight')]

from replay import input_play

SCALE = int(sys.argv[1]) if len(sys.argv) > 1 else 1
SKIP_WEIGHT_CHECKS = '--no-weight-checks' in sys.argv
RUN_DIR = 'iteration1028-item-weight-scale%d' % SCALE

_real_main = input_play.main


def _main_with_scale(argv):
    return _real_main(list(argv) + ['--scale', str(SCALE)])


input_play.main = _main_with_scale

import iteration1028_weight_checks as checks

checks.configure(SCALE, ROOT / 'runs' / RUN_DIR / 'ui')

source_path = ROOT / 'runs' / 'iteration959-calculated-owner-inventory' / 'ui_smoke.py'
source = source_path.read_text(encoding='utf-8')

# Redirect the consumer's own outputs into this run's directory.
assert source.count('iteration959-calculated-owner-inventory') == 3
source = source.replace('iteration959-calculated-owner-inventory', RUN_DIR)

# The port's render_current_owner_records takes sdb_pak= now; the older
# harness stub does not, so refresh the stub signature.
stale_stub = ("ui_panel.render_current_owner_records = lambda _base, _owner, "
              "_items: stale_panel.copy()")
assert source.count(stale_stub) == 1, source.count(stale_stub)
source = source.replace(
    stale_stub,
    "ui_panel.render_current_owner_records = lambda _base, _owner, _items, "
    "**_kwargs: stale_panel.copy()")

# Inject the weight acceptance into the consumer's farewell flow.
needle = ("    \"        assert signature() == before_view, 'closing the "
          "refreshed view changed owner/game state'\\n\"\n"
          "    \"        later(open_repeat, 300)\\n\")")
assert source.count(needle) == 1, source.count(needle)
replacement = (
    "    \"        assert signature() == before_view, 'closing the "
    "refreshed view changed owner/game state'\\n\"\n"
    "    \"        __import__('iteration1028_weight_checks').run(ctx, live_button, signature)\\n\"\n"
    "    \"        later(open_repeat, 300)\\n\")")
if not SKIP_WEIGHT_CHECKS:
    source = source.replace(needle, replacement, 1)

namespace = {'__file__': str(source_path), '__name__': '__main__'}
captured = io.StringIO()
try:
    with contextlib.redirect_stdout(captured):
        exec(compile(source, str(source_path), 'exec'), namespace)
except BaseException:
    print(captured.getvalue()[-4000:])
    raise

out = ROOT / 'runs' / RUN_DIR / 'ui'
out.mkdir(parents=True, exist_ok=True)
result_path = out / 'smoke-result.json'
result = json.loads(result_path.read_text(encoding='utf-8'))
result['iteration1028_weight_checks'] = checks.CHECKS
result['iteration1028_scale'] = SCALE
result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                       encoding='utf-8')
print(json.dumps({'ui_smoke': 'passed', 'scale': SCALE,
                  'weight_checks': checks.CHECKS,
                  'result': result_path.relative_to(ROOT).as_posix()},
                 ensure_ascii=False, indent=2))
