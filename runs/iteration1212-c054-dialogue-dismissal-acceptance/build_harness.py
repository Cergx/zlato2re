from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from automation.host_paths import assert_writable_target, resolve_host_path

ROOT = resolve_host_path('project_root', must_exist=True).resolve()
OUT = ROOT / 'runs' / 'iteration1212-c054-dialogue-dismissal-acceptance'
assert_writable_target(OUT, label='C054 retained-harness output')
BASE = ROOT / 'runs' / 'iteration1209-c053-final-matrix-retry' / 'viewer_verify.py'
assert BASE.is_file(), BASE
source = BASE.read_text(encoding='utf-8')

def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise AssertionError('%s anchor count=%d' % (label, count))
    return text.replace(old, new, 1)

source = replace_once(
    source,
    'import json\nimport sys\nimport tkinter\n',
    'import json\nimport os\nimport sys\nimport time\nimport tkinter\n',
    'imports')
source = replace_once(
    source,
    '    immutable_input_roots, is_within, resolve_host_path)',
    '    assert_writable_target, immutable_input_roots, is_within, resolve_host_path)',
    'host path imports')
source = replace_once(
    source,
    'recovery_results = {}\n',
    'recovery_results = {}\naudio_backends = {}\n',
    'audio backend registry')
source = replace_once(
    source,
    '    user32.SetForegroundWindow.restype = wintypes.BOOL\n',
    '    user32.SetForegroundWindow.restype = wintypes.BOOL\n'
    '    user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))\n'
    '    user32.GetWindowThreadProcessId.restype = wintypes.DWORD\n',
    'window process API')
source = replace_once(
    source,
    '    def foreground_gate(window, action):\n',
    '    root_hwnd = top_hwnd(root)\n'
    '    root_pid = wintypes.DWORD()\n'
    '    root_thread = user32.GetWindowThreadProcessId(root_hwnd, ctypes.byref(root_pid))\n'
    '    if not root_thread or root_pid.value != os.getpid():\n'
    '        raise AssertionError("pre-input HWND/PID does not identify this harness process")\n'
    '    target_process_identity = {"pid": os.getpid(),\n'
    '                              "image": str(Path(sys.executable).resolve()),\n'
    '                              "hwnd": root_hwnd,\n'
    '                              "window_pid": int(root_pid.value),\n'
    '                              "thread_id": int(root_thread)}\n\n'
    '    def foreground_gate(window, action):\n',
    'pre-input HWND process identity')
source = replace_once(
    source,
    '        hwnd = foreground_gate(top, action)\n'
    '        x = widget.winfo_rootx() + widget.winfo_width() // 2\n',
    '        hwnd = foreground_gate(top, action)\n'
    '        owner_pid = wintypes.DWORD()\n'
    '        owner_thread = user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner_pid))\n'
    '        if not owner_thread or owner_pid.value != os.getpid():\n'
    '            raise AssertionError("actual pointer target HWND/PID differs from harness process")\n'
    '        if hwnd != target_process_identity["hwnd"]:\n'
    '            raise AssertionError("actual pointer target HWND differs from pre-input HWND")\n'
    '        x = widget.winfo_rootx() + widget.winfo_width() // 2\n',
    'actual pointer target identity')
source = replace_once(
    source,
    "        input_events.append({'kind': 'mouse_click', 'action': action,\n"
    "                             'screen_xy': [x, y], 'target_hwnd': hwnd,\n"
    "                             'foreground_after': int(\n"
    "                                 user32.GetForegroundWindow() or 0)})\n",
    "        input_events.append({'kind': 'mouse_click', 'action': action,\n"
    "                             'screen_xy': [x, y], 'target_hwnd': hwnd,\n"
    "                             'target_pid': int(owner_pid.value),\n"
    "                             'process_image': target_process_identity['image'],\n"
    "                             'foreground_after': int(\n"
    "                                 user32.GetForegroundWindow() or 0)})\n",
    'actual pointer receipt')
source = replace_once(
    source,
    "            'camera_state': {\n"
    "                'viewport_offset': (None if ctx.get('viewport') is None else\n"
    "                                    ctx['viewport'].get('offset')),\n"
    "                'movement_camera': (None if ctx.get('movement') is None else\n"
    "                                    ctx['movement'].camera),\n"
    "            },\n",
    "            'dialogue_page_effects': (None if page is None else {\n"
    "                key: page.get(key) for key in (\n"
    "                    'state_writes', 'item_commands', 'deferred_commands',\n"
    "                    'party_commands', 'policy_commands', 'close_requested',\n"
    "                    'audio_commands', 'audio_playbacks')}),\n"
    "            'dialogue_callback_epoch': state.get('dialogue_callback_epoch'),\n"
    "            'camera_state': {\n"
    "                'viewport_offset': (None if ctx.get('viewport') is None else\n"
    "                                    ctx['viewport'].get('offset')),\n"
    "                'movement_camera': (None if ctx.get('movement') is None else\n"
    "                                    ctx['movement'].camera),\n"
    "            },\n",
    'page effects and callback epoch')
