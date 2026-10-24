from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'runs' / 'iteration1207-c053-clock-ablation' / 'viewer_verify.py'
source = BASE.read_text(encoding='utf-8')

def replace_once(old, new):
    global source
    count = source.count(old)
    assert count == 1, (count, old[:180])
    source = source.replace(old, new, 1)

replace_once("    root.geometry('+20+20')",
             "    root.geometry('+20+0')")
replace_once("OUT = (ROOT / 'runs' / 'iteration1207-c053-clock-ablation').resolve()",
             "OUT = (ROOT / 'runs' / 'iteration1208-c053-scene-recovery').resolve()")
replace_once("active_route = None\nroute_evidence = {}\n",
             "active_route = None\nactive_scale = None\nsession_phase = None\nroute_evidence = {}\n"
             "session_handoff_records = {}\nscene_handoff_results = {}\nrecovery_results = {}\n")
replace_once("    state = ctx['state']\n    events = []\n",
             "    state = ctx['state']\n    phase = session_phase\n    events = []\n")
replace_once("    original_hold = None\n",
             "    original_hold = None\n    stale_clock_button = None\n")
replace_once("            'clock_active': (None if state.get('game_clock') is None else\n"
             "                             state['game_clock'].active),\n",
             "            'clock_active': (None if state.get('game_clock') is None else\n"
             "                             state['game_clock'].active),\n"
             "            'scene_changed': state.get('scene_changed'),\n"
             "            'travel_status': state.get('travel_status'),\n")
