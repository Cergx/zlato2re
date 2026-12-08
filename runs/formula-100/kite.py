"""Auto-kite probe: tap the hero away from Ilon every ~6s, log distance and
lives each cycle. Decides whether Ilon gains (kite hopeless) or the gap
holds (long flip session viable). Stops on death, low lives, or budget.

Usage: python runs/formula-100/kite.py <pid> <seconds>
"""
import json
import math
import subprocess
import sys
import time

sys.path.insert(0, '.')
sys.path.insert(0, 'runs/task-ilon-retaliation')
sys.path.insert(0, 'replay')

import memread
import drive

SESSION = '01a23eda-0856-7479-8ef8-c02d3d36ad03'


def send(steps):
    p = subprocess.run(
        [sys.executable, '-m', 'automation.game_command', 'run',
         '--session', SESSION, '--steps', json.dumps(steps)],
        capture_output=True, text=True, timeout=60)
    try:
        return json.loads(p.stdout).get('status')
    except Exception:
        return 'ERR ' + (p.stdout + p.stderr)[:100]


def main():
    pid = int(sys.argv[1])
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 180.0
    log = []
    t0 = time.time()
    n = 0
    while time.time() - t0 < budget:
        n += 1
        try:
            s = memread.read_snapshot(pid)
        except Exception as ex:
            log.append({'cycle': n, 'err': 'snapshot %s' % ex})
            break
        e = {x['id']: x for x in s['entities']}
        if 1 not in e or 3 not in e:
            log.append({'cycle': n, 'err': 'someone gone',
                        'ids': sorted(e)})
            break
        try:
            _, srv1 = memread.target_record(s, 1)
            _, srv2 = memread.target_record(s, 2)
            _, srv3 = memread.target_record(s, 3)
            lives = {1: srv1.get('life'), 2: srv2.get('life'),
                     3: srv3.get('life')}
        except Exception as ex:
            lives = {'err': '%s' % ex}
        hg, ig = e[1]['grid'], e[3]['grid']
        dist = math.hypot(hg[0] - ig[0], hg[1] - ig[1])
        H = drive.compute_anchor(e[1]['pos'], s['camera'], s['viewport'])
        I = drive.compute_anchor(e[3]['pos'], s['camera'], s['viewport'])
        dx, dy = H[0] - I[0], H[1] - I[1]
        norm = math.hypot(dx, dy) or 1.0
        tx = max(40, min(984, int(H[0] + dx / norm * 250)))
        ty = max(40, min(600, int(H[1] + dy / norm * 250)))
        status = send([{'action': 'click', 'x': tx, 'y': ty},
                       {'action': 'wait', 'seconds': 2}])
        if e[1]['flags'] == 2114:
            send([{'action': 'key', 'key': 'SPACE'},
                  {'action': 'wait', 'seconds': 2}])
        rec = {'cycle': n, 't': round(time.time() - t0, 1), 'hero': hg,
               'ilon': ig, 'dist': round(dist, 1), 'lives': lives,
               'tap': [tx, ty], 'status': status,
               'flags': e[1]['flags']}
        log.append(rec)
        print(json.dumps(rec), flush=True)
        hero_life = lives.get(1)
        if hero_life is not None and hero_life <= 0:
            break
        if hero_life is not None and hero_life < 15:
            print('hero critical, stopping', flush=True)
            break
        time.sleep(3)
    json.dump(log, open('runs/formula-100/kite-log.json', 'w'), indent=1)
    print('KITE_DONE cycles=%d' % n)


if __name__ == '__main__':
    main()
