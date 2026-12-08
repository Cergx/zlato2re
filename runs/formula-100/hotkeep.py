"""Keep combat hot: snapshot every 20s, Space only when paused (2114).
Minimal input, no observer (no race, no rec perturbation).

Usage: python runs/formula-100/hotkeep.py <pid> <seconds>
"""
import json
import subprocess
import sys
import time

sys.path.insert(0, '.')
sys.path.insert(0, 'runs/task-ilon-retaliation')

import memread

SESSION = '01a23eda-0856-7479-8ef8-c02d3d36ad03'


def main():
    pid, budget = int(sys.argv[1]), float(sys.argv[2])
    t0 = time.time()
    n = 0
    while time.time() - t0 < budget:
        n += 1
        try:
            s = memread.read_snapshot(pid)
        except Exception as ex:
            print('snapshot err %s' % ex, flush=True)
            break
        e = {x['id']: x for x in s['entities']}
        if 1 not in e:
            print('hero gone, stop', flush=True)
            break
        f = e[1]['flags']
        print('cycle %d t=%.0f flags=%s hero=%s' % (n, time.time() - t0, f, e[1]['grid']), flush=True)
        if f == 2114:
            steps = json.dumps([{'action': 'key', 'key': 'SPACE'},
                                {'action': 'wait', 'seconds': 2}])
            subprocess.run(
                [sys.executable, '-m', 'automation.game_command', 'run',
                 '--session', SESSION, '--steps', steps],
                capture_output=True, text=True, timeout=60)
        time.sleep(20)
    print('HOTKEEP_DONE n=%d' % n)


if __name__ == '__main__':
    main()
