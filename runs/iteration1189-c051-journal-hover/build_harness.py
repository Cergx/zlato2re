from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'runs' / 'iteration1188-c051-journal-hover' / 'acceptance.py'
OUTPUT = Path(__file__).resolve().with_name('acceptance.py')
if not OUTPUT.resolve().is_relative_to(ROOT.resolve()):
    raise ValueError('generated harness escaped project_root')
if OUTPUT.exists():
    raise FileExistsError(OUTPUT)
source = BASE.read_text(encoding='utf-8')


def sub(old, new, count=1):
    global source
    actual = source.count(old)
    if actual != count:
        raise AssertionError((actual, count, old[:100]))
    source = source.replace(old, new, count)


sub('import ctypes\nimport hashlib\n',
    'import ctypes\nimport copy\nimport hashlib\n', 1)
sub('from pathlib import Path\n\nfrom PIL',
    'from pathlib import Path\nfrom dataclasses import asdict, is_dataclass\n\nfrom PIL', 1)
sub("RUN = Path(__file__).resolve().parent / 'attempt3'",
    "RUN = Path(__file__).resolve().parent / 'attempt5'", 1)
sub('def run_scale(scale):\n', '''STATE_SNAPSHOT_PHASES = frozenset((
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
''', 1)
sub("        'source_transitions': [],\n",
    "        'source_transitions': [],\n"
    "        'publication_connection_events': [],\n"
    "        'supported_state_comparisons': [],\n"
    "        'render_connection_calls': [],\n", 1)
sub('    def tracked_resolver(pak):\n'
    '        result = original_resolver(pak)\n',
    '    def tracked_resolver(pak):\n'
    '        frame = sys._getframe(1)\n'
    '        live_state = None\n'
    '        live_presentation = None\n'
    '        while frame is not None:\n'
    '            local = frame.f_locals\n'
    '            live_state = live_state or local.get(\'state\')\n'
    '            live_presentation = (live_presentation\n'
    '                                 or local.get(\'presentation\'))\n'
    '            frame = frame.f_back\n'
    '        if not isinstance(live_state, dict) or live_presentation is None:\n'
    '            raise AssertionError(\'source resolution lacks live viewer state/context\')\n'
    '        app_state[\'state_ref\'] = live_state\n'
    '        app_state[\'presentation\'] = live_presentation\n'
    '        if app_state.get(\'active_phase\') == \'source_hint_visible\':\n'
    '            if app_state.get(\'pre_source_hover_state\') is not None:\n'
    '                raise AssertionError(\'initial hover source resolved more than once\')\n'
    '            app_state[\'pre_source_hover_state\'] = supported_session_snapshot(\n'
    '                live_state, app_state.get(\'player\'), live_presentation)\n'
    '        result = original_resolver(pak)\n', 1)
sub('    gate_calls = []\n',
    "    state_comparisons = run['supported_state_comparisons']\n"
    "    suppressed_draw_calls = run['render_connection_calls']\n"
    '    gate_calls = []\n', 1)
sub('    original_play = input_play.play\n    original_mainloop = None\n',
    '    original_play = input_play.play\n'
    '    original_draw = input_play._draw_journal_hint\n'
    '    original_player_init = input_play.Player.__init__\n'
    '    original_mainloop = None\n', 1)
sub('        input_play._journal_hud_action_allowed = tracked_action_gate\n'
    '        app_state = {}\n',
    '        input_play._journal_hud_action_allowed = tracked_action_gate\n'
    '        app_state = {\'players\': []}\n'
    '        def tracked_player_init(self, *args, **kwargs):\n'
    '            original_player_init(self, *args, **kwargs)\n'
    '            app_state[\'players\'].append(self)\n'
    '            app_state[\'player\'] = self\n'
    '        input_play.Player.__init__ = tracked_player_init\n'
    '        def suppress_hint_draw(image, text, rect, base_size):\n'
    '            suppressed_draw_calls.append({\n'
    '                \'text\': text, \'rect\': list(rect),\n'
    '                \'base_size\': list(base_size),\n'
    '                \'image_size\': list(image.size),\n'
    '            })\n'
    '        ', 1)
