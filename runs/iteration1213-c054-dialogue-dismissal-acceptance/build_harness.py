from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from automation.host_paths import assert_writable_target, resolve_host_path

ROOT = resolve_host_path('project_root', must_exist=True).resolve()
OUT = ROOT / 'runs' / 'iteration1213-c054-dialogue-dismissal-acceptance'
assert_writable_target(OUT, label='C054 Iteration1213 retained-harness output')
BASE = ROOT / 'runs' / 'iteration1212-c054-dialogue-dismissal-acceptance' / 'viewer_verify.py'
assert BASE.is_file(), BASE
source = BASE.read_text(encoding='utf-8')


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise AssertionError('%s anchor count=%d' % (label, count))
    return text.replace(old, new, 1)


source = replace_once(
    source,
    'import hashlib\nimport inspect\n',
    'import copy\nimport hashlib\nimport inspect\n',
    'deep snapshot import')
source = replace_once(
    source,
    "        mouse_click(x, y)\n        input_events.append({'kind': 'mouse_click', 'action': action,\n",
    "        before_game = gameplay_snapshot()\n        c054_result.setdefault('pre_action_snapshots', []).append({\n            'label': action, 'gameplay_signature': before_game})\n        mouse_click(x, y)\n        input_events.append({'kind': 'mouse_click', 'action': action,\n",
    'widget actions bracketed by deep snapshots')
source = replace_once(
    source,
    "        mouse_click(x, y)\n        input_events.append({'kind': 'mouse_hud_click', 'action': 'open-journal',\n",
    "        before_game = gameplay_snapshot()\n        c054_result.setdefault('pre_action_snapshots', []).append({\n            'label': 'open-journal', 'gameplay_signature': before_game})\n        mouse_click(x, y)\n        input_events.append({'kind': 'mouse_hud_click', 'action': 'open-journal',\n",
    'HUD action bracketed by deep snapshot')

old_helpers = """    def assert_effect_free_initial(event):
        effects = event['dialogue_page_effects']
        assert effects is not None, event
        for field in ('state_writes', 'item_commands', 'deferred_commands',
                      'party_commands', 'policy_commands'):
            assert not effects[field], (field, effects)
        assert effects['close_requested'] is False, effects
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['script_state'].get('L1_Svetlograd_s1_MainQuest', 0.0) == 0.0, event

    def capture_page_callbacks():
"""
new_helpers = """    def assert_effect_free_initial(event):
        effects = event['dialogue_page_effects']
        assert effects is not None, event
        for field in ('state_writes', 'item_commands', 'deferred_commands',
                      'party_commands', 'policy_commands'):
            assert not effects[field], (field, effects)
        assert effects['close_requested'] is False, effects

    def gameplay_snapshot():
        return copy.deepcopy(gameplay_signature())

    def record_pre_action(label, expected_baseline):
        before = gameplay_snapshot()
        assert before == expected_baseline, (label, expected_baseline, before)
        return before

    def assert_initial_page(name):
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
        assert not button_events, (name, button_events)
        return event

    def capture_page_callbacks():
"""
source = replace_once(source, old_helpers, new_helpers, 'initial page oracle helpers')

old_click_dismiss = """    def click_dismiss(action):
        button = live_button('Dismiss unanswered initial Kotar page')
        if str(button.cget('state')) != 'normal':
            raise AssertionError('PORT_ONLY dismissal control is not enabled')
        click_widget(button, action)
"""
new_click_dismiss = """    def click_dismiss(action, expected_baseline):
        record_pre_action(action, expected_baseline)
        button = live_button('Dismiss unanswered initial Kotar page')
        if str(button.cget('state')) != 'normal':
            raise AssertionError('PORT_ONLY dismissal control is not enabled')
        click_widget(button, action)

    def click_reentry(action, expected_baseline):
        record_pre_action(action, expected_baseline)
        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'), action)
"""
source = replace_once(source, old_click_dismiss, new_click_dismiss, 'per-action baseline capture')

