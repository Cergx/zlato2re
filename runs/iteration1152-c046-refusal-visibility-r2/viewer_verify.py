"""Iteration1152 actual-Tk refusal visibility and control-bounds capture for RL_5.

For each scale, the separate launcher probe removes the selected occupancy
snapshot from a disposable scenario copy and invokes the ordinary viewer CLI.
It must fail closed before Tk or a movement object is published. The exact copy
is then restored byte-for-byte and this harness launches the ordinary viewer,
proves the southeast-only ablation is refused without state change, retries the
same click through the restored route, checks native arrival and camera-follow
behavior, and exits with no callback traceback.

Every arm records code, harness, scenario-copy, configured movement-scenario,
and actual configured PAK hashes before and after execution.
"""
import argparse
import hashlib
import inspect
import json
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
from ground_routes import NativeRouteWorld, UnsupportedRoute  # noqa: E402

def _without_southeast(self, start, destination):
    route = self.plan(start, destination)
    if route is None:
        return None
    northwest = all(x <= start[0] and y <= start[1] for x, y in route)
    northeast = all(x >= start[0] and y <= start[1] for x, y in route)
    southwest = all(x <= start[0] and y >= start[1] for x, y in route)
    if not (northwest or northeast or southwest):
        raise UnsupportedRoute(SE_ABLATION_ERROR)
    return route

