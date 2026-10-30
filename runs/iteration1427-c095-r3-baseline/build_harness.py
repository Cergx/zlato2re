from pathlib import Path
import hashlib
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


from automation.host_paths import (
    assert_writable_target, immutable_input_roots, is_within,
    resolve_host_path,
)

PROJECT = Path(resolve_host_path('project_root', must_exist=True)).resolve()
RUN_DIR = (PROJECT / 'runs' / 'iteration1427-c095-r3-baseline').resolve()
BASE_PATH = (PROJECT / 'runs' / 'iteration1425-c095-r2-completion'
             / 'acceptance.py')
DEST = RUN_DIR / 'acceptance.py'


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise RuntimeError('%s anchor count is %d, expected exactly 1' % (label, count))
    return text.replace(old, new, 1)


def replace_all_counted(text, old, new, label):
    count = text.count(old)
    if count < 1:
        raise RuntimeError('%s marker is absent' % label)
    return text.replace(old, new), count


if PROJECT != Path(__file__).resolve().parents[2]:
    raise RuntimeError('builder is not under the configured project_root')
if any(is_within(RUN_DIR, root) for root in immutable_input_roots().values()):
    raise RuntimeError('iteration output overlaps an immutable input root')
RUN_DIR.mkdir(parents=True, exist_ok=True)
assert_writable_target(RUN_DIR, label='Iteration1427 C095 output')
if DEST.exists():
    raise RuntimeError('generated acceptance harness already exists; refusing overwrite')
assert_writable_target(DEST, label='Iteration1427 generated Tk harness')
if not BASE_PATH.is_file():
    raise RuntimeError('retained 1425 acceptance harness is missing')

base_text = BASE_PATH.read_text(encoding='utf-8')
base_hash = sha256_file(BASE_PATH)
text = base_text

text, version_label_count = replace_all_counted(
    text, 'Iteration1425', 'Iteration1427', 'iteration label')
text, iteration_count = replace_all_counted(
    text, "'iteration': 1425,", "'iteration': 1427,", 'iteration number')
text, cycle_count = replace_all_counted(
    text, "'cycle': 'RE-C095 r2/G2'", "'cycle': 'RE-C095 r3/G2'",
    'cycle revision')

# Fix 1 (r3 core): capture the post-Save baseline IMMEDIATELY after the
# intentional Save, BEFORE Restart. Retain it through Restart/Load/edge/Quit
# and never overwrite it afterwards. The outer expected pair derives from
# this post-Save state, not the final after-input state.
save_anchor = """        click_button(save_button, 'ordinary-save-reunion-branch-slot1')
        root.update()"""
save_replacement = """        click_button(save_button, 'ordinary-save-reunion-branch-slot1')
        root.update()
        route['post_save_baseline'] = slot_checkpoint_snapshot()
        route['post_save_checkpoint_files'] = checkpoint_pair_snapshot(
            Path(route['run_dir']))"""
text = replace_once(text, save_anchor, save_replacement,
                   'immediate post-Save baseline capture')

# Fix 2: the late re-baseline at line 1879 must go; it overwrote the baseline
# AFTER the operations it purported to verify.
late_anchor = """        # The ordinary Save above intentionally created the run-local
        # checkpoint file. Re-baseline the slot/checkpoint invariant here so
        # the final comparison proves Load/Restart left it unchanged rather
        # than demanding continued absence.
        route['selected_checkpoint_state_before_input'] = slot_checkpoint_snapshot()
        live_before_edge = live_companion_readout('live-before-display-edge')"""
late_replacement = """        # R3: the post-Save baseline captured immediately after the
        # intentional Save is retained; it must NOT be overwritten here.
        live_before_edge = live_companion_readout('live-before-display-edge')"""
text = replace_once(text, late_anchor, late_replacement,
                   'remove late baseline overwrite')

# Fix 3: the final slot comparison must use the post-Save baseline.
final_anchor = """        slot_checkpoint_after = slot_checkpoint_snapshot()
        route['selected_checkpoint_state_after_input'] = slot_checkpoint_after
        route['slot_checkpoint_unchanged'] = (
            route['selected_checkpoint_state_before_input'] == slot_checkpoint_after)"""
final_replacement = """        slot_checkpoint_after = slot_checkpoint_snapshot()
        route['selected_checkpoint_state_after_input'] = slot_checkpoint_after
        route['slot_checkpoint_unchanged'] = (
            route['post_save_baseline'] == slot_checkpoint_after)"""
text = replace_once(text, final_anchor, final_replacement,
                   'final comparison uses post-Save baseline')

# Fix 4: the outer expected pair derives from the post-Save baseline too.
outer_anchor = """            publication_snapshot = (route.get('selected_checkpoint_state_after_input')
                                    or {}).get('checkpoint_slots')"""
outer_replacement = """            publication_snapshot = (route.get('post_save_baseline')
                                    or {}).get('checkpoint_slots')"""
text = replace_once(text, outer_anchor, outer_replacement,
                   'outer gate uses post-Save baseline')

