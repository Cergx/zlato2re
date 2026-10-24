"""Real Tk acceptance for the fitted L1_3 Journal hover at scales 1 and 2."""
import ctypes
import copy
import hashlib
import json
import os
import struct
import sys
import traceback
import zlib
from pathlib import Path
from dataclasses import asdict, is_dataclass

from PIL import Image, ImageChops, ImageGrab

RUN = Path(__file__).resolve().parent / 'attempt5'
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / 'replay') not in sys.path:
    sys.path.insert(0, str(ROOT / 'replay'))

from automation.host_paths import immutable_input_roots, resolve_host_path
from pak_reader import Pak
import input_play
import ui_panel

PROJECT = resolve_host_path('project_root', must_exist=True).resolve()
DATA = resolve_host_path('pak_data_dir', must_exist=True).resolve()
SOURCE_PAK = DATA / 'sdb.pak'
RECT = (869, 637, 66, 23)
BASE_SIZE = (1024, 768)
MEMBER = 'sdb\\hints.sdb'
SDB_KEY = 0x0d
USER32 = ctypes.windll.user32


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def ensure_project_path(path):
    resolved = Path(path).resolve()
    if not resolved.is_relative_to(PROJECT):
        raise ValueError('acceptance output escaped project_root: %s' % resolved)
    for name, root in immutable_input_roots().items():
        if resolved.is_relative_to(root.resolve()):
            raise ValueError('acceptance output overlaps immutable %s: %s'
                             % (name, resolved))
    return resolved


def strip_sdb_key(payload, key):
    cursor = 4 if payload[:4] == b'SDB ' else 0
    output = bytearray(payload[:cursor])
    removed = 0
    while cursor < len(payload):
        if cursor + 8 > len(payload):
            raise ValueError('truncated source SDB header')
        record_key, length = struct.unpack_from('<II', payload, cursor)
        end = cursor + 8 + length
        if end > len(payload):
            raise ValueError('truncated source SDB record')
        if record_key == key:
            removed += 1
        else:
            output.extend(payload[cursor:end])
        cursor = end
    if removed != 1:
        raise ValueError('expected one native hint key, removed %d' % removed)
    return bytes(output)


def rebuild_pak_with_member(source_path, output_path, member, replacement):
    source = Pak(source_path)
    if member not in source.by_name:
        raise KeyError(member)
    rows = []
    for entry in source.entries:
        payload = replacement if entry.name == member else source.read(entry.name)
        name_bytes = entry.name.encode('cp1251')
        compressed = zlib.compress(payload, 9)
        encoded = struct.pack('<II', 1, len(compressed)) + compressed
        rows.append((entry.name, name_bytes, payload, encoded))
    index_size = sum(4 + len(name_bytes) + 8
                     for _, name_bytes, _, _ in rows)
    offset = 12 + index_size
    index = bytearray()
    data = bytearray()
    for _name, name_bytes, payload, encoded in rows:
        index.extend(struct.pack('<I', len(name_bytes)))
        index.extend(name_bytes)
        index.extend(struct.pack('<II', len(payload), offset))
        data.extend(encoded)
        offset += len(encoded)
    rebuilt = (b'PAK ' + struct.pack('<II', source.header_word, len(rows))
               + bytes(index) + bytes(data))
    ensure_project_path(output_path).write_bytes(rebuilt)
    check = Pak(output_path)
    if len(check) != len(source) or check.read(member) != replacement:
        raise ValueError('rebuilt local source PAK failed positive checks')
    for entry in source.entries:
        expected = replacement if entry.name == member else source.read(entry.name)
        if check.read(entry.name) != expected:
            raise ValueError('rebuilt local source changed %s' % entry.name)
    return rebuilt


def widgets(root):
    pending = [root]
    while pending:
        parent = pending.pop()
        try:
            children = parent.winfo_children()
        except Exception:
            continue
        pending.extend(children)
        yield from children


def find_image_label(root):
    for widget in widgets(root):
        try:
            image_name = widget.cget('image')
            if image_name:
                width = int(root.tk.call('image', 'width', image_name))
                height = int(root.tk.call('image', 'height', image_name))
                if width > 0 and height > 0:
                    return widget, (width, height)
        except Exception:
            pass
    raise AssertionError('no visible PhotoImage label found')


def find_button(root, text, exact=True):
    matches = []
    for widget in widgets(root):
        try:
            if widget.winfo_class() != 'Button':
                continue
            actual = widget.cget('text')
            match = actual == text if exact else text in actual
            if match and widget.cget('state') != 'disabled':
                matches.append(widget)
        except Exception:
            pass
    visible = [widget for widget in matches if widget.winfo_viewable()]
    if not visible:
        raise AssertionError('visible button not found: %r' % text)
    return visible[0]


def find_journal_body(root):
    for widget in widgets(root):
        try:
            if widget.winfo_class() == 'Text':
                return widget
        except Exception:
            pass
    return None


def find_viewport_status(root):
    for widget in widgets(root):
        try:
            if (widget.winfo_class() == 'Label'
                    and 'viewport:' in widget.cget('text')
                    and 'offset=(' in widget.cget('text')):
                return widget.cget('text')
        except Exception:
            pass
    raise AssertionError('viewport status label not found')


def pointer(x, y):
    if not USER32.SetCursorPos(int(x), int(y)):
        raise OSError('SetCursorPos failed at (%s,%s)' % (x, y))


def capture(path):
    path = ensure_project_path(path)
    image = ImageGrab.grab().convert('RGB')
    image.save(path)
    return image


def bubble_expectation(display_size, text):
    blank = Image.new('RGB', display_size, (17, 23, 31))
    input_play._draw_journal_hint(blank, text, RECT, BASE_SIZE)
    difference = ImageChops.difference(
        blank, Image.new('RGB', display_size, (17, 23, 31)))
    bounds = difference.getbbox()
    if bounds is None:
        raise AssertionError('source text produced no visible tooltip pixels')
    return blank, bounds