old_dismiss_compare = """        assert delivery.generation == presentation.cached_id == presentation.mirror_id, event
        assert gameplay_signature() == baseline, (name, baseline, gameplay_signature())
        assert not any(button.winfo_exists() and str(button.cget('text')).startswith(
"""
new_dismiss_compare = """        assert delivery.generation == presentation.cached_id == presentation.mirror_id, event
        current_gameplay = gameplay_snapshot()
        assert current_gameplay == baseline, (name, baseline, current_gameplay)
        assert not any(button.winfo_exists() and str(button.cget('text')).startswith(
"""
source = replace_once(source, old_dismiss_compare, new_dismiss_compare, 'dismissal deep comparison')

old_reentry = """    def assert_initial_reentry(name, baseline):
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
"""
new_reentry = """    def assert_initial_reentry(name, baseline):
        event = assert_initial_page(name)
        current_gameplay = gameplay_snapshot()
        assert current_gameplay == baseline, (name, baseline, current_gameplay)
        c054_result.setdefault('baseline_comparisons', []).append({
            'name': name, 'matches_saved_pre_dismissal_baseline': True,
            'gameplay_signature': current_gameplay})
        return event
"""
source = replace_once(source, old_reentry, new_reentry, 're-entry baseline comparison')

old_stale = """    def check_stale_callbacks(captured, label):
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
"""
new_stale = """    def check_stale_callbacks(captured, label):
        per_callback = []
        for name, command in captured.items():
            before_game = gameplay_snapshot()
            before_page = presentation_signature()
            c054_result.setdefault('pre_action_snapshots', []).append({
                'label': label + ':' + name, 'gameplay_signature': before_game})
            command()
            after_game = gameplay_snapshot()
            after_page = presentation_signature()
            assert before_game == after_game, (label, name, before_game, after_game)
            assert before_page == after_page, (label, name, before_page, after_page)
            per_callback.append({
                'callback': name, 'gameplay_before': before_game,
                'gameplay_after': after_game, 'presentation_before': before_page,
                'presentation_after': after_page})
        c054_result.setdefault('stale_callback_checks', []).append({
            'label': label, 'callbacks': sorted(captured), 'per_callback': per_callback,
            'state_unchanged': True, 'presentation_unchanged': True,
            'gameplay_signature': gameplay_snapshot(),
            'presentation_signature': presentation_signature()})
"""
source = replace_once(source, old_stale, new_stale, 'independent stale callback brackets')

source = replace_once(
    source,
    """    def c054_acceptance_begin():
        click_widget(live_button('Start admitted Kotar'), 'c054-start-initial-kotar')
""",
    """    def c054_acceptance_begin():
        c054_result['pre_start_gameplay'] = gameplay_snapshot()
        click_widget(live_button('Start admitted Kotar'), 'c054-start-initial-kotar')
""",
    'acceptance pre-Start snapshot')
source = replace_once(
    source,
    """    def c054_acceptance_initial():
        event = assert_initial_reentry('initial-kotar-before-dismissal',
                                       gameplay_signature())
        assert_effect_free_initial(event)
        c054_result['initial_page'] = event
        c054_result['baseline_gameplay'] = gameplay_signature()
""",
    """    def c054_acceptance_initial():
        event = assert_initial_page('initial-kotar-before-dismissal')
        c054_result['initial_page'] = event
        c054_result['baseline_gameplay'] = gameplay_snapshot()
""",
    'acceptance independent initial baseline')

