from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'runs' / 'iteration1206-c053-held-diary' / 'viewer_verify.py'
source = BASE.read_text(encoding='utf-8')

def replace_once(old, new):
    global source
    count = source.count(old)
    assert count == 1, (count, old[:180])
    source = source.replace(old, new, 1)

replace_once("OUT = (ROOT / 'runs' / 'iteration1206-c053-held-diary').resolve()",
             "OUT = (ROOT / 'runs' / 'iteration1207-c053-clock-ablation').resolve()")
replace_once("    held_clock_snapshot = None\n    held_poll_receipts = []\n",
             "    held_clock_snapshot = None\n    held_poll_receipts = []\n"
             "    restored_hold_poll_receipts = []\n"
             "    ablation_calls = []\n"
             "    ablation_result = {}\n"
             "    hold_class = None\n"
             "    original_hold = None\n")
replace_once("            'clock_active': (None if state.get('game_clock') is None else\n"
             "                             state['game_clock'].active),\n",
             "            'clock_active': (None if state.get('game_clock') is None else\n"
             "                             state['game_clock'].active),\n"
             "            'camera_state': {\n"
             "                'viewport_offset': (None if ctx.get('viewport') is None else\n"
             "                                    ctx['viewport'].get('offset')),\n"
             "                'movement_camera': (None if ctx.get('movement') is None else\n"
             "                                    ctx['movement'].camera),\n"
             "            },\n")