# Fix 5: repeated-refresh helper records selection + both files/absences
# around the refresh, not just semantic state.
refresh_anchor = """    def live_companion_refresh_is_read_only(label):
        before = stable_semantic_snapshot(ctx)
        before_text = live_companion_readout(label + '-before')['live_text']
        ctx['refresh']()
        root.update()
        after = stable_semantic_snapshot(ctx)
        after_text = live_companion_readout(label + '-after')['live_text']
        if before != after:
            raise AssertionError('%s: ordinary refresh mutated session/mover state'
                                 % label)
        if before_text != after_text:
            raise AssertionError('%s: refresh changed the live text without a state change'
                                 % label)"""
refresh_replacement = """    def live_companion_refresh_is_read_only(label):
        before = stable_semantic_snapshot(ctx)
        before_slots = slot_checkpoint_snapshot()
        before_files = checkpoint_pair_snapshot(Path(route['run_dir']))
        before_text = live_companion_readout(label + '-before')['live_text']
        ctx['refresh']()
        root.update()
        after = stable_semantic_snapshot(ctx)
        after_slots = slot_checkpoint_snapshot()
        after_files = checkpoint_pair_snapshot(Path(route['run_dir']))
        after_text = live_companion_readout(label + '-after')['live_text']
        if before != after:
            raise AssertionError('%s: ordinary refresh mutated session/mover state'
                                 % label)
        if before_slots != after_slots:
            raise AssertionError('%s: ordinary refresh changed selection/checkpoint slots'
                                 % label)
        if before_files != after_files:
            raise AssertionError('%s: ordinary refresh changed checkpoint files'
                                 % label)
        if before_text != after_text:
            raise AssertionError('%s: refresh changed the live text without a state change'
                                 % label)"""
text = replace_once(text, refresh_anchor, refresh_replacement,
                   'refresh helper records slot/file snapshots')

# Fix 6: display-edge block compares selection + both files/absences too.
edge_anchor = """        live_before_edge = live_companion_readout('live-before-display-edge')
        before_edge_snapshot = stable_semantic_snapshot(ctx)
        original_live_text = input_play._live_companion_order_text"""
edge_replacement = """        live_before_edge = live_companion_readout('live-before-display-edge')
        before_edge_snapshot = stable_semantic_snapshot(ctx)
        before_edge_slots = slot_checkpoint_snapshot()
        before_edge_files = checkpoint_pair_snapshot(Path(route['run_dir']))
        original_live_text = input_play._live_companion_order_text"""
text = replace_once(text, edge_anchor, edge_replacement,
                   'edge block records slot/file snapshots')

edge_check_anchor = """            if stable_semantic_snapshot(ctx) != before_edge_snapshot:
                raise AssertionError('display-projection fault mutated session/mover state')"""
edge_check_replacement = """            if stable_semantic_snapshot(ctx) != before_edge_snapshot:
                raise AssertionError('display-projection fault mutated session/mover state')
            if slot_checkpoint_snapshot() != before_edge_slots:
                raise AssertionError('display-projection fault changed selection/checkpoint slots')
            if checkpoint_pair_snapshot(Path(route['run_dir'])) != before_edge_files:
                raise AssertionError('display-projection fault changed checkpoint files')"""
text = replace_once(text, edge_check_anchor, edge_check_replacement,
                   'edge fault compares slot/file snapshots')

edge_recover_anchor = """        if stable_semantic_snapshot(ctx) != before_edge_snapshot:
            raise AssertionError('display-edge recovery changed session/mover state')"""
edge_recover_replacement = """        if stable_semantic_snapshot(ctx) != before_edge_snapshot:
            raise AssertionError('display-edge recovery changed session/mover state')
        if slot_checkpoint_snapshot() != before_edge_slots:
            raise AssertionError('display-edge recovery changed selection/checkpoint slots')
        if checkpoint_pair_snapshot(Path(route['run_dir'])) != before_edge_files:
            raise AssertionError('display-edge recovery changed checkpoint files')"""
text = replace_once(text, edge_recover_anchor, edge_recover_replacement,
                   'edge recovery compares slot/file snapshots')

# Retarget the outer expected paths to this run tag.
text = replace_once(
    text, "runs/iteration1425-c095-r2-completion/attempt1/viewer-scale%d/checkpoint.json",
    "runs/iteration1427-c095-r3-baseline/attempt1/viewer-scale%d/checkpoint.json",
    'r3 run-tag in outer gate')
text = replace_once(
    text, "runs/iteration1425-c095-r2-completion/attempt1/viewer-scale%d/checkpoint-slot2.json",
    "runs/iteration1427-c095-r3-baseline/attempt1/viewer-scale%d/checkpoint-slot2.json",
    'r3 run-tag in outer gate slot2')

compile(text, str(DEST), 'exec')
DEST.write_text(text, encoding='utf-8', newline='')
print(json.dumps({
    'generated': DEST.relative_to(PROJECT).as_posix(),
    'sha256': sha256_file(DEST),
    'base_acceptance': BASE_PATH.relative_to(PROJECT).as_posix(),
    'base_acceptance_sha256': base_hash,
    'version_label_replacements': version_label_count,
    'iteration_number_replacements': iteration_count,
    'cycle_revision_replacements': cycle_count,
    'size_bytes': DEST.stat().st_size,
}, ensure_ascii=False, indent=2))