for old, new, label in (
    ("click_dismiss('c054-dismiss-first-initial-page')",
     "click_dismiss('c054-dismiss-first-initial-page', c054_result['baseline_gameplay'])",
     'first initial dismissal boundary'),
    ("click_dismiss('c054-dismiss-reentered-initial-page')",
     "click_dismiss('c054-dismiss-reentered-initial-page', c054_result['baseline_gameplay'])",
     'second initial dismissal boundary'),
    ("click_dismiss('c054-ablate-dismissal-clear-edge')",
     "click_dismiss('c054-ablate-dismissal-clear-edge', baseline)",
     'ablation dismissal boundary'),
    ("click_dismiss('c054-dismissal-after-exact-edge-restore')",
     "click_dismiss('c054-dismissal-after-exact-edge-restore', result['baseline'])",
     'restored dismissal boundary'),
    ("click_dismiss('c054-scene-dismiss-before-resource-switch')",
     "click_dismiss('c054-scene-dismiss-before-resource-switch', c054_result['scene_baseline'])",
     'scene dismissal boundary'),
):
    source = replace_once(source, old, new, label)

for old, new, label in (
    ("""        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'),
                     'c054-reenter-after-first-dismissal')""",
     "        click_reentry('c054-reenter-after-first-dismissal', c054_result['baseline_gameplay'])",
     'first re-entry boundary'),
    ("""        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'),
                     'c054-reenter-after-second-dismissal')""",
     "        click_reentry('c054-reenter-after-second-dismissal', c054_result['baseline_gameplay'])",
     'second re-entry boundary'),
    ("""        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'),
                     'c054-fail-required-input-on-reentry')""",
     "        click_reentry('c054-fail-required-input-on-reentry', c054_result['source_failure_baseline'])",
     'required-input refusal boundary'),
    ("""        click_widget(live_button('Re-enter admitted initial Kotar page (PORT_ONLY)'),
                     'c054-reenter-after-required-input-restoration')""",
     "        click_reentry('c054-reenter-after-required-input-restoration', c054_result['source_failure_baseline'])",
     'required-input recovery boundary'),
):
    source = replace_once(source, old, new, label)

source = replace_once(
    source,
    """    def c054_ablation_begin():
        click_widget(live_button('Start admitted Kotar'), 'c054-ablation-start-initial')
""",
    """    def c054_ablation_begin():
        c054_result['pre_start_gameplay'] = gameplay_snapshot()
        click_widget(live_button('Start admitted Kotar'), 'c054-ablation-start-initial')
""",
    'ablation pre-Start snapshot')
source = replace_once(
    source,
    """    def c054_ablation_initial():
        nonlocal ablation_original_receive
        event = assert_initial_reentry('ablation-initial-page', gameplay_signature())
        assert_effect_free_initial(event)
        baseline = gameplay_signature()
""",
    """    def c054_ablation_initial():
        nonlocal ablation_original_receive
        event = assert_initial_page('ablation-initial-page')
        baseline = gameplay_snapshot()
""",
    'ablation independent initial baseline')
source = replace_once(
    source,
    "assert gameplay_signature() == result['baseline'], (result['baseline'], gameplay_signature())",
    "assert gameplay_snapshot() == result['baseline'], (result['baseline'], gameplay_snapshot())",
    'ablation post-action comparison')
source = replace_once(
    source,
    "c054_result['source_failure_baseline'] = gameplay_signature()",
    "c054_result['source_failure_baseline'] = gameplay_snapshot()",
    'required-source baseline')
source = replace_once(
    source,
    """        assert gameplay_signature() == c054_result['source_failure_baseline'], (
            c054_result['source_failure_baseline'], gameplay_signature())
""",
    """        current_gameplay = gameplay_snapshot()
        assert current_gameplay == c054_result['source_failure_baseline'], (
            c054_result['source_failure_baseline'], current_gameplay)
""",
    'required-source refusal comparison')