sub('            allowed = original_action_gate(\n'
    '                scene_name, state, presentation_closed, secondary_window_open)\n'
    '            gate_calls.append({',
    '            allowed = original_action_gate(\n'
    '                scene_name, state, presentation_closed, secondary_window_open)\n'
    '            caller = sys._getframe(1)\n'
    '            presentation = (caller.f_locals.get(\'presentation\')\n'
    '                            or app_state.get(\'presentation\'))\n'
    '            if presentation is None:\n'
    '                raise AssertionError(\'live presentation object was not exposed\')\n'
    '            if (app_state.get(\'state_ref\') is not None\n'
    '                    and app_state[\'state_ref\'] is not state):\n'
    '                raise AssertionError(\'viewer replaced the supported state object\')\n'
    '            app_state[\'state_ref\'] = state\n'
    '            app_state[\'presentation\'] = presentation\n'
    '            gate_calls.append({', 1)
sub('        def schedule_phase(root, index, name, action):\n'
    '            if root_state[\'failed\']:\n'
    '                return\n'
    '            try:\n'
    '                action(lambda result=None: phase_done(\n',
    '        def schedule_phase(root, index, name, action):\n'
    '            if root_state[\'failed\']:\n'
    '                return\n'
    '            try:\n'
    '                app_state[\'active_phase\'] = name\n'
    '                if name in STATE_SNAPSHOT_PHASES:\n'
    '                    app_state[\'phase_snapshot\'] = {\n'
    '                        \'phase\': name,\n'
    '                        \'state\': supported_session_snapshot(\n'
    '                            app_state.get(\'state_ref\'),\n'
    '                            app_state.get(\'player\'),\n'
    '                            app_state.get(\'presentation\')),\n'
    '                    }\n'
    '                action(lambda result=None: phase_done(\n'
, 1)
sub('        def phase_done(root, index, name, result):\n'
    '            if root_state[\'failed\']:\n'
    '                return\n'
    "            run['phases'].append({'phase': name, 'result': result})\n",
    '        def phase_done(root, index, name, result):\n'
    '            if root_state[\'failed\']:\n'
    '                return\n'
    '            if name in STATE_SNAPSHOT_PHASES:\n'
    '                before = app_state.pop(\'phase_snapshot\', None)\n'
    '                if before is None or before[\'phase\'] != name:\n'
    '                    raise AssertionError(\'missing supported-state snapshot for %s\' % name)\n'
    '                after = supported_session_snapshot(\n'
    '                    app_state.get(\'state_ref\'), app_state.get(\'player\'),\n'
    '                    app_state.get(\'presentation\'))\n'
    '                unchanged = before[\'state\'] == after\n'
    '                comparison = {\n'
    '                    \'phase\': name, \'before\': before[\'state\'],\n'
    '                    \'after\': after, \'unchanged\': unchanged,\n'
    '                }\n'
    '                state_comparisons.append(comparison)\n'
    '                if not unchanged:\n'
    '                    raise AssertionError(\n'
    '                        \'supported session state changed during pure hover phase %s\' % name)\n'
    '                if result is None:\n'
    '                    result = {}\n'
    '                elif not isinstance(result, dict):\n'
    '                    result = {\'value\': result}\n'
    '                else:\n'
    '                    result = dict(result)\n'
    '                result[\'supported_session_state_unchanged\'] = True\n'
    '                result[\'supported_state_comparison_index\'] = len(state_comparisons) - 1\n'
    "            run['phases'].append({'phase': name, 'result': result})\n", 1)
