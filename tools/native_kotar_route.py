"""Supported state-driven Kotar initial-grant and repeat observation.

This is the maintained entry point for the one native Kotar route validated on
2026-11-06.  It derives a pinned observer from ``runs/iteration885-kotar-owner-
bracket/observe.py``, replaces the old fixed 15-step route with two menu
clicks, and gates every reply on page/text references, live context, dynamic
dark-row points, unique Client/Server target identity and raw/parsed owner rows.

Run evidence is written only below ``runs/`` in a fresh directory.  The
references and the pinned base observer remain read-only fixtures under
``runs/``; this maintained code never edits them.
"""
from __future__ import annotations
import argparse
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from automation.native_kotar_acceptance import route_exit_code
BASE = ROOT / "runs" / "iteration885-kotar-owner-bracket" / "observe.py"
PIN = "f1a22ecaf17e3b99b6d2dba1bb2bbae35f385d50266e3ff56ed7273fb8ac16e6"
REFS = (
    ROOT / "runs/20261009T042700Z-type12-wndproc-stackfix-d0e2a551/screenshots/step-002-kotar-dialogue.png",
    ROOT / "runs/20261009T042700Z-type12-wndproc-stackfix-d0e2a551/screenshots/step-003-kotar-stage1.png",
    ROOT / "runs/iteration951-kotar-admission/attempt-1/iteration885-farewell-open-before-wait.png",
    ROOT / "runs/iteration951-kotar-admission/attempt-1/repeat-after-settle.png",
)


def _parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        help="fresh evidence directory below runs/; default is timestamped")
    parser.add_argument("--validate-only", action="store_true",
                        help="hash, reference and transform check; no launch or input")
    parser.add_argument("--execute", action="store_true",
                        help="launch the disposable game and send the bounded route")
    parser.add_argument("--observe-only", action="store_true",
                        help="open and snapshot the initial Kotar page; send no reply input")
    parser.add_argument("--check-observation", type=Path,
                        help="classify an existing item-observation.json; no launch")
    args = parser.parse_args()
    if sum(bool(value) for value in (
            args.validate_only, args.execute, args.observe_only,
            args.check_observation)) != 1:
        parser.error("choose exactly one of --validate-only, --execute, --observe-only or --check-observation")
    if args.validate_only:
        out = ROOT / "runs" / "native-kotar-route-validate"
    elif args.output is not None:
        out = args.output if args.output.is_absolute() else ROOT / args.output
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        out = ROOT / "runs" / ("native-kotar-route-" + stamp)
    out = out.resolve()
    runs = (ROOT / "runs").resolve()
    if out != runs and runs not in out.parents:
        raise SystemExit("output must be below the project runs/ directory")
    if out.exists() and any(out.iterdir()):
        raise SystemExit("refusing to overwrite non-empty evidence directory: %s" % out)
    return args, out


ARGS, OUT = _parse_args()
OUT_REL = OUT.relative_to(ROOT / "runs").as_posix()
if ARGS.check_observation:
    import json
    from automation.native_kotar_acceptance import classify_route
    path = ARGS.check_observation
    if not path.is_absolute():
        path = ROOT / path
    data = json.loads(path.read_text(encoding="utf-8"))
    route = data.get("state_visual_route") or data
    verdict = classify_route(route)
    print(json.dumps(verdict, ensure_ascii=False, indent=2))
    raise SystemExit(route_exit_code(verdict["verdict"]))

raw = BASE.read_bytes()
if hashlib.sha256(raw).hexdigest() != PIN:
    raise RuntimeError("base observer changed; refusing to derive")
source = raw.decode("utf-8").replace("\r\n", "\n")

source = source.replace("iteration885-kotar-owner-bracket", OUT_REL)
source = source.replace('"iteration": 885', '"iteration": 0')