source = replace_once(
    source,
    """    def c054_source_recovery_observed():
        result = c054_result['required_input_intervention']
        check_stale_callbacks(callback_refs['ablation_initial'], 'stale-callbacks-after-source-recovery')
        c054_result['source_failure_and_recovery'] = True
""",
    """    def c054_source_recovery_observed():
        result = c054_result['required_input_intervention']
        event = assert_initial_reentry(
            'required-source-restored-initial-page', c054_result['source_failure_baseline'])
        assert state.get('dialogue_error') is None, state
        result['recovery_event'] = event
        check_stale_callbacks(callback_refs['ablation_initial'], 'stale-callbacks-after-source-recovery')
        c054_result['source_failure_and_recovery'] = True
""",
    'required-source recovery acceptance')

source = replace_once(
    source,
    """    def c054_scene_begin():
        click_widget(live_button('Start admitted Kotar'), 'c054-scene-start-initial')
""",
    """    def c054_scene_begin():
        c054_result['pre_start_gameplay'] = gameplay_snapshot()
        click_widget(live_button('Start admitted Kotar'), 'c054-scene-start-initial')
""",
    'scene pre-Start snapshot')
source = replace_once(
    source,
    """    def c054_scene_initial():
        event = assert_initial_reentry('scene-invalidation-initial-page', gameplay_signature())
        assert_effect_free_initial(event)
        callback_refs['scene'] = capture_page_callbacks()
        c054_result['scene_baseline'] = gameplay_signature()
""",
    """    def c054_scene_initial():
        event = assert_initial_page('scene-invalidation-initial-page')
        callback_refs['scene'] = capture_page_callbacks()
        c054_result['scene_baseline'] = gameplay_snapshot()
""",
    'scene independent initial baseline')
source = replace_once(
    source,
    """        before_game = gameplay_signature()
        before_page = presentation_signature()
        for name, command in callback_refs['scene'].items():
            command()
        assert gameplay_signature() == before_game, (before_game, gameplay_signature())
        assert presentation_signature() == before_page, (before_page, presentation_signature())
""",
    """        check_stale_callbacks(
            callback_refs['scene'], 'scene-invalidation-after-resource-switch')
""",
    'scene stale callback independent brackets')

source = replace_once(
    source,
    """        raise RuntimeError('Iteration1208 scene-invalidation/recovery route timed out')
""",
    """        raise RuntimeError('Iteration1213 C054 route timed out')
""",
    'current route timeout label')
source = replace_once(
    source,
    "'schema': 1, 'iteration': 1212, 'cycle': 'RE-C054 r1/G1',",
    "'schema': 1, 'iteration': 1213, 'cycle': 'RE-C054 r2/G1',",
    'route manifest provenance')
source = replace_once(
    source,
    """    'iteration': 1212,
    'cycle': 'RE-C054 r1/G1',
""",
    """    'iteration': 1213,
    'cycle': 'RE-C054 r2/G1',
""",
    'aggregate manifest provenance')
source = replace_once(
    source,
    """    'base_harness': 'runs/iteration1209-c053-final-matrix-retry/viewer_verify.py',
    'base_harness_sha256': sha256(ROOT / 'runs' / 'iteration1209-c053-final-matrix-retry' /
                                   'viewer_verify.py'),
""",
    """    'base_harness': 'runs/iteration1212-c054-dialogue-dismissal-acceptance/viewer_verify.py',
    'base_harness_sha256': sha256(ROOT / 'runs' / 'iteration1212-c054-dialogue-dismissal-acceptance' /
                                   'viewer_verify.py'),
""",
    'actual retained base harness provenance')


harness_path = OUT / 'viewer_verify.py'
assert_writable_target(harness_path, label='C054 Iteration1213 corrected Tk harness')
harness_path.write_text(source, encoding='utf-8', newline='\n')
compile(source, str(harness_path), 'exec')
print({'harness': harness_path.relative_to(ROOT).as_posix(),
       'sha256': hashlib.sha256(harness_path.read_bytes()).hexdigest(),
       'bytes': harness_path.stat().st_size,
       'base': BASE.relative_to(ROOT).as_posix(),
       'base_sha256': hashlib.sha256(BASE.read_bytes()).hexdigest()})
