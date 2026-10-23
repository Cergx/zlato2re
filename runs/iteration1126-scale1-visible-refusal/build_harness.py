from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import immutable_input_roots, resolve_host_path  # noqa: E402

PROJECT = resolve_host_path('project_root', must_exist=True).resolve()
HERE = Path(__file__).resolve().parent
BASE = PROJECT / 'runs' / 'iteration1125-required-snapshot-matrix'
PATCHES = []


def assert_local(path):
    path = Path(path).resolve()
    if not path.is_relative_to(PROJECT):
        raise RuntimeError('generated artifact escaped project_root: ' + str(path))
    for name, protected in immutable_input_roots().items():
        protected = protected.resolve()
        if path == protected or protected in path.parents:
            raise RuntimeError('generated artifact overlaps immutable root: ' + name)
    return path


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sub(source, file, anchor, old, new, count=1):
    actual = source.count(old)
    if actual != count:
        raise AssertionError('%s %s: expected %d anchor(s), found %d: %r'
                             % (file, anchor, count, actual, old[:100]))
    PATCHES.append({'file': file, 'anchor': anchor, 'count': count,
                    'old_sha256': hashlib.sha256(old.encode()).hexdigest(),
                    'new_sha256': hashlib.sha256(new.encode()).hexdigest()})
    return source.replace(old, new, count)