old_route = '''MENU_ARGV = [str(Path(menu.__file__).resolve()), "--steps",
             ",".join([
                 "DRAG@768:147",
                 "DRAG@847:724",
                 "DRAG@255:573",
                 "DRAG@255:695",
                 "DRAG@753:700",
                 "DRAG@753:700",
                 "DRAG@753:700",
                 "DRAG@255:695",
                 "DRAG@300:685",
                 "DRAG@300:635",
                 "DRAG@753:700",
                 "DRAG@753:700",
                 "DRAG@753:700",
                 "DRAG@300:685",
                 "DRAG@300:553",
             ]),
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]'''
new_route = '''MENU_ARGV = [str(Path(menu.__file__).resolve()), "--steps",
             ",".join([
                 "DRAG@768:147",
                 "DRAG@847:724",
             ]),
             "--wait-seconds", "150", "--settle-seconds", "3.0",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]'''
if source.count(old_route) != 1:
    raise RuntimeError("menu route anchor changed")
source = source.replace(old_route, new_route, 1)

probe = r'''

OBSERVE_ONLY_DIALOG = False

CLIENT_RECORD_ADDRESS = 0x1AF184


def state_visual_route(g, hwnd, original_drag):
    """Five-click visual route: stage0 -> stage1 reply1 -> farewell, then repeat."""
    import struct
    C, W, U, K = g['C'], g['W'], g['U'], g['K']
    obs, save = g['OBSERVATION'], g['save_observation']
    if OBSERVE_ONLY_DIALOG:
        obs['named_contract'] = (
            'read-only Kotar first-page Server D_Say/D_Answer head and bounded node list')
        obs['interpretation_limit'] = (
            'An empty Server list does not prove that no visible page or reply exists; '
            'the entry row requires the packaged CScript graph and visual confirmation. '
            'This observation sends no reply input.')

    capture = g['capture_snapshot']
    menu = g['menu']
    u32 = g['u32']
    from automation.native_kotar_acceptance import (
        classify_route, multiset_delta, page_input_allowed, target_input_allowed)
    refs = {
        'stage0': g['PROJECT'] / 'runs/20261009T042700Z-type12-wndproc-stackfix-d0e2a551/screenshots/step-002-kotar-dialogue.png',
        'stage1': g['PROJECT'] / 'runs/20261009T042700Z-type12-wndproc-stackfix-d0e2a551/screenshots/step-003-kotar-stage1.png',
        'farewell': g['PROJECT'] / 'runs/iteration951-kotar-admission/attempt-1/iteration885-farewell-open-before-wait.png',
        'repeat': g['PROJECT'] / 'runs/iteration951-kotar-admission/attempt-1/repeat-after-settle.png',
    }
    for path in refs.values():
        if not path.is_file():
            raise RuntimeError('missing reference: %s' % path)
    pid = W.DWORD()
    if not U.GetWindowThreadProcessId(hwnd, C.byref(pid)) or not pid.value:
        raise RuntimeError('cannot resolve owned game PID')
    handle = K.OpenProcess(0x410, False, pid.value)
    if not handle:
        raise C.WinError(C.get_last_error())
    BOX = (200, 515, 820, 712)
    TEXT_BOX = (220, 520, 790, 705)
    LAYOUT = {
        'stage0': [(568, 578)],
        'stage1': [(648, 662), (688, 702)],
        'farewell': [(652, 658)],
        'repeat': [(551, 558)],
    }

    def border(image):
        pixels = image.convert('RGB').load()
        best = 0
        for y in range(495, 566):
            run = 0
            for x in range(40, image.size[0] - 40):
                r, gc, b = pixels[x, y]
                if (r + gc + b) // 3 >= 190:
                    run += 1
                    best = max(best, run)
                else:
                    run = 0
        return best

    def match(image, name):
        reference = Image.open(refs[name]).convert('RGB')
        if reference.size != image.size:
            return {'match': False, 'reason': 'size'}
        current = image.crop(BOX).convert('L')
        expected = reference.crop(BOX).convert('L')
        diff = ImageChops.difference(current, expected)
        hist = diff.histogram()
        mean = ImageStat.Stat(diff).mean[0]
        changed = sum(hist[9:]) / sum(hist) if sum(hist) else 1.0
        return {'match': mean < 2.0 and changed < 0.02,
                'mean': round(mean, 4), 'changed': round(changed, 5)}

    def text_match(image, name):
        reference = Image.open(refs[name]).convert('RGB')
        if reference.size != image.size:
            return {'match': False, 'reason': 'size'}
        current = image.crop(TEXT_BOX).convert('L')
        expected = reference.crop(TEXT_BOX).convert('L')
        diff = ImageChops.difference(current, expected)
        hist = diff.histogram()
        mean = ImageStat.Stat(diff).mean[0]
        changed = sum(hist[9:]) / sum(hist) if sum(hist) else 1.0
        return {'match': mean < 1.0 and changed < 0.005,
                'mean': round(mean, 4), 'changed': round(changed, 5)}

    def block_point(image, block):
        y0, y1 = block
        pixels = image.load()
        dark = [(x, y) for y in range(y0, y1 + 1)
                for x in range(220, 790) if max(pixels[x, y]) < 40]
        if len(dark) < 20:
            return None, {'y': [y0, y1], 'dark_pixels': len(dark)}
        center_x, center_y = 500, (y0 + y1) // 2
        point = min(dark, key=lambda item: (item[0] - center_x) ** 2
                    + (item[1] - center_y) ** 2)
        return point, {'y': [y0, y1], 'dark_pixels': len(dark),
                       'point': list(point)}

    def blocks_match(image, name):
        checks, points = [], []
        for block in LAYOUT[name]:
            point, check = block_point(image, block)
            points.append(point)
            checks.append(check)
        return all(point is not None for point in points), checks, points

    def context():
        from automation.native_state_gates import server_dialog_state
        return server_dialog_state(lambda address: u32(handle, address))


    def owner_rows(snap):
        rows = []
        for item in (snap.get('current_item_records') or {}).get('item_records') or []:
            if item.get('registry_bit_occupied') is False:
                continue
            raw = bytes.fromhex(item['raw_0xC0'])
            raw_row = (struct.unpack_from('<I', raw, 0x08)[0],
                       struct.unpack_from('<I', raw, 0xA8)[0],
                       struct.unpack_from('<i', raw, 0xB0)[0])
            parsed = (int(item['kind_u32_at_0x08']),
                      int(item['item_reference_u32_at_0xA8']),
                      int(item['amount_signed_i32_at_0xB0']))
            if raw_row != parsed:
                raise RuntimeError('owner raw/parsed row disagrees')
            rows.append(parsed)
        return sorted(rows)

    def kotar_identity(snap):
        clients = [e for e in snap.get('client_entities', [])
                   if e.get('entity_id') == 2]
        server_counts = snap.get('server_type2_actor_count_by_key', {})
        server = snap.get('server_type2_positions', {}).get('2')
        module = snap.get('modules', {}).get('Client.dll', {})
        valid = (len(clients) == 1
                 and clients[0].get('name_region_cp1251') == 'Верховный Жрец Котар'
                 and str(server_counts.get('2')) in ('1',)
                 and server is not None and server.get('actor_key') == 2
                 and server.get('name_region_cp1251') == 'L1_3.P1_Kotar'
                 and clients[0].get('position_raw') == server.get('position_raw')
                 and module.get('file_sha256') == 'fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16'
                 and module.get('base') == '0x12000000')
        hit = None
        if valid:
            owner = int(snap['owner_pointer'], 16)
            hit = u32(handle, owner + 0x418)
            valid = hit == int(clients[0]['pointer'], 16)
        return {'valid': valid, 'clients': len(clients),
                'server_key2': server, 'module': module, 'hit': hit}

    def wait_page(name, timeout=10):
        deadline = time.monotonic() + timeout
        last = None
        while time.monotonic() < deadline:
            image = menu._grab(hwnd).convert('RGB')
            m = match(image, name)
            t = text_match(image, name)
            ok, checks, points = blocks_match(image, name)
            ctx = context()
            last = {'match': m, 'text_match': t, 'blocks': checks,
                    'border': border(image), 'context': ctx}
            if page_input_allowed(last):
                return image, last, points[0]
            time.sleep(0.2)
        raise RuntimeError('%s page not reached; last=%r' % (name, last))

    def recheck(name, expected=None):
        image = menu._grab(hwnd).convert('RGB')
        m = match(image, name)
        t = text_match(image, name)
        ok, checks, points = blocks_match(image, name)
        ctx = context()
        if (expected is not None
                and (ctx.get('generation') != expected.get('generation')
                     or ctx.get('caller') != expected.get('caller'))):
            raise RuntimeError('%s context changed immediately before input: %r'
                               % (name, {'expected': expected, 'got': ctx}))
        current = {'match': m, 'text_match': t, 'blocks': checks,
                   'border': border(image), 'context': ctx}
        if not page_input_allowed(current):
            raise RuntimeError('%s changed immediately before input: %r'
                               % (name, current))
        return points[0]

    def click(point, label):
        if U.GetForegroundWindow() != hwnd:
            raise RuntimeError('owned game lost foreground before %s' % label)
        return original_drag(hwnd, point[0], point[1], hold=.35, steps=6)
    def settled_click(label, expected_pointer):
        if U.GetForegroundWindow() != hwnd:
            raise RuntimeError('refusing settled click: not foreground')
        owner = int(gate_snap1['owner_pointer'], 16)
        hit = u32(handle, owner + 0x418)
        if hit != expected_pointer:
            raise RuntimeError('settled click hit pointer changed: %r' % (hit,))
        from automation.render_capture import _INPUT, _MOUSEINPUT
        def send(flags):
            event = _INPUT()
            event.type = 0
            event.mi = _MOUSEINPUT(0, 0, 0, flags, 0, 0)
            return int(U.SendInput(1, C.pointer(event), C.sizeof(_INPUT)))
        down = send(0x0002)
        time.sleep(0.10)
        up = send(0x0004)
        origin = W.POINT(0, 0)
        U.ClientToScreen(hwnd, C.byref(origin))
        return {'key': 'SETTLED_CLICK', 'client_point': [570, 315],
                'screen_point': [origin.x + 570, origin.y + 315],
                'move_events': 0, 'down_events': down, 'up_events': up,
                'hold_s': 0.10, 'count': 1, 'label': label}


    step = {'status': 'RUNNING', 'events': []}
    obs['state_visual_route'] = step
    save()
    try:
        image, info, point0 = wait_page('stage0')
        step['stage0'] = {'info': info, 'context': context()}
        if OBSERVE_ONLY_DIALOG:
            step['status'] = 'OBSERVED_ONLY'
            step['stop_reason'] = 'first gated page captured; no reply input sent'
            save()
            return

        if context()['active'] != 1:
            raise RuntimeError('stage0 context is not active')
        _, snap0 = capture(hwnd, 'visual-initial', 'visual-initial.png')
        before = owner_rows(snap0)
        step['owner_before'] = before
        if before != [(18, 812, 1000)]:
            raise RuntimeError('unexpected initial owner rows: %r' % (before,))
        point0 = recheck('stage0', info['context'])
        step['click_3551'] = {'point': list(point0),
                             'gesture': click(point0, '0x3551')}
        save()

        image, info, point1 = wait_page('stage1')
        step['stage1'] = {'info': info, 'context': context()}
        _, snap_pre = capture(hwnd, 'visual-stage1', 'visual-stage1.png')
        pre = owner_rows(snap_pre)
        step['owner_pre_stage1'] = pre
        if pre != [(18, 812, 1000)]:
            raise RuntimeError('unexpected owner before stage1 reply: %r' % (pre,))
        point1 = recheck('stage1', info['context'])
        step['click_3aad'] = {'point': list(point1),
                             'gesture': click(point1, '0x3AAD')}
        save()

        image, info, pointF = wait_page('farewell')
        step['farewell'] = {'info': info, 'context': context()}
        _, snap_f = capture(hwnd, 'visual-farewell', 'visual-farewell.png')
        pre_farewell = owner_rows(snap_f)
        step['owner_pre_farewell'] = pre_farewell
        if pre_farewell != [(18, 812, 1000)]:
            raise RuntimeError('unexpected owner before farewell: %r'
                               % (pre_farewell,))
        pointF = recheck('farewell', info['context'])
        step['click_3583'] = {'point': list(pointF),
                             'gesture': click(pointF, '0x3583')}
        save()

        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            image = menu._grab(hwnd).convert('RGB')
            ctx = context()
            if border(image) < 100 and ctx['active'] == 0:
                break
            time.sleep(0.2)
        else:
            raise RuntimeError('dialogue did not close')
        _, snap1 = capture(hwnd, 'visual-closed', 'visual-closed.png')
        after = owner_rows(snap1)
        added, removed = multiset_delta(before, after)
        step['closed'] = {'context': ctx, 'border': border(image),
                          'owner_rows': after, 'added': added, 'removed': removed}
        if not (before == [(18, 812, 1000)]
                and after == [(18, 812, 1000), (25, 1019, 1)]
                and added == [(25, 1019, 1)] and not removed):
            raise RuntimeError('initial grant owner mismatch: before=%r after=%r'
                               % (before, after))
        step['initial_status'] = 'PASS'

        # Reopen only after the existing settled target/hit gate, twice.
        # Hover first: the +0x418 hovered-actor field is zero without a target.
        step['repeat_hover'] = menu._hover(hwnd, 570, 315, 0.8)
        time.sleep(0.3)
        _, gate_snap1 = capture(hwnd, 'repeat-gate-1', 'repeat-gate-1.png')
        gate1 = kotar_identity(gate_snap1)
        time.sleep(0.5)
        _, gate_snap2 = capture(hwnd, 'repeat-gate-2', 'repeat-gate-2.png')
        gate2 = kotar_identity(gate_snap2)
        gate_ctx = context()
        step['repeat_gate'] = {'first': gate1, 'second': gate2,
                               'context': gate_ctx,
                               'stable': gate1 == gate2,
                               'foreground': U.GetForegroundWindow() == hwnd}
        save()
        if not target_input_allowed(step['repeat_gate']):
            raise RuntimeError('repeat-open target/hit gate failed: %r'
                               % (step['repeat_gate'],))
        step['repeat_open_click'] = {
            'point': [570, 315],
            'gesture': settled_click('repeat-open', gate1['hit'])}
        save()
        image, info, pointR = wait_page('repeat')
        step['repeat'] = {'info': info, 'context': context()}
        _, snap_r = capture(hwnd, 'visual-repeat', 'visual-repeat.png')
        pre_repeat = owner_rows(snap_r)
        step['owner_pre_repeat'] = pre_repeat
        if pre_repeat != [(18, 812, 1000), (25, 1019, 1)]:
            raise RuntimeError('unexpected owner before repeat reply: %r'
                               % (pre_repeat,))
        time.sleep(0.5)
        _, snap_r2 = capture(hwnd, 'visual-repeat-no-input', 'visual-repeat-no-input.png')
        if owner_rows(snap_r2) != pre_repeat:
            raise RuntimeError('repeat page owner changed with no input')
        pointR = recheck('repeat', info['context'])
        step['click_321a'] = {'point': list(pointR),
                             'gesture': click(pointR, '0x321A')}
        save()

        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            image = menu._grab(hwnd).convert('RGB')
            ctx = context()
            if border(image) < 100 and ctx['active'] == 0:
                break
            time.sleep(0.2)
        else:
            raise RuntimeError('repeat dialogue did not close')
        _, snap_rc = capture(hwnd, 'visual-repeat-closed', 'visual-repeat-closed.png')
        post_repeat = owner_rows(snap_rc)
        time.sleep(0.5)
        _, snap_rc2 = capture(hwnd, 'visual-repeat-closed-2', 'visual-repeat-closed-2.png')
        post_repeat_2 = owner_rows(snap_rc2)
        if post_repeat_2 != post_repeat:
            raise RuntimeError('repeat post-close owner changed between samples')
        r_added, r_removed = multiset_delta(pre_repeat, post_repeat)
        step['repeat_closed'] = {'context': ctx, 'border': border(image),
                                 'owner_rows': post_repeat,
                                 'owner_rows_2': post_repeat_2,
                                 'stable': post_repeat_2 == post_repeat,
                                 'added': r_added, 'removed': r_removed}
        step['acceptance'] = classify_route(step)
        step['status'] = step['acceptance']['verdict']
    except Exception as exc:
        step['status'] = 'STOPPED'
        step['error'] = '%s: %s' % (type(exc).__name__, exc)
    finally:
        try:
            K.CloseHandle(handle)
        except Exception:
            pass
        save()



'''
if probe.count('OBSERVE_ONLY_DIALOG = False') != 1:
    raise RuntimeError("observe-only mode marker changed")
