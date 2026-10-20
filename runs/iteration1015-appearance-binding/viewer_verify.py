r"""Iteration1015 consumer acceptance of the RE-C029 explicit appearance binding.

WHAT THIS RUN PROVES
--------------------
The RL_5 controlled actor's appearance is no longer a bare global resource
constant: it is an EXPLICIT `AppearanceBinding` that is resolved through the
NATIVE CLIENT CHAIN before anything is decoded -

    person id -> scripts\persons\<person_id>.scr -> res_name: ->
    persons\<res_name>\<res_name>.pad + persons\<res_name>\animation\<state>.csx

The chain is the client's own (PROVEN_STATIC: the client's person loader
formats `scripts\persons\%s.scr`, searches the script for the `res_name:` key
and loads `persons\%s\%s.pad` plus `persons\%s\animation\%s`).

The checks below are deliberately INDEPENDENT of the producer's own
`describe()` / `frame()` output:

  1. BINDING: the harness re-reads the person script from `scripts.pak` with
     its OWN regex, re-reads the .pad and both animation members from
     `persons.pak`, and records their sizes and SHA-256 digests. The producer's
     published provenance must agree with those independent reads.
  2. FEED: every sprite the viewer actually fed to the display is compared
     pixel-by-pixel with a crop the HARNESS decodes itself out of the BOUND
     member bytes. A producer wired to another family, another state or
     another cell cannot pass this.
  3. DISPLAY: each sample's scheduled display is reconstructed from its own
     retained state through the SAME production compositor and compared
     pixel-exactly (the retained Iteration1012/C028 method), so a stale or
     unwired display is a pixel mismatch.
  4. ABELATION: `--wrong-binding` installs a MISMATCHED binding (a person id
     whose chain resolves to another family). The viewer must REFUSE to start.
     The wrong binding must not reach the display.

Usage:
  python runs/iteration1015-appearance-binding/viewer_verify.py --scale 1
  python runs/iteration1015-appearance-binding/viewer_verify.py --scale 2
  python runs/iteration1015-appearance-binding/viewer_verify.py --wrong-binding
"""
import argparse
import hashlib
import inspect
import json
import re
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
import tkinter  # noqa: E402

from PIL import Image, ImageChops, ImageGrab  # noqa: E402

from automation.host_paths import immutable_input_roots, resolve_host_path  # noqa: E402
from replay import input_play  # noqa: E402
from entity_presentation import (AppearanceBinding,  # noqa: E402
                                 CONTROLLED_ACTOR_BINDING,
                                 PresentationResourceError)

SNAPSHOT_ID = 'iteration1006-northeast-detour-command'
# The retained Iteration1006 NORTH EXTENSION cell: an already supported DIRECT
# ray from the startup detour's arrival cell (76,77), with a retained native
# oracle float. The startup snapshot already walks to (76,77), so the walk
# phase needs a cell the mover is NOT standing on.
WALK_CELL = [76, 68]
# The harness's OWN res_name regex. Deliberately not the producer's: the
# identity evidence must not come from the code under test.
HARNESS_RES_NAME_RE = re.compile(r'res_name\s*:\s*"([^"]*)"')
BACK = chr(92)


def source_identity():
    """SHA-256 of every production module and evidence file this run depends on.

    A deliberate wrong-binding ablation MUST use its own --run-tag so it can
    never overwrite the acceptance artifact, and every run states the exact
    module versions that produced it.
    """
    paths = ['replay/entity_presentation.py', 'replay/input_play.py',
             'replay/ground_movement.py', 'replay/ground_routes.py',
             'replay/scene_render.py', 'replay/csx.py',
             'evidence/scenarios/slot1-rl5-movement.json',
             'evidence/scenarios/slot1-rl5-terrain-detours.json']
    identity = {}
    for relative in paths:
        target = ROOT / relative
        if target.exists():
            identity[relative] = hashlib.sha256(
                target.read_bytes()).hexdigest()
    return identity