marker = "    def journal_text():\n"
helpers = '''    def gameplay_signature():
        owner = state.get('current_person_owner')
        owner_row = None if owner is None else asdict(owner.current_owner)
        quests = state.get('current_quests')
        diary = state.get('current_diary')
        clock = state.get('game_clock')
        return {
            'script_state': dict(state.get('script_state') or {}),
            'owner_identity': None if owner is None else id(owner),
            'owner': owner_row,
            'quest_identity': None if quests is None else id(quests),
            'quest_pending': None if quests is None else quests.notification_count,
            'quest_pending_rows': None if quests is None else [asdict(row) for row in quests.pending],
            'quest_roots': None if quests is None else [asdict(row) for row in quests.roots],
            'diary_identity': None if diary is None else id(diary),
            'diary_roots': None if diary is None else [asdict(row) for row in diary.roots],
            'clock_active': None if clock is None else bool(clock.active),
            'clock_weekday_bias': None if clock is None else int(clock.weekday_bias),
            'camera_state': {
                'viewport_offset': None if ctx.get('viewport') is None else ctx['viewport'].get('offset'),
                'movement_camera': None if ctx.get('movement') is None else ctx['movement'].camera,
            },
        }

    def presentation_signature():
        page = state.get('dialogue_page')
        delivery = state.get('dialogue_delivery')
        presentation = ctx['presentation']
        return {
            'scene_changed': state.get('scene_changed'),
            'admission': state.get('dialogue_admission'),
            'dialogue_index': state.get('dialogue_index'),
            'page_keys': [] if page is None else list(page.get('keys', ())),
            'delivery_generation': None if delivery is None else delivery.generation,
            'delivery_active': None if delivery is None else delivery.active,
            'presentation_cached_id': presentation.cached_id,
            'presentation_mirror_id': presentation.mirror_id,
            'presentation_closed': presentation.closed,
            'presentation_content_is_page': presentation.content is page,
            'dialogue_error': state.get('dialogue_error'),
        }

    def assert_effect_free_initial(event):
        effects = event['dialogue_page_effects']
        assert effects is not None, event
        for field in ('state_writes', 'item_commands', 'deferred_commands',
                      'party_commands', 'policy_commands'):
            assert not effects[field], (field, effects)
        assert effects['close_requested'] is False, effects
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['script_state'].get('L1_Svetlograd_s1_MainQuest', 0.0) == 0.0, event

    def capture_page_callbacks():
        captured = {}
        for label, button in (
                ('dismiss', live_button('Dismiss unanswered initial Kotar page')),
                ('reply', live_choice(0x3551)),
                ('start', live_button('Start admitted Kotar'))):
            index = next(i for i, candidate in enumerate(buttons) if candidate is button)
            command = button_commands[index]
            if not callable(command):
                raise AssertionError('missing %s command closure' % label)
            captured[label] = command
        return captured

    def click_dismiss(action):
        button = live_button('Dismiss unanswered initial Kotar page')
        if str(button.cget('state')) != 'normal':
            raise AssertionError('PORT_ONLY dismissal control is not enabled')
        click_widget(button, action)

    def assert_dismissed(name, baseline):
        event = snapshot(name)
        assert state.get('dialogue_admission') == 'dismissed_initial', event
        assert state.get('dialogue_index') is None and state.get('dialogue_page') is None, event
        delivery = state.get('dialogue_delivery')
        assert delivery is not None and delivery.active is False, event
        presentation = ctx['presentation']
        assert presentation.closed and presentation.content is None, event
        assert delivery.generation == presentation.cached_id == presentation.mirror_id, event
        assert gameplay_signature() == baseline, (name, baseline, gameplay_signature())
        assert not any(button.winfo_exists() and str(button.cget('text')).startswith(
            'Dismiss unanswered initial Kotar page') for button in buttons), event
        return event

    def assert_initial_reentry(name, baseline):
        page = state.get('dialogue_page')
        assert page is not None and page.get('keys') == [0x40A2, 0x3551], page
        assert state.get('dialogue_admission') == 'initial' and state.get('dialogue_index') == 0, state
        delivery = state.get('dialogue_delivery')
        presentation = ctx['presentation']
        assert delivery is not None and delivery.active, delivery
        assert not presentation.closed and presentation.content is page, presentation
        assert delivery.generation == presentation.cached_id == presentation.mirror_id, (delivery, presentation)
        event = snapshot(name)
        assert_effect_free_initial(event)
        assert gameplay_signature() == baseline, (name, baseline, gameplay_signature())
        return event

    def check_stale_callbacks(captured, label):
        before_game = gameplay_signature()
        before_page = presentation_signature()
        for name, command in captured.items():
            command()
        after_game = gameplay_signature()
        after_page = presentation_signature()
        assert before_game == after_game, (label, before_game, after_game)
        assert before_page == after_page, (label, before_page, after_page)
        c054_result.setdefault('stale_callback_checks', []).append({
            'label': label, 'callbacks': sorted(captured),
            'state_unchanged': True, 'presentation_unchanged': True,
            'gameplay_signature': after_game, 'presentation_signature': after_page})

    def c054_acceptance_begin():
        click_widget(live_button('Start admitted Kotar'), 'c054-start-initial-kotar')
        later(c054_acceptance_initial)

    def c054_acceptance_initial():
        event = assert_initial_reentry('initial-kotar-before-dismissal',
                                       gameplay_signature())
        assert_effect_free_initial(event)
        c054_result['initial_page'] = event
        c054_result['baseline_gameplay'] = gameplay_signature()
        callback_refs['first_page'] = capture_page_callbacks()
        c054_result['epoch_first_page'] = state.get('dialogue_callback_epoch')
        click_dismiss('c054-dismiss-first-initial-page')
        later(c054_acceptance_dismissed)

    def c054_acceptance_dismissed():
        baseline = c054_result['baseline_gameplay']
        event = assert_dismissed('first-dismissal-clear', baseline)
        c054_result.setdefault('dismissals', []).append({
            'event': event, 'callback_epoch_before': c054_result['epoch_first_page'],
            'callback_epoch_after': state.get('dialogue_callback_epoch')})
        assert state.get('dialogue_callback_epoch') != c054_result['epoch_first_page'], state
        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'),
                     'c054-reenter-after-first-dismissal')
        later(c054_acceptance_reentered)

    def c054_acceptance_reentered():
        baseline = c054_result['baseline_gameplay']
        event = assert_initial_reentry('first-same-session-reentry', baseline)
        c054_result.setdefault('reentries', []).append(event)
        check_stale_callbacks(callback_refs['first_page'], 'stale-first-page-after-reentry')
        callback_refs['second_page'] = capture_page_callbacks()
        c054_result['epoch_second_page'] = state.get('dialogue_callback_epoch')
        click_dismiss('c054-dismiss-reentered-initial-page')
        later(c054_acceptance_second_dismissed)

    def c054_acceptance_second_dismissed():
        baseline = c054_result['baseline_gameplay']
        event = assert_dismissed('second-dismissal-clear', baseline)
        c054_result['dismissals'].append({
            'event': event, 'callback_epoch_before': c054_result['epoch_second_page'],
            'callback_epoch_after': state.get('dialogue_callback_epoch')})
        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'),
                     'c054-reenter-after-second-dismissal')
        later(c054_acceptance_second_reentered)

    def c054_acceptance_second_reentered():
        baseline = c054_result['baseline_gameplay']
        event = assert_initial_reentry('second-same-session-reentry', baseline)
        c054_result['reentries'].append(event)
        check_stale_callbacks(callback_refs['second_page'], 'stale-second-page-after-reentry')
        choose(0x3551, c054_second_page)

    def c054_second_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x31A7, 0x3AAD, 0x31AD], page
        if any(button.winfo_exists() and str(button.cget('text')).startswith(
                'Dismiss unanswered initial Kotar page') for button in buttons):
            raise AssertionError('dismissal remained available on a later dialogue page')
        before = presentation_signature()
        stale_dismiss = callback_refs['second_page']['dismiss']
        stale_dismiss()
        assert presentation_signature() == before, (before, presentation_signature())
        snapshot('later-page-dismissal-refusal')
        choose(0x31AD, c054_branch_31b3)

    def c054_branch_31b3():
        page = state['dialogue_page']
        assert page['keys'] == [0x31B3, 0x31B4, 0x3AAD], page
        snapshot('later-page-31b3')
        choose(0x31B4, c054_branch_52)

    def c054_branch_52():
        page = state['dialogue_page']
        assert page['keys'] == [0x52, 0x31B7, 0x3AAD], page
        snapshot('later-page-0052')
        choose(0x3AAD, c054_terminal_page)

    def c054_terminal_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x3B2F, 0x3583], page
        assert page['calculated_only_selectable_keys'] == [0x3583], page
        snapshot('calculated-farewell-before-close')
        choose(0x3583, c054_await_closed)

    def c054_await_closed():
        quests = state.get('current_quests')
        if quests is None:
            raise AssertionError('earned close removed the live quest registry')
        if quests.notification_count:
            root.after(200, lambda: guarded(c054_await_closed))
            return
        event = snapshot('earned-close-after-quest-settlement')
        assert event['presentation_closed'] is True and event['dialogue_index'] is None, event
        assert event['script_state']['L1_Svetlograd_s1_MainQuest'] == 1.0, event
        assert event['script_state']['L1_Svetlograd_n1_GetWeapon'] == 0.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0 and len(event['quest_roots']) == 1, event
        assert event['quest_roots'][0]['key'] == 482 and event['quest_roots'][0]['children'] == (483,), event
        diary = state.get('current_diary')
        assert diary is not None and len(diary.roots) == 1, diary
        assert diary.roots[0].key == 482 and diary.roots[0].children == (483,), diary.roots
        assert tuple(diary.roots[0].date_words) == tuple(event['clock_snapshot'][:3]), (diary.roots[0], event)
        assert state['current_quests'].pending == (), state['current_quests']
        c054_result['earned_close'] = event
        check_stale_callbacks(callback_refs['first_page'], 'stale-initial-callbacks-after-earned-close')
        click_widget(live_button('Open admitted retained-state Kotar repeat'),
                     'c054-open-retained-state-repeat')
        later(c054_retained_repeat)

    def c054_retained_repeat():
        page = state['dialogue_page']
        assert page['keys'] == [0x3203, 0x321A], page
        assert page['lines'] == ['Не задерживайся здесь. ', 'Да, учитель...'], page
        assert state['dialogue_admission'] == 'retained_repeat', state
        assert not page['state_writes'] and not page['item_commands'], page
        assert not page['deferred_commands'] and not page['close_requested'], page
        owner = state['current_person_owner'].current_owner
        assert owner.count_reference(1019) == 1 and owner.money == 1000, owner
        assert state['current_quests'].notification_count == 0
        c054_result['retained_repeat'] = snapshot('retained-state-repeat-page')
        click_widget(live_button('Quit viewer'), 'c054-visible-quit-acceptance')

    def c054_ablation_begin():
        click_widget(live_button('Start admitted Kotar'), 'c054-ablation-start-initial')
        later(c054_ablation_initial)

    def c054_ablation_initial():
        nonlocal ablation_original_receive
        event = assert_initial_reentry('ablation-initial-page', gameplay_signature())
        assert_effect_free_initial(event)
        baseline = gameplay_signature()
        callback_refs['ablation_initial'] = capture_page_callbacks()
        presentation = ctx['presentation']
        original_receive = presentation.receive
        ablation_original_receive = original_receive
        had_receive_override = 'receive' in vars(presentation)
        old_receive_override = vars(presentation).get('receive')
        calls = []

        def ablated_receive(record, resolve_content):
            import struct
            record_id, phrase, count = struct.unpack_from('<III', record)
            if phrase == 0 and count == 0:
                calls.append({'record_id': record_id, 'phrase': phrase, 'count': count})
                return 'ABLATED_CLEAR_EDGE'
            return original_receive(record, resolve_content)

        def restore_receive():
            if had_receive_override:
                presentation.receive = old_receive_override
            elif 'receive' in vars(presentation):
                del presentation.receive
            if presentation.receive != original_receive:
                raise AssertionError('presentation receive seam was not exactly restored')

        presentation.receive = ablated_receive
        restore_hooks.append(restore_receive)
        c054_result['clear_edge_ablation'] = {'calls': calls, 'baseline': baseline}
        click_dismiss('c054-ablate-dismissal-clear-edge')
        later(c054_ablation_edge_observed, delay=500)

    def c054_ablation_edge_observed():
        result = c054_result['clear_edge_ablation']
        presentation = ctx['presentation']
        assert len(result['calls']) == 1, result
        assert state.get('dialogue_admission') == 'initial' and state.get('dialogue_page') is not None, state
        assert state['dialogue_page']['keys'] == [0x40A2, 0x3551], state['dialogue_page']
        assert state.get('dialogue_delivery').active and not presentation.closed, presentation
        assert presentation.content is state['dialogue_page'], presentation
        assert gameplay_signature() == result['baseline'], (result['baseline'], gameplay_signature())
        result['ablation_event'] = snapshot('ablation-clear-edge-kept-live-page')
        result['refused_without_mutation'] = True
        for restore in tuple(restore_hooks):
            restore()
        restore_hooks.clear()
        result['restored'] = presentation.receive == ablation_original_receive
        assert result['restored'], presentation.receive
        click_dismiss('c054-dismissal-after-exact-edge-restore')
        later(c054_ablation_dismissed)

    def c054_ablation_dismissed():
        nonlocal source_read_patch, source_read_original
        result = c054_result['clear_edge_ablation']
        event = assert_dismissed('restored-edge-dismissal-cleared', result['baseline'])
        result['restored_dismissal'] = event
        c054_result['source_failure_baseline'] = gameplay_signature()
        scripts_pak = inspect.getclosurevars(start_command).nonlocals.get('scripts_pak')
        if scripts_pak is None:
            raise AssertionError('start callback lacks exact scripts PAK closure')
        member = r'scripts\\dialogs_special\\zlato_vars.scr'
        original_bytes = scripts_pak.read(member)
        lines = original_bytes.decode('cp1251').splitlines(keepends=True)
        target = 'L23_IvlisHome_HelpIvlis'
        matching = [line for line in lines
                    if len(line.partition('//')[0].split()) >= 2
                    and line.partition('//')[0].split()[1] == target]
        assert len(matching) == 1, (target, matching)
        altered_text = ''.join(line for line in lines if line != matching[0])
        altered_bytes = altered_text.encode('cp1251')
        input_dir = route_dir / 'inputs'
        assert_writable_target(input_dir, label='C054 project-local source intervention')
        input_dir.mkdir(parents=True, exist_ok=True)
        original_path = input_dir / 'zlato_vars-original.scr'
        altered_path = input_dir / 'zlato_vars-missing-required-int.scr'
        for path in (original_path, altered_path):
            assert_writable_target(path, label='C054 project-local source input')
        original_path.write_bytes(original_bytes)
        altered_path.write_bytes(altered_bytes)
        active = {'once': True}
        source_calls = []
        source_read_original = Pak.read

        def ablated_read(instance, name):
            if instance is scripts_pak and name == member and active['once']:
                active['once'] = False
                payload = altered_path.read_bytes()
                source_calls.append({'member': name, 'sha256': hashlib.sha256(payload).hexdigest(),
                                     'path': altered_path.relative_to(ROOT).as_posix()})
                return payload
            return source_read_original(instance, name)

        def restore_read():
            Pak.read = source_read_original
            if Pak.read is not source_read_original:
                raise AssertionError('Pak.read source intervention was not exactly restored')

        source_read_patch = ablated_read
        Pak.read = source_read_patch
        restore_hooks.append(restore_read)
        c054_result['required_input_intervention'] = {
            'member': member, 'target_declaration': target,
            'original_sha256': hashlib.sha256(original_bytes).hexdigest(),
            'altered_sha256': hashlib.sha256(altered_bytes).hexdigest(),
            'original_copy': original_path.relative_to(ROOT).as_posix(),
            'altered_copy': altered_path.relative_to(ROOT).as_posix(),
            'calls': source_calls}
        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'),
                     'c054-fail-required-input-on-reentry')
        later(c054_source_failure_observed, delay=500)

    def c054_source_failure_observed():
        result = c054_result['required_input_intervention']
        assert len(result['calls']) == 1 and Pak.read is source_read_patch, result
        assert state.get('dialogue_error') == 'packaged initial Kotar declarations are incomplete', state
        assert state.get('dialogue_page') is None and state.get('dialogue_index') is None, state
        assert state.get('dialogue_admission') == 'dismissed_initial', state
        assert state.get('dialogue_delivery').active is False, state
        assert ctx['presentation'].closed, ctx['presentation']
        assert gameplay_signature() == c054_result['source_failure_baseline'], (
            c054_result['source_failure_baseline'], gameplay_signature())
        result['failure_event'] = snapshot('required-source-failure-refused-without-page')
        for restore in tuple(restore_hooks):
            restore()
        restore_hooks.clear()
        assert Pak.read is source_read_original, Pak.read
        result['refused_without_page_or_gameplay_mutation'] = True
        result['restored'] = True
        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'),
                     'c054-reenter-after-required-input-restoration')
        later(c054_source_recovery_observed)
    def c054_source_recovery_observed():
        result = c054_result['required_input_intervention']
        check_stale_callbacks(callback_refs['ablation_initial'], 'stale-callbacks-after-source-recovery')
        c054_result['source_failure_and_recovery'] = True
        click_widget(live_button('Quit viewer'), 'c054-visible-quit-ablation')

    def c054_scene_begin():
        click_widget(live_button('Start admitted Kotar'), 'c054-scene-start-initial')
        later(c054_scene_initial)

    def c054_scene_initial():
        event = assert_initial_reentry('scene-invalidation-initial-page', gameplay_signature())
        assert_effect_free_initial(event)
        callback_refs['scene'] = capture_page_callbacks()
        c054_result['scene_baseline'] = gameplay_signature()
        click_dismiss('c054-scene-dismiss-before-resource-switch')
        later(c054_scene_dismissed)

    def c054_scene_dismissed():
        assert_dismissed('scene-invalidation-dismissed-before-switch', c054_result['scene_baseline'])
        click_widget(live_button('PORT_ONLY: load'), 'c054-actual-resource-scene-invalidation')
        later(c054_scene_invalidated, delay=500)

    def c054_scene_invalidated():
        if not state.get('scene_changed'):
            raise AssertionError('resource scene invalidation did not set scene_changed')
        travel = state.get('travel_status') or ''
        if 'loaded packaged destination l1_2' not in travel.casefold():
            raise AssertionError('resource scene invalidation did not load expected packaged destination: %r' % travel)
        assert state.get('current_person_owner') is None, state
        assert state.get('game_clock') is None, state
        assert state.get('current_quests') is None and state.get('current_diary') is None, state
        assert state.get('clock_after_id') is None, state
        assert state.get('dialogue_page') is None and ctx['presentation'].closed, state
        before_game = gameplay_signature()
        before_page = presentation_signature()
        for name, command in callback_refs['scene'].items():
            command()
        assert gameplay_signature() == before_game, (before_game, gameplay_signature())
        assert presentation_signature() == before_page, (before_page, presentation_signature())
        c054_result['scene_invalidation'] = {
            'scene_changed': state['scene_changed'], 'travel_status': travel,
            'stale_callbacks_refused': True, 'gameplay_unchanged_after_stale_callbacks': True,
            'presentation_unchanged_after_stale_callbacks': True}
        snapshot('resource-scene-invalidated-stale-callbacks-refused')
        click_widget(live_button('Quit viewer'), 'c054-visible-quit-scene-invalidation')

'''
source = replace_once(source, marker, helpers + marker, 'C054 helpers and route handlers')
source = replace_once(
    source,
    "    if phase == 'handoff':\n        root.after(800, lambda: guarded(begin))\n    elif phase == 'recovery':\n        root.after(800, lambda: guarded(recovery_begin))\n    else:\n        raise AssertionError('unknown real-Tk session phase: %r' % phase)\n",
    "    c054_result = {'phase': phase}\n"
    "    restore_hooks = []\n"
    "    callback_refs = {}\n"
    "    ablation_original_receive = None\n"
    "    source_read_patch = None\n"
    "    source_read_original = None\n"
    "    start_nonlocals = inspect.getclosurevars(start_command).nonlocals\n"
    "    if phase == 'c054_acceptance':\n"
    "        root.after(800, lambda: guarded(c054_acceptance_begin))\n"
    "    elif phase == 'c054_ablation':\n"
    "        root.after(800, lambda: guarded(c054_ablation_begin))\n"
    "    elif phase == 'c054_scene':\n"
    "        root.after(800, lambda: guarded(c054_scene_begin))\n"
    "    else:\n"
    "        raise AssertionError('unknown C054 real-Tk phase: %r' % phase)\n",
    'C054 phase dispatch')