sub('            if name in STATE_SNAPSHOT_PHASES:\n'
    '                before = app_state.pop(\'phase_snapshot\', None)\n',
    '            if name == \'source_hint_visible\':\n'
    '                before = app_state.pop(\'pre_source_hover_state\', None)\n'
    '                if before is None:\n'
    '                    raise AssertionError(\'initial hover lacks its pre-resolution state sample\')\n'
    '                after = supported_session_snapshot(\n'
    '                    app_state.get(\'state_ref\'), app_state.get(\'player\'),\n'
    '                    app_state.get(\'presentation\'))\n'
    '                unchanged = before == after\n'
    '                state_comparisons.append({\n'
    '                    \'phase\': name, \'before\': before,\n'
    '                    \'after\': after, \'unchanged\': unchanged,\n'
    '                })\n'
    '                if not unchanged:\n'
    '                    raise AssertionError(\'supported state changed during initial pure hover\')\n'
    '                if result is None:\n'
    '                    result = {}\n'
    '                else:\n'
    '                    result = dict(result)\n'
    '                result[\'supported_session_state_unchanged\'] = True\n'
    '                result[\'supported_state_comparison_index\'] = len(state_comparisons) - 1\n'
    '            if name in STATE_SNAPSHOT_PHASES:\n'
    '                before = app_state.pop(\'phase_snapshot\', None)\n', 1)
sub('                image_center = (RECT[0] + RECT[2] // 2,\n'
    '                                RECT[1] + RECT[3] // 2)\n'
    '                image_point = (image_center[0] * display_size[0] // BASE_SIZE[0],\n'
    '                               image_center[1] * display_size[1] // BASE_SIZE[1])\n',
    '                image_center = (RECT[0] + RECT[2] // 2,\n'
    '                                RECT[1] + RECT[3] // 2)\n'
    '                image_point = (image_center[0] * display_size[0] // BASE_SIZE[0],\n'
    '                               image_center[1] * display_size[1] // BASE_SIZE[1])\n'
    '                display_left = (RECT[0] * display_size[0]\n'
    '                                + BASE_SIZE[0] - 1) // BASE_SIZE[0]\n'
    '                display_top = (RECT[1] * display_size[1]\n'
    '                               + BASE_SIZE[1] - 1) // BASE_SIZE[1]\n'
    '                display_right = ((RECT[0] + RECT[2]) * display_size[0]\n'
    '                                 + BASE_SIZE[0] - 1) // BASE_SIZE[0]\n'
    '                display_bottom = ((RECT[1] + RECT[3]) * display_size[1]\n'
    '                                  + BASE_SIZE[1] - 1) // BASE_SIZE[1]\n'
    '                adjacent_image_point = (\n'
    '                    display_left - 1, display_top +\n'
    '                    (display_bottom - display_top - 1) // 2)\n'
    '                image_rect = (0, 0, display_size[0], display_size[1])\n'
    '                target_frame_point = ui_panel.image_point_to_frame(\n'
    '                    image_rect, image_point[0], image_point[1])\n'
    '                adjacent_frame_point = ui_panel.image_point_to_frame(\n'
    '                    image_rect, adjacent_image_point[0], adjacent_image_point[1])\n'
    '                if (target_frame_point is None or adjacent_frame_point is None\n'
    '                        or not ui_panel.scaled_point_in_rect(\n'
    '                            RECT, *target_frame_point, display_size, BASE_SIZE)\n'
    '                        or ui_panel.scaled_point_in_rect(\n'
    '                            RECT, *adjacent_frame_point, display_size, BASE_SIZE)):\n'
    '                    raise AssertionError(\'fitted target/adjacent mapping is invalid\')\n'
    '                if not (0 <= adjacent_image_point[0] < display_size[0]\n'
    '                        and 0 <= adjacent_image_point[1] < display_size[1]):\n'
    '                    raise AssertionError(\'adjacent point escaped the fitted image\')\n', 1)
sub("                    'journal_image_point': list(image_point),\n"
    "                    'bubble_bounds': list(bounds),\n",
    "                    'journal_image_point': list(image_point),\n"
    "                    'fitted_journal_rect': [display_left, display_top,\n"
    "                                            display_right, display_bottom],\n"
    "                    'adjacent_in_image_point': list(adjacent_image_point),\n"
    "                    'target_frame_point': list(target_frame_point),\n"
    "                    'target_source_coordinate': [\n"
    "                        target_frame_point[0] * BASE_SIZE[0] // display_size[0],\n"
    "                        target_frame_point[1] * BASE_SIZE[1] // display_size[1]],\n"
    "                    'adjacent_frame_point': list(adjacent_frame_point),\n"
    "                    'adjacent_source_coordinate': [\n"
    "                        adjacent_frame_point[0] * BASE_SIZE[0] // display_size[0],\n"
    "                        adjacent_frame_point[1] * BASE_SIZE[1] // display_size[1]],\n"
    "                    'adjacent_inside_hit_rect': False,\n"
    "                    'bubble_bounds': list(bounds),\n", 1)