SNAPSHOT_ID = 'movement759-original-raw-command'
START_WORLD = [882, 733]
SE_CELL = [76, 84]
SE_ROUTE = [[75, 84], [76, 84], [76, 84]]
SE_ABLATION_ERROR = 'Iteration1126 southeast direction connection ablated'
SE_POSITION = [918, 760]
SE_FLOAT = [918.5780029296875, 760.1158447265625]
SE_HEADING = 6
NORTH_CELL = [76, 68]
NORTH_FLOAT = [918.70947265625, 617.557861328125]
# A west-adjacent cell tests a subsequent command through current-camera mapping.
FOLLOW_TARGET = [75, 84]
# The copied rejection and return phases are not scheduled by Iteration1124.
REJECTION_MOVE_CELL = [76, 68]
# Base-phase values are retained only for unscheduled callback definitions.
RETURN_CELL = [76, 77]
CAMERA_PRE_FOLLOW = [176, 294]


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def source_identity(input_root):
    """Hash executable modules and every input used by the RL_5 viewer."""
    modules = ('replay/ground_movement.py', 'replay/ground_routes.py',
               'replay/input_play.py', 'replay/entity_presentation.py',
               'replay/scene_render.py', 'replay/host_data.py',
               'replay/pak_reader.py', 'replay/ui_panel.py')
    identity = {relative: sha256_file(ROOT / relative) for relative in modules}
    identity['configured-scenario/slot1-rl5-movement.json'] = sha256_file(
        ROOT / 'evidence/scenarios/slot1-rl5-movement.json')
    identity['native-retarget-observation'] = sha256_file(
        ROOT / 'evidence/scenarios/slot1-rl5-repeated-movement.json')
    for name in ('slot1-rl5-terrain-routing.json',
                 'slot1-rl5-terrain-detours.json'):
        identity['scenario-copy/' + name] = sha256_file(input_root / name)
    resources = resolve_host_path('pak_data_dir', must_exist=True).resolve()
    for name in ('levels.pak', 'scripts.pak', 'persons.pak',
                 'sdb.pak', 'engineres.pak'):
        identity['configured-pak/' + name] = sha256_file(resources / name)
    harness_root = ROOT / 'runs' / 'iteration1152-c046-refusal-visibility-r2'
    for name in ('build_harness.py', 'viewer_verify.py'):
        identity['harness/' + name] = sha256_file(harness_root / name)
    return identity


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scale', type=int, required=True)
    parser.add_argument('--run-tag', default=None,
                        help='output subdirectory name; a deliberate '
                             'old-code ablation MUST use its own tag so it '
                             'never overwrites the acceptance artifact')
    parser.add_argument('--input-root', type=Path, required=True)
    args = parser.parse_args()
    scale = args.scale
    assert scale >= 1

    tag = args.run_tag or ('viewer-scale%d' % scale)
    run_root = ROOT / 'runs' / 'iteration1152-c046-refusal-visibility-r2'
    out = run_root / tag
    input_root = args.input_root.resolve()
    project = resolve_host_path('project_root').resolve()
    assert out.resolve().is_relative_to(project)
    assert input_root.is_relative_to(project)
    for name, protected in immutable_input_roots().items():
        protected = protected.resolve()
        assert out.resolve() != protected and protected not in out.resolve().parents, name
        assert input_root != protected and protected not in input_root.parents, name
    if out.exists():
        raise FileExistsError('refusing to overwrite viewer run: %s' % out)
    NativeRouteWorld._scenario_path = staticmethod(lambda name: input_root / name)
    source_identity_before = source_identity(input_root)
    harness_sha256_before = sha256_file(Path(__file__))
    out.mkdir(parents=True, exist_ok=False)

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
        sprite = refresh_ctx['sprite']
        image_label = labels[0]
        expect_w = 1024 // scale
        expect_h = 768 // scale
        assert movement is not None and (image_label.winfo_width(), image_label.winfo_height()) == (expect_w, expect_h), \
            ((image_label.winfo_width(), image_label.winfo_height()), (expect_w, expect_h))
        assert presentation is not None

        # Count the viewer's own movement ticks. A frozen viewer (the retained
        # C028 failure) stops rescheduling the tick, so this counter is the
        # direct liveness observable.
        real_advance = movement.advance

        def counted_advance(now_ms):
            counters['tick_calls'] += 1
            return real_advance(now_ms)

        movement.advance = counted_advance

        # ATTRIBUTABLE callback-error capture. Tk routes an exception raised
        # inside a callback to report_callback_exception; the default handler
        # only prints it, which is exactly how the retained failure escaped
        # unnoticed. Replacing it records the real exception and its traceback,
        # so an empty list means "no unhandled Tk exception occurred" instead
        # of "nothing ever wrote here".
        def report_callback_exception(exc_type, exc_value, exc_tb):
            text = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
            counters['tracebacks'].append({'phase': counters['phase'],
                                           'traceback': text})

        root.report_callback_exception = report_callback_exception

        # PROVE THE HOOK IS NON-VACUOUS. An assertion against an always-empty
        # list proves nothing, and the review named exactly that failure. Tk
        # routes a callback exception to report_callback_exception, so one
        # deliberately failing callback must land in the counter.
        def _deliberate_failure():
            raise RuntimeError('deliberate callback failure for hook self-check')

        root.after(0, _deliberate_failure)
        root.update()
        # A 0ms timer is due immediately, but give the event loop one more
        # turn so the callback certainly ran before the counter is read.
        root.update_idletasks()
        root.update()
        self_check = counters['hook_self_check']
        self_check['deliberate_error'] = ('RuntimeError: deliberate callback '
                                          'failure for hook self-check')
        self_check['captured'] = [entry['traceback']
                                  for entry in counters['tracebacks']]
        assert any('deliberate callback failure' in text
                   for text in self_check['captured']), self_check
        counters['tracebacks'] = []

        def movement_state():
            return {
                'camera': list(movement.camera),
                'world': list(movement.controlled.world_position),
                'float': list(movement.controlled.float_world),
                'current_cell': list(movement.current_cell),
                'next_cell': list(movement.next_cell),
                'destination': (list(movement.destination)
                                if movement.destination else None),
                'heading': movement.heading,
                'moving': movement.moving,
                'turning': movement.turning,
                'route': [list(cell) for cell in movement.route],
                'route_index': movement.route_index,
                'tick_clock': movement.tick_clock,
                'error': movement.route_error,
                'snapshot_id': movement.native_snapshot_id,
                'tick_calls': counters['tick_calls'],
            }

        def presentation_state():
            current = presentation.state()
            return {'anim': current['anim'], 'row': current['row'],
                    'col': current['col'], 'cell': current['cell'],
                    'heading': current['heading']}

        def widget_bounds(widget):
            x, y = widget.winfo_rootx(), widget.winfo_rooty()
            return [x, y, x + widget.winfo_width(), y + widget.winfo_height()]

        def desktop_bounds():
            return [0, 0, root.winfo_screenwidth(), root.winfo_screenheight()]

        def current_status_widget():
            for label in labels:
                try:
                    if label.winfo_exists():
                        text = str(label.cget('text'))
                        if (SE_ABLATION_ERROR in text
                                or 'Unsupported target: no command sent.' in text):
                            return label
                except tkinter.TclError:
                    pass
            return None

        def snapshot(name):
            # Capture the actual primary desktop, never the off-screen root bbox.
            root.update_idletasks()
            desktop = desktop_bounds()
            image = ImageGrab.grab(bbox=tuple(desktop))
            expected_dimensions = (desktop[2] - desktop[0], desktop[3] - desktop[1])
            if image.size != expected_dimensions:
                raise AssertionError(('desktop capture dimensions', image.size,
                                      expected_dimensions))
            path = out / (name + '.png')
            image.save(path)
            status = current_status_widget()
            top_control = live_button('Pan view left')
            event = {'name': name, 'scale': scale,
                     'screenshot': path.relative_to(ROOT).as_posix(),
                     'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                     'dimensions': list(image.size),
                     'capture_scope': 'primary-display-full-desktop',
                     'desktop_bounds': desktop,
                     'root_bounds': widget_bounds(root),
                     'root_size': [root.winfo_width(), root.winfo_height()],
                     'scene_bounds': widget_bounds(image_label),
                     'top_control_bounds': widget_bounds(top_control),
                     'top_control_size': [top_control.winfo_width(), top_control.winfo_height()],
                     'top_control_mapped': bool(top_control.winfo_ismapped()),
                     'scene_size': [image_label.winfo_width(), image_label.winfo_height()],
                     'status_bounds': widget_bounds(status) if status else None,
                     'status_text': str(status.cget('text')) if status else None,
                     'status_requested_size': ([status.winfo_reqwidth(), status.winfo_reqheight()]
                                               if status else None),
                     'status_mapped': bool(status.winfo_ismapped()) if status else False,
                     'movement': movement_state(),
                     'presentation': presentation_state()}
            events.append(event)
            return event

        def guarded(fn):
            try:
                fn()
            except Exception:
                errors.append(traceback.format_exc())
                ctx['state']['done'] = True
                root.after(50, root.destroy)

        def settle_clock(callback, ms=300):
            """Let the viewer's own tick drain any stale mover clock."""
            remaining = [ms]

            def step():
                remaining[0] -= 16
                if remaining[0] > 0:
                    root.after(16, lambda: guarded(step))
                else:
                    callback()

            root.after(16, lambda: guarded(step))

        def screen_point(cell):
            camera = movement.camera
            return (cell[0] * 12 + 6 - camera[0], cell[1] * 9 + 4 - camera[1])

        def click_at(px, py, expect_in_band=False):
            """Real Label <Button-1> through the viewer's own ground bind."""
            assert 0 <= px < expect_w * scale, (px, expect_w)
            heading_before = movement.heading
            clock_before = movement.tick_clock
            image_label.event_generate('<Button-1>', x=px // scale, y=py // scale)
            root.update_idletasks()
            return {'heading_before': heading_before,
                    'clock_before': clock_before,
                    'clock_after': movement.tick_clock,
                    'heading_after': movement.heading,
                    'turning_after': movement.turning,
                    'moving_after': movement.moving,
                    'destination_after': (list(movement.destination)
                                          if movement.destination else None),
                    'error_after': movement.route_error,
                    'expect_in_band': expect_in_band}

        def click_cell(cell):
            px, py = screen_point(cell)
            assert 0 <= py < 630, (cell, px, py, movement.camera)
            return click_at(px, py)

        def wait_until(predicate, done, timeout_ms=8000, step_ms=16):
            """Wait for a production-state predicate on the viewer's own tick."""
            waited = [0]

            def step():
                waited[0] += step_ms
                if predicate():
                    done({'waited_ms': waited[0]})
                    return
                if waited[0] >= timeout_ms:
                    done({'waited_ms': waited[0], 'timed_out': True})
                    return
                root.after(step_ms, lambda: guarded(step))

            root.after(step_ms, lambda: guarded(step))

        def sample_series(step_ms, cap, done, label, fixed=False):
            """Scheduled sampler.

            With `fixed=False` it stops when the mover stops; with `fixed=True`
            it always takes the cap, which is what the stationary idle window
            needs (motion is legitimately absent there).
            """
            series = []

            def sample():
                series.append({
                    'selected': presentation_state(),
                    'display_pixels': display_probe(),
                    'forced_refresh': counters['forced_refresh'],
                    'world': list(movement.controlled.world_position),
                    'float': list(movement.controlled.float_world),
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

        # ---------------------------------------------------------------- display
        # The RE-C028 r1 review required DISPLAYED temporal proof, not a
        # presentation SELECTION state. The method below is the retained
        # Iteration1012 one (runs/iteration1012-ablation-pixels/viewer_verify.py):
        # the scheduled display's actor region is rebuilt into a FULLY OPAQUE
        # sprite mask, the overlay positions are excluded WINDOW-WIDE, and only
        # the opaque sprite pixels are hashed. A naive hash of the whole actor
        # crop would change whenever the actor crosses a cell boundary even
        # with a completely frozen sprite, so it cannot discriminate.
        MARKER_COLOURS = {(54, 136, 106), (230, 90, 70),
                          (180, 110, 230), (255, 220, 0)}

        def displayed():
            return holder['frame']

        def entity_anchor():
            x, y = movement.controlled.x, movement.controlled.y
            assert (x, y) == tuple(movement.controlled.world_position), \
                ((x, y), movement.controlled.world_position)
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
            """Cheap immutable capture of the SCHEDULED display + selected frame.

            Runs on the Tk loop before any forced refresh, so the measurement
            cannot block or reshape the window it measures.
            """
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
                'box': list(box),
                'crop_rgb': crop.tobytes(),
                'crop_size': list(crop.size),
                'sprite_rgba': sprite.tobytes(),
                'sprite_size': [sprite.width, sprite.height],
                'world_position': [movement.controlled.x,
                                   movement.controlled.y],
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
                'scenario': {
                    'viewport_extent':
                        list(movement.scenario['viewport_extent']),
                    'frame_size': list(movement.scenario['frame_size'])},
            }

        def actor_mask(probe):
            """Display-space mask of FULLY OPAQUE sprite pixels (alpha == 255)."""
            sprite = Image.frombytes('RGBA', tuple(probe['sprite_size']),
                                     probe['sprite_rgba'])
            world = probe['world_position']
            camera = probe['camera']
            width, height = probe['scenario']['viewport_extent']
            ax = world[0] - sprite.width // 2
            ay = world[1] - sprite.height
            mask = Image.new('L', tuple(probe['scenario']['frame_size']), 0)
            mask.paste(sprite.getchannel('A'), (ax, ay))
            mask = mask.crop((camera[0], camera[1],
                              camera[0] + width, camera[1] + height))
            if scale != 1:
                mask = mask.resize((mask.width // scale, mask.height // scale),
                                   Image.NEAREST)
            return mask.crop(tuple(probe['box']))

        def window_marker_union(series, marker_colours):
            """Box-relative positions where ANY sample shows an overlay colour.

            The overlays move with the entity, so a per-sample exclusion would
            itself vary. Excluding the WINDOW-WIDE union keeps the compared
            position set identical for every sample of the window.
            """
            positions = set()
            for sample in series:
                probe = sample['display_pixels']
                crop = Image.frombytes('RGB', tuple(probe['crop_size']),
                                       probe['crop_rgb'])
                pixels = crop.load()
                for y in range(crop.height):
                    for x in range(crop.width):
                        if pixels[x, y] in marker_colours:
                            positions.add((x, y))
            return positions

        def displayed_actor_signature(probe, excluded):
            """Appearance signature of the ACTUAL scheduled display.

            Reads only the FULLY OPAQUE sprite pixels of the scheduled display
            through the same paste/crop/NEAREST-scale path as the compositor.
            Semi-transparent pixels legitimately vary over moving terrain, and
            overlay positions are excluded window-wide, so neither background
            terrain nor overlay geometry can fake or hide a frame change.
            """
            mask = actor_mask(probe)
            crop = Image.frombytes('RGB', tuple(probe['crop_size']),
                                   probe['crop_rgb'])
            pixels = crop.load()
            opaque = mask.load()
            data = bytearray()
            opaque_count = 0
            compared = 0
            for y in range(mask.height):
                for x in range(mask.width):
                    if opaque[x, y] != 255:
                        continue
                    opaque_count += 1
                    if (x, y) in excluded:
                        continue
                    data.extend(pixels[x, y])
                    compared += 1
            return {'signature': hashlib.sha256(bytes(data)).hexdigest(),
                    'opaque_pixels': opaque_count,
                    'compared_pixels': compared,
                    'overlay_excluded_pixels': opaque_count - compared}

        # The retained Iteration1012 display method, ported verbatim in
        # substance: every sample's SCHEDULED display is reconstructed from its
        # own retained state through the SAME production compositor and
        # compared pixel-exactly. A stale display, a wrongly selected frame or a
        # repaint that skipped the actor becomes a pixel mismatch. This is
        # stronger than a hash of the actor crop, and it is the retained
        # reviewed pattern, so the 1014 display proof uses it instead of a
        # marker-exclusion signature (whose window-wide overlay exclusion
        # swallowed every opaque actor pixel on a diagonal route).
        harness_state = {'transparent': Image.new('RGBA', (64, 96),
                                                  (0, 0, 0, 0))}

        def scale_frame(image):
            if scale == 1:
                return image
            return image.resize((image.width // scale, image.height // scale),
                                Image.NEAREST)

        def expected_frames():
            base = input_play.compose_movement_view(
                scene, movement, harness_state['transparent'], scale=1)
            sprite = presentation.frame()
            x0, y0 = entity_anchor()
            ax = x0 - sprite.width // 2
            ay = y0 - sprite.height
            assert ax >= 0 and ay >= 0, (ax, ay)
            composite = base.convert('RGBA')
            composite.alpha_composite(sprite, (ax, ay))
            return (scale_frame(base), scale_frame(composite.convert('RGB')),
                    (ax, ay), sprite)

        def verify_display_pixels(series, label):
            """Post-window pixel check of every sample's SCHEDULED display.

            Each probe captured `holder['frame']` and the then-selected sprite on
            the Tk loop, before any forced refresh. After the window (when the
            mover has already moved on) every sample is rebuilt from its own
            retained state through the SAME compositor. A stale display, a
            wrongly selected frame, or a repaint that skipped the actor is then
            a pixel mismatch, not merely an unchanged hash.
            """
            from types import SimpleNamespace
            checked = 0
            mismatches = []
            for index, sample in enumerate(series):
                probe = sample.get('display_pixels')
                assert probe is not None, ('sample lacks a display probe', index)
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
                # Mirror the viewer exactly: compose_movement_view draws the
                # selected sprite FIRST, then the supported-cell / route /
                # destination overlays on top, crops to the viewport and
                # scales. A stand-in presentation keeps that draw order
                # instead of pasting the sprite over the overlays.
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
                    if not mismatches:
                        actual.save(out / ('mismatch-%s-%d-actual.png'
                                           % (label, index)))
                        want.save(out / ('mismatch-%s-%d-want.png'
                                         % (label, index)))
                        diff.save(out / ('mismatch-%s-%d-diff.png'
                                         % (label, index)))
                    mismatches.append({
                        'sample': index, 'box': list(box),
                        'world': list(world),
                        'selected_cell': sample['selected']['cell'],
                        'diff_bbox': list(diff.getbbox()),
                        'diff_colors': sorted(
                            diff.getcolors(maxcolors=1 << 16) or [])[:8],
                        'displayed_sha256': hashlib.sha256(
                            actual.tobytes()).hexdigest(),
                        'expected_sha256': hashlib.sha256(
                            want.tobytes()).hexdigest()})
            assert not mismatches, (
                'the SCHEDULED display is not the composition of the state the '
                'sample recorded', label, mismatches[:5])
            assert checked == len(series), (
                'not every sample was pixel-checked', label, checked,
                len(series))
            return {'label': label,
                    'samples_pixel_checked': checked,
                    'exact_reconstruction_mismatches': 0,
                    'captured_before_forced_refresh': True,
                    'checked_after_window': True}

        def trace(series):
            return [{'anim': s['selected']['anim'], 'row': s['selected']['row'],
                     'col': s['selected']['col'], 'cell': s['selected']['cell'],
                     'heading': s['heading'], 'world': s['world'],
                     'moving': s['moving'], 'turning': s['turning'],
                     'ticks': s['tick_calls']}
                    for s in series]

        def c046_active_replacement_start():
            old_target = [57, 69]
            replacement_target = [73, 81]
            expected_native_mid_cell = [70, 78]
            # Port cell semantics differ at the identical published float.
            expected_port_mid_cell = [69, 78]
            expected_precommand_float = [837.8135375976562, 708.1450805664062]
            expected_precommand_velocity = [-4.909616947174072, -2.761659622192383]
            assert movement.native_snapshot_id == SNAPSHOT_ID, movement_state()
            assert list(movement.controlled.world_position) == [882, 733], movement_state()
            assert list(movement.camera) == [176, 294], movement_state()
            assert not movement.moving and not movement.turning, movement_state()
            events.append({'name': 'initial-controlled-state', 'scale': scale,
                           'scenario': 'slot1-rl5-movement.json',
                           'native_snapshot_id': SNAPSHOT_ID,
                           'world': movement_state()['world'],
                           'camera': movement_state()['camera'],
                           'movement': movement_state()})
            snapshot('01-c046-initial')
            initial_ticks = counters['tick_calls']

            def issue_original_command():
                px, py = screen_point(old_target)
                click = click_cell(old_target)
                assert click['moving_after'], click
                assert click['destination_after'] == old_target, click
                assert movement.route_error is None, movement_state()
                assert movement.route and all(
                    cell == tuple(old_target) for cell in movement.route), movement_state()
                events.append({'name': 'original-destination-command',
                               'scale': scale, 'target': old_target,
                               'screen_xy_full_resolution': [px, py],
                               'tk_event_xy': [px // scale, py // scale],
                               'click': click,
                               'movement_after': movement_state()})
                wait_until(
                    lambda: movement.moving
                    and movement.destination == tuple(old_target)
                    and list(movement.current_cell) == expected_port_mid_cell
                    and list(movement.controlled.float_world) == expected_precommand_float
                    and list(movement.velocity) == expected_precommand_velocity
                    and movement.heading == 13
                    and movement.tick_ms == 53
                    and not movement.turning,
                    lambda result: guarded(
                        lambda: retarget_while_active(result)),
                    timeout_ms=8000, step_ms=16)

            refusal_attempted = [False]
            refusal_before_state = [None]
            refusal_tick_calls = [None]

            def retarget_while_active(wait_result):
                assert not wait_result.get('timed_out'), (wait_result, movement_state())
                if not refusal_attempted[0]:
                    before = active_state()
                    assert before['moving'] is True, before
                    assert before['destination'] == tuple(old_target), before
                    assert list(before['current_cell']) == expected_port_mid_cell, before
                    assert list(before['float_world']) == expected_precommand_float, before
                    assert list(before['velocity']) == expected_precommand_velocity, before
                    assert before['heading'] == 13, before
                    assert before['tick_ms'] == 53, before
                    assert all(cell == tuple(old_target) for cell in before['route']), before
                    assert movement.route_error is None, movement_state()

                    unsupported_target = [76, 76]
                    refusal_obstacle = movement.route_world.obstacle(
                        tuple(unsupported_target))
                    assert refusal_obstacle == 2, (unsupported_target, refusal_obstacle)
                    assert movement.route_world.direct_route(
                        tuple(before['current_cell']), tuple(unsupported_target)) is None
                    refusal_before_state[0] = active_state()
                    refusal_tick_calls[0] = counters['tick_calls']
                    refusal_route_error_before = movement.route_error
                    refusal_px, refusal_py = screen_point(unsupported_target)
                    refusal_click = click_cell(unsupported_target)
                    refusal_after_state = active_state()
                    assert refusal_after_state == refusal_before_state[0], (
                        'unsupported active target mutated mover state',
                        jsonable(refusal_before_state[0]), jsonable(refusal_after_state))
                    assert refusal_click['moving_after'] is True, refusal_click
                    assert refusal_click['destination_after'] == old_target, refusal_click
                    assert refusal_click['error_after'], refusal_click
                    assert movement.route_error, movement_state()
                    assert refusal_route_error_before is None, refusal_route_error_before
                    assert counters['tick_calls'] == refusal_tick_calls[0], counters['tick_calls']
                    refusal_attempted[0] = True
                    events.append({
                        'name': 'active-unsupported-target-refusal',
                        'scale': scale,
                        'target': unsupported_target,
                        'occupancy_snapshot_id': SNAPSHOT_ID,
                        'occupancy_obstacle_entity_id': refusal_obstacle,
                        'direct_route': None,
                        'screen_xy_full_resolution': [refusal_px, refusal_py],
                        'tk_event_xy': [refusal_px // scale, refusal_py // scale],
                        'native_port_midretarget_comparison': {
                            'native_current_cell': expected_native_mid_cell,
                            'port_current_cell': list(refusal_before_state[0]['current_cell']),
                            'current_cell_matches':
                                list(refusal_before_state[0]['current_cell'])
                                == expected_native_mid_cell,
                            'native_float_world': expected_precommand_float,
                            'port_float_world': list(refusal_before_state[0]['float_world']),
                            'float_matches':
                                list(refusal_before_state[0]['float_world'])
                                == expected_precommand_float,
                            'native_velocity': expected_precommand_velocity,
                            'port_velocity': list(refusal_before_state[0]['velocity']),
                            'velocity_matches':
                                list(refusal_before_state[0]['velocity'])
                                == expected_precommand_velocity,
                            'native_heading': 13,
                            'port_heading': refusal_before_state[0]['heading'],
                            'native_tick_ms': 53,
                            'port_tick_ms': refusal_before_state[0]['tick_ms'],
                        },
                        'click': refusal_click,
                        'command_boundary': {
                            'before': jsonable(refusal_before_state[0]),
                            'after': jsonable(refusal_after_state),
                            'all_mover_state_unchanged':
                                refusal_before_state[0] == refusal_after_state,
                            'route_error_before': refusal_route_error_before,
                            'route_error_after': movement.route_error,
                            'tick_calls_before': refusal_tick_calls[0],
                            'tick_calls_after': counters['tick_calls'],
                        },
                        'visual_check': 'separate desktop snapshots capture the refused command and continuing original route',
                    })
                    refusal_scene_capture = snapshot('02-c046-refusal-command')
                    status_marker = 'Unsupported target: no command sent.'
                    refusal_status_widget = current_status_widget()
                    assert refusal_status_widget is not None, [
                        str(label.cget('text')) for label in labels
                        if label.winfo_exists()]
                    assert status_marker in str(refusal_status_widget.cget('text'))
                    assert refusal_status_widget.winfo_ismapped()
                    surface_state_before = active_state()
                    assert surface_state_before == refusal_after_state, (
                        'mover changed before the refusal surface capture',
                        jsonable(refusal_after_state), jsonable(surface_state_before))
                    surface_ticks_before = counters['tick_calls']
                    surface_screen = desktop_bounds()
                    original_root_bounds = widget_bounds(root)
                    original_scene_bounds = widget_bounds(image_label)
                    root.geometry('+12-120')
                    root.update_idletasks()
                    status_capture = snapshot('02b-c046-refusal-status-controls')
                    status_text = status_capture['status_text']
                    status_bounds = status_capture['status_bounds']
                    root_bounds_during_capture = status_capture['root_bounds']
                    assert status_capture['status_mapped'], status_capture
                    assert status_text is not None and status_marker in status_text, status_capture
                    assert status_bounds is not None, status_capture
                    assert (status_bounds[0] >= surface_screen[0]
                            and status_bounds[1] >= surface_screen[1]
                            and status_bounds[2] <= surface_screen[2]
                            and status_bounds[3] <= surface_screen[3] - 80), (
                        surface_screen, status_bounds)
                    quit_widget = live_button('Quit viewer')
                    quit_bounds = widget_bounds(quit_widget)
                    quit_visible = (quit_widget.winfo_ismapped()
                                    and quit_widget.winfo_width() > 1
                                    and quit_widget.winfo_height() > 1
                                    and quit_bounds[0] >= surface_screen[0]
                                    and quit_bounds[1] >= surface_screen[1]
                                    and quit_bounds[2] <= surface_screen[2]
                                    and quit_bounds[3] <= surface_screen[3] - 80)
                    # Record Quit visibility; it is not a refusal-status gate.
                    capture_state = active_state()
                    assert capture_state == surface_state_before, (
                        'window reposition/capture changed the active mover',
                        jsonable(surface_state_before), jsonable(capture_state))
                    assert counters['tick_calls'] == surface_ticks_before, counters['tick_calls']
                    assert (root_bounds_during_capture[0] >= surface_screen[0]
                            and root_bounds_during_capture[2] <= surface_screen[2]
                            and root_bounds_during_capture[3] <= surface_screen[3] - 80), (
                        surface_screen, root_bounds_during_capture)
                    top_control_visible = (
                        refusal_scene_capture['top_control_mapped']
                        and refusal_scene_capture['top_control_size'][0] > 1
                        and refusal_scene_capture['top_control_size'][1] > 1
                        and refusal_scene_capture['top_control_bounds'][0] >= surface_screen[0]
                        and refusal_scene_capture['top_control_bounds'][1] >= surface_screen[1]
                        and refusal_scene_capture['top_control_bounds'][2] <= surface_screen[2]
                        and refusal_scene_capture['top_control_bounds'][3] <= surface_screen[3])
                    assert top_control_visible, refusal_scene_capture
                    status_capture.update({
                        'capture_purpose': 'active-unsupported-target-visible-refusal',
                        'scene_capture': refusal_scene_capture['screenshot'],
                        'scene_size_before_reposition': refusal_scene_capture['scene_size'],
                        'top_control_visible_in_scene_capture': top_control_visible,
                        'quit_button_bounds': quit_bounds if quit_visible else None,
                        'quit_button_raw_bounds': quit_bounds,
                        'quit_button_visible': quit_visible,
                        'quit_accessibility_claim': ('visible' if quit_visible else
                                                     'unproven: widget not mapped or clipped'),
                        'mover_state_unchanged_during_capture': True,
                        'active_route_destination': list(movement.destination),
                        'active_route_still_moving': movement.moving,
                        'root_bounds_before_reposition': original_root_bounds,
                        'root_bounds_during_capture': root_bounds_during_capture,
                        'desktop_bounds': surface_screen,
                    })
                    assert movement.moving and movement.destination == tuple(old_target), movement_state()
                    root.geometry('+12+12')
                    root.update_idletasks()
                    restored_root_bounds = widget_bounds(root)
                    restored_scene_bounds = widget_bounds(image_label)
                    assert restored_root_bounds == original_root_bounds, (
                        original_root_bounds, restored_root_bounds)
                    assert restored_scene_bounds == original_scene_bounds, (
                        original_scene_bounds, restored_scene_bounds)
                    assert active_state() == surface_state_before, movement_state()
                    assert counters['tick_calls'] == surface_ticks_before, counters['tick_calls']
                    status_capture['root_bounds_after_restore'] = restored_root_bounds
                    status_capture['window_restored_before_continuation'] = True
                    wait_until(
                        lambda: movement.moving
                        and movement.destination == tuple(old_target)
                        and movement.controlled.float_world
                        != refusal_before_state[0]['float_world'],
                        lambda result: guarded(
                            lambda: retarget_while_active(result)),
                        timeout_ms=1200, step_ms=16)
                    return

                before = active_state()
                assert before['moving'] is True, before
                assert before['destination'] == tuple(old_target), before
                assert before['route'] == refusal_before_state[0]['route'], before
                assert before['float_world'] != refusal_before_state[0]['float_world'], before
                assert counters['tick_calls'] > refusal_tick_calls[0], counters['tick_calls']
                retry_direct_route = movement.route_world.direct_route(
                    tuple(before['current_cell']), tuple(replacement_target))
                assert retry_direct_route is not None, (
                    before['current_cell'], replacement_target)
                events.append({
                    'name': 'original-route-continues-after-refusal',
                    'scale': scale,
                    'continuation_wait': wait_result,
                    'old_destination': old_target,
                    'refused_target': [76, 76],
                    'before_refusal': jsonable(refusal_before_state[0]),
                    'after_refusal_motion': jsonable(before),
                    'old_route_preserved': before['route'] == refusal_before_state[0]['route'],
                    'position_advanced':
                        before['float_world'] != refusal_before_state[0]['float_world'],
                    'tick_calls_before_refusal': refusal_tick_calls[0],
                    'tick_calls_after_refusal': counters['tick_calls'],
                    'retry_target': replacement_target,
                    'retry_direct_route': [list(cell) for cell in retry_direct_route],
                })
                snapshot('03-c046-refusal-continuity')
                before_float = list(before['float_world'])
                before_world = list(before['world_position'])
                before_route = jsonable(before['route'])
                before_tick = counters['tick_calls']
                px, py = screen_point(replacement_target)
                click = click_cell(replacement_target)
                after = active_state()
                assert click['moving_after'] is True, click
                assert click['destination_after'] == replacement_target, click
                assert after['moving'] is True, after
                assert after['destination'] == tuple(replacement_target), after
                assert after['route'] != before['route'], (before, after)
                assert after['route'] and all(
                    cell == tuple(replacement_target) for cell in after['route']), (before, after)
                assert after['current_cell'] == before['current_cell'], (before, after)
                assert list(after['float_world']) == before_float, (before, after)
                assert click['turning_after'] is True, click
                assert after['turning'] is True, after
                assert movement.route_error is None, movement_state()
                events.append({'name': 'active-valid-retry-after-refusal',
                               'scale': scale,
                               'old_target': old_target,
                               'replacement_target': replacement_target,
                               'post_refusal_continuation_wait': wait_result,
                               'refusal_boundary_state':
                                   jsonable(refusal_before_state[0]),
                               'retry_precommand_state': jsonable(before),
                               'retry_direct_route':
                                   [list(cell) for cell in retry_direct_route],
                               'screen_xy_full_resolution': [px, py],
                               'tk_event_xy': [px // scale, py // scale],
                               'click': click,
                               'command_boundary': {
                                   'before': jsonable(before),
                                   'after': jsonable(after),
                                   'published_world_unchanged':
                                       before_world == list(after['world_position']),
                                   'published_float_unchanged':
                                       before_float == list(after['float_world']),
                                   'route_replaced': before_route != jsonable(after['route']),
                                   'tick_calls_before': before_tick,
                                   'tick_calls_after_input': counters['tick_calls']}})
                snapshot('04-c046-valid-retry-command')
                sample_series(
                    8, 1500,
                    lambda series: guarded(
                        lambda: replacement_arrived(series, before, before_tick)),
                    'c046-active-replacement')

            def replacement_arrived(series, before, before_tick):
                assert series, 'active replacement produced no scheduled samples'
                pixel_check = verify_display_pixels(series, 'c046-active-replacement')
                turning = [sample for sample in series if sample['turning']]
                assert turning, trace(series)
                assert all(sample['float'] == list(before['float_world'])
                           for sample in turning), trace(series)
                moving = [sample for sample in series if sample['moving']]
                distinct_world = {tuple(sample['world']) for sample in moving}
                assert len(distinct_world) >= 2, trace(series)
                assert any(tuple(sample['world']) != tuple(before['world_position'])
                           for sample in moving), trace(series)
                assert any(sample['selected']['anim'] != 'tb_stay'
                           for sample in series), trace(series)
                assert counters['tick_calls'] > before_tick, counters['tick_calls']
                assert movement.route_error is None, movement_state()
                assert movement.destination == tuple(replacement_target), movement_state()
                assert movement.current_cell == tuple(replacement_target), movement_state()
                assert not movement.moving and not movement.turning, movement_state()
                trajectory = [{
                    'world': sample['world'],
                    'float': sample['float'],
                    'heading': sample['heading'],
                    'moving': sample['moving'],
                    'turning': sample['turning'],
                    'tick_clock': sample['tick_clock'],
                    'tick_calls': sample['tick_calls'],
                    'selected': sample['selected'],
                    'route': sample['display_pixels']['route'],
                    'route_index': sample['display_pixels']['route_index'],
                    'destination': sample['display_pixels']['destination'],
                    'camera': sample['display_pixels']['camera']}
                    for sample in series]
                events.append({'name': 'replacement-arrival', 'scale': scale,
                               'criterion': ('the in-flight first route was replaced; '
                                             'turn held the published float; motion '
                                             'continued on the new route and settled'),
                               'turn_hold_samples': len(turning),
                               'distinct_moving_world_samples': len(distinct_world),
                               'tick_calls_before': before_tick,
                               'tick_calls_after': counters['tick_calls'],
                               'pixel_reconstruction': pixel_check,
                               'trajectory': trajectory,
                               'arrival': movement_state(),
                               'presentation': presentation_state()})
                snapshot('05-c046-valid-retry-arrival')
                root.after(120, lambda: guarded(finish_c046))

            def finish_c046():
                assert movement.route_error is None, movement_state()
                assert movement.destination == tuple(replacement_target), movement_state()
                assert movement.current_cell == tuple(replacement_target), movement_state()
                assert not movement.moving and not movement.turning, movement_state()
                assert counters['tick_calls'] > initial_ticks, counters['tick_calls']
                assert not [entry for entry in counters['tracebacks']
                            if entry['phase'] == 'acceptance'], counters['tracebacks']
                events.append({'name': 'clean-arrival-and-quit', 'scale': scale,
                               'movement': movement_state(),
                               'presentation': presentation_state(),
                               'callback_tracebacks': counters['tracebacks'],
                               'quit': 'ordinary Quit viewer button'})
                counters['phase'] = 'teardown'
                live_button('Quit viewer').invoke()

            settle_clock(lambda: guarded(issue_original_command))

        # ---------------------------------------------------------------- phases
        def start():
            assert movement.native_snapshot_id == SNAPSHOT_ID, movement_state()
            assert list(movement.controlled.world_position) == START_WORLD, movement_state()
            assert list(movement.camera) == CAMERA_PRE_FOLLOW, movement_state()
            idle = presentation_state()
            assert idle['anim'] == 'tb_stay', idle
            events.append({'name': 'idle-start', 'scale': scale, 'fresh': True,
                           'presentation': idle, 'movement': movement_state()})
            snapshot('01-idle-start')

            before_ablation = active_state()
            production_plan_bounded = NativeRouteWorld.plan_bounded
            NativeRouteWorld.plan_bounded = _without_southeast
            try:
                rejected_click = click_cell(SE_CELL)
                after_ablation = active_state()
                assert movement.route_error == SE_ABLATION_ERROR, movement_state()
                assert not movement.moving, movement_state()
                assert after_ablation == before_ablation, (
                    before_ablation, after_ablation)
                visible_status = []
                visible_status_widgets = []
                for label in labels:
                    try:
                        if label.winfo_exists():
                            text = str(label.cget('text'))
                            if SE_ABLATION_ERROR in text:
                                visible_status.append(text)
                                visible_status_widgets.append(label)
                    except tkinter.TclError:
                        pass
                assert visible_status, movement.route_error
                events.append({'name': 'se-route-ablation-refusal',
                               'scale': scale, 'fresh': True,
                               'target': list(SE_CELL),
                               'route_error': movement.route_error,
                               'visible_status_texts': visible_status,
                               'click': rejected_click,
                               'mover_state_before': jsonable(before_ablation),
                               'mover_state_after': jsonable(after_ablation)})
                scene_capture = snapshot('02-se-ablation-scene')
                status_widget = next((label for label in visible_status_widgets
                                      if label.winfo_exists()
                                      and SE_ABLATION_ERROR in str(label.cget('text'))), None)
                assert status_widget is not None, visible_status
            finally:
                NativeRouteWorld.plan_bounded = production_plan_bounded
            assert NativeRouteWorld.plan_bounded is production_plan_bounded
            events.append({'name': 'se-route-gate-restored', 'scale': scale,
                           'method_restored': True})

            def retry_same_command():
                accepted_click = click_cell(SE_CELL)
                assert movement.destination == tuple(SE_CELL), movement_state()
                assert [list(cell) for cell in movement.route] == SE_ROUTE, movement_state()
                assert movement.route_error is None, movement_state()
                assert list(movement.controlled.world_position) == START_WORLD, movement_state()
                events.append({'name': 'se-route-same-click-retry-accepted',
                               'scale': scale, 'fresh': True,
                               'target': list(SE_CELL),
                               'route': [list(cell) for cell in movement.route],
                               'click': accepted_click,
                               'movement': movement_state()})
                snapshot('03-se-retry-start')
                sample_series(10, 1600,
                              lambda series: guarded(lambda: walk_done(series)),
                              'se-detour')

            def bounds_inside(bounds, desktop):
                return (bounds is not None
                        and bounds[0] >= desktop[0] and bounds[1] >= desktop[1]
                        and bounds[2] <= desktop[2] and bounds[3] <= desktop[3])

            def stable_mover_state():
                state = jsonable(active_state())
                state.pop('tick_clock', None)  # time-derived idle clock only
                return state

            refusal_state = stable_mover_state()
            initial_scene_size = (image_label.winfo_width(), image_label.winfo_height())
            initial_root_size = (root.winfo_width(), root.winfo_height())
            if initial_scene_size != (expect_w, expect_h):
                raise AssertionError(('initial scene size', initial_scene_size,
                                      (expect_w, expect_h)))
            if not bounds_inside(scene_capture['scene_bounds'], scene_capture['desktop_bounds']):
                raise AssertionError(('initial scene not fully on desktop', scene_capture))
            surface_capture = {}

            def restore_window_and_retry():
                root.update_idletasks()
                root_bounds = widget_bounds(root)
                scene_bounds = widget_bounds(image_label)
                if (root_bounds[:2] != scene_capture['root_bounds'][:2]
                        or root_bounds[2] != scene_capture['root_bounds'][2]
                        or root.winfo_width() != initial_root_size[0]):
                    raise AssertionError(('viewer window did not return to original position/width',
                                          root_bounds, scene_capture['root_bounds'], initial_root_size))
                if (scene_bounds[2] - scene_bounds[0], scene_bounds[3] - scene_bounds[1]) != initial_scene_size:
                    raise AssertionError(('scene dimensions changed during capture', scene_bounds,
                                          initial_scene_size))
                if stable_mover_state() != refusal_state:
                    raise AssertionError('mover changed while refusal surfaces were captured')
                events.append({'name': 'se-refusal-visible-surface-pair',
                               'scale': scale,
                               'desktop_bounds': surface_capture['desktop_bounds'],
                               'scene_capture': scene_capture['screenshot'],
                               'status_capture': surface_capture['status_capture'],
                               'scene_capture_dimensions': scene_capture['dimensions'],
                               'status_capture_dimensions': surface_capture['status_dimensions'],
                               'scene_bounds_initial': scene_capture['scene_bounds'],
                               'scene_size': scene_capture['scene_size'],
                               'top_control_bounds_initial': scene_capture['top_control_bounds'],
                               'top_control_fully_visible_initial': (
                                   scene_capture['top_control_mapped']
                                   and scene_capture['top_control_size'][0] > 1
                                   and scene_capture['top_control_size'][1] > 1
                                   and bounds_inside(scene_capture['top_control_bounds'],
                                                      scene_capture['desktop_bounds'])),
                               'control_root_bounds': surface_capture['root_bounds'],
                               'status_bounds': surface_capture['status_bounds'],
                               'quit_button_bounds': surface_capture['quit_bounds'],
                               'status_text': surface_capture['status_text'],
                               'window_repositioned': surface_capture['repositioned'],
                               'status_fully_visible': True,
                               'quit_fully_visible': surface_capture['quit_visible'],
                               'mover_state_unchanged': True,
                               'scene_size_unchanged': True,
                               'capture_scope': 'primary-display-full-desktop',
                               'root_bounds_after_restore': root_bounds})
                settle_clock(lambda: guarded(retry_same_command))

            def capture_controls_after_layout(screen, repositioned):
                root.update_idletasks()
                root_bounds = widget_bounds(root)
                status_bounds = widget_bounds(status_widget)
                quit_widget = live_button('Quit viewer')
                quit_bounds = widget_bounds(quit_widget)
                quit_visible = (bool(quit_widget.winfo_ismapped())
                                and quit_widget.winfo_width() > 1
                                and quit_widget.winfo_height() > 1
                                and bounds_inside(quit_bounds, screen)
                                and quit_bounds[3] <= screen[3] - 80)
                if (not bounds_inside(status_bounds, screen)
                        or status_bounds[3] > screen[3] - 80
                        or root_bounds[0] < 0 or root_bounds[2] > screen[2]
                        or root_bounds[3] > screen[3] - 80):
                    raise AssertionError(('refusal status is not safely on desktop',
                                          screen, root_bounds, status_bounds, quit_bounds))
                if not status_widget.winfo_ismapped():
                    raise AssertionError('refusal status widget is not mapped')
                if SE_ABLATION_ERROR not in str(status_widget.cget('text')):
                    raise AssertionError('refusal reason changed before surface capture')
                if stable_mover_state() != refusal_state:
                    raise AssertionError('mover changed before visible refusal capture')
                status_capture = (snapshot('02-se-ablation-controls')
                                  if repositioned else scene_capture)
                surface_capture.update({
                    'desktop_bounds': screen,
                    'status_capture': status_capture['screenshot'],
                    'status_dimensions': status_capture['dimensions'],
                    'root_bounds': root_bounds,
                    'status_bounds': status_bounds,
                    'quit_bounds': quit_bounds if quit_visible else None,
                    'quit_visible': quit_visible,
                    'status_text': str(status_widget.cget('text')),
                    'repositioned': repositioned,
                })
                if stable_mover_state() != refusal_state:
                    raise AssertionError('mover changed while capturing visible controls')
                root.geometry('+12+12')
                root.after(120, lambda: guarded(restore_window_and_retry))

            def expose_refusal_controls():
                root.update_idletasks()
                screen = desktop_bounds()
                status_bounds = widget_bounds(status_widget)
                root_bounds = widget_bounds(root)
                needs_reposition = (
                    not bounds_inside(status_bounds, screen)
                    or status_bounds[3] > screen[3] - 80
                    or root_bounds[3] > screen[3] - 80)
                if needs_reposition:
                    # Bottom-align the existing window, leaving taskbar clearance.
                    # The companion scene capture records the same refused state.
                    root.geometry('+12-120')
                    root.after(150, lambda: guarded(
                        lambda: capture_controls_after_layout(screen, True)))
                else:
                    capture_controls_after_layout(screen, False)

            root.after(0, lambda: guarded(expose_refusal_controls))

        def issue(cell, step_ms, cap, on_done, label):
            def go():
                click_cell(cell)
                sample_series(step_ms, cap, on_done, label)
            settle_clock(lambda: guarded(go))

        def walk_done(series):
            events.append({'name': 'walk-window-trace', 'scale': scale,
                           'samples': len(series), 'trace': trace(series)})
            turning = [s for s in series if s['turning']]
            walking = [s for s in series if s['moving'] and not s['turning']
                       and s['selected']['anim'] == 'tb_go']
            turn_positions = {tuple(s['world']) for s in turning}
            if turning:
                assert len(turn_positions) == 1, ('the turn held position?', turn_positions)
            assert walking, ('no walking samples were observed', trace(series)[:6])
            by_row = {}
            for s in walking:
                by_row.setdefault(s['selected']['row'], []).append(s)
            multi = {row: sorted({s['selected']['col'] for s in items})
                     for row, items in by_row.items()}
            multi = {row: cols for row, cols in multi.items() if len(cols) >= 2}
            assert multi, ('no walking row advanced >=2 frames', multi)
            # DISPLAYED temporal proof: every walking sample's SCHEDULED
            # display must be pixel-exactly the composition of the production
            # state that sample recorded. A stale display, a wrongly selected
            # frame or a repaint that skipped the actor is a pixel mismatch,
            # not merely an unchanged hash. Because the reconstruction contains
            # the selected sprite, a matching display PROVES the display showed
            # that frame.
            pixel_link = verify_display_pixels(series, 'walk')
            assert len({s['forced_refresh'] for s in series}) == 1, \
                'the walk sampling window must not force a refresh'
            # The captured southeast detour must match its native oracle.
            assert list(movement.controlled.world_position) == SE_POSITION, movement_state()
            assert list(movement.controlled.float_world) == SE_FLOAT, movement_state()
            assert movement.heading == SE_HEADING, movement_state()
            assert movement.current_cell == tuple(SE_CELL), movement_state()
            assert movement.destination == tuple(SE_CELL), movement_state()
            assert [list(cell) for cell in movement.route] == SE_ROUTE, movement_state()
            assert movement.route_error is None, movement_state()
            arrived = presentation_state()
            assert arrived['anim'] == 'tb_stay', arrived
            events.append({'name': 'se-detour-native-oracle', 'scale': scale,
                           'fresh': True,
                           'criterion': 'Iteration1123 captured southeast native arrival',
                           'turn_samples': len(turning),
                           'walking_samples': len(walking),
                           'rows_with_multiple_frames': multi,
                           'movement': movement_state(),
                           'presentation': arrived})
            snapshot('04-se-arrival')
            root.after(120, lambda: guarded(follow_phase))

        def north_phase():
            issue(NORTH_CELL, 10, 1600,
                  lambda series: guarded(lambda: north_done(series)), 'north')

        def north_done(series):
            events.append({'name': 'north-window-trace', 'scale': scale,
                           'samples': len(series), 'trace': trace(series)})
            # (2) The already-supported north extension keeps its native oracle.
            assert list(movement.controlled.float_world) == NORTH_FLOAT, movement_state()
            assert movement.route_error is None, movement_state()
            events.append({'name': 'north-extension-native-oracle', 'scale': scale,
                           'fresh': True,
                           'criterion': 'retained native north-extension arrival float',
                           'movement': movement_state(),
                           'presentation': presentation_state()})
            snapshot('03-north-arrival')
            root.after(120, lambda: guarded(return_phase))

        def return_phase():
            """(3) The retained failing return command."""
            before_ticks = counters['tick_calls']
            diagnostics = []

            def go():
                diagnostics.append(click_cell(RETURN_CELL))
                sample_series(10, 1600,
                              lambda series: guarded(lambda: return_done(series,
                                                                        before_ticks,
                                                                        diagnostics)),
                              'return')

            settle_clock(lambda: guarded(go))

        def return_done(series, before_ticks, diagnostics):
            events.append({'name': 'return-window-trace', 'scale': scale,
                           'samples': len(series), 'trace': trace(series),
                           'click_diagnostics': diagnostics})
            # The mover must NOT be frozen with moving=True.
            assert not movement.moving, (
                'the viewer froze with moving=True', movement_state(),
                trace(series)[-6:])
            # The Tk movement tick must have kept rescheduling through the
            # return: a frozen viewer stops ticking entirely.
            after_ticks = counters['tick_calls']
            assert after_ticks > before_ticks, (
                'the movement tick stopped rescheduling', before_ticks, after_ticks)
            # No unhandled traceback may have escaped into the consumer.
            assert not [entry for entry in counters['tracebacks']
                        if entry['phase'] == 'acceptance'], counters['tracebacks']
            # The status must be honest: the actor reached its destination cell.
            assert list(movement.current_cell) == RETURN_CELL, movement_state()
            assert movement.route_error is None, movement_state()
            arrived = presentation_state()
            assert arrived['anim'] == 'tb_stay', arrived
            events.append({'name': 'return-stays-live', 'scale': scale,
                           'fresh': True,
                           'criterion': ('the retained failing return must not '
                                         'freeze the viewer or escape a traceback'),
                           'tick_calls_before': before_ticks,
                           'tick_calls_after': after_ticks,
                           'tick_kept_rescheduling': True,
                           'moving_after': movement.moving,
                           'route_error_after': movement.route_error,
                           'arrival_float_basis': ('PORT_ONLY calculated; the '
                                                   'retained native capture '
                                                   'covers the NE detour and '
                                                   'the north extension only'),
                           'movement': movement_state(),
                           'presentation': arrived})
            snapshot('04-return-arrival')
            root.after(120, lambda: guarded(follow_phase))

        def follow_phase():
            """Use the real follow button, then prove current-camera input."""
            camera_before = list(movement.camera)
            follow = live_button('Enable camera follow (PORT_ONLY)')
            follow.invoke()
            root.update_idletasks()
            camera_after = list(movement.camera)
            assert movement.camera_follow_enabled, movement_state()
            assert camera_after != camera_before, (
                'enabling the real follow button must move the camera',
                camera_before, camera_after)
            # The screen point of the adjacent current-camera target.
            px = FOLLOW_TARGET[0] * 12 + 6 - movement.camera[0]
            py = FOLLOW_TARGET[1] * 9 + 4 - movement.camera[1]
            resolved = ((px + movement.camera[0]) // 12,
                        (py + movement.camera[1]) // 9)
            stale = ((px + camera_before[0]) // 12,
                     (py + camera_before[1]) // 9)
            assert resolved == tuple(FOLLOW_TARGET), (resolved, FOLLOW_TARGET)
            assert stale != resolved, (
                'the stale camera must resolve the same screen point '
                'differently', stale, resolved)
            events.append({'name': 'follow-camera-enabled', 'scale': scale,
                           'fresh': True,
                           'criterion': ('the real follow button moves the '
                                         'camera and the moved camera maps '
                                         'screen input to the intended cell'),
                           'camera_before': camera_before,
                           'camera_after': camera_after,
                           'camera_follow_enabled': True,
                           'screen_point': [px, py],
                           'resolved_cell_with_current_camera': list(resolved),
                           'resolved_cell_with_stale_camera': list(stale),
                           'stale_camera_discriminator_rows':
                               abs(resolved[1] - stale[1]),
                           'movement': movement_state()})
            snapshot('05-follow-camera')
            root.after(120, lambda: guarded(post_follow_phase))

        def post_follow_phase():
            """A command issued from the MOVED camera must move and settle."""
            px = FOLLOW_TARGET[0] * 12 + 6 - movement.camera[0]
            py = FOLLOW_TARGET[1] * 9 + 4 - movement.camera[1]
            before = active_state()
            diagnostics = []

            def go():
                diagnostics.append(click_at(px, py))
                sample_series(10, 1600,
                              lambda series: guarded(lambda: post_follow_done(
                                  series, before, diagnostics)),
                              'post-follow')

            settle_clock(lambda: guarded(go))

        def post_follow_done(series, before, diagnostics):
            events.append({'name': 'post-follow-window-trace', 'scale': scale,
                           'samples': len(series), 'trace': trace(series),
                           'click_diagnostics': diagnostics})
            assert not movement.moving, ('the post-follow command did not settle',
                                         movement_state())
            assert movement.destination == tuple(FOLLOW_TARGET), movement_state()
            assert movement.route_error is None, movement_state()
            # The actor really moved to the target cell from the moved camera.
            assert movement.current_cell == tuple(FOLLOW_TARGET), movement_state()
            assert movement.controlled.float_world != before['float_world'], (
                'the post-follow command did not move the actor', before)
            pixel_link = verify_display_pixels(series, 'post-follow')
            assert len({s['forced_refresh'] for s in series}) == 1, \
                'the post-follow sampling window must not force a refresh'
            events.append({'name': 'post-follow-command', 'scale': scale,
                           'fresh': True,
                           'criterion': ('a command issued from the moved '
                                         'camera reaches the intended cell and '
                                         'animates on the scheduled display'),
                           'destination': list(FOLLOW_TARGET),
                           'arrival_float': list(movement.controlled.float_world),
                           'arrival_world': list(movement.controlled.world_position),
                           'arrival_float_basis': ('PORT_ONLY calculated from '
                                                   'this post-follow command; '
                                                   'the native oracle covers '
                                                   'the preceding SE arrival.'),
                           'arrival_cell': list(movement.current_cell),
                           'display_pixel_link': pixel_link,
                           'movement': movement_state(),
                           'presentation': presentation_state()})
            snapshot('06-post-follow-arrival')
            root.after(120, lambda: guarded(finish))

        def idle_window():
            """Stationary idle: distinct idle frames WITHOUT a forced refresh.

            The RE-C028 r1 review asked for scheduled DISPLAYED movement AND
            idle. The movement half is proven above; this proves the idle half
            with the retained Iteration1012 criterion: at an identical position
            the entity shows >=2 distinct idle frames, the SCHEDULED display
            changes on its own (a broken automatic repaint trigger cannot pass),
            and no refresh is forced inside the window.
            """
            before_refresh = counters['forced_refresh']
            pose = list(movement.controlled.world_position)

            def done(series):
                events.append({'name': 'idle-window-trace', 'scale': scale,
                               'samples': len(series),
                               'anims': sorted({s['selected']['anim']
                                                for s in series}),
                               'world_positions': sorted({tuple(s['world'])
                                                          for s in series}),
                               'fed_frames': len({s['display_pixels']['sprite_rgba']
                                                  for s in series}),
                               'display_crops': len({s['display_pixels']['crop_rgb']
                                                     for s in series})})
                assert counters['forced_refresh'] == before_refresh, \
                    'the automatic-repaint window must not force a refresh'
                positions = {tuple(s['world']) for s in series}
                anims = {s['selected']['anim'] for s in series}
                fed = {s['display_pixels']['sprite_rgba'] for s in series}
                display = {s['display_pixels']['crop_rgb'] for s in series}
                assert len(positions) == 1, ('idle must hold its position',
                                             positions)
                assert list(positions)[0] == tuple(pose), (positions, pose)
                assert anims == {'tb_stay'}, anims
                assert len(fed) >= 2, ('idle must advance >=2 fed frames', len(fed))
                assert len(display) >= 2, \
                    'the SCHEDULED display must change without a forced refresh'
                pixel_link = verify_display_pixels(series, 'idle')
                assert len({s['forced_refresh'] for s in series}) == 1, \
                    'the idle sampling window must not force a refresh'
                events.append({'name': 'idle-distinct-frames-auto-repaint',
                               'scale': scale, 'fresh': True,
                               'criterion': ('distinct stationary idle frames '
                                             'shown by the scheduled display '
                                             'with no forced refresh'),
                               'samples': len(series),
                               'world_positions': [list(p) for p in positions],
                               'distinct_fed_frames': len(fed),
                               'distinct_scheduled_display_frames': len(display),
                               'display_pixel_link': pixel_link,
                               'forced_refresh_calls_in_window': 0,
                               'automatic_repaint_observed': True})
                snapshot('07-idle-distinct-frames')
                root.after(120, lambda: guarded(rejection_phase))

            # The retained Iteration1012 idle window took 130 samples at 30ms and
            # observed 12 distinct idle frames, so 60 samples at 30ms is a
            # comparable window that still shows several distinct frames.
            sample_series(30, 60,
                          lambda series: guarded(lambda: done(series)),
                          'idle', fixed=True)

        def manual_pan_phase():
            """(5) Manual pan disables follow and moves no entity."""
            pose = movement.controlled.float_world
            camera_before = list(movement.camera)
            live_button('Pan view down').invoke()
            root.update_idletasks()
            assert not movement.camera_follow_enabled, movement_state()
            assert movement.controlled.float_world == pose, movement_state()
            assert list(movement.camera) != camera_before, movement_state()
            events.append({'name': 'manual-pan-disables-follow', 'scale': scale,
                           'fresh': True,
                           'criterion': 'manual pan disables follow and moves no entity',
                           'camera_before': camera_before,
                           'camera_after': list(movement.camera),
                           'entity_pose_unchanged': True,
                           'movement': movement_state()})
            snapshot('09-manual-pan')
            root.after(120, lambda: guarded(modal_phase))

        def jsonable(value):
            """JSON-safe view of a mover state snapshot (tuples become lists)."""
            if isinstance(value, tuple):
                return [jsonable(item) for item in value]
            if isinstance(value, list):
                return [jsonable(item) for item in value]
            if isinstance(value, dict):
                return {key: jsonable(item) for key, item in value.items()}
            return value

        def active_state():
            """Every private state field a rejected command must not disturb.

            The review required the active-rejection check to cover the whole
            mover state, not a selected subset: a rejected command that reset
            only an unchecked field (a route entry, an index, a retry flag, the
            turn state) would still have looked identical to the old check.
            """
            return {
                'destination': movement.destination,
                'float_world': movement.controlled.float_world,
                'velocity': movement.velocity,
                'tick_clock': movement.tick_clock,
                'heading': movement.heading,
                'moving': movement.moving,
                'turning': movement.turning,
                'route': movement.route,
                'route_index': movement.route_index,
                'route_retry': movement.route_retry,
                'intermediate_target': movement.intermediate_target,
                '_turn_target': movement._turn_target,
                '_turn_sign': movement._turn_sign,
                'current_cell': movement.current_cell,
                'next_cell': movement.next_cell,
                '_cell_pending': movement._cell_pending,
                'tick_ms': movement.tick_ms,
                'camera': movement.camera,
                'camera_follow_enabled': movement.camera_follow_enabled,
                'world_position': movement.controlled.world_position,
            }

        def command_state():
            """The COMMAND-RELEVANT mover state, for the modal exclusion.

            Unlike `active_state`, this omits the time-derived clock fields:
            opening a modal refreshes the view, which lets the viewer's own
            idle tick advance the processed clock, so the clock is not a
            command-relevant disturbance. Everything a command could change is
            here.
            """
            return {
                'destination': movement.destination,
                'route': movement.route,
                'route_index': movement.route_index,
                'route_retry': movement.route_retry,
                'intermediate_target': movement.intermediate_target,
                '_turn_target': movement._turn_target,
                '_turn_sign': movement._turn_sign,
                'float_world': movement.controlled.float_world,
                'velocity': movement.velocity,
                'current_cell': movement.current_cell,
                'next_cell': movement.next_cell,
                '_cell_pending': movement._cell_pending,
                'heading': movement.heading,
                'moving': movement.moving,
                'turning': movement.turning,
                'world_position': movement.controlled.world_position,
            }

        def rejection_phase():
            """(5) A rejection during active movement preserves the live state."""
            self_state = {}
            diagnostics = []

            def go():
                # Start a supported move to a DIFFERENT cell, so the mover is
                # genuinely active (a command to the current cell is a no-op
                # under 1401FF50), then click an unsupported target while it
                # walks.
                diagnostics.append(click_cell(REJECTION_MOVE_CELL))

                def during(result):
                    assert not result.get('timed_out'), result
                    before = active_state()
                    assert before['moving'], ('the mover was not active during '
                                              'the rejection', before)
                    # A HUD-band click issues no command at all.
                    hud = click_at(10, 640, expect_in_band=True)
                    hud_state = active_state()
                    # A target outside the captured terrain patch is rejected.
                    px, py = screen_point([40, 40])
                    bad = click_at(px, py)
                    after = active_state()
                    self_state.update({'before': before, 'after': after,
                                       'hud': hud, 'hud_state': hud_state,
                                       'bad': bad})
                    sample_series(10, 1200,
                                  lambda series: guarded(lambda: rejection_done(
                                      series, self_state, diagnostics)),
                                  'rejection')

                wait_until(lambda: movement.moving and not movement.turning,
                           lambda result: guarded(lambda: during(result)),
                           4000, 16)

            settle_clock(lambda: guarded(go))

        def rejection_done(series, state, diagnostics):
            events.append({'name': 'rejection-window-trace', 'scale': scale,
                           'samples': len(series), 'trace': trace(series),
                           'click_diagnostics': diagnostics})
            before, after = state['before'], state['after']
            assert before['destination'] is not None, state
            # The rejected command changed NOTHING about the active movement:
            # every mover state field, not a selected subset.
            assert before == after, (
                'a rejected command disturbed the active movement',
                {key: (before[key], after[key])
                 for key in before if before[key] != after[key]})
            assert before['moving'], ('the rejection did not happen during an '
                                      'active movement', before)
            # The HUD-band click must not have issued a command either.
            assert state['hud_state'] == before, (
                'a HUD-band click disturbed the active movement',
                {key: (before[key], state['hud_state'][key])
                 for key in before if before[key] != state['hud_state'][key]})
            assert state['hud']['destination_after'] == list(before['destination']), state
            assert state['bad']['destination_after'] == list(before['destination']), state
            assert not movement.moving, ('the active move did not settle',
                                         movement_state())
            events.append({'name': 'rejection-during-active-movement', 'scale': scale,
                           'fresh': True,
                           'criterion': ('a rejected target leaves EVERY mover '
                                         'state field intact'),
                           'fields_compared': sorted(before),
                           'before': jsonable(before),
                           'after': jsonable(after),
                           'hud_click': state['hud'],
                           'hud_state': jsonable(state['hud_state']),
                           'unsupported_click': state['bad'],
                           'movement': movement_state()})
            snapshot('08-rejection')
            root.after(120, lambda: guarded(manual_pan_phase))

        def modal_phase():
            """(7) A modal window must exclude ground input.

            The RE-C028 r1 review found that Iteration1013 never exercised a
            modal exclusion. While the modal is open the ground binding must
            issue no command at all, and the mover state must be untouched.
            Only COMMAND-RELEVANT fields are compared: opening the modal
            refreshes the view, which lets the viewer's own idle tick advance
            the processed clock, so the time-derived clock fields are excluded
            rather than silently reported as a disturbance.
            """
            inventory = None
            for button in buttons:
                try:
                    if button.winfo_exists() and 'inventory' in str(
                            button.cget('text')).lower():
                        inventory = button
                        break
                except tkinter.TclError:
                    pass
            assert inventory is not None, 'no inventory button to open a modal'
            before = command_state()
            error_before = movement.route_error
            inventory.invoke()
            root.update_idletasks()
            # While the modal is open, a ground click must issue no command.
            px, py = screen_point(FOLLOW_TARGET)
            modal_click = click_at(px, py)
            after = command_state()
            assert before == after, (
                'a ground click during a modal disturbed the mover state',
                {key: (before[key], after[key])
                 for key in before if before[key] != after[key]})
            assert movement.route_error == error_before, (
                'a modal-excluded click changed the route error status',
                error_before, movement.route_error)
            assert modal_click['destination_after'] == list(before['destination']), \
                modal_click
            events.append({'name': 'modal-excludes-ground-input', 'scale': scale,
                           'fresh': True,
                           'criterion': ('a ground click while a modal is open '
                                         'issues no command and changes no '
                                         'command-relevant mover state'),
                           'fields_compared': sorted(before),
                           'route_error_before': error_before,
                           'route_error_after': movement.route_error,
                           'click': modal_click,
                           'movement': movement_state()})
            snapshot('10-modal')
            live_button('Hide inventory preview (PORT_ONLY)').invoke()
            root.update_idletasks()
            root.after(120, lambda: guarded(finish))

        def finish():
            # Final state after the restored southeast route and current-camera command.
            assert movement.route_error is None, movement_state()
            assert movement.destination == tuple(FOLLOW_TARGET), movement_state()
            assert movement.current_cell == tuple(FOLLOW_TARGET), movement_state()
            assert not movement.moving, movement_state()
            assert not [entry for entry in counters['tracebacks']
                        if entry['phase'] == 'acceptance'], counters['tracebacks']
            events.append({'name': 'final', 'scale': scale,
                           'movement': movement_state(),
                           'presentation': presentation_state(),
                           'tick_calls': counters['tick_calls'],
                           'captured_callback_tracebacks': counters['tracebacks'],
                           'callback_error_capture': 'root.report_callback_exception'})
            snapshot('07-final')
            # Normal Quit must cancel the viewer's owned callbacks before Tk is destroyed.
            counters['phase'] = 'teardown'
            live_button('Quit viewer').invoke()

        root.after(250, lambda: guarded(c046_active_replacement_start))
        root.after(120000, lambda: guarded(lambda: (_ for _ in ()).throw(
            TimeoutError('bounded iteration1152 viewer run timed out'))))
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

    source_identity_after = source_identity(input_root)
    harness_sha256_after = sha256_file(Path(__file__))
    if source_identity_after != source_identity_before:
        errors.append('configured code or input hashes changed during viewer run')
    if harness_sha256_after != harness_sha256_before:
        errors.append('viewer harness bytes changed during viewer run')
    input_occupancy_sha256 = sha256_file(input_root / 'slot1-rl5-terrain-detours.json')
    result = {'iteration': 'Iteration1152', 'cycle_id': 'RE-C046',
              'run_kind': 'active-refusal-visible-status-and-controls',
              'scale': scale, 'snapshot_id': SNAPSHOT_ID,
              'input': 'Tk Label.event_generate through the actual RL_5 ground bind',
              'native_game_launched': False,
              'production_code_changed': False,
              'native_route_observation': 'evidence/scenarios/slot1-rl5-repeated-movement.json#mid-retarget',
              'input_root': str(input_root),
              'source_identity_before': source_identity_before,
              'source_identity_after': source_identity_after,
              'source_identity_unchanged': source_identity_after == source_identity_before,
              'harness_sha256_before': harness_sha256_before,
              'harness_sha256_after': harness_sha256_after,
              'harness_unchanged': harness_sha256_before == harness_sha256_after,
              'input_occupancy_sha256': input_occupancy_sha256,
              'events': events, 'errors': errors,
              'clean_exit': not errors and not counters['tracebacks'],
              'captured_callback_tracebacks': counters['tracebacks'],
              'callback_error_capture': 'root.report_callback_exception',
              'callback_hook_self_check': counters['hook_self_check']}
    (out / 'viewer-result.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'scale': scale, 'clean_exit': result['clean_exit'],
                      'errors': len(errors),
                      'events': [event['name'] for event in events]}, indent=2))
    return 0 if result['clean_exit'] else 1


if __name__ == '__main__':
    sys.exit(main())