source = replace_once(
    source,
    "    finally:\n        try:\n            mouse_event_up = 0x0004\n",
    "    finally:\n        for restore in tuple(restore_hooks):\n            try:\n                restore()\n            except Exception as error:\n                errors.append('intervention cleanup: %r' % (error,))\n        restore_hooks.clear()\n        try:\n            mouse_event_up = 0x0004\n",
    'intervention finally restoration')
source = replace_once(
    source,
    "        'scene_handoff_result': scene_handoff_results.get(active_scale),\n"
    "        'recovery_result': recovery_results.get(active_scale),\n",
    "        'scene_handoff_result': scene_handoff_results.get(active_scale),\n"
    "        'recovery_result': recovery_results.get(active_scale),\n"
    "        'target_process_identity': target_process_identity,\n"
    "        'c054_result': c054_result,\n",
    'C054 route receipt fields')
source = replace_once(
    source,
    "        'schema': 1, 'iteration': 1209, 'cycle': 'RE-C053 r3/G1',\n",
    "        'schema': 1, 'iteration': 1212, 'cycle': 'RE-C054 r1/G1',\n",
    'per-route iteration metadata')
old_runner = '''try:
    for active_scale in (1, 2):
        session_phase = 'handoff'
        active_route = 'scene-handoff-scale%d' % active_scale
        foreground_return_hwnd = int(restore_user32.GetForegroundWindow() or 0)
        input_play.main([
            '--play', 'l1_3', '--scale', str(active_scale),
            '--output', str(OUT / (active_route + '-render'))])
        current = route_evidence[active_route]
        if (not current['clean_exit'] or not current['mainloop_returned']
                or not current['root_destroyed_after_return']
                or not current['cursor_restored']
                or not current['foreground_restored']):
            raise AssertionError('scene-handoff Tk route did not satisfy cleanup: %r' % current)

        session_phase = 'recovery'
        active_route = 'recovery-scale%d' % active_scale
        foreground_return_hwnd = int(restore_user32.GetForegroundWindow() or 0)
        input_play.main([
            '--play', 'l1_3', '--scale', str(active_scale),
            '--output', str(OUT / (active_route + '-render'))])
        current = route_evidence[active_route]
        if (not current['clean_exit'] or not current['mainloop_returned']
                or not current['root_destroyed_after_return']
                or not current['cursor_restored']
                or not current['foreground_restored']):
            raise AssertionError('fresh recovery Tk route did not satisfy cleanup: %r' % current)
finally:
    tkinter.Button.__init__ = old_button_init
    tkinter.Tk.mainloop = old_mainloop
'''
new_runner = '''try:
    for active_scale in (1, 2):
        for session_phase, suffix in (
                ('c054_acceptance', 'viewer-scale%d'),
                ('c054_ablation', 'ablation-scale%d'),
                ('c054_scene', 'scene-invalidation-scale%d')):
            active_route = suffix % active_scale
            foreground_return_hwnd = int(restore_user32.GetForegroundWindow() or 0)
            input_play.main([
                '--play', 'l1_3', '--scale', str(active_scale),
                '--output', str(OUT / (active_route + '-render'))])
            current = route_evidence[active_route]
            if (not current['clean_exit'] or not current['mainloop_returned']
                    or not current['root_destroyed_after_return']
                    or not current['cursor_restored']
                    or not current['foreground_restored']):
                raise AssertionError('C054 Tk route did not satisfy clean exit: %r' % current)
            assert current['target_process_identity']['pid'] == current['target_process_identity']['window_pid']
            assert current['input_events'], (active_route, current)
            assert all(row['target_pid'] == current['target_process_identity']['pid']
                       and row['target_hwnd'] == current['target_process_identity']['hwnd']
                       for row in current['input_events'] if row['kind'] == 'mouse_click'), current['input_events']
            first = next(event for event in current['events']
                         if 'initial-page' in event['name'] or event['name'] == 'initial-kotar-before-dismissal')
            realized = first['display_size']
            assert tuple(realized) == (1024 // active_scale, 768 // active_scale), (active_route, realized)
            current['realized_canvas_size'] = realized
            current['realized_scale'] = 1024 // realized[0]
            backend = audio_backends.get(active_route)
            if backend is None:
                raise AssertionError('%s has no actual configured audio backend' % active_route)
            deadline = time.monotonic() + 5
            processes = list(getattr(backend, '_processes', ()))
            while time.monotonic() < deadline and len(backend.results) < len(processes):
                time.sleep(0.05)
            current['audio_workers'] = [
                {'pid': process.pid, 'returncode': process.poll()}
                for process in processes]
            current['audio_worker_results'] = list(backend.results)
            if any(row['returncode'] is None for row in current['audio_workers']):
                raise AssertionError('audio worker remains live after viewer teardown: %r' % current['audio_workers'])
            receipt_path = OUT / (active_route + '-postrun.json')
            assert_writable_target(receipt_path, label='C054 route receipt')
            receipt_path.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding='utf-8')
finally:
    tkinter.Button.__init__ = old_button_init
    tkinter.Tk.mainloop = old_mainloop
'''
source = replace_once(source, old_runner, new_runner, 'C054 six-route runner')
source = replace_once(
    source,
    "for scale in (1, 2):\n    handoff = scene_handoff_results[scale]\n",
    "for scale in ((1, 2) if any(run['session_phase'] == 'handoff' for run in route_evidence.values()) else ()):\n    handoff = scene_handoff_results[scale]\n",
    'disable C053-only assertions')