def independent_member_reads(persons_pak, scripts_pak):
    """Re-derive the binding from the archives, independently of the producer.

    Returns the person script text's own res_name, the exact member paths and
    their sizes/digests - read here, not taken from the producer.
    """
    script_key = ('scripts' + BACK + 'persons' + BACK
                  + CONTROLLED_ACTOR_BINDING.person_id.lower() + '.scr')
    assert script_key in scripts_pak.by_name, script_key
    text = scripts_pak.read(script_key).decode('cp1251', 'replace')
    match = HARNESS_RES_NAME_RE.search(text)
    assert match, 'the person script carries no res_name: key'
    res = match.group(1)
    family = res.lower()
    members = {
        'pad': 'persons' + BACK + family + BACK + family + '.pad',
        'idle': ('persons' + BACK + family + BACK + 'animation' + BACK
                 + CONTROLLED_ACTOR_BINDING.idle_state + '.csx'),
        'walk': ('persons' + BACK + family + BACK + 'animation' + BACK
                 + CONTROLLED_ACTOR_BINDING.walk_state + '.csx'),
    }
    digests = {}
    for role, key in members.items():
        assert key in persons_pak.by_name, key
        data = persons_pak.read(key)
        digests[role] = {'member': key, 'size': len(data),
                         'sha256': hashlib.sha256(data).hexdigest()}
    return {'person_script': script_key,
            'person_script_sha256': hashlib.sha256(
                scripts_pak.read(script_key)).hexdigest(),
            'res_name': res, 'family': family, 'members': digests}


def independent_member_crop(persons_pak, member_key, anim, row, col):
    """Decode the BOUND member here and crop one cell - no producer involved.

    The geometry comes from the established `.pad` record decoder
    (`scene_render.pad_record`), not from the producer under test.
    """
    import scene_render as sr
    from csx import decode as csx_decode
    cols, rows, fw, fh, _dur = sr.pad_record(
        persons_pak, CONTROLLED_ACTOR_BINDING.res_name, anim)
    sheet = csx_decode(persons_pak.read(member_key))
    assert sheet.width == cols * fw and sheet.height == rows * fh, (
        sheet.width, sheet.height, cols, fw, rows, fh)
    ox, oy = col * fw, row * fh
    assert col < cols and row < rows, (row, col, rows, cols)
    image = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
    pixels = image.load()
    for y in range(fh):
        base = (oy + y) * sheet.width + ox
        for x in range(fw):
            value = sheet.pixels[base + x]
            if value == -1:
                continue
            pal = sheet.palette[value]
            pixels[x, y] = (pal[2], pal[1], pal[0], 255 - pal[3])
    return image