old_closed_callback = '''    def earned_journal_reopened_closed():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal should be closed before retained repeat')
        start_retained_repeat()
'''
new_handoff_callbacks = '''    def earned_journal_reopened_closed():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal should be closed before resource handoff')
        begin_scene_handoff()

    def begin_scene_handoff():
        nonlocal stale_clock_button
        if not ctx['presentation'].closed:
            raise AssertionError('ordinary dialogue must close before scene handoff')
        diary = state.get('current_diary')
        clock = state.get('game_clock')
        if diary is None or clock is None:
            raise AssertionError('earned diary and live clock required before handoff')
        roots = [asdict(row) for row in diary.roots]
        if len(roots) != 1 or roots[0]['key'] != 482 or roots[0]['children'] != (483,):
            raise AssertionError('pre-handoff earned diary does not match the accepted root')
        session_handoff_records[active_scale] = {
            'diary_object': diary,
            'diary_roots': roots,
            'clock_object': clock,
            'clock_snapshot': list(clock.snapshot()),
        }
        snapshot('before-resource-scene-handoff')
        stale_clock_button = live_button('Hold calculated clock (PORT_ONLY)')
        click_widget(live_button('PORT_ONLY: load'), 'actual-resource-scene-handoff')
        later(check_resource_handoff, delay=300)

    def old_diary_snapshot():
        retained = session_handoff_records[active_scale]['diary_object']
        return [asdict(row) for row in retained.roots]

    def clock_control_status():
        pending = [root]
        while pending:
            widget = pending.pop()
            try:
                text = str(widget.cget('text'))
                if text.startswith('Calculated clock'):
                    return text
            except (tkinter.TclError, TypeError):
                pass
            try:
                pending.extend(widget.winfo_children())
            except tkinter.TclError:
                pass
        raise AssertionError('calculated-clock status label not found')

    def check_resource_handoff():
        retained = session_handoff_records[active_scale]
        if not state['scene_changed'] or 'destination l1_2' not in state['travel_status'].casefold():
            raise AssertionError('ordinary travel control did not load packaged L1_2 resource scene: %r %r'
                                 % (state['scene_changed'], state['travel_status']))
        if (state.get('game_clock') is not None or state.get('current_quests') is not None
                or state.get('current_diary') is not None):
            raise AssertionError('scene handoff retained an invalidated L1_3 session')
        if state.get('clock_after_id') is not None:
            raise AssertionError('invalidated session clock timer did not stop')
        if old_diary_snapshot() != retained['diary_roots']:
            raise AssertionError('scene handoff mutated retained immutable diary records')
        if list(retained['clock_object'].snapshot()) != retained['clock_snapshot']:
            raise AssertionError('scene handoff mutated the retained immutable clock value')
        status = clock_control_status()
        button_text = str(stale_clock_button.cget('text'))
        button_state = str(stale_clock_button.cget('state'))
        if ('unavailable' not in status or button_text != 'Calculated clock unavailable'
                or button_state != 'disabled'):
            raise AssertionError('stale clock controls did not refuse outside L1_3: %r'
                                 % (status, button_text, button_state))
        scene_handoff_results[active_scale] = {
            'scene_changed': state['scene_changed'],
            'travel_status': state['travel_status'],
            'invalidated_clock_is_none': state.get('game_clock') is None,
            'invalidated_quests_are_none': state.get('current_quests') is None,
            'invalidated_diary_is_none': state.get('current_diary') is None,
            'clock_timer_stopped': state.get('clock_after_id') is None,
            'stale_status_text': status,
            'stale_button_text': button_text,
            'stale_button_state': button_state,
            'pre_handoff_diary_roots': retained['diary_roots'],
            'post_handoff_diary_roots': old_diary_snapshot(),
            'retained_diary_unchanged': True,
            'retained_clock_snapshot': retained['clock_snapshot'],
            'retained_clock_unchanged': True,
        }
        snapshot('resource-scene-invalidated-controls-unavailable')
        click_widget(stale_clock_button, 'physical-click-disabled-stale-clock-control')
        later(verify_stale_control_refusal, delay=200)

    def verify_stale_control_refusal():
        retained = session_handoff_records[active_scale]
        if (state.get('game_clock') is not None or state.get('current_diary') is not None
                or state.get('current_quests') is not None
                or state.get('clock_after_id') is not None):
            raise AssertionError('disabled stale-control click recreated the invalidated session')
        if str(stale_clock_button.cget('state')) != 'disabled':
            raise AssertionError('stale clock button became enabled after physical input')
        if 'unavailable' not in clock_control_status():
            raise AssertionError('stale clock status stopped refusing the missing session')
        if old_diary_snapshot() != retained['diary_roots']:
            raise AssertionError('stale-control click mutated prior earned diary records')
        scene_handoff_results[active_scale].update({
            'physical_stale_control_click_recorded': True,
            'clock_still_none_after_click': state.get('game_clock') is None,
            'clock_timer_still_stopped_after_click': state.get('clock_after_id') is None,
            'diary_still_invalidated_after_click': state.get('current_diary') is None,
            'old_records_unchanged_after_click': True,
        })
        snapshot('stale-clock-control-click-refused')
        click_widget(live_button('Quit viewer'), 'visible-quit-after-resource-handoff')

    def recovery_begin():
        retained = session_handoff_records[active_scale]
        clock = state.get('game_clock')
        diary = state.get('current_diary')
        quests = state.get('current_quests')
        if (clock is None or not clock.active or diary is None or quests is None
                or state['scene_changed']):
            raise AssertionError('ordinary fresh L1_3 initialization did not recover a live session')
        if clock is retained['clock_object']:
            raise AssertionError('fresh L1_3 session reused the invalidated clock object')
        roots = [asdict(row) for row in diary.roots]
        if roots:
            raise AssertionError('fresh session unexpectedly carried prior earned diary roots')
        if old_diary_snapshot() != retained['diary_roots']:
            raise AssertionError('fresh recovery mutated prior immutable diary records')
        button = live_button('Hold calculated clock (PORT_ONLY)')
        if str(button.cget('state')) != 'normal':
            raise AssertionError('fresh L1_3 session did not re-enable its ordinary clock control')
        recovery_results[active_scale] = {
            'fresh_l1_3_live_session': True,
            'fresh_clock_active': bool(clock.active),
            'fresh_clock_is_distinct': True,
            'fresh_diary_roots': roots,
            'fresh_session_clock_snapshot': list(clock.snapshot()),
            'fresh_clock_button_state': str(button.cget('state')),
            'old_records_unchanged_after_recovery': True,
            'journal_empty': False,
            'dialogue_choices': [],
            'initial_dialogue_continued': False,
        }
        snapshot('fresh-l1_3-session-after-supported-initialization')
        send_j('open-recovered-empty-journal')
        later(recovery_journal_opened)

    def recovery_journal_opened():
        if journal_text() != 'No registered storyline quests in this session.':
            raise AssertionError('fresh recovery Journal did not start empty')
        recovery_results[active_scale]['journal_empty'] = True
        journal_events.append(journal_capture('recovered-session-empty-journal'))
        click_widget(live_button('Close journal'), 'close-recovered-empty-journal')
        later(recovery_begin_dialogue)

    def recovery_begin_dialogue():
        click_widget(live_button('Start admitted Kotar'), 'start-kotar-after-supported-recovery')
        later(recovery_initial_page)

    def recovery_initial_page():
        page = state['dialogue_page']
        if page['keys'] != [0x40A2, 0x3551]:
            raise AssertionError('fresh L1_3 dialogue admission changed: %r' % page)
        snapshot('recovered-session-initial-kotar-page')
        choose(0x3551, recovery_second_page)

    def recovery_second_page():
        page = state['dialogue_page']
        if page['keys'] != [0x31A7, 0x3AAD, 0x31AD]:
            raise AssertionError('supported first reply did not continue dialogue: %r' % page)
        snapshot('recovered-session-phrase-31a7')
        choose(0x31AD, recovery_third_page)

    def recovery_third_page():
        page = state['dialogue_page']
        if page['keys'] != [0x31B3, 0x31B4, 0x3AAD]:
            raise AssertionError('supported 31AD reply did not continue dialogue: %r' % page)
        snapshot('recovered-session-phrase-31b3')
        choose(0x31B4, recovery_fourth_page)

    def recovery_fourth_page():
        page = state['dialogue_page']
        if page['keys'] != [0x52, 0x31B7, 0x3AAD]:
            raise AssertionError('supported 31B4 continuation did not reach phrase 0x52: %r' % page)
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('recovered L1_3 session clock did not remain active')
        if old_diary_snapshot() != session_handoff_records[active_scale]['diary_roots']:
            raise AssertionError('recovered dialogue mutated prior immutable diary records')
        recovery_results[active_scale]['dialogue_choices'] = [item['choice'] for item in button_events]
        recovery_results[active_scale]['initial_dialogue_continued'] = True
        recovery_results[active_scale]['old_records_unchanged_after_dialogue'] = True
        snapshot('recovered-session-phrase-0052')
        click_widget(live_button('Quit viewer'), 'visible-quit-after-l1-3-recovery')
'''
replace_once(old_closed_callback, new_handoff_callbacks)
replace_once("    def begin():\n        send_j('open-empty-journal-key')\n        later(empty_journal_opened)\n",
             "    def begin():\n        send_j('open-empty-journal-key')\n        later(empty_journal_opened)\n")