source = replace_once(
    source,
    "    'schema': 1,\n    'iteration': 1209,\n    'cycle': 'RE-C053 r3/G1',\n",
    "    'schema': 1,\n    'iteration': 1212,\n    'cycle': 'RE-C054 r1/G1',\n",
    'manifest iteration metadata')
source = replace_once(
    source,
    "    'mode': 'PORT_ONLY_REAL_TK_FINAL_COMPOSED_CLOCK_MATRIX',\n",
    "    'mode': 'PORT_ONLY_REAL_TK_C054_DIALOGUE_DISMISSAL_MATRIX',\n",
    'manifest mode')
source = replace_once(
    source,
    "    'scope': ('Full final two-scale causal, native-clock-oracle, scene-invalidation '\n"
    "              'and recovery matrix: invalidation, immutable-record preservation, '\n"
    "              'held diary, supported dialogue and fresh L1_3 recovery; not native gameplay or cadence.'),\n",
    "    'scope': ('Two-scale actual-pointer C054 initial-page dismissal/re-entry, later reply and earned close, '\n"
    "              'clear-edge ablation/restoration, required-source refusal/recovery, resource-scene invalidation, '\n"
    "              'callback safety, HWND/PID-bound inputs and clean viewer exit; PORT_ONLY, not native gameplay.'),\n",
    'manifest scope')