def run_wrong_binding(out):
    """Ablation: a MISMATCHED binding must stop the viewer from starting.

    The person id is real, but the binding declares a family its chain does
    not resolve to. The producer must refuse the binding instead of falling
    back to some other family.
    """
    wrong = AppearanceBinding(
        person_id=CONTROLLED_ACTOR_BINDING.person_id,
        res_name='l0.p1045_bandits_male03',
        classification='ABLATION')
    input_play.CONTROLLED_ACTOR_BINDING = wrong
    refused = None
    started = False
    try:
        input_play.main(['--play', 'rl_5', '--scale', '1',
                         '--native-snapshot', SNAPSHOT_ID,
                         '--output', str(out / 'render')])
        started = True
    except PresentationResourceError as exc:
        refused = str(exc)
    except Exception as exc:  # pragma: no cover - any other error is a failure
        refused = 'UNEXPECTED %s: %s' % (type(exc).__name__, exc)
    result = {
        'iteration': 'Iteration1015', 'cycle_id': 'RE-C029',
        'mode': 'wrong-binding-ablation',
        'binding': {'person_id': wrong.person_id, 'res_name': wrong.res_name},
        'viewer_started': started,
        'refused_with': refused,
        'binding_mismatch_reported': bool(refused and 'binding mismatch' in refused),
        'source_identity': source_identity(),
        'harness_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (out / 'ablation-result.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))
    if started or not result['binding_mismatch_reported']:
        print('ABLATION FAILED: the wrong binding was not refused')
        return 1
    print('ABLATION PASSED: the wrong binding was refused, nothing was drawn')
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scale', type=int, default=1)
    parser.add_argument('--run-tag', default=None,
                        help='output subdirectory name; an ablation MUST use '
                             'its own tag so it never overwrites the '
                             'acceptance artifact')
    parser.add_argument('--wrong-binding', action='store_true',
                        help='run the mismatched-binding ablation instead')
    args = parser.parse_args()
    scale = args.scale
    assert scale >= 1

    tag = args.run_tag or ('viewer-scale%d' % scale)
    out = ROOT / 'runs' / 'iteration1015-appearance-binding' / tag
    project = resolve_host_path('project_root').resolve()
    assert out.resolve().is_relative_to(project)
    for name, protected in immutable_input_roots().items():
        protected = protected.resolve()
        assert out.resolve() != protected and protected not in out.resolve().parents, name
    out.mkdir(parents=True, exist_ok=True)

    if args.wrong_binding:
        return run_wrong_binding(out)

    import scene_render as sr
    scripts_pak, persons_pak = sr._appearance_paks()

    buttons, commands, labels, events, errors = [], [], [], [], []
    counters = {'tick_calls': 0, 'tracebacks': [], 'phase': 'acceptance',
                'hook_self_check': {}, 'forced_refresh': 0}
    old_button_init = tkinter.Button.__init__
    old_label_init = tkinter.Label.__init__
    old_mainloop = tkinter.Tk.mainloop

    def capture_button(self, *a, **kw):
        old_button_init(self, *a, **kw)
        buttons.append(self)
        commands.append(kw.get('command'))

    def capture_label(self, *a, **kw):
        old_label_init(self, *a, **kw)
        labels.append(self)

    tkinter.Button.__init__ = capture_button
    tkinter.Label.__init__ = capture_label

    def live_button(prefix):
        for button in buttons:
            try:
                if button.winfo_exists() and str(button.cget('text')).startswith(prefix):
                    return button
            except tkinter.TclError:
                pass
        raise AssertionError('live button not found: ' + prefix)

    def mainloop(root, *a, **kw):
        root.geometry('+12+12')
        root.update()
        pan_button = live_button('Pan view down')
        pan_viewport = inspect.getclosurevars(
            commands[buttons.index(pan_button)]).nonlocals['pan_viewport']
        ctx = inspect.getclosurevars(pan_viewport).nonlocals
        refresh_ctx = inspect.getclosurevars(ctx['refresh']).nonlocals
        movement = ctx['movement']
        presentation = refresh_ctx['entity_presentation']
        holder = refresh_ctx['holder']
        scene = refresh_ctx['scene']
        image_label = labels[0]
        expect_w = 1024 // scale
        assert movement is not None and image_label.winfo_width() == expect_w, \
            (image_label.winfo_size(), expect_w)
        assert presentation is not None

        real_advance = movement.advance

        def counted_advance(now_ms):
            counters['tick_calls'] += 1
            return real_advance(now_ms)

        movement.advance = counted_advance

        def report_callback_exception(exc_type, exc_value, exc_tb):
            text = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
            counters['tracebacks'].append({'phase': counters['phase'],
                                           'traceback': text})

        root.report_callback_exception = report_callback_exception

        def _deliberate_failure():
            raise RuntimeError('deliberate callback failure for hook self-check')

        root.after(0, _deliberate_failure)
        root.update()
        root.update_idletasks()
        root.update()
        self_check = counters['hook_self_check']
        self_check['deliberate_error'] = 'RuntimeError: deliberate callback failure'
        self_check['captured'] = [entry['traceback']
                                  for entry in counters['tracebacks']]
        assert any('deliberate callback failure' in text
                   for text in self_check['captured']), self_check
        counters['tracebacks'] = []

        # ---------------------------------------------------------------- binding
        independent = independent_member_reads(persons_pak, scripts_pak)
        published = presentation.binding_provenance()
        binding_event = {
            'name': 'binding-resolved-through-the-native-chain',
            'scale': scale,
            'independent': independent,
            'published': {k: v for k, v in published.items() if k != 'members'},
            'published_members': published.get('members'),
        }
        # The producer's published provenance must agree with the harness's own
        # archive reads, member by member.
        assert published['person_id'] == CONTROLLED_ACTOR_BINDING.person_id
        assert published['res_name'] == independent['res_name'], (
            published['res_name'], independent['res_name'])
        assert published['family'] == independent['family']
        assert published['person_script'] == independent['person_script']
        assert published['classification'] == 'PORT_ONLY'
        for role, info in independent['members'].items():
            got = published['members'][role]
            assert got['member'] == info['member'], (role, got, info)
            assert got['sha256'] == info['sha256'], (role, got, info)
            assert got['size'] == info['size'], (role, got, info)
        binding_event['agrees_with_independent_reads'] = True
        events.append(binding_event)

        def movement_state():
            return {'camera': list(movement.camera),
                    'world': list(movement.controlled.world_position),
                    'current_cell': list(movement.current_cell),
                    'destination': (list(movement.destination)
                                     if movement.destination else None),
                    'heading': movement.heading,
                    'moving': movement.moving,
                    'turning': movement.turning,
                    'route': [list(cell) for cell in movement.route],
                    'tick_clock': movement.tick_clock,
                    'tick_calls': counters['tick_calls']}

        def presentation_state():
            current = presentation.state()
            return {'anim': current['anim'], 'row': current['row'],
                    'col': current['col'], 'cell': current['cell'],
                    'heading': current['heading']}

        def displayed():
            return holder['frame']

        def entity_anchor():
            x, y = movement.controlled.x, movement.controlled.y
            assert (x, y) == tuple(movement.controlled.world_position)
            return x - movement.camera[0], y - movement.camera[1]

        def anchor_box():
            sprite = presentation.frame()
            x0, y0 = entity_anchor()
            ax = x0 - sprite.width // 2
            ay = y0 - sprite.height
            left = max(0, ax // scale)
            top = max(0, ay // scale)
            right = min(displayed().width, (ax + sprite.width) // scale)
            bottom = min(displayed().height, (ay + sprite.height) // scale)
            assert right > left and bottom > top, (ax, ay, left, top, right, bottom)
            return (left, top, right, bottom)

        def display_probe():
            box = anchor_box()
            sprite = presentation.frame()
            crop = displayed().convert('RGB').crop(box)
            occupancy = movement.route_world.occupancy
            if isinstance(occupancy, dict):
                cells = sorted(occupancy)
                values = [[list(cell), occupancy[cell]] for cell in cells]
            else:
                cells = list(occupancy)
                values = [list(cell) for cell in cells]
            return {
                'box': list(box), 'crop_rgb': crop.tobytes(),
                'crop_size': list(crop.size),
                'sprite_rgba': sprite.tobytes(),
                'sprite_size': [sprite.width, sprite.height],
                'world_position': [movement.controlled.x, movement.controlled.y],
                'camera': list(movement.camera),
                'route': [list(cell) for cell in movement.route],
                'route_index': movement.route_index,
                'destination': (None if movement.destination is None
                                 else list(movement.destination)),
                'supported_cells': [list(cell)
                                    for cell in movement.supported_cells],
                'frozen_occupancy_enabled':
                    bool(movement.route_world.frozen_occupancy_enabled),
                'occupancy_cells': [list(cell) for cell in cells],
                'occupancy_values': values,
                'scenario': {'viewport_extent':
                              list(movement.scenario['viewport_extent']),
                              'frame_size':
                              list(movement.scenario['frame_size'])},
            }

        def snapshot(name):
            root.update_idletasks()
            bounds = (root.winfo_rootx(), root.winfo_rooty(),
                      root.winfo_rootx() + root.winfo_width(),
                      root.winfo_rooty() + root.winfo_height())
            image = ImageGrab.grab(bbox=bounds)
            path = out / (name + '.png')
            image.save(path)
            events.append({'name': name, 'scale': scale,
                           'screenshot': path.relative_to(ROOT).as_posix(),
                           'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                           'dimensions': list(image.size),
                           'movement': movement_state(),
                           'presentation': presentation_state()})
            return path

        def guarded(fn):
            try:
                fn()
            except Exception:
                errors.append(traceback.format_exc())
                ctx['state']['done'] = True
                root.after(50, root.destroy)

        def screen_point(cell):
            camera = movement.camera
            return (cell[0] * 12 + 6 - camera[0], cell[1] * 9 + 4 - camera[1])

        def click_cell(cell):
            px, py = screen_point(cell)
            image_label.event_generate('<Button-1>', x=px // scale, y=py // scale)
            root.update_idletasks()
            return {'cell': list(cell), 'screen': [px, py],
                    'destination_after': (list(movement.destination)
                                          if movement.destination else None),
                    'moving_after': movement.moving}

        harness_state = {'transparent': Image.new('RGBA', (64, 96),
                                                  (0, 0, 0, 0))}

        def verify_display_pixels(series, label):
            """Rebuild every sample's SCHEDULED display and compare exactly."""
            from types import SimpleNamespace
            checked = 0
            mismatches = []
            for index, sample in enumerate(series):
                probe = sample['display_pixels']
                sprite = Image.frombytes('RGBA', tuple(probe['sprite_size']),
                                         probe['sprite_rgba'])
                world = probe['world_position']
                player = SimpleNamespace(x=world[0], y=world[1],
                                         world_position=(world[0], world[1]))
                stand = SimpleNamespace(
                    controlled=player,
                    supported_cells=[tuple(c) for c in probe['supported_cells']],
                    route_world=SimpleNamespace(
                        frozen_occupancy_enabled=probe['frozen_occupancy_enabled'],
                        occupancy=[tuple(c) for c in probe['occupancy_cells']]),
                    route=[tuple(c) for c in probe['route']],
                    route_index=probe['route_index'],
                    destination=(None if probe['destination'] is None
                                 else tuple(probe['destination'])),
                    camera=tuple(probe['camera']),
                    scenario={'viewport_extent':
                              tuple(probe['scenario']['viewport_extent']),
                              'frame_size':
                              tuple(probe['scenario']['frame_size'])})
                retained = SimpleNamespace(frame=lambda: sprite)
                expected = input_play.compose_movement_view(
                    scene, stand, harness_state['transparent'], scale=scale,
                    presentation=retained)
                box = tuple(probe['box'])
                actual = Image.frombytes('RGB', tuple(probe['crop_size']),
                                         probe['crop_rgb'])
                want = expected.crop(box)
                checked += 1
                diff = ImageChops.difference(actual, want)
                if diff.getbbox() is not None:
                    mismatches.append({'sample': index, 'box': list(box),
                                       'diff_bbox': list(diff.getbbox())})
            assert not mismatches, ('the SCHEDULED display is not the '
                                     'composition of the recorded state',
                                     label, mismatches[:5])
            assert checked == len(series), ('not every sample was pixel-checked',
                                            label, checked, len(series))
            return {'label': label, 'samples_pixel_checked': checked,
                    'exact_reconstruction_mismatches': 0}

        def verify_bound_feeding(series, label):
            """Every fed sprite must equal the HARNESS's own crop of the member.

            This is the binding proof: the bytes on the display come out of
            the bound package member, decoded by the harness itself.
            """
            checked = 0
            mismatches = []
            for index, sample in enumerate(series):
                probe = sample['display_pixels']
                state = sample['selected']
                anim = state['anim']
                role = 'idle' if anim == CONTROLLED_ACTOR_BINDING.idle_state \
                    else 'walk'
                member = independent['members'][role]['member']
                want = independent_member_crop(persons_pak, member, anim,
                                               state['row'], state['col'])
                got = Image.frombytes('RGBA', tuple(probe['sprite_size']),
                                      probe['sprite_rgba'])
                checked += 1
                if got.tobytes() != want.tobytes():
                    mismatches.append({'sample': index, 'anim': anim,
                                       'row': state['row'], 'col': state['col'],
                                       'member': member})
            assert not mismatches, ('a fed frame did not come from the BOUND '
                                     'member', label, mismatches[:5])
            return {'label': label, 'samples_checked': checked,
                    'bound_member_mismatches': 0,
                    'members': {role: info['member']
                                for role, info in independent['members'].items()}}

        def sample_series(step_ms, cap, done, label, fixed=False):
            series = []

            def sample():
                series.append({
                    'selected': presentation_state(),
                    'display_pixels': display_probe(),
                    'world': list(movement.controlled.world_position),
                    'heading': movement.heading,
                    'moving': movement.moving,
                    'turning': movement.turning,
                    'tick_clock': movement.tick_clock,
                    'tick_calls': counters['tick_calls'],
                })
                more = len(series) < cap and (fixed or movement.moving
                                              or movement.turning)
                if more:
                    root.after(step_ms, lambda: guarded(sample))
                    return
                done(series)

            root.after(step_ms, lambda: guarded(sample))

        def start():
            # PHASE 1: the stationary IDLE window. The mover does not move, so
            # the idle sheet is the one the display must be fed from.
            def after_idle():
                idle_series = idle_result[0]
                events.append({'name': 'idle-window', 'scale': scale,
                               'samples': len(idle_series),
                               'anims': sorted({s['selected']['anim']
                                                for s in idle_series}),
                               'distinct_frames': len({s['selected']['cell']
                                                       for s in idle_series}),
                               'display': verify_display_pixels(idle_series, 'idle'),
                               'bound_feeding': verify_bound_feeding(idle_series,
                                                                      'idle')})
                snapshot('02-idle')
                # PHASE 2: a real ground click that makes the mover ACTIVE, so
                # the WALK sheet is scheduled and fed.
                click = click_cell(WALK_CELL)
                events.append({'name': 'walk-command', 'scale': scale,
                               'click': click,
                               'movement': movement_state()})
                assert movement.destination == tuple(WALK_CELL), movement_state()
                assert movement.moving or movement.turning, movement_state()
                root.after(16, lambda: guarded(sample_walk))

            def after_walk(series):
                walk_series = series
                assert walk_series, 'no walk samples'
                anims = sorted({s['selected']['anim'] for s in walk_series})
                assert CONTROLLED_ACTOR_BINDING.walk_state in anims, (
                    'the walk window never scheduled the walk sheet', anims)
                assert len({s['selected']['cell'] for s in walk_series}) >= 2, (
                    'the walk window scheduled a single frame')
                events.append({'name': 'walk-window', 'scale': scale,
                               'samples': len(walk_series),
                               'anims': anims,
                               'moving_samples': sum(1 for s in walk_series
                                                     if s['moving']),
                               'distinct_cells': len({s['selected']['cell']
                                                       for s in walk_series}),
                               'display': verify_display_pixels(walk_series, 'walk'),
                               'bound_feeding': verify_bound_feeding(walk_series,
                                                                      'walk')})
                snapshot('03-walk')
                finish()

            def sample_walk():
                sample_series(16, 90, lambda s: guarded(lambda: after_walk(s)),
                              'walk')

            idle_result = [None]

            def after_idle_series(series):
                idle_result[0] = series
                after_idle()

            sample_series(40, 20, lambda s: guarded(lambda: after_idle_series(s)),
                          'idle', fixed=True)

        def finish():
            assert not [entry for entry in counters['tracebacks']
                        if entry['phase'] == 'acceptance'], counters['tracebacks']
            events.append({'name': 'final', 'scale': scale,
                           'movement': movement_state(),
                           'presentation': presentation_state(),
                           'tick_calls': counters['tick_calls'],
                           'captured_callback_tracebacks': counters['tracebacks']})
            snapshot('04-final')
            counters['phase'] = 'teardown'
            live_button('Quit viewer').invoke()

        root.after(250, lambda: guarded(start))
        root.after(120000, lambda: guarded(lambda: (_ for _ in ()).throw(
            TimeoutError('bounded iteration1015 viewer run timed out'))))
        old_mainloop(root, *a, **kw)

    tkinter.Tk.mainloop = mainloop
    try:
        input_play.main(['--play', 'rl_5', '--scale', str(scale),
                         '--native-snapshot', SNAPSHOT_ID,
                         '--output', str(out / 'render')])
    finally:
        tkinter.Button.__init__ = old_button_init
        tkinter.Label.__init__ = old_label_init
        tkinter.Tk.mainloop = old_mainloop

    result = {'iteration': 'Iteration1015', 'cycle_id': 'RE-C029', 'scale': scale,
              'snapshot_id': SNAPSHOT_ID,
              'input': 'Tk Label.event_generate through the actual RL_5 ground bind',
              'native_game_launched': False,
              'production_code_changed': True,
              'binding': {'person_id': CONTROLLED_ACTOR_BINDING.person_id,
                          'res_name': CONTROLLED_ACTOR_BINDING.res_name,
                          'classification': CONTROLLED_ACTOR_BINDING.classification},
              'source_identity': source_identity(),
              'harness_sha256': hashlib.sha256(
                  Path(__file__).read_bytes()).hexdigest(),
              'events': events, 'errors': errors, 'clean_exit': not errors,
              'captured_callback_tracebacks': counters['tracebacks'],
              'callback_error_capture': 'root.report_callback_exception',
              'callback_hook_self_check': counters['hook_self_check']}
    (out / 'viewer-result.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'scale': scale, 'clean_exit': result['clean_exit'],
                      'errors': len(errors),
                      'events': [event['name'] for event in events]}, indent=2))
    return 0 if not errors else 1


if __name__ == '__main__':
    sys.exit(main())