replace_once("    root.after(800, lambda: guarded(begin))\n",
             "    if phase == 'handoff':\n"
             "        root.after(800, lambda: guarded(begin))\n"
             "    elif phase == 'recovery':\n"
             "        root.after(800, lambda: guarded(recovery_begin))\n"
             "    else:\n"
             "        raise AssertionError('unknown real-Tk session phase: %r' % phase)\n")
replace_once("        'route': active_route,\n        'requested_scale': active_scale,\n",
             "        'route': active_route,\n        'session_phase': phase,\n        'requested_scale': active_scale,\n")
replace_once("        'ablation_result': ablation_result,\n",
             "        'ablation_result': ablation_result,\n"
             "        'scene_handoff_result': scene_handoff_results.get(active_scale),\n"
             "        'recovery_result': recovery_results.get(active_scale),\n")
old_top_loop = '''try:
    for active_scale in (1, 2):
        active_route = 'clock-ablation-scale%d' % active_scale
        foreground_return_hwnd = int(restore_user32.GetForegroundWindow() or 0)
        input_play.main([
            '--play', 'l1_3', '--scale', str(active_scale),
            '--output', str(OUT / (active_route + '-render'))])
        current = route_evidence[active_route]
        if (not current['clean_exit'] or not current['mainloop_returned']
                or not current['root_destroyed_after_return']
                or not current['cursor_restored']
                or not current['foreground_restored']):
            raise AssertionError('Tk route did not satisfy cleanup: %r' % current)
finally:
'''
new_top_loop = '''try:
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
'''
replace_once(old_top_loop, new_top_loop)
replace_once("for route, run in route_evidence.items():\n    assert run['clean_exit'] and run['mainloop_returned'], (route, run)\n",
             "for route, run in route_evidence.items():\n"
             "    assert run['clean_exit'] and run['mainloop_returned'], (route, run)\n")
replace_once("for route, run in route_evidence.items():\n    assert run['clean_exit'] and run['mainloop_returned'], (route, run)\n",
             "for route, run in route_evidence.items():\n"
             "    if run['session_phase'] != 'handoff':\n"
             "        continue\n"
             "    assert run['clean_exit'] and run['mainloop_returned'], (route, run)\n")
replace_once("for route, run in route_evidence.items():\n    assert run['ablation_result']['calendar_advanced'] is True, (route, run)\n",
             "for route, run in route_evidence.items():\n"
             "    if run['session_phase'] != 'handoff':\n"
             "        continue\n"
             "    assert run['ablation_result']['calendar_advanced'] is True, (route, run)\n")
