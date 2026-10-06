"""Run the WHOLE test suite and print one total.

This exists because reporting "15 tests pass" from test_person_placement.py
alone was wrong: the session suite is 32 tests across four files, and two of
them cover surfaces the person/render changes touch. That mis-scope recurred
repeatedly before this runner existed.

Each file is run as its own process because they do not share a runner:
test_person_placement.py is a custom script with bare test_* functions and its
own demo(), while the other three are unittest modules. Discovery alone would
silently skip the former.

    python tests/run_all.py
"""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Discovered, NOT hand-listed: an explicit list is exactly how a new test file
# gets written and silently left out of the suite.
FILES = sorted(os.path.basename(p) for p in
               glob.glob(os.path.join(HERE, 'test_*.py')))


def run(path):
    p = subprocess.run([sys.executable, os.path.join(HERE, path)],
                       capture_output=True, text=True)
    out = p.stdout + p.stderr
    # unittest prints "Ran N tests"; the custom runner prints "ALL PASS".
    m = re.search(r'Ran (\d+) tests?', out)
    n = int(m.group(1)) if m else (len(re.findall(r'^PASS ', out, re.M)))
    ok = p.returncode == 0 and (not out.strip() or 'FAILED' not in out)
    return n, ok, out


if __name__ == '__main__':
    total = 0
    bad = []
    for f in FILES:
        n, ok, out = run(f)
        total += n
        print('%-28s %3d tests  %s' % (f, n, 'OK' if ok else 'FAIL'))
        if not ok:
            bad.append(f)
            print(out[-2500:])
    print('-' * 46)
    print('%-28s %3d tests  %s' % ('TOTAL', total,
                                   'OK' if not bad else 'FAIL: %s' % bad))
    sys.exit(1 if bad else 0)