def main():
    if ROOT.resolve() != PROJECT:
        raise RuntimeError('script root differs from configured project_root')
    assert_local(HERE)
    viewer_path = assert_local(BASE / 'viewer_verify.py')
    matrix_path = assert_local(BASE / 'run_matrix.py')
    refusal_path = assert_local(BASE / 'snapshot_refusal.py')
    base_hashes = {path.name: sha256_file(path)
                   for path in (viewer_path, matrix_path, refusal_path)}

    viewer = viewer_path.read_text(encoding='utf-8')
    viewer = sub(viewer, 'viewer_verify.py', 'run paths',
                 'iteration1125-required-snapshot-matrix',
                 'iteration1126-scale1-visible-refusal', count=2)
    viewer = sub(viewer, 'viewer_verify.py', 'non-overwriting viewer attempt06',
                 "'attempt01'", "'attempt06'")
    viewer = sub(viewer, 'viewer_verify.py', 'iteration identity',
                 'Iteration1125', 'Iteration1126', count=3)
    viewer = sub(viewer, 'viewer_verify.py', 'timeout diagnostic',
                 'iteration1124 viewer run timed out',
                 'iteration1126 viewer run timed out')
    viewer = sub(viewer, 'viewer_verify.py', 'realized scene dimensions',
                 r"""        expect_w = 1024 // scale
        assert movement is not None and image_label.winfo_width() == expect_w, \
            (image_label.winfo_size(), expect_w)
""",
                 r"""        expect_w = 1024 // scale
        expect_h = 768 // scale
        assert movement is not None and (image_label.winfo_width(), image_label.winfo_height()) == (expect_w, expect_h), \
            ((image_label.winfo_width(), image_label.winfo_height()), (expect_w, expect_h))
""")
    viewer = sub(viewer, 'viewer_verify.py', 'full desktop capture',
                 r"""        def snapshot(name):
            root.update_idletasks()
            bounds = (root.winfo_rootx(), root.winfo_rooty(),
                      root.winfo_rootx() + root.winfo_width(),
                      root.winfo_rooty() + root.winfo_height())
            image = ImageGrab.grab(bbox=bounds)
            path = out / (name + '.png')
            image.save(path)
            event = {'name': name, 'scale': scale,
                     'screenshot': path.relative_to(ROOT).as_posix(),
                     'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                     'dimensions': list(image.size),
                     'movement': movement_state(),
                     'presentation': presentation_state()}
            events.append(event)
            return event
""",
                 r"""        def widget_bounds(widget):
            x, y = widget.winfo_rootx(), widget.winfo_rooty()
            return [x, y, x + widget.winfo_width(), y + widget.winfo_height()]

        def desktop_bounds():
            return [0, 0, root.winfo_screenwidth(), root.winfo_screenheight()]

        def current_status_widget():
            for label in labels:
                try:
                    if label.winfo_exists() and SE_ABLATION_ERROR in str(label.cget('text')):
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
""")
    viewer = sub(viewer, 'viewer_verify.py', 'capture status widget identity',
                 '                visible_status = []\n',
                 '                visible_status = []\n                visible_status_widgets = []\n')
    viewer = sub(viewer, 'viewer_verify.py', 'retain actual status widget',
                 '                                visible_status.append(text)\n',
                 '                                visible_status.append(text)\n'
                 '                                visible_status_widgets.append(label)\n')
    viewer = sub(viewer, 'viewer_verify.py', 'capture refusal scene',
                 "                snapshot('02-se-ablation-rejected')\n",
                 r"""                scene_capture = snapshot('02-se-ablation-scene')
                status_widget = next((label for label in visible_status_widgets
                                      if label.winfo_exists()
                                      and SE_ABLATION_ERROR in str(label.cget('text'))), None)
                assert status_widget is not None, visible_status
""")
    viewer = sub(viewer, 'viewer_verify.py', 'asynchronous visible-control capture',
                 '            settle_clock(lambda: guarded(retry_same_command))\n',
                 r"""            def bounds_inside(bounds, desktop):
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
""")

    refusal = refusal_path.read_text(encoding='utf-8')
    refusal = sub(refusal, 'snapshot_refusal.py', 'harness paths',
                  'iteration1125-required-snapshot-matrix',
                  'iteration1126-scale1-visible-refusal', count=4)
    refusal = sub(refusal, 'snapshot_refusal.py', 'iteration identity',
                  'Iteration1125', 'Iteration1126')

    matrix = matrix_path.read_text(encoding='utf-8')
    matrix = sub(matrix, 'run_matrix.py', 'run directory',
                 'iteration1125-required-snapshot-matrix',
                 'iteration1126-scale1-visible-refusal')
    matrix = sub(matrix, 'run_matrix.py', 'iteration identity',
                 'Iteration1125', 'Iteration1126', count=3)
    matrix = sub(matrix, 'run_matrix.py', 'non-overwriting attempt06',
                 "'attempt01'", "'attempt06'", count=2)
    matrix = sub(matrix, 'run_matrix.py', 'Pillow verification import',
                 'from pathlib import Path\n',
                 'from pathlib import Path\n\nfrom PIL import Image\n')
    matrix = sub(matrix, 'run_matrix.py', 'visible refusal event required',
                 "    required = {'se-route-ablation-refusal', 'se-route-gate-restored',\n",
                 "    required = {'se-refusal-visible-surface-pair',\n                'se-route-ablation-refusal', 'se-route-gate-restored',\n")
    matrix = sub(matrix, 'run_matrix.py', 'independent desktop and image checks',
                 r"""    return {'scale': scale, 'viewer_result': str(path.relative_to(ROOT)),
            'required_events': sorted(required), 'arrival': arrival, 'post_follow': post,
            'source_identity_count': len(result['source_identity_before']),
            'source_identity': result['source_identity_before'],
            'harness_sha256_before': result['harness_sha256_before']}
""",
                 r"""    surface = events['se-refusal-visible-surface-pair']
    desktop = surface.get('desktop_bounds')
    expected_scene_size = [1024 // scale, 768 // scale]
    def inside(rect, outer):
        return (isinstance(rect, list) and len(rect) == 4
                and rect[0] >= outer[0] and rect[1] >= outer[1]
                and rect[2] <= outer[2] and rect[3] <= outer[3])
    if (not isinstance(desktop, list) or len(desktop) != 4
            or desktop[:2] != [0, 0]
            or surface.get('scene_size') != expected_scene_size
            or surface.get('capture_scope') != 'primary-display-full-desktop'
            or surface.get('status_fully_visible') is not True
            or surface.get('top_control_fully_visible_initial') is not True
            or surface.get('mover_state_unchanged') is not True
            or surface.get('scene_size_unchanged') is not True
            or not inside(surface.get('scene_bounds_initial'), desktop)
            or not inside(surface.get('top_control_bounds_initial'), desktop)
            or not inside(surface.get('status_bounds'), desktop)
            or surface['status_bounds'][3] > desktop[3] - 80
            or surface.get('status_text') is None
            or 'southeast direction connection ablated' not in surface['status_text']
            or surface.get('scene_capture_dimensions') != [desktop[2], desktop[3]]
            or surface.get('status_capture_dimensions') != [desktop[2], desktop[3]]):
        raise AssertionError('visible refusal surface/desktop bounds were not verified: %r' % surface)
    if (surface.get('quit_fully_visible')
            and not inside(surface.get('quit_button_bounds'), desktop)):
        raise AssertionError('reported visible Quit control is outside the desktop: %r' % surface)
    if scale == 1 and surface.get('window_repositioned'):
        if (surface['control_root_bounds'][0] < 0
                or surface['control_root_bounds'][2] > desktop[2]
                or surface['control_root_bounds'][3] > desktop[3] - 80):
            raise AssertionError('repositioned scale1 controls overlap the desktop edge/taskbar')
    snapshot_events = {event.get('screenshot'): event
                       for event in result.get('events', [])
                       if isinstance(event, dict) and event.get('screenshot')}
    checked_images = []
    for key in ('scene_capture', 'status_capture'):
        relative = surface[key]
        event = snapshot_events.get(relative)
        image_path = ROOT / relative
        if event is None or not image_path.is_file():
            raise AssertionError('visible-surface screenshot is missing: %s' % relative)
        if not image_path.resolve().is_relative_to(ROOT.resolve()):
            raise AssertionError('visible-surface screenshot escaped project_root')
        with Image.open(image_path) as image:
            if list(image.size) != [desktop[2], desktop[3]]:
                raise AssertionError(('screenshot is not the full desktop', relative, image.size, desktop))
        digest = sha256_file(image_path)
        if digest != event.get('sha256'):
            raise AssertionError(('screenshot digest mismatch', relative, digest, event.get('sha256')))
        checked_images.append({'path': relative, 'sha256': digest,
                               'dimensions': [desktop[2], desktop[3]]})
    return {'scale': scale, 'viewer_result': str(path.relative_to(ROOT)),
            'required_events': sorted(required), 'arrival': arrival, 'post_follow': post,
            'visible_refusal_surface': surface,
            'checked_desktop_images': checked_images,
            'source_identity_count': len(result['source_identity_before']),
            'source_identity': result['source_identity_before'],
            'harness_sha256_before': result['harness_sha256_before']}
""")

    outputs = {
        'viewer_verify.py': viewer,
        'snapshot_refusal.py': refusal,
        'run_matrix.py': matrix,
    }
    for name, text in outputs.items():
        target = assert_local(HERE / name)
        target.write_text(text, encoding='utf-8')
    record = {
        'iteration': 'Iteration1126', 'cycle_id': 'RE-C043',
        'base_run': 'runs/iteration1125-required-snapshot-matrix',
        'base_sha256': base_hashes,
        'generated_sha256': {name: sha256_file(HERE / name) for name in outputs},
        'patches': PATCHES,
        'intent': 'Capture the actual full desktop and expose existing scale1 refusal controls without resizing the scene.',
    }
    record_path = assert_local(HERE / 'harness-build-attempt06.json')
    record_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'generated': record['generated_sha256'],
                      'patch_count': len(PATCHES)}, indent=2))


if __name__ == '__main__':
    main()