sub("                    'image_point': image_point,\n"
    "                    'expected_image': expected_image,\n",
    "                    'image_point': image_point,\n"
    "                    'adjacent_image_point': adjacent_image_point,\n"
    "                    'expected_image': expected_image,\n", 1)
sub('                def current_origin():\n'
    '                    label = app_state[\'label\']\n'
    '                    return (label.winfo_rootx(), label.winfo_rooty())\n',
    '                def current_origin():\n'
    '                    label = app_state[\'label\']\n'
    '                    return (label.winfo_rootx(), label.winfo_rooty())\n'
    '                def verify_pointer_mapping(point, in_image, in_rect, on_label):\n'
    '                    mapped = ui_panel.image_point_to_frame(\n'
    '                        (0, 0, display_size[0], display_size[1]),\n'
    '                        point[0], point[1])\n'
    '                    if (mapped is not None) != in_image:\n'
    '                        raise AssertionError(\'pointer image mapping differs\')\n'
    '                    hit = (mapped is not None and ui_panel.scaled_point_in_rect(\n'
    '                        RECT, mapped[0], mapped[1], display_size, BASE_SIZE))\n'
    '                    if hit != in_rect:\n'
    '                        raise AssertionError(\'pointer HUD hit-test mapping differs\')\n'
    '                    recorded = pointer_positions[-1]\n'
    '                    label_origin = current_origin()\n'
    '                    screen_point = [label_origin[0] + point[0],\n'
    '                                    label_origin[1] + point[1]]\n'
    '                    if recorded[\'target\'] != screen_point or recorded[\'actual\'] != screen_point:\n'
    '                        raise AssertionError(\'actual pointer missed its requested image point\')\n'
    '                    label_match = recorded[\'widget\'] == str(app_state[\'label\'])\n'
    '                    if label_match != on_label:\n'
    '                        raise AssertionError(\'pointer was delivered to the wrong Tk widget\')\n'
    '                    event = None\n'
    '                    if on_label:\n'
    '                        matches = [entry for entry in motion_events\n'
    '                                   if entry.get(\'kind\') == \'motion\'\n'
    '                                   and entry.get(\'x\') == point[0]\n'
    '                                   and entry.get(\'y\') == point[1]]\n'
    '                        if not matches:\n'
    '                            raise AssertionError(\'image widget did not receive the pointer motion\')\n'
    '                        event = matches[-1]\n'
    '                    return {\n'
    '                        \'image_point\': list(point),\n'
    '                        \'mapped_frame_point\': list(mapped) if mapped is not None else None,\n'
    '                        \'source_coordinate\': ([\n'
    '                            mapped[0] * BASE_SIZE[0] // display_size[0],\n'
    '                            mapped[1] * BASE_SIZE[1] // display_size[1]]\n'
    '                            if mapped is not None else None),\n'
    '                        \'inside_hud_hit_rect\': hit,\n'
    '                        \'actual_cursor\': recorded[\'actual\'],\n'
    '                        \'widget\': recorded[\'widget\'],\n'
    '                        \'widget_class\': recorded[\'widget_class\'],\n'
    '                        \'motion_event\': event,\n'
    '                    }\n', 1)