source = replace_once(
    source,
    "    'scene_handoff': scene_handoff_results,\n"
    "    'fresh_l1_3_recovery': recovery_results,\n",
    "    'scene_handoff': scene_handoff_results,\n"
    "    'fresh_l1_3_recovery': recovery_results,\n"
    "    'c054_assertions': {\n"
    "        'both_scales': True,\n"
    "        'two_same_session_dismissal_reentries': True,\n"
    "        'cancelled_initial_page_has_no_script_item_quest_or_diary_effect': True,\n"
    "        'later_reply_and_earned_diary_close_preserved': True,\n"
    "        'retained_repeat_semantics_preserved': True,\n"
    "        'clear_edge_ablation_restored_and_retried_same_session': True,\n"
    "        'required_source_failure_refused_and_restored_same_session': True,\n"
    "        'scene_changed_and_stale_callbacks_refused': True,\n"
    "        'pre_input_hwnd_pid_and_pointer_receipts': True,\n"
    "        'original_tk_mainloop_returned_and_root_destroyed': True,\n"
    "        'cursor_and_foreground_restored': True,\n"
    "        'all_attributable_audio_workers_terminated': True,\n"
    "        'native_game_or_dxwnd_launched': False,\n"
    "    },\n",
    'C054 acceptance summary')