def compare_bubble(screenshot, label_origin, expected_image, bounds):
    x0, y0, x1, y1 = bounds
    actual = screenshot.crop((label_origin[0] + x0, label_origin[1] + y0,
                              label_origin[0] + x1, label_origin[1] + y1))
    expected = expected_image.crop(bounds)
    if actual.size != expected.size:
        raise AssertionError('tooltip crop has unexpected size')
    exact = sum(a == b for a, b in zip(
        actual.get_flattened_data(), expected.get_flattened_data()))
    ratio = exact / max(1, actual.width * actual.height)
    if ratio < 0.85:
        raise AssertionError('visible tooltip pixel match too low: %.3f' % ratio)
    return {'pixel_match': ratio, 'bbox_in_image': list(bounds)}


def compare_no_bubble(screenshot, baseline, label_origin, bounds,
                      baseline_origin=None):
    x0, y0, x1, y1 = bounds
    baseline_origin = baseline_origin or label_origin
    actual_box = (label_origin[0] + x0, label_origin[1] + y0,
                  label_origin[0] + x1, label_origin[1] + y1)
    baseline_box = (baseline_origin[0] + x0, baseline_origin[1] + y0,
                    baseline_origin[0] + x1, baseline_origin[1] + y1)
    actual = screenshot.crop(actual_box)
    expected = baseline.crop(baseline_box)
    changed = sum(a != b for a, b in zip(
        actual.get_flattened_data(), expected.get_flattened_data()))
    ratio = changed / max(1, actual.width * actual.height)
    if ratio > 0.01:
        raise AssertionError('tooltip remained or background shifted: %.3f' % ratio)
    return {'changed_pixel_ratio': ratio, 'bbox_on_screen': list(actual_box)}


STATE_SNAPSHOT_PHASES = frozenset((
    'off_target_leave_clears',
    'adjacent_pixel_rejected', 'reentry_reloads_source',
    'outside_image_rejected', 'widget_exit_clears',
    'post_pan_hover_visible', 'leave_before_publication_ablation',
    'publication_source_valid', 'publication_connection_disabled',
    'publication_ablation_no_hint',
    'publication_connection_restored',
    'publication_connection_rehover_visible',
    'leave_before_source_ablation', 'real_loader_missing_key_refused',
    'same_path_source_restored', 'restored_source_rehover_visible',
    'restored_widget_exit_clears', 'dialogue_context_suppresses_hint',
))


def _dataclass_snapshot(value, label):
    if not is_dataclass(value) or isinstance(value, type):
        raise AssertionError('%s is not an observed dataclass instance' % label)
    return asdict(value)


def supported_session_snapshot(state, player, presentation):
    if not isinstance(state, dict) or player is None or presentation is None:
        raise AssertionError('live session/player/presentation was not captured')
    owner = state.get('current_person_owner')
    quests = state.get('current_quests')
    diary = state.get('current_diary')
    if owner is None or quests is None or diary is None:
        raise AssertionError('supported owner/quest/diary state is unavailable')
    if owner.current_owner is None:
        raise AssertionError('current owner inventory is unavailable')
    delivery = state.get('dialogue_delivery')
    return {
        'script_state': copy.deepcopy(state.get('script_state')),
        'quests': _dataclass_snapshot(quests, 'quest registrations'),
        'quest_pending_count': quests.notification_count,
        'diary': _dataclass_snapshot(diary, 'diary registrations'),
        'dialogue': {
            'page': copy.deepcopy(state.get('dialogue_page')),
            'page_kind': state.get('dialogue_page_kind'),
            'index': state.get('dialogue_index'),
            'admission': state.get('dialogue_admission'),
            'delivery': (asdict(delivery) if is_dataclass(delivery)
                         and not isinstance(delivery, type) else None),
            'presentation_closed': bool(presentation.closed),
            'presentation_cached_id': presentation.cached_id,
            'presentation_mirror_id': presentation.mirror_id,
            'presentation_content': copy.deepcopy(presentation.content),
            'presentation_unsupported': presentation.unsupported,
        },
        'owner_items': {
            'binding': _dataclass_snapshot(owner, 'current person owner'),
            'money': owner.current_owner.money,
            'item_count': len(owner.current_owner.items),
        },
        'movement_player': {
            'scene': player.scene.name,
            'player_class': type(player).__name__,
            'x': player.x,
            'y': player.y,
            'walking': state.get('walking'),
            'port_only_active': state.get('port_only_active'),
            'scene_changed': state.get('scene_changed'),
            'done': state.get('done'),
        },
    }

def json_default(value):
    if is_dataclass(value) and not isinstance(value, type):
        return asdict(value)
    raise TypeError('unserializable acceptance value: %s' % type(value).__name__)



