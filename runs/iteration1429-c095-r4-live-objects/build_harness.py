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
RUN_DIR = (PROJECT / 'runs' / 'iteration1429-c095-r4-live-objects').resolve()
BASE_PATH = (PROJECT / 'runs' / 'iteration1427-c095-r3-baseline'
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
assert_writable_target(RUN_DIR, label='Iteration1429 C095 output')
if DEST.exists():
    raise RuntimeError('generated acceptance harness already exists; refusing overwrite')
assert_writable_target(DEST, label='Iteration1429 generated Tk harness')
if not BASE_PATH.is_file():
    raise RuntimeError('retained 1427 acceptance harness is missing')

base_text = BASE_PATH.read_text(encoding='utf-8')
base_hash = sha256_file(BASE_PATH)
text = base_text

text, version_label_count = replace_all_counted(
    text, 'Iteration1427', 'Iteration1429', 'iteration label')
text, iteration_count = replace_all_counted(
    text, "'iteration': 1427,", "'iteration': 1429,", 'iteration number')
text, cycle_count = replace_all_counted(
    text, "'cycle': 'RE-C095 r3/G2'", "'cycle': 'RE-C095 r4/G2'",
    'cycle revision')

# R4 core: after publication replaces movement/presentation nonlocals, the
# startup-copied ctx['movement']/ctx['presentation'] are retired. Re-resolve
# CURRENT objects from the ordinary refresh/load closure cells at snapshot
# time, and record current-vs-retired identity around Restart/Load and before
# the existing display edge.
resolve_anchor = """    def slot_checkpoint_snapshot():"""
resolve_replacement = """    def resolve_live_objects(label):
        live_movement = None
        live_presentation = None
        try:
            live_closure = closure_nonlocals(ctx['load_command'])
            live_refresh = live_closure.get('refresh')
            if callable(live_refresh):
                live_values = closure_nonlocals(live_refresh)
                live_movement = live_values.get('movement')
                live_presentation = live_values.get('presentation')
        except Exception:
            live_movement = None
            live_presentation = None
        retired_movement = ctx.get('movement')
        retired_presentation = ctx.get('presentation')
        row = {'action': label,
               'retired_movement_id': id(retired_movement),
               'live_movement_id': id(live_movement) if live_movement is not None else None,
               'movement_is_current': live_movement is retired_movement,
               'retired_presentation_id': id(retired_presentation),
               'live_presentation_id': (id(live_presentation)
                                        if live_presentation is not None else None),
               'presentation_is_current': live_presentation is retired_presentation}
        route.setdefault('live_object_identity', []).append(row)
        return live_movement, live_presentation, row

    def current_movement_snapshot(label):
        live_movement, _live_presentation, row = resolve_live_objects(label)
        if live_movement is None:
            raise AssertionError('%s: live movement is unresolvable' % label)
        row['movement_snapshot'] = movement_snapshot(live_movement)
        return row['movement_snapshot']

    def slot_checkpoint_snapshot():"""
text = replace_once(text, resolve_anchor, resolve_replacement,
                   'live object resolver')

# The semantic snapshot helper must read CURRENT movement/presentation, not
# the startup dictionary copies.
semantic_anchor = """def semantic_snapshot(ctx):
    state = ctx['state']
    presentation = ctx['presentation']"""
semantic_replacement = """def semantic_snapshot(ctx):
    state = ctx['state']
    presentation = ctx.get('__live_presentation__', ctx['presentation'])"""
text = replace_once(text, semantic_anchor, semantic_replacement,
                   'semantic snapshot reads live presentation')

movement_anchor = """        'movement': movement_snapshot(ctx['movement'])})"""
movement_replacement = """        'movement': movement_snapshot(
            ctx.get('__live_movement__', ctx['movement']))})"""
text = replace_once(text, movement_anchor, movement_replacement,
                   'semantic snapshot reads live movement')

# Before the existing display edge, re-resolve CURRENT objects from the live
# closure cells, record the current-vs-retired identity join, and publish them
# for the snapshot helpers through live keys (startup dict never mutated).
edge_anchor = """        live_before_edge = live_companion_readout('live-before-display-edge')
        before_edge_snapshot = stable_semantic_snapshot(ctx)"""
edge_replacement = """        live_movement, live_presentation, identity_row = resolve_live_objects(
            'live-object-identity-before-edge')
        if live_movement is None or live_presentation is None:
            raise AssertionError('live movement/presentation unresolvable before edge')
        identity_row['live_tick_clock'] = live_movement.tick_clock
        identity_row['live_moving'] = live_movement.moving
        identity_row['live_turning'] = live_movement.turning
        identity_row['live_presentation_closed'] = live_presentation.closed
        ctx['__live_movement__'] = live_movement
        ctx['__live_presentation__'] = live_presentation
        try:
            live_before_edge = live_companion_readout('live-before-display-edge')
            before_edge_snapshot = stable_semantic_snapshot(ctx)
        finally:
            ctx.pop('__live_movement__', None)
            ctx.pop('__live_presentation__', None)"""
text = replace_once(text, edge_anchor, edge_replacement,
                   'edge uses live-resolved objects')

# The fault/recovery comparisons inside the edge block must use the same
# live-resolved objects.
fault_anchor = """            if stable_semantic_snapshot(ctx) != before_edge_snapshot:
                raise AssertionError('display-projection fault mutated session/mover state')"""
fault_replacement = """            ctx['__live_movement__'] = live_movement
            ctx['__live_presentation__'] = live_presentation
            try:
                if stable_semantic_snapshot(ctx) != before_edge_snapshot:
                    raise AssertionError('display-projection fault mutated session/mover state')
            finally:
                ctx.pop('__live_movement__', None)
                ctx.pop('__live_presentation__', None)"""
text = replace_once(text, fault_anchor, fault_replacement,
                   'fault compares live-resolved objects')

recover_anchor = """        if stable_semantic_snapshot(ctx) != before_edge_snapshot:
            raise AssertionError('display-edge recovery changed session/mover state')"""
recover_replacement = """        ctx['__live_movement__'] = live_movement
        ctx['__live_presentation__'] = live_presentation
        try:
            if stable_semantic_snapshot(ctx) != before_edge_snapshot:
                raise AssertionError('display-edge recovery changed session/mover state')
        finally:
            ctx.pop('__live_movement__', None)
            ctx.pop('__live_presentation__', None)"""
text = replace_once(text, recover_anchor, recover_replacement,
                   'recovery compares live-resolved objects')

# Retarget the outer expected paths to this run tag.
text = replace_once(
    text, "runs/iteration1427-c095-r3-baseline/attempt1/viewer-scale%d/checkpoint.json",
    "runs/iteration1429-c095-r4-live-objects/attempt1/viewer-scale%d/checkpoint.json",
    'r4 run-tag in outer gate')
text = replace_once(
    text, "runs/iteration1427-c095-r3-baseline/attempt1/viewer-scale%d/checkpoint-slot2.json",
    "runs/iteration1429-c095-r4-live-objects/attempt1/viewer-scale%d/checkpoint-slot2.json",
    'r4 run-tag in outer gate slot2')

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