sub('                        def settled():\n'
    '                            shot = capture(screenshots / (name + \'.png\'))\n'
    '                            current = current_origin()\n'
    '                            result = compare_bubble(\n'
    '                                shot, current, expected_image, bounds)\n'
    "                            result['source_reads'] = len(runtime_reads)\n"
    "                            result['image_origin'] = list(current)\n"
    "                            result['motion_binding'] = str(\n"
    "                                app_state['label'].bind('<Motion>'))\n"
    '                            return done(result)\n',
    '                        reads_before = len(runtime_reads)\n'
    '                        def settled():\n'
    '                            shot = capture(screenshots / (name + \'.png\'))\n'
    '                            current = current_origin()\n'
    '                            result = compare_bubble(\n'
    '                                shot, current, expected_image, bounds)\n'
    '                            state = app_state[\'state_ref\']\n'
    '                            if (state.get(\'journal_hint_hovered\') is not True\n'
    '                                    or state.get(\'journal_hint_text\') != original_hint):\n'
    '                                raise AssertionError(\'hover did not publish the source-backed hint state\')\n'
    '                            if (len(runtime_reads) != reads_before + 1\n'
    '                                    or runtime_reads[-1][\'resolved_text\'] != original_hint\n'
    '                                    or runtime_reads[-1][\'archive_sha256\'] != original_hash):\n'
    '                                raise AssertionError(\'positive hover did not read the exact valid source once\')\n'
    '                            result[\'pointer_mapping\'] = verify_pointer_mapping(\n'
    '                                image_point, True, True, True)\n'
    "                            result['published_hint_state'] = True\n"
    "                            result['resolved_text'] = state.get('journal_hint_text')\n"
    "                            result['source_reads'] = len(runtime_reads)\n"
    "                            result['image_origin'] = list(current)\n"
    "                            result['motion_binding'] = str(\n"
    "                                app_state['label'].bind('<Motion>'))\n"
    '                            return done(result)\n', 1)
sub('                        def settled():\n'
    '                            shot = capture(screenshots / (name + \'.png\'))\n'
    '                            current = current_origin()\n'
    '                            result = compare_no_bubble(\n'
    '                                shot, app_state[\'baseline\'], current, bounds,\n'
    '                                app_state[\'baseline_origin\'])\n'
    "                            result['source_reads'] = len(runtime_reads)\n"
    '                            return done(result)\n',
    '                        def settled():\n'
    '                            shot = capture(screenshots / (name + \'.png\'))\n'
    '                            current = current_origin()\n'
    '                            result = compare_no_bubble(\n'
    '                                shot, app_state[\'baseline\'], current, bounds,\n'
    '                                app_state[\'baseline_origin\'])\n'
    '                            if name == \'adjacent-rejected\':\n'
    '                                result[\'pointer_mapping\'] = verify_pointer_mapping(\n'
    '                                    point, True, False, True)\n'
    '                            elif name == \'outside-image-rejected\':\n'
    '                                result[\'pointer_mapping\'] = verify_pointer_mapping(\n'
    '                                    point, False, False, False)\n'
    '                            state = app_state[\'state_ref\']\n'
    '                            if (state.get(\'journal_hint_hovered\') is not False\n'
    '                                    or state.get(\'journal_hint_text\') is not None):\n'
    '                                raise AssertionError(\'off-target point retained a hint state\')\n'
    "                            result['source_reads'] = len(runtime_reads)\n"
    '                            return done(result)\n', 1)
sub("                    after_pointer(root, x, y, settled)\n"
    '                def close_journal(done):\n',
    "                    after_pointer(root, x, y, settled)\n"
    '                def close_journal(done):\n', 1)
sub("                        return done(compare_no_bubble(\n"
    "                            shot, app_state['baseline'], current, bounds,\n"
    "                            app_state['baseline_origin']))\n"
    '                    after_pointer(root, x, y, settled)\n',
    "                        result = compare_no_bubble(\n"
    "                            shot, app_state['baseline'], current, bounds,\n"
    "                            app_state['baseline_origin'])\n"
    "                        result['pointer_mapping'] = verify_pointer_mapping(\n"
    "                            (display_size[0] + 20, display_size[1] + 20),\n"
    "                            False, False, False)\n"
    "                        state = app_state['state_ref']\n"
    "                        if (state.get('journal_hint_hovered') is not False\n"
    "                                or state.get('journal_hint_text') is not None):\n"
    "                            raise AssertionError('widget exit retained a hint state')\n"
    '                        return done(result)\n'
    '                    after_pointer(root, x, y, settled)\n', 1)