source = replace_once(
    source,
    "            'replay/input_play.py', 'replay/quest_registration.py',\n"
    "            'replay/game_clock.py', 'replay/cs_dialogue.py',\n"
    "            'replay/dialogue_entry.py', 'replay/ui_panel.py')},\n",
    "            'replay/input_play.py', 'replay/quest_registration.py',\n"
    "            'replay/game_clock.py', 'replay/cs_dialogue.py',\n"
    "            'replay/dialogue_entry.py', 'replay/ui_panel.py',\n"
    "            'replay/dialogue_delivery.py', 'replay/interaction.py',\n"
    "            'replay/pak_reader.py')},\n",
    'C054 source pins')
source = replace_once(
    source,
    "    'base_harness': 'runs/iteration1208-c053-scene-recovery/viewer_verify.py',\n"
    "    'base_harness_sha256': sha256(ROOT / 'runs' / 'iteration1208-c053-scene-recovery' /\n"
    "                                   'viewer_verify.py'),\n",
    "    'base_harness': 'runs/iteration1209-c053-final-matrix-retry/viewer_verify.py',\n"
    "    'base_harness_sha256': sha256(ROOT / 'runs' / 'iteration1209-c053-final-matrix-retry' /\n"
    "                                   'viewer_verify.py'),\n",
    'retained base provenance')