old_clock_phases = '''    def initial_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x40A2, 0x3551], page
        snapshot('initial-page-running')
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('ordinary dialogue did not expose a running session clock')
        click_widget(live_button('Hold calculated clock (PORT_ONLY)'),
                     'hold-before-ordinary-kotar-progression')
        later(begin_held_poll, delay=250)

    def begin_held_poll():
        nonlocal held_clock_snapshot
        held = state.get('game_clock')
        if held is None or held.active:
            raise AssertionError('visible hold control did not suspend the live session clock')
        held_clock_snapshot = tuple(held.snapshot())
        snapshot('held-clock-before-progression')
        root.after(75, lambda: guarded(check_held_poll))
    def check_held_poll():
        clock = state.get('game_clock')
        if clock is None or clock.active:
            raise AssertionError('held session clock resumed before diary enqueue')
        held_poll_receipts.append({
            'after_id': state.get('clock_after_id'),
            'snapshot': list(clock.snapshot()),
        })
        if len(held_poll_receipts) < 6:
            root.after(75, lambda: guarded(check_held_poll))
            return
        ids = [row['after_id'] for row in held_poll_receipts]
        if len(set(ids)) < 2:
            raise AssertionError('existing clock timer did not continue polling while held')
        if any(tuple(row['snapshot']) != held_clock_snapshot
               for row in held_poll_receipts):
            raise AssertionError('live held clock words changed before dialogue choices')
        choose(0x3551, second_page)
'''
new_clock_phases = '''    def initial_page():
        nonlocal hold_class, original_hold
        page = state['dialogue_page']
        assert page['keys'] == [0x40A2, 0x3551], page
        baseline = snapshot('initial-page-running')
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('ordinary dialogue did not expose a running session clock')
        hold_class = type(clock)
        original_hold = hold_class.hold_at
        ablation_result['before_snapshot'] = list(clock.snapshot())
        ablation_result['before_after_id'] = state.get('clock_after_id')

        def ablated_hold_at(instance, tick_ms):
            ablation_calls.append({
                'tick_ms': int(tick_ms),
                'snapshot': list(instance.snapshot()),
                'was_active': bool(instance.active),
            })
            return instance

        hold_class.hold_at = ablated_hold_at
        ablation_button = live_button('Hold calculated clock (PORT_ONLY)')
        click_widget(ablation_button, 'ablation-hold-control-stop-edge')
        later(check_ablation_effect, delay=700)

    def check_ablation_effect():
        try:
            clock = state.get('game_clock')
            if len(ablation_calls) != 1:
                raise AssertionError('visible hold input did not invoke exactly one ablated stop edge')
            if clock is None or not clock.active:
                raise AssertionError('ablation unexpectedly stopped or removed the live clock')
            after = tuple(clock.snapshot())
            before = tuple(ablation_result['before_snapshot'])
            if after == before:
                raise AssertionError('ablation did not make the live calendar advance')
            after_id = state.get('clock_after_id')
            if after_id == ablation_result['before_after_id']:
                raise AssertionError('ordinary timer polling did not remain live during ablation')
            ablation_result.update({
                'calendar_advanced': True,
                'after_snapshot': list(after),
                'after_id': after_id,
                'active_during_ablation': True,
                'only_hold_at_call_suppressed': True,
            })
            snapshot('clock-running-after-stop-edge-ablation')
        finally:
            hold_class.hold_at = original_hold
            ablation_result['exact_hold_at_restored'] = (hold_class.hold_at is original_hold)
        click_widget(live_button('Hold calculated clock (PORT_ONLY)'),
                     'visible-hold-after-exact-connection-restore')
        later(verify_restored_hold, delay=250)

    def compare_nonclock_state(name, event):
        baseline = events[0]
        fields = ('script_state', 'owner', 'owner_ref1019_count', 'owner_money',
                  'quest_pending', 'quest_roots', 'diary_roots',
                  'delivery_generation', 'delivery_active',
                  'presentation_cached_id', 'presentation_mirror_id',
                  'presentation_closed', 'camera_state')
        changed = {field: (baseline[field], event[field]) for field in fields
                   if baseline[field] != event[field]}
        if changed:
            raise AssertionError('%s changed unrelated state during clock-only control: %r'
                                 % (name, changed))
        ablation_result[name] = {'unchanged_fields': list(fields),
                                 'camera_state': event['camera_state']}

    def verify_restored_hold():
        nonlocal held_clock_snapshot
        clock = state.get('game_clock')
        if clock is None or clock.active:
            raise AssertionError('restored visible hold control did not stop the same session clock')
        held_clock_snapshot = tuple(clock.snapshot())
        event = snapshot('restored-hold-before-dialogue-progression')
        compare_nonclock_state('restored_hold_state_invariants', event)
        root.after(75, lambda: guarded(sample_restored_hold))

    def sample_restored_hold():
        clock = state.get('game_clock')
        if clock is None or clock.active:
            raise AssertionError('restored hold did not persist during existing timer polling')
        restored_hold_poll_receipts.append({
            'after_id': state.get('clock_after_id'),
            'snapshot': list(clock.snapshot()),
        })
        if len(restored_hold_poll_receipts) < 3:
            root.after(75, lambda: guarded(sample_restored_hold))
            return
        ids = [row['after_id'] for row in restored_hold_poll_receipts]
        if len(set(ids)) < 2 or any(row['snapshot'] != list(held_clock_snapshot)
                                    for row in restored_hold_poll_receipts):
            raise AssertionError('restored hold did not preserve calendar while the timer polled')
        click_widget(live_button('Resume calculated clock (PORT_ONLY)'),
                     'resume-for-clock-only-invariant')
        later(verify_clock_only_resume, delay=250)

    def verify_clock_only_resume():
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('visible resume did not restore the same live session clock')
        event = snapshot('resumed-before-dialogue-progression')
        compare_nonclock_state('resume_state_invariants', event)
        click_widget(live_button('Hold calculated clock (PORT_ONLY)'),
                     'rehold-before-ordinary-kotar-progression')
        later(begin_held_poll, delay=250)

    def begin_held_poll():
        nonlocal held_clock_snapshot
        held = state.get('game_clock')
        if held is None or held.active:
            raise AssertionError('restored visible hold did not re-hold before ordinary progression')
        held_clock_snapshot = tuple(held.snapshot())
        snapshot('held-clock-before-progression')
        root.after(75, lambda: guarded(check_held_poll))

    def check_held_poll():
        clock = state.get('game_clock')
        if clock is None or clock.active:
            raise AssertionError('held session clock resumed before diary enqueue')
        held_poll_receipts.append({
            'after_id': state.get('clock_after_id'),
            'snapshot': list(clock.snapshot()),
        })
        if len(held_poll_receipts) < 6:
            root.after(75, lambda: guarded(check_held_poll))
            return
        ids = [row['after_id'] for row in held_poll_receipts]
        if len(set(ids)) < 2:
            raise AssertionError('existing clock timer did not continue polling while held')
        if any(tuple(row['snapshot']) != held_clock_snapshot
               for row in held_poll_receipts):
            raise AssertionError('live held clock words changed before dialogue choices')
        compare_nonclock_state('held_before_dialogue_state_invariants',
                               next(event for event in events
                                    if event['name'] == 'held-clock-before-progression'))
        choose(0x3551, second_page)
'''
replace_once(old_clock_phases, new_clock_phases)
replace_once("        'held_poll_receipts': held_poll_receipts,\n",
             "        'held_poll_receipts': held_poll_receipts,\n"
             "        'restored_hold_poll_receipts': restored_hold_poll_receipts,\n"
             "        'ablation_calls': ablation_calls,\n"
             "        'ablation_result': ablation_result,\n")