def run_scale(scale):
    scale_dir = ensure_project_path(RUN / ('scale%d' % scale))
    screenshots = ensure_project_path(scale_dir / 'screenshots')
    output_dir = ensure_project_path(scale_dir / 'viewer-output')
    local_dir = ensure_project_path(scale_dir / 'local')
    manifest_path = ensure_project_path(scale_dir / 'acceptance.json')
    for path in (screenshots, output_dir, local_dir):
        path.mkdir(parents=True, exist_ok=True)
    if manifest_path.exists():
        raise FileExistsError(manifest_path)

    original_bytes = SOURCE_PAK.read_bytes()
    original_hash = sha256(original_bytes)
    original_archive = Pak(SOURCE_PAK)
    original_hint = ui_panel.gpanel_journal_hint_text(original_archive)
    if original_hint != 'Журнал [J]':
        raise AssertionError('configured source did not resolve expected native hint')
    source_payload = original_archive.read(MEMBER)
    missing_payload = strip_sdb_key(source_payload, SDB_KEY)
    local_source = ensure_project_path(local_dir / 'sdb.pak')
    local_source.write_bytes(original_bytes)
    if sha256(local_source.read_bytes()) != original_hash:
        raise AssertionError('local same-path source copy differs from configured PAK')

    runtime_reads = []
    original_resolver = ui_panel.gpanel_journal_hint_text

    def tracked_resolver(pak):
        frame = sys._getframe(1)
        live_state = None
        live_presentation = None
        while frame is not None:
            local = frame.f_locals
            live_state = live_state or local.get('state')
            live_presentation = (live_presentation
                                 or local.get('presentation'))
            frame = frame.f_back
        if not isinstance(live_state, dict) or live_presentation is None:
            raise AssertionError('source resolution lacks live viewer state/context')
        app_state['state_ref'] = live_state
        app_state['presentation'] = live_presentation
        if app_state.get('active_phase') == 'source_hint_visible':
            if app_state.get('pre_source_hover_state') is not None:
                raise AssertionError('initial hover source resolved more than once')
            app_state['pre_source_hover_state'] = supported_session_snapshot(
                live_state, app_state.get('player'), live_presentation)
        result = original_resolver(pak)
        runtime_reads.append({
            'archive_sha256': sha256(pak.data),
            'resolved_text': result,
        })
        return result

    ui_panel.gpanel_journal_hint_text = tracked_resolver
    run = {
        'scale': scale,
        'status': 'running',
        'phases': [],
        'callback_exceptions': [],
        'runtime_source_reads': runtime_reads,
        'original_configured_sdb_sha256': original_hash,
        'hint_member_sha256': sha256(source_payload),
        'hint_key': SDB_KEY,
        'hint_text': original_hint,
        'same_path_relative': str(local_source.relative_to(PROJECT)),
        'source_transitions': [],
        'publication_connection_events': [],
        'supported_state_comparisons': [],
        'render_connection_calls': [],
        'quit_clicked': False,
        'mainloop_returned': False,
    }
    state_comparisons = run['supported_state_comparisons']
    suppressed_draw_calls = run['render_connection_calls']
    gate_calls = []
    motion_events = []
    run['journal_gate_calls'] = gate_calls
    run['image_motion_events'] = motion_events
    pointer_positions = []
    run['pointer_positions'] = pointer_positions
    class CursorPoint(ctypes.Structure):
        _fields_ = [('x', ctypes.c_long), ('y', ctypes.c_long)]
    cursor = CursorPoint()
    if not USER32.GetCursorPos(ctypes.byref(cursor)):
        raise ctypes.WinError()
    cursor_before = (cursor.x, cursor.y)
    def cursor_position():
        current = CursorPoint()
        if not USER32.GetCursorPos(ctypes.byref(current)):
            raise ctypes.WinError()
        return current.x, current.y
    ui_module_hash = sha256((ROOT / 'replay' / 'input_play.py').read_bytes())
    panel_module_hash = sha256((ROOT / 'replay' / 'ui_panel.py').read_bytes())
    run['input_play_sha256'] = ui_module_hash
    run['ui_panel_sha256'] = panel_module_hash
    root_state = {'root': None, 'failed': False, 'completed': False}
    original_tk = None
    original_play = input_play.play
    original_draw = input_play._draw_journal_hint
    original_player_init = input_play.Player.__init__
    original_mainloop = None

    def callback_exception(exc, value, tb):
        run['callback_exceptions'].append({
            'type': getattr(exc, '__name__', str(exc)),
            'message': str(value),
            'traceback': ''.join(traceback.format_exception(exc, value, tb)),
        })
        abort(value)
    def abort(error):
        if root_state['failed']:
            return
        root_state['failed'] = True
        run['status'] = 'failed'
        run['failure'] = ''.join(traceback.format_exception(
            type(error), error, error.__traceback__))
        root = root_state['root']
        if root is not None:
            try:
                root.destroy()
            except Exception:
                pass

    try:
        import tkinter
        original_tk = tkinter.Tk
        original_mainloop = original_tk.mainloop

        class ObservedTk(original_tk):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                root_state['root'] = self
                self.report_callback_exception = callback_exception

            def mainloop(self, *args, **kwargs):
                root = self
                run['mainloop_entered'] = True
                root.after(900, lambda: start_acceptance(root))
                root.after(60000, lambda: abort(
                    TimeoutError('real-Tk acceptance watchdog expired')))
                result = original_mainloop(self, *args, **kwargs)
                run['mainloop_returned'] = True
                return result

        tkinter.Tk = ObservedTk

        def play_with_local_source(*args, **kwargs):
            kwargs['sdb_pak_path'] = os.fspath(local_source)
            return original_play(*args, **kwargs)

        input_play.play = play_with_local_source
        original_action_gate = input_play._journal_hud_action_allowed

        def tracked_action_gate(scene_name, state, presentation_closed,
                                secondary_window_open):
            allowed = original_action_gate(
                scene_name, state, presentation_closed, secondary_window_open)
            caller = sys._getframe(1)
            presentation = (caller.f_locals.get('presentation')
                            or app_state.get('presentation'))
            if presentation is None:
                raise AssertionError('live presentation object was not exposed')
            if (app_state.get('state_ref') is not None
                    and app_state['state_ref'] is not state):
                raise AssertionError('viewer replaced the supported state object')
            app_state['state_ref'] = state
            app_state['presentation'] = presentation
            gate_calls.append({
                'scene_name': scene_name,
                'presentation_closed': presentation_closed,
                'secondary_window_open': secondary_window_open,
                'state': {key: state.get(key) for key in (
                    'done', 'scene_changed', 'walking', 'inventory_visible',
                    'dialogue_page', 'dialogue_page_kind', 'dialogue_index',
                    'journal_hint_hovered')},
                'allowed': allowed,
                'journal_hint_text': state.get('journal_hint_text'),
                'cursor': list(cursor_position()),
            })
            return allowed

        input_play._journal_hud_action_allowed = tracked_action_gate
        app_state = {'players': []}
        def tracked_player_init(self, *args, **kwargs):
            original_player_init(self, *args, **kwargs)
            app_state['players'].append(self)
            app_state['player'] = self
        input_play.Player.__init__ = tracked_player_init
        def suppress_hint_draw(image, text, rect, base_size):
            suppressed_draw_calls.append({
                'text': text, 'rect': list(rect),
                'base_size': list(base_size),
                'image_size': list(image.size),
            })
        
        def schedule_phase(root, index, name, action):
            if root_state['failed']:
                return
            try:
                app_state['active_phase'] = name
                if name in STATE_SNAPSHOT_PHASES:
                    app_state['phase_snapshot'] = {
                        'phase': name,
                        'state': supported_session_snapshot(
                            app_state.get('state_ref'),
                            app_state.get('player'),
                            app_state.get('presentation')),
                    }
                action(lambda result=None: phase_done(
                    root, index, name, result))
            except Exception as exc:
                abort(exc)

        def phase_done(root, index, name, result):
            if root_state['failed']:
                return
            if name == 'source_hint_visible':
                before = app_state.pop('pre_source_hover_state', None)
                if before is None:
                    raise AssertionError('initial hover lacks its pre-resolution state sample')
                after = supported_session_snapshot(
                    app_state.get('state_ref'), app_state.get('player'),
                    app_state.get('presentation'))
                unchanged = before == after
                state_comparisons.append({
                    'phase': name, 'before': before,
                    'after': after, 'unchanged': unchanged,
                })
                if not unchanged:
                    raise AssertionError('supported state changed during initial pure hover')
                if result is None:
                    result = {}
                else:
                    result = dict(result)
                result['supported_session_state_unchanged'] = True
                result['supported_state_comparison_index'] = len(state_comparisons) - 1
            if name in STATE_SNAPSHOT_PHASES:
                before = app_state.pop('phase_snapshot', None)
                if before is None or before['phase'] != name:
                    raise AssertionError('missing supported-state snapshot for %s' % name)
                after = supported_session_snapshot(
                    app_state.get('state_ref'), app_state.get('player'),
                    app_state.get('presentation'))
                unchanged = before['state'] == after
                comparison = {
                    'phase': name, 'before': before['state'],
                    'after': after, 'unchanged': unchanged,
                }
                state_comparisons.append(comparison)
                if not unchanged:
                    raise AssertionError(
                        'supported session state changed during pure hover phase %s' % name)
                if result is None:
                    result = {}
                elif not isinstance(result, dict):
                    result = {'value': result}
                else:
                    result = dict(result)
                result['supported_session_state_unchanged'] = True
                result['supported_state_comparison_index'] = len(state_comparisons) - 1
            run['phases'].append({'phase': name, 'result': result})
            if index + 1 < len(app_state['steps']):
                root.after(80, lambda: schedule_phase(
                    root, index + 1, *app_state['steps'][index + 1]))

        def after_pointer(root, screen_x, screen_y, callback, delay=400):
            pointer(screen_x, screen_y)
            def settled():
                position = cursor_position()
                widget = root.winfo_containing(screen_x, screen_y)
                pointer_positions.append({
                    'target': [screen_x, screen_y],
                    'actual': list(position),
                    'widget': str(widget) if widget is not None else None,
                    'widget_class': widget.winfo_class() if widget is not None else None,
                })
                callback()
            root.after(delay, settled)

        def click_coordinates(root, screen_x, screen_y, callback, delay=450):
            pointer(screen_x, screen_y)
            root.after(160, lambda: USER32.mouse_event(0x0002, 0, 0, 0, 0))
            def release():
                USER32.mouse_event(0x0004, 0, 0, 0, 0)
                root.after(delay, callback)
            root.after(240, release)

        def click_button(root, text, callback, exact=True, delay=500):
            button = find_button(root, text, exact=exact)
            x = button.winfo_rootx() + button.winfo_width() // 2
            y = button.winfo_rooty() + button.winfo_height() // 2
            click_coordinates(root, x, y, callback, delay=delay)


        def start_acceptance(root):
            try:
                image_label, display_size = find_image_label(root)
                expected_size = (1024, 768) if scale == 1 else (512, 384)
                image_label.bind(
                    '<Motion>',
                    lambda event: motion_events.append({
                        'kind': 'motion', 'x': event.x, 'y': event.y,
                        'journal_hint_hovered':
                            app_state.get('journal_hint_hovered'),
                    }), add='+')
                image_label.bind(
                    '<Leave>',
                    lambda _event: motion_events.append({'kind': 'leave'}),
                    add='+')
                if display_size != expected_size:
                    raise AssertionError('unexpected fitted PhotoImage size: %r'
                                         % (display_size,))
                if (image_label.winfo_width(), image_label.winfo_height()) != display_size:
                    raise AssertionError('label dimensions differ from actual PhotoImage')
                label_origin = (image_label.winfo_rootx(), image_label.winfo_rooty())
                image_center = (RECT[0] + RECT[2] // 2,
                                RECT[1] + RECT[3] // 2)
                image_point = (image_center[0] * display_size[0] // BASE_SIZE[0],
                               image_center[1] * display_size[1] // BASE_SIZE[1])
                display_left = (RECT[0] * display_size[0]
                                + BASE_SIZE[0] - 1) // BASE_SIZE[0]
                display_top = (RECT[1] * display_size[1]
                               + BASE_SIZE[1] - 1) // BASE_SIZE[1]
                display_right = ((RECT[0] + RECT[2]) * display_size[0]
                                 + BASE_SIZE[0] - 1) // BASE_SIZE[0]
                display_bottom = ((RECT[1] + RECT[3]) * display_size[1]
                                  + BASE_SIZE[1] - 1) // BASE_SIZE[1]
                adjacent_image_point = (
                    display_left - 1, display_top +
                    (display_bottom - display_top - 1) // 2)
                image_rect = (0, 0, display_size[0], display_size[1])
                target_frame_point = ui_panel.image_point_to_frame(
                    image_rect, image_point[0], image_point[1])
                adjacent_frame_point = ui_panel.image_point_to_frame(
                    image_rect, adjacent_image_point[0], adjacent_image_point[1])
                if (target_frame_point is None or adjacent_frame_point is None
                        or not ui_panel.scaled_point_in_rect(
                            RECT, *target_frame_point, display_size, BASE_SIZE)
                        or ui_panel.scaled_point_in_rect(
                            RECT, *adjacent_frame_point, display_size, BASE_SIZE)):
                    raise AssertionError('fitted target/adjacent mapping is invalid')
                if not (0 <= adjacent_image_point[0] < display_size[0]
                        and 0 <= adjacent_image_point[1] < display_size[1]):
                    raise AssertionError('adjacent point escaped the fitted image')
                expected_image, bounds = bubble_expectation(
                    display_size, original_hint)
                run.update({
                    'display_size': list(display_size),
                    'label_size': [image_label.winfo_width(), image_label.winfo_height()],
                    'label_origin': list(label_origin),
                    'journal_image_point': list(image_point),
                    'fitted_journal_rect': [display_left, display_top,
                                            display_right, display_bottom],
                    'adjacent_in_image_point': list(adjacent_image_point),
                    'target_frame_point': list(target_frame_point),
                    'target_source_coordinate': [
                        target_frame_point[0] * BASE_SIZE[0] // display_size[0],
                        target_frame_point[1] * BASE_SIZE[1] // display_size[1]],
                    'adjacent_frame_point': list(adjacent_frame_point),
                    'adjacent_source_coordinate': [
                        adjacent_frame_point[0] * BASE_SIZE[0] // display_size[0],
                        adjacent_frame_point[1] * BASE_SIZE[1] // display_size[1]],
                    'adjacent_inside_hit_rect': False,
                    'bubble_bounds': list(bounds),
                    'screen_size': [root.winfo_screenwidth(), root.winfo_screenheight()],
                })
                app_state.update({
                    'label': image_label,
                    'display_size': display_size,
                    'label_origin': label_origin,
                    'image_point': image_point,
                    'adjacent_image_point': adjacent_image_point,
                    'expected_image': expected_image,
                    'bounds': bounds,
                    'baseline': None,
                    'empty_body': 'No registered storyline quests in this session.',
                    'pan_status_before': find_viewport_status(root),
                })
                def current_origin():
                    label = app_state['label']
                    return (label.winfo_rootx(), label.winfo_rooty())
                def verify_pointer_mapping(point, in_image, in_rect, on_label):
                    mapped = ui_panel.image_point_to_frame(
                        (0, 0, display_size[0], display_size[1]),
                        point[0], point[1])
                    if (mapped is not None) != in_image:
                        raise AssertionError('pointer image mapping differs')
                    hit = (mapped is not None and ui_panel.scaled_point_in_rect(
                        RECT, mapped[0], mapped[1], display_size, BASE_SIZE))
                    if hit != in_rect:
                        raise AssertionError('pointer HUD hit-test mapping differs')
                    recorded = pointer_positions[-1]
                    label_origin = current_origin()
                    screen_point = [label_origin[0] + point[0],
                                    label_origin[1] + point[1]]
                    if recorded['target'] != screen_point or recorded['actual'] != screen_point:
                        raise AssertionError('actual pointer missed its requested image point')
                    label_match = recorded['widget'] == str(app_state['label'])
                    if label_match != on_label:
                        raise AssertionError('pointer was delivered to the wrong Tk widget')
                    event = None
                    if on_label:
                        matches = [entry for entry in motion_events
                                   if entry.get('kind') == 'motion'
                                   and entry.get('x') == point[0]
                                   and entry.get('y') == point[1]]
                        if not matches:
                            raise AssertionError('image widget did not receive the pointer motion')
                        event = matches[-1]
                    return {
                        'image_point': list(point),
                        'mapped_frame_point': list(mapped) if mapped is not None else None,
                        'source_coordinate': ([
                            mapped[0] * BASE_SIZE[0] // display_size[0],
                            mapped[1] * BASE_SIZE[1] // display_size[1]]
                            if mapped is not None else None),
                        'inside_hud_hit_rect': hit,
                        'actual_cursor': recorded['actual'],
                        'widget': recorded['widget'],
                        'widget_class': recorded['widget_class'],
                        'motion_event': event,
                    }


                def baseline(done):
                    origin = current_origin()
                    x = origin[0] + 10
                    y = origin[1] + 10
                    def settled():
                        app_state['baseline'] = capture(
                            screenshots / 'baseline-no-hint.png')
                        app_state['baseline_origin'] = current_origin()
                        return done({'image_size': list(display_size)})
                    after_pointer(root, x, y, settled)

                def visible(name):
                    def action(done):
                        origin = current_origin()
                        off_x, off_y = origin[0] + 10, origin[1] + 10
                        x = origin[0] + image_point[0]
                        y = origin[1] + image_point[1]
                        reads_before = len(runtime_reads)
                        def settled():
                            shot = capture(screenshots / (name + '.png'))
                            current = current_origin()
                            result = compare_bubble(
                                shot, current, expected_image, bounds)
                            state = app_state['state_ref']
                            if (state.get('journal_hint_hovered') is not True
                                    or state.get('journal_hint_text') != original_hint):
                                raise AssertionError('hover did not publish the source-backed hint state')
                            if (len(runtime_reads) != reads_before + 1
                                    or runtime_reads[-1]['resolved_text'] != original_hint
                                    or runtime_reads[-1]['archive_sha256'] != original_hash):
                                raise AssertionError('positive hover did not read the exact valid source once')
                            result['pointer_mapping'] = verify_pointer_mapping(
                                image_point, True, True, True)
                            result['published_hint_state'] = True
                            result['resolved_text'] = state.get('journal_hint_text')
                            result['source_reads'] = len(runtime_reads)
                            result['image_origin'] = list(current)
                            result['motion_binding'] = str(
                                app_state['label'].bind('<Motion>'))
                            return done(result)
                        after_pointer(
                            root, off_x, off_y,
                            lambda: after_pointer(
                                root, x, y, settled, delay=550),
                            delay=120)
                    return action

                def absent(name, point):
                    def action(done):
                        origin = current_origin()
                        x = origin[0] + point[0]
                        y = origin[1] + point[1]
                        def settled():
                            shot = capture(screenshots / (name + '.png'))
                            current = current_origin()
                            result = compare_no_bubble(
                                shot, app_state['baseline'], current, bounds,
                                app_state['baseline_origin'])
                            if name == 'adjacent-rejected':
                                result['pointer_mapping'] = verify_pointer_mapping(
                                    point, True, False, True)
                            elif name == 'outside-image-rejected':
                                result['pointer_mapping'] = verify_pointer_mapping(
                                    point, False, False, False)
                            state = app_state['state_ref']
                            if (state.get('journal_hint_hovered') is not False
                                    or state.get('journal_hint_text') is not None):
                                raise AssertionError('off-target point retained a hint state')
                            result['source_reads'] = len(runtime_reads)
                            return done(result)
                        after_pointer(root, x, y, settled)
                    return action

                def widget_exit(done):
                    origin = current_origin()
                    x = origin[0] + display_size[0] + 20
                    y = origin[1] + display_size[1] + 20
                    def settled():
                        shot = capture(screenshots / 'widget-exit-clear.png')
                        current = current_origin()
                        result = compare_no_bubble(
                            shot, app_state['baseline'], current, bounds,
                            app_state['baseline_origin'])
                        result['source_reads'] = len(runtime_reads)
                        return done(result)
                    after_pointer(root, x, y, settled)
                def close_journal(done):
                    def closed():
                        if find_journal_body(root) is not None:
                            raise AssertionError('Close journal did not close Toplevel')
                        shot = capture(screenshots / 'journal-closed.png')
                        current = current_origin()
                        result = compare_no_bubble(
                            shot, app_state['baseline'], current, bounds,
                            app_state['baseline_origin'])
                        return done(result)
                    click_button(root, 'Close journal', closed)

                def pan_and_journal(done):
                    before = find_viewport_status(root)
                    def after_pan():
                        after_status = find_viewport_status(root)
                        if after_status == before:
                            raise AssertionError('pan button did not change viewport')
                        current_label, current_size = find_image_label(root)
                        if current_size != display_size:
                            raise AssertionError('pan changed fitted HUD image dimensions')
                        current = (current_label.winfo_rootx(),
                                   current_label.winfo_rooty())
                        app_state['label'] = current_label
                        app_state['label_origin'] = current
                        app_state['pan_status_after'] = after_status
                        run['label_origin_after_pan'] = list(current)
                        app_state['baseline'] = capture(
                            screenshots / 'post-pan-no-hint.png')
                        app_state['baseline_origin'] = current
                        done({'status_before': before, 'status_after': after_status,
                              'image_size_unchanged': True,
                              'image_origin': list(current)})
                    click_button(root, 'Pan view right', after_pan)

                def journal_click_action(done):
                    def open_and_check():
                        body = find_journal_body(root)
                        if body is None:
                            raise AssertionError('HUD click did not open Journal')
                        body_text = body.get('1.0', 'end-1c')
                        if body_text != app_state['empty_body']:
                            raise AssertionError('Journal content changed: %r' % body_text)
                        capture(screenshots / 'journal-hud-open.png')
                        done({'body': body_text,
                              'source_reads': len(runtime_reads)})
                    current = current_origin()
                    click_coordinates(
                        root, current[0] + image_point[0],
                        current[1] + image_point[1], open_and_check)

                def after_pan_background(done):
                    current = current_origin()
                    after_pointer(root, current[0] + 10, current[1] + 10,
                                  lambda: done({'captured': True}))
                def validate_publication_source():
                    payload = local_source.read_bytes()
                    resolved = original_resolver(Pak(local_source))
                    if sha256(payload) != original_hash or resolved != original_hint:
                        raise AssertionError('publication test source is not pristine and resolvable')
                    return sha256(payload), resolved
                def publication_source_valid(done):
                    digest, resolved = validate_publication_source()
                    run['publication_connection_events'].append({
                        'event': 'valid_source_before_render_disconnect',
                        'source_sha256': digest, 'resolved_text': resolved,
                    })
                    done({'source_sha256': digest, 'resolved_text': resolved,
                          'source_valid': True})
                def disable_publication_connection(done):
                    digest, resolved = validate_publication_source()
                    if input_play._draw_journal_hint is not original_draw:
                        raise AssertionError('render connection is not at its original callable')
                    input_play._draw_journal_hint = suppress_hint_draw
                    run['publication_connection_events'].append({
                        'event': 'render_publication_disconnected',
                        'seam': 'input_play._draw_journal_hint',
                        'source_sha256': digest, 'resolved_text': resolved,
                    })
                    done({'seam': 'input_play._draw_journal_hint',
                          'source_sha256': digest, 'resolved_text': resolved,
                          'source_still_valid': True})
                def publication_ablation_hover(done):
                    reads_before = len(runtime_reads)
                    calls_before = len(suppressed_draw_calls)
                    origin = current_origin()
                    x, y = origin[0] + image_point[0], origin[1] + image_point[1]
                    def settled():
                        shot = capture(screenshots / 'render-connection-ablation-no-hint.png')
                        current = current_origin()
                        result = compare_no_bubble(
                            shot, app_state['baseline'], current, bounds,
                            app_state['baseline_origin'])
                        state = app_state['state_ref']
                        digest, resolved = validate_publication_source()
                        if (state.get('journal_hint_hovered') is not True
                                or state.get('journal_hint_text') != original_hint):
                            raise AssertionError('connection ablation blocked the source/input state instead of only rendering')
                        if (len(runtime_reads) != reads_before + 1
                                or runtime_reads[-1]['archive_sha256'] != original_hash
                                or runtime_reads[-1]['resolved_text'] != original_hint):
                            raise AssertionError('ablation hover did not resolve the pristine source through the real loader')
                        if (len(suppressed_draw_calls) <= calls_before
                                or suppressed_draw_calls[-1]['text'] != original_hint):
                            raise AssertionError('the publication render connection was not exercised')
                        if input_play._draw_journal_hint is not suppress_hint_draw:
                            raise AssertionError('publication render connection changed during ablation')
                        result.update({
                            'source_sha256': digest, 'resolved_text': resolved,
                            'real_loader_resolved_valid_source': True,
                            'hint_state_published': True,
                            'render_connection_suppressed': True,
                            'suppressed_draw_calls': len(suppressed_draw_calls),
                            'source_reads': len(runtime_reads),
                        })
                        run['publication_connection_events'].append({
                            'event': 'ablation_hover_proved',
                            'source_sha256': digest, 'resolved_text': resolved,
                            'published_state': True, 'visible_hint': False,
                            'source_reads': len(runtime_reads),
                            'draw_calls': len(suppressed_draw_calls),
                        })
                        return done(result)
                    after_pointer(root, x, y, settled, delay=550)
                def restore_publication_connection(done):
                    if input_play._draw_journal_hint is not suppress_hint_draw:
                        raise AssertionError('render connection changed before restoration')
                    input_play._draw_journal_hint = original_draw
                    digest, resolved = validate_publication_source()
                    run['publication_connection_events'].append({
                        'event': 'render_publication_restored',
                        'source_sha256': digest, 'resolved_text': resolved,
                    })
                    done({'source_sha256': digest, 'resolved_text': resolved,
                          'same_callable_restored': input_play._draw_journal_hint is original_draw,
                          'source_still_valid': True})

                def mutate_source_to_missing(done):
                    missing_archive = rebuild_pak_with_member(
                        SOURCE_PAK, local_source, MEMBER, missing_payload)
                    run['source_transitions'].append({
                        'transition': 'same_path_key_removed',
                        'relative_path': str(local_source.relative_to(PROJECT)),
                        'sha256': sha256(missing_archive),
                        'parser_result': original_resolver(Pak(local_source)),
                    })
                    if run['source_transitions'][-1]['parser_result'] is not None:
                        raise AssertionError('missing key remained resolvable')
                    return done({'archive_sha256': sha256(missing_archive),
                                 'same_path': True, 'source_key_absent': True})

                def missing_source_hover(done):
                    origin = current_origin()
                    x = origin[0] + image_point[0]
                    y = origin[1] + image_point[1]
                    def settled():
                        shot = capture(screenshots / 'missing-source-no-hint.png')
                        current = current_origin()
                        result = compare_no_bubble(
                            shot, app_state['baseline'], current, bounds,
                            app_state['baseline_origin'])
                        if not runtime_reads or runtime_reads[-1]['resolved_text'] is not None:
                            raise AssertionError('real loader did not refuse missing key')
                        if runtime_reads[-1]['archive_sha256'] != run['source_transitions'][-1]['sha256']:
                            raise AssertionError('loader did not read changed same-path PAK')
                        result['loader_archive_sha256'] = runtime_reads[-1]['archive_sha256']
                        result['resolved_text'] = runtime_reads[-1]['resolved_text']
                        result['source_reads'] = len(runtime_reads)
                        return done(result)
                    after_pointer(root, x, y, settled, delay=550)

                def missing_source_journal(done):
                    def opened():
                        body = find_journal_body(root)
                        if body is None:
                            raise AssertionError('Journal action failed during hint ablation')
                        body_text = body.get('1.0', 'end-1c')
                        if body_text != app_state['empty_body']:
                            raise AssertionError('Journal changed during source ablation')
                        return done({'body': body_text,
                                     'missing_source_action_still_works': True})
                    current = current_origin()
                    click_coordinates(
                        root, current[0] + image_point[0],
                        current[1] + image_point[1], opened)

                def restore_source(done):
                    local_source.write_bytes(original_bytes)
                    restored_hash = sha256(local_source.read_bytes())
                    if restored_hash != original_hash:
                        raise AssertionError('same-path source did not restore byte-exactly')
                    restored_hint = original_resolver(Pak(local_source))
                    if restored_hint != original_hint:
                        raise AssertionError('restored source did not resolve original text')
                    run['source_transitions'].append({
                        'transition': 'same_path_restored',
                        'relative_path': str(local_source.relative_to(PROJECT)),
                        'sha256': restored_hash,
                        'parser_result': restored_hint,
                    })
                    return done({'archive_sha256': restored_hash,
                                 'byte_exact_restore': True,
                                 'cache_reset_used': False})

                def final_widget_exit(done):
                    origin = current_origin()
                    x = origin[0] + display_size[0] + 20
                    y = origin[1] + display_size[1] + 20
                    def settled():
                        shot = capture(screenshots / 'restored-widget-exit.png')
                        current = current_origin()
                        result = compare_no_bubble(
                            shot, app_state['baseline'], current, bounds,
                            app_state['baseline_origin'])
                        result['pointer_mapping'] = verify_pointer_mapping(
                            (display_size[0] + 20, display_size[1] + 20),
                            False, False, False)
                        state = app_state['state_ref']
                        if (state.get('journal_hint_hovered') is not False
                                or state.get('journal_hint_text') is not None):
                            raise AssertionError('widget exit retained a hint state')
                        return done(result)
                    after_pointer(root, x, y, settled)

                def dialogue_open(done):
                    def opened():
                        labels = []
                        for widget in widgets(root):
                            try:
                                if widget.winfo_class() == 'Button':
                                    labels.append(widget.cget('text'))
                            except Exception:
                                pass
                        if not any('Я слушаю.' in text or '0x3551' in text
                                   for text in labels):
                            raise AssertionError('supported Kotar page/reply is not visible')
                        capture(screenshots / 'dialogue-open.png')
                        app_state['baseline'] = capture(
                            screenshots / 'dialogue-background.png')
                        app_state['baseline_origin'] = current_origin()
                        return done({'visible_reply': next(
                            text for text in labels
                            if 'Я слушаю.' in text or '0x3551' in text)})
                    click_button(root, 'Start admitted Kotar (packaged initial world state)',
                                 opened)

                def dialogue_hover_blocked(done):
                    prior_reads = len(runtime_reads)
                    origin = current_origin()
                    x = origin[0] + image_point[0]
                    y = origin[1] + image_point[1]
                    def settled():
                        shot = capture(screenshots / 'dialogue-hover-suppressed.png')
                        current = current_origin()
                        result = compare_no_bubble(
                            shot, app_state['baseline'], current, bounds,
                            app_state['baseline_origin'])
                        if len(runtime_reads) != prior_reads:
                            raise AssertionError('dialogue-blocked hover read source')
                        result['source_reads_unchanged'] = True
                        return done(result)
                    after_pointer(root, x, y, settled)
                def quit_viewer(done):
                    button = find_button(root, 'Quit viewer')
                    x = button.winfo_rootx() + button.winfo_width() // 2
                    y = button.winfo_rooty() + button.winfo_height() // 2
                    run['quit_clicked'] = True
                    run['phases'].append({'phase': 'visible_ordinary_quit_clicked'})
                    pointer(x, y)
                    root.after(160, lambda: USER32.mouse_event(0x0002, 0, 0, 0, 0))
                    root.after(240, lambda: USER32.mouse_event(0x0004, 0, 0, 0, 0))

                def close_journal_missing(done):
                    def closed():
                        if find_journal_body(root) is not None:
                            raise AssertionError('Journal remained open after ablation check')
                        return done({'journal_closed': True})
                    click_button(root, 'Close journal', closed)

                steps = [
                    ('baseline_no_hint', baseline),
                    ('source_hint_visible', visible('source-hint-visible-first')),
                    ('off_target_leave_clears', absent('off-target-clear', (10, 10))),
                    ('adjacent_pixel_rejected', absent(
                        'adjacent-rejected', adjacent_image_point)),
                    ('reentry_reloads_source', visible('source-hint-reentry')),
                    ('outside_image_rejected', absent(
                        'outside-image-rejected',
                        (display_size[0] + 1, image_point[1]))),
                    ('widget_exit_clears', widget_exit),
                    ('pan_preserves_fitted_hud_target', pan_and_journal),
                    ('post_pan_hover_visible', visible('post-pan-hint-visible')),
                    ('ordinary_hud_journal_open', journal_click_action),
                    ('ordinary_journal_close', close_journal),
                    ('leave_before_publication_ablation', after_pan_background),
                    ('publication_source_valid', publication_source_valid),
                    ('publication_connection_disabled', disable_publication_connection),
                    ('publication_ablation_no_hint', publication_ablation_hover),
                    ('publication_ablation_journal_open', journal_click_action),
                    ('publication_ablation_journal_close', close_journal),
                    ('publication_ablation_pan_usable', pan_and_journal),
                    ('publication_connection_restored', restore_publication_connection),
                    ('publication_connection_rehover_visible',
                     visible('publication-connection-restored-visible')),
                    ('leave_before_source_ablation', after_pan_background),
                    ('same_path_missing_key_prepared', mutate_source_to_missing),
                    ('real_loader_missing_key_refused', missing_source_hover),
                    ('journal_action_survives_hint_ablation', missing_source_journal),
                    ('journal_close_during_ablation', close_journal_missing),
                    ('same_path_source_restored', restore_source),
                    ('restored_source_rehover_visible', visible('restored-hint-visible')),
                    ('restored_widget_exit_clears', final_widget_exit),
                    ('supported_kotar_dialogue_interaction', dialogue_open),
                    ('dialogue_context_suppresses_hint', dialogue_hover_blocked),
                    ('visible_quit', quit_viewer),
                ]
                app_state['steps'] = steps
                schedule_phase(root, 0, *steps[0])
            except Exception as exc:
                abort(exc)

        try:
            input_play.main(['--play', 'l1_3', '--scale', str(scale),
                             '--output', os.fspath(output_dir)])
            run['main_returned'] = True
            root = root_state['root']
            if root is None:
                raise AssertionError('viewer did not create a Tk root')
            try:
                run['root_destroyed'] = not bool(root.winfo_exists())
            except Exception:
                run['root_destroyed'] = True
            if root_state['failed']:
                run['status'] = 'failed'
            elif not run.get('quit_clicked') or not run.get('mainloop_returned'):
                run['status'] = 'failed'
                run['failure'] = 'viewer returned without verified visible-Quit/mainloop completion'
            elif run['callback_exceptions']:
                run['status'] = 'failed'
                run['failure'] = 'Tk callback exceptions were recorded'
            elif not run['root_destroyed']:
                run['status'] = 'failed'
                run['failure'] = 'Tk root remained alive after mainloop return'
            else:
                run['status'] = 'passed'
                root_state['completed'] = True
        finally:
            if original_tk is not None:
                tkinter.Tk = original_tk
            input_play.play = original_play
            input_play._journal_hud_action_allowed = original_action_gate
            input_play._draw_journal_hint = original_draw
            input_play.Player.__init__ = original_player_init
            ui_panel.gpanel_journal_hint_text = original_resolver
    except Exception as exc:
        abort(exc)
        run['status'] = 'failed'
        run['failure'] = run.get('failure') or ''.join(
            traceback.format_exception(type(exc), exc, exc.__traceback__))
    finally:
        if local_source.exists():
            local_source.unlink()
        if sha256(SOURCE_PAK.read_bytes()) != original_hash:
            run['configured_source_unchanged'] = False
            run['status'] = 'failed'
            run['failure'] = 'configured immutable source archive changed'
        else:
            run['configured_source_unchanged'] = True
        run['runtime_source_reads'] = list(runtime_reads)
        run['callback_exceptions'] = list(run['callback_exceptions'])
        run['completed'] = root_state['completed']
        run['runtime_source_hash_sequence'] = [
            item['archive_sha256'] for item in runtime_reads]
        USER32.mouse_event(0x0004, 0, 0, 0, 0)
        if not USER32.SetCursorPos(*cursor_before):
            run['cursor_restored'] = False
            run['status'] = 'failed'
            run['failure'] = 'could not restore original pointer position'
        else:
            run['cursor_restored'] = True
        run['harness_sha256'] = sha256(Path(__file__).read_bytes())
        run['status'] = 'passed' if run.get('status') == 'passed' else 'failed'
        ensure_project_path(manifest_path).write_text(
            json.dumps(run, ensure_ascii=False, indent=2, default=json_default) + '\n',
            encoding='utf-8')
    if run['status'] != 'passed':
        raise RuntimeError('scale %d real-Tk acceptance failed; see %s'
                           % (scale, manifest_path))
    return run


if ROOT.resolve() != PROJECT:
    raise RuntimeError('script root differs from configured project_root')
ensure_project_path(RUN)
results = [run_scale(1), run_scale(2)]
print(json.dumps({
    'status': 'passed',
    'results': [
        {'scale': item['scale'], 'status': item['status'],
         'phases': len(item['phases']),
         'source_reads': len(item['runtime_source_reads']),
         'root_destroyed': item.get('root_destroyed'),
         'mainloop_returned': item.get('mainloop_returned')}
        for item in results],
}, ensure_ascii=False, indent=2))