old_assertions = """    'assertions': {
        'empty_before_progression': True,
        'ordinary_supported_dialogue_choices': True,
        'clock_held_before_and_during_ordinary_progression': True,
        'existing_poll_timer_continued_while_held': True,
        'held_diary_date_matches_live_clock': True,
        'resume_preserved_earned_diary_date': True,
        'live_queue_drained': True,
        'earned_root_key_and_date': True,
        'stage_key': 483,
        'visible_text_matches_native_capture_and_sdb': True,
        'keyboard_j_open': True,
        'keyboard_journal_reopen': True,
        'both_scales': True,
        'scene_invalidation_cleared_clock_and_diary': True,
        'disabled_stale_control_refused': True,
        'old_earned_records_unchanged': True,
        'fresh_l1_3_initialization_recovered': True,
        'journal_empty_and_dialogue_continuation': True,
        'native_game_or_dxwnd_launched': False,
    },
"""
new_assertions = """    'assertions': {
        'both_scales': True,
        'two_same_session_dismissal_reentries': True,
        'initial_dismissal_did_not_mutate_gameplay_state': True,
        'later_reply_and_earned_diary_close_preserved': True,
        'retained_repeat_semantics_preserved': True,
        'clear_edge_ablation_restored_same_session': True,
        'required_source_failure_refused_then_recovered': True,
        'scene_changed_and_stale_callbacks_refused': True,
        'pre_input_hwnd_pid_bound_actual_pointer_actions': True,
        'mainloop_return_root_destroyed_cursor_foreground_restored': True,
        'audio_workers_terminated_after_viewer_exit': True,
        'native_game_or_dxwnd_launched': False,
    },
"""
source = replace_once(source, old_assertions, new_assertions, 'C054 assertion list')
source = replace_once(
    source,
    "manifest_path = OUT / 'manifest.json'\n",
    "manifest['runs'] = route_evidence\n"
    "manifest['c054_route_results'] = {key: value.get('c054_result', {})\n"
    "                                   for key, value in route_evidence.items()}\n"
    "manifest_path = OUT / 'manifest.json'\n",
    'C054 route result manifest')
source = replace_once(
    source,
    "                  'expected_visible_entry': expected_text,\n"
    "                  'independent_oracle': oracle},\n",
    "                  'expected_visible_entry': expected_text,\n"
    "                  'independent_oracle': oracle,\n"
    "                  'c054_assertions': manifest['assertions']},\n",
    'C054 final summary')

harness_path = OUT / 'viewer_verify.py'
assert_writable_target(harness_path, label='C054 retained Tk harness')
harness_path.write_text(source, encoding='utf-8', newline='\n')
compile(source, str(harness_path), 'exec')
print({'harness': harness_path.relative_to(ROOT).as_posix(),
       'sha256': hashlib.sha256(harness_path.read_bytes()).hexdigest(),
       'bytes': harness_path.stat().st_size,
       'base': BASE.relative_to(ROOT).as_posix(),
       'base_sha256': hashlib.sha256(BASE.read_bytes()).hexdigest()})