replace_once("'schema': 1, 'iteration': 1206, 'cycle': 'RE-C053 r2/G1',",
             "'schema': 1, 'iteration': 1207, 'cycle': 'RE-C053 r3/G1',")
replace_once("active_route = 'held-diary-scale%d' % active_scale",
             "active_route = 'clock-ablation-scale%d' % active_scale")
replace_once("'runs/iteration974-kotar-early-farewell-ui.py',",
             "'runs/iteration1206-c053-held-diary/viewer_verify.py',")
replace_once("ROOT / 'runs' /\n                                   'iteration974-kotar-early-farewell-ui.py'",
             "ROOT / 'runs' / 'iteration1206-c053-held-diary' /\n                                   'viewer_verify.py'")
replace_once("'PORT_ONLY_REAL_TK_EARNED_DIARY_CONSUMER'",
             "'PORT_ONLY_REAL_TK_CLOCK_ABLATION_AND_RETRY'")
replace_once("'Visible calculated-port diary earned through supported Kotar '",
             "'Visible calculated-clock control ablation and exact same-session '")
replace_once("'dialogue while the ordinary session clock is visibly held, then resumed; '",
             "'restoration/retry, unrelated-state invariants, then held-diary Kotar '")
replace_once("'not native world execution.'),",
             "'progression at fitted scales; not native world execution.'),")
replace_once("'runs': route_evidence,",
             "'runs': route_evidence,\n    'causal_ablation': True,\n    'same_session_restore_and_retry': True,\n    'clock_only_state_invariants': True,")
replace_once("oracle = {",
             "for route, run in route_evidence.items():\n"
             "    assert run['ablation_result']['calendar_advanced'] is True, (route, run)\n"
             "    assert run['ablation_result']['active_during_ablation'] is True, (route, run)\n"
             "    assert run['ablation_result']['exact_hold_at_restored'] is True, (route, run)\n"
             "    assert len(run['ablation_calls']) == 1, (route, run)\n"
             "    assert len(run['restored_hold_poll_receipts']) >= 3, (route, run)\n"
             "    assert run['ablation_result']['restored_hold_state_invariants']['unchanged_fields'], (route, run)\n"
             "    assert run['ablation_result']['resume_state_invariants']['unchanged_fields'], (route, run)\n\n"
             "oracle = {")
replace_once("Iteration1206 held-diary consumer route timed out",
             "Iteration1207 clock-ablation consumer route timed out")
TARGET = OUT / 'viewer_verify.py'
TARGET.write_text(source, encoding='utf-8')
compile(source, str(TARGET), 'exec')
print({'target': TARGET.relative_to(ROOT).as_posix(),
       'sha256': hashlib.sha256(TARGET.read_bytes()).hexdigest(),
       'base_sha256': hashlib.sha256(BASE.read_bytes()).hexdigest(),
       'bytes': TARGET.stat().st_size})