replace_once("oracle = {\n",
             "for scale in (1, 2):\n"
             "    handoff = scene_handoff_results[scale]\n"
             "    recovery = recovery_results[scale]\n"
             "    assert handoff['invalidated_clock_is_none'] and handoff['clock_timer_stopped'], handoff\n"
             "    assert handoff['invalidated_diary_is_none'] and handoff['invalidated_quests_are_none'], handoff\n"
             "    assert handoff['stale_button_state'] == 'disabled', handoff\n"
             "    assert handoff['physical_stale_control_click_recorded'] and handoff['clock_still_none_after_click'], handoff\n"
             "    assert handoff['retained_diary_unchanged'] and handoff['old_records_unchanged_after_click'], handoff\n"
             "    assert recovery['fresh_l1_3_live_session'] and recovery['fresh_clock_is_distinct'], recovery\n"
             "    assert recovery['fresh_diary_roots'] == [] and recovery['journal_empty'], recovery\n"
             "    assert recovery['initial_dialogue_continued'] and recovery['old_records_unchanged_after_dialogue'], recovery\n"
             "    recovery_route = route_evidence['recovery-scale%d' % scale]\n"
             "    initial = next(event for event in recovery_route['events']\n"
             "                   if event['name'] == 'fresh-l1_3-session-after-supported-initialization')\n"
             "    recovery_route['realized_canvas_size'] = initial['display_size']\n"
             "    recovery_route['realized_scale'] = 1024 // initial['display_size'][0]\n"
             "    assert [item['choice'] for item in recovery_route['choices']] == ['0x3551', '0x31ad', '0x31b4'], recovery_route\n\n"
             "oracle = {\n")
replace_once("'schema': 1, 'iteration': 1207, 'cycle': 'RE-C053 r3/G1',",
             "'schema': 1, 'iteration': 1208, 'cycle': 'RE-C053 r3/G1',")
replace_once("    'iteration': 1206,\n    'cycle': 'RE-C053 r2/G1',",
             "    'iteration': 1208,\n    'cycle': 'RE-C053 r3/G1',")
replace_once("'PORT_ONLY_REAL_TK_CLOCK_ABLATION_AND_RETRY'",
             "'PORT_ONLY_REAL_TK_SCENE_INVALIDATION_AND_RECOVERY'")
replace_once("'Visible calculated-clock control ablation and exact same-session '",
             "'Ordinary resource-scene invalidation, disabled stale-clock refusal, '")
replace_once("'restoration/retry, unrelated-state invariants, then held-diary Kotar '",
             "'immutable earned-record preservation and fresh L1_3 recovery, plus '")
replace_once("'progression at fitted scales; not native world execution.'),",
             "'held-diary consumer and dialogue continuation at fitted scales; not native world execution.'),")
replace_once("    'causal_ablation': True,\n    'same_session_restore_and_retry': True,\n    'clock_only_state_invariants': True,",
             "    'causal_ablation': True,\n    'same_session_restore_and_retry': True,\n    'clock_only_state_invariants': True,\n"
             "    'scene_handoff': scene_handoff_results,\n"
             "    'fresh_l1_3_recovery': recovery_results,\n")
replace_once("        'both_scales': True,\n        'native_game_or_dxwnd_launched': False,",
             "        'both_scales': True,\n"
             "        'scene_invalidation_cleared_clock_and_diary': True,\n"
             "        'disabled_stale_control_refused': True,\n"
             "        'old_earned_records_unchanged': True,\n"
             "        'fresh_l1_3_initialization_recovered': True,\n"
             "        'journal_empty_and_dialogue_continuation': True,\n"
             "        'native_game_or_dxwnd_launched': False,")
replace_once("'runs/iteration1206-c053-held-diary/viewer_verify.py',",
             "'runs/iteration1207-c053-clock-ablation/viewer_verify.py',")
replace_once("ROOT / 'runs' / 'iteration1206-c053-held-diary' /\n                                   'viewer_verify.py'",
             "ROOT / 'runs' / 'iteration1207-c053-clock-ablation' /\n                                   'viewer_verify.py'")
replace_once("Iteration1207 clock-ablation consumer route timed out",
             "Iteration1208 scene-invalidation/recovery route timed out")
TARGET = OUT / 'viewer_verify.py'
TARGET.write_text(source, encoding='utf-8')
compile(source, str(TARGET), 'exec')
print({'target': TARGET.relative_to(ROOT).as_posix(),
       'sha256': hashlib.sha256(TARGET.read_bytes()).hexdigest(),
       'base_sha256': hashlib.sha256(BASE.read_bytes()).hexdigest(),
       'bytes': TARGET.stat().st_size})