sub('                def after_pan_background(done):\n'
    '                    current = current_origin()\n'
    '                    after_pointer(root, current[0] + 10, current[1] + 10,\n'
    "                                  lambda: done({'captured': True}))\n",
    '                def after_pan_background(done):\n'
    '                    current = current_origin()\n'
    '                    after_pointer(root, current[0] + 10, current[1] + 10,\n'
    "                                  lambda: done({'captured': True}))\n"
    '                def validate_publication_source():\n'
    '                    payload = local_source.read_bytes()\n'
    '                    resolved = original_resolver(Pak(local_source))\n'
    '                    if sha256(payload) != original_hash or resolved != original_hint:\n'
    '                        raise AssertionError(\'publication test source is not pristine and resolvable\')\n'
    '                    return sha256(payload), resolved\n'
    '                def publication_source_valid(done):\n'
    '                    digest, resolved = validate_publication_source()\n'
    '                    run[\'publication_connection_events\'].append({\n'
    "                        'event': 'valid_source_before_render_disconnect',\n"
    "                        'source_sha256': digest, 'resolved_text': resolved,\n"
    '                    })\n'
    "                    done({'source_sha256': digest, 'resolved_text': resolved,\n"
    "                          'source_valid': True})\n"
    '                def disable_publication_connection(done):\n'
    '                    digest, resolved = validate_publication_source()\n'
    '                    if input_play._draw_journal_hint is not original_draw:\n'
    '                        raise AssertionError(\'render connection is not at its original callable\')\n'
    '                    input_play._draw_journal_hint = suppress_hint_draw\n'
    '                    run[\'publication_connection_events\'].append({\n'
    "                        'event': 'render_publication_disconnected',\n"
    "                        'seam': 'input_play._draw_journal_hint',\n"
    "                        'source_sha256': digest, 'resolved_text': resolved,\n"
    '                    })\n'
    "                    done({'seam': 'input_play._draw_journal_hint',\n"
    "                          'source_sha256': digest, 'resolved_text': resolved,\n"
    "                          'source_still_valid': True})\n"
    '                def publication_ablation_hover(done):\n'
    '                    reads_before = len(runtime_reads)\n'
    '                    calls_before = len(suppressed_draw_calls)\n'
    '                    origin = current_origin()\n'
    '                    x, y = origin[0] + image_point[0], origin[1] + image_point[1]\n'
    '                    def settled():\n'
    "                        shot = capture(screenshots / 'render-connection-ablation-no-hint.png')\n"
    '                        current = current_origin()\n'
    '                        result = compare_no_bubble(\n'
    "                            shot, app_state['baseline'], current, bounds,\n"
    "                            app_state['baseline_origin'])\n"
    "                        state = app_state['state_ref']\n"
    "                        digest, resolved = validate_publication_source()\n"
    "                        if (state.get('journal_hint_hovered') is not True\n"
    "                                or state.get('journal_hint_text') != original_hint):\n"
    "                            raise AssertionError('connection ablation blocked the source/input state instead of only rendering')\n"
    "                        if (len(runtime_reads) != reads_before + 1\n"
    "                                or runtime_reads[-1]['archive_sha256'] != original_hash\n"
    "                                or runtime_reads[-1]['resolved_text'] != original_hint):\n"
    "                            raise AssertionError('ablation hover did not resolve the pristine source through the real loader')\n"
    "                        if (len(suppressed_draw_calls) <= calls_before\n"
    "                                or suppressed_draw_calls[-1]['text'] != original_hint):\n"
    "                            raise AssertionError('the publication render connection was not exercised')\n"
    "                        if input_play._draw_journal_hint is not suppress_hint_draw:\n"
    "                            raise AssertionError('publication render connection changed during ablation')\n"
    "                        result.update({\n"
    "                            'source_sha256': digest, 'resolved_text': resolved,\n"
    "                            'real_loader_resolved_valid_source': True,\n"
    "                            'hint_state_published': True,\n"
    "                            'render_connection_suppressed': True,\n"
    "                            'suppressed_draw_calls': len(suppressed_draw_calls),\n"
    "                            'source_reads': len(runtime_reads),\n"
    "                        })\n"
    "                        run['publication_connection_events'].append({\n"
    "                            'event': 'ablation_hover_proved',\n"
    "                            'source_sha256': digest, 'resolved_text': resolved,\n"
    "                            'published_state': True, 'visible_hint': False,\n"
    "                            'source_reads': len(runtime_reads),\n"
    "                            'draw_calls': len(suppressed_draw_calls),\n"
    "                        })\n"
    '                        return done(result)\n'
    '                    after_pointer(root, x, y, settled, delay=550)\n'
    '                def restore_publication_connection(done):\n'
    '                    if input_play._draw_journal_hint is not suppress_hint_draw:\n'
    '                        raise AssertionError(\'render connection changed before restoration\')\n'
    '                    input_play._draw_journal_hint = original_draw\n'
    '                    digest, resolved = validate_publication_source()\n'
    '                    run[\'publication_connection_events\'].append({\n'
    "                        'event': 'render_publication_restored',\n"
    "                        'source_sha256': digest, 'resolved_text': resolved,\n"
    '                    })\n'
    "                    done({'source_sha256': digest, 'resolved_text': resolved,\n"
    "                          'same_callable_restored': input_play._draw_journal_hint is original_draw,\n"
    "                          'source_still_valid': True})\n", 1)