probe = probe.replace(
    'OBSERVE_ONLY_DIALOG = False',
    'OBSERVE_ONLY_DIALOG = %s' % bool(ARGS.observe_only), 1)


anchor = "def gated_drag(hwnd, x, y, **kwargs):"
if source.count(anchor) != 1:
    raise RuntimeError("gated_drag anchor changed")
source = source.replace(anchor, probe + anchor, 1)

old_early = '''    if label != "kotar-goodbye":
        return original_drag(hwnd, x, y, **kwargs)'''
new_early = '''    if label != "kotar-goodbye":
        result = original_drag(hwnd, x, y, **kwargs)
        if (x, y) == (847, 724):
            state_visual_route(globals(), hwnd, original_drag)
        return result'''
if source.count(old_early) != 1:
    raise RuntimeError("gated_drag early branch changed")
source = source.replace(old_early, new_early, 1)

from PIL import Image
_original_save = Image.Image.save
def _bounded_save(self, fp, format=None, **params):
    text = str(fp)
    if text.lower().endswith('.png'):
        if str(OUT) not in text:
            return None  # menu step frames are represented by manifest stats only
        image = self.copy()
        image.thumbnail((256, 192))
        return _original_save(image, fp, format='PNG', **params)
    return _original_save(self, fp, format=format, **params)
