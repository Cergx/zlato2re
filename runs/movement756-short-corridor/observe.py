"""Same read-only identity/ownership gates; shorter segments avoid observed replanning."""
from pathlib import Path
import importlib.util
import json
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target
OUT = assert_writable_target(Path(__file__).parent)
spec = importlib.util.spec_from_file_location('ground_observation', ROOT / 'runs/movement756-ground-only/observe.py')
observation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(observation)
for module in (observation, observation.command, observation.m, observation.base):
    module.OUT = OUT
original_send = observation.send_world
original_capture = observation.capture
TARGETS = {'mid-retarget': (71, 80), 'forward-after-arrival': (68, 77), 'return-after-arrival': (71, 80)}
def capture(handle, label):
    row = original_capture(handle, label)
    movement = row['server']['movement']
    if movement['action'] == 4 and movement['path_cells'] != [movement['destination']]:
        raise RuntimeError('Dynamic native path changed: preserve observation, do not model unsupported replanning')
    return row
observation.capture = capture
def send(handle, hwnd, target, label, **kwargs):
    if observation.errors:
        raise RuntimeError(observation.errors)
    return original_send(handle, hwnd, TARGETS.get(label, target), label, **kwargs)
observation.send_world = send
if __name__ == '__main__':
    (OUT / 'input-before.json').write_text(json.dumps(observation.m.snapshot(), indent=2), encoding='utf-8')
    code = observation.base.main()
    path = OUT / 'runtime-observation.json'
    manifest = json.loads(path.read_text(encoding='utf-8'))
    manifest.update(schema='zlato2.repeated-movement.v1', iteration=756, run_id=OUT.name,
                    method='ReadProcessMemory only. Initial (57,69), moving retarget (71,80), post-arrival (68,77), return (71,80); reject dynamic path changes throughout observation.')
    manifest.pop('material_difference_from_582', None)
    manifest['instrumentation_source']['patched_byte_policy'] = 'No debugger, breakpoint, watch or process write.'
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    raise SystemExit(code)