sub('                def baseline(done):\n'
    '                    origin = current_origin()\n'
    '                    x = origin[0] + 10\n'
    '                    y = origin[1] + 10\n'
    '                    def settled():\n'
    "                        app_state['baseline'] = capture(\n"
    "                            screenshots / 'baseline-no-hint.png')\n"
    "                        app_state['baseline_origin'] = current_origin()\n"
    "                        return done({'image_size': list(display_size)})\n"
    '                    after_pointer(root, x, y, settled)\n',
    '                def baseline(done):\n'
    '                    origin = current_origin()\n'
    '                    x = origin[0] + 10\n'
    '                    y = origin[1] + 10\n'
    '                    def settled():\n'
    "                        app_state['baseline'] = capture(\n"
    "                            screenshots / 'baseline-no-hint.png')\n"
    "                        app_state['baseline_origin'] = current_origin()\n"
    "                        return done({'image_size': list(display_size)})\n"
    '                    after_pointer(root, x, y, settled)\n'
, 1)
sub("                    ('adjacent_pixel_rejected', absent(\n"
    "                        'adjacent-rejected', (RECT[0] - 1, image_point[1]))),\n",
    "                    ('adjacent_pixel_rejected', absent(\n"
    "                        'adjacent-rejected', adjacent_image_point)),\n", 1)
sub("                    ('ordinary_journal_close', close_journal),\n"
    "                    ('leave_before_source_ablation', after_pan_background),\n",
    "                    ('ordinary_journal_close', close_journal),\n"
    "                    ('leave_before_publication_ablation', after_pan_background),\n"
    "                    ('publication_source_valid', publication_source_valid),\n"
    "                    ('publication_connection_disabled', disable_publication_connection),\n"
    "                    ('publication_ablation_no_hint', publication_ablation_hover),\n"
    "                    ('publication_ablation_journal_open', journal_click_action),\n"
    "                    ('publication_ablation_journal_close', close_journal),\n"
    "                    ('publication_ablation_pan_usable', pan_and_journal),\n"
    "                    ('publication_connection_restored', restore_publication_connection),\n"
    "                    ('publication_connection_rehover_visible',\n"
    "                     visible('publication-connection-restored-visible')),\n"
    "                    ('leave_before_source_ablation', after_pan_background),\n", 1)
sub('            input_play._journal_hud_action_allowed = original_action_gate\n'
    '            ui_panel.gpanel_journal_hint_text = original_resolver\n',
    '            input_play._journal_hud_action_allowed = original_action_gate\n'
    '            input_play._draw_journal_hint = original_draw\n'
    '            input_play.Player.__init__ = original_player_init\n'
    '            ui_panel.gpanel_journal_hint_text = original_resolver\n', 1)

sub('                root.after(25000, lambda: abort(\n',
    '                root.after(60000, lambda: abort(\n', 1)
sub("    json.dumps(run, ensure_ascii=False, indent=2) + '\\n',",
    "    json.dumps(run, ensure_ascii=False, indent=2, default=json_default) + '\\n',", 1)
OUTPUT.write_text(source, encoding='utf-8', newline='\n')
print('built %s from %s' % (OUTPUT.relative_to(ROOT), BASE.relative_to(ROOT)))