Image.Image.save = _bounded_save

compile(source, str(BASE), 'exec')
for marker in ('state_visual_route', 'DRAG@847:724', 'REFERENCE',
               'OBSERVE_ONLY_DIALOG'):
    if marker not in source:
        raise RuntimeError('transformed observer lacks marker: ' + marker)
for reference in REFS:
    if not reference.is_file():
        raise RuntimeError('missing reference: %s' % reference)
if ARGS.validate_only:
    print('native-kotar-route dry-run: pinned base hash, references and two-click/state transforms compiled')
    raise SystemExit(0)

namespace = {'__name__': '__main__', '__file__': str(Path(__file__).resolve())}
try:
    exec(compile(source, str(BASE), 'exec'), namespace)
finally:
    import json
    manifest = OUT / 'game-temp-cleanup.json'
    record = {'run_dir': None, 'files': [], 'errors': []}
    observation = OUT / 'item-observation.json'
    if observation.is_file():
        data = json.loads(observation.read_text(encoding='utf-8'))
        run_dir = ((data.get('harness') or {}).get('summary') or {}).get('run')
        if run_dir:
            run = Path(run_dir)
            local = run / 'local'
            if local.is_dir():
                for path in sorted(local.rglob('*')):
                    if path.is_file():
                        record['files'].append({'path': str(path),
                                                'bytes': path.stat().st_size})
                        try:
                            path.unlink()
                        except OSError as exc:
                            record['errors'].append({'path': str(path),
                                                     'error': repr(exc)})
                for directory in sorted((p for p in local.rglob('*') if p.is_dir()),
                                        key=lambda p: len(p.parts), reverse=True):
                    try:
                        directory.rmdir()
                    except OSError:
                        pass
            record['run_dir'] = str(run)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(record, indent=2), encoding='utf-8')

if not ARGS.check_observation:
    import json
    observation = OUT / 'item-observation.json'
    route_status = None
    if observation.is_file():
        try:
            data = json.loads(observation.read_text(encoding='utf-8'))
            route_status = (data.get('state_visual_route') or {}).get('status')
        except Exception:
            route_status = None
    if ARGS.observe_only and route_status == 'OBSERVED_ONLY':
        code = 0
        print('native-kotar-route observation-only: first Kotar page captured without a reply')
    else:
        code = route_exit_code(route_status)
    if code:
        print('native-kotar-route failed: route status %r' % (route_status,))
    raise SystemExit(code)
