from __future__ import annotations
import importlib.util,json,struct,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
OUT=assert_writable_target(Path(__file__).parent)
sys.argv=[sys.argv[0],str(OUT)]
spec=importlib.util.spec_from_file_location('movement_command',ROOT/'runs/movement-slot1-command/observe.py')
command=importlib.util.module_from_spec(spec);spec.loader.exec_module(command)
original_capture=command.m.capture

def capture(handle,phase):
    row=original_capture(handle,phase)
    actor=int(row['server']['actor'],16)
    read=command.m.read;u32=command.m.u32
    floats=lambda offset: list(struct.unpack('<2f',read(handle,actor+offset,8)))
    pairs=lambda offset: list(struct.unpack('<2i',read(handle,actor+offset,8)))
    path_count=u32(handle,actor+0x550)
    if path_count>111: raise RuntimeError('actor movement path exceeds fixed native array')
    profile=u32(handle,actor+0x16C)
    row['server']['movement']={
        'action':u32(handle,actor+0x168),'animation':u32(handle,actor+0x5F4),
        'frame':u32(handle,actor+0x20),'tick_ms':u32(handle,actor+0x55C),
        'tick_clock':u32(handle,actor+0x630),'global_clock':u32(handle,0x14088E1C),
        'float_position':floats(0x4FC),'velocity_per_tick':floats(0x584),
        'current_cell':pairs(0x604),'destination_cell':pairs(0x60C),
        'segment_stop':floats(0x620),'previous_float_position':floats(0x628),
        'path_count':path_count,'path_remaining':u32(handle,actor+0x554),
        'path_cells':[pairs(0x17C+8*i) for i in range(path_count)],
        'profile':hex(profile),
        'profile_xy_step':list(struct.unpack('<2f',read(handle,profile+8,8))) if profile else None,
    }
    return row

command.m.capture=capture
(OUT/'input-before.json').write_text(json.dumps(command.m.snapshot(),indent=2),encoding='utf-8')
code=command.m.base.main()
path=OUT/'runtime-observation.json';manifest=json.loads(path.read_text(encoding='utf-8'))
manifest.update(schema='zlato2.movement-slot1-timing.v1',iteration=755,run_id='movement-slot1-timing',method='ReadProcessMemory only; same verified player/entity command route, with native action, destination, velocity, interval and path fields to resolve the executable movement timing gap.')
manifest.pop('material_difference_from_582',None)
if 'instrumentation_source' in manifest:manifest['instrumentation_source']['patched_byte_policy']='No debugger, breakpoints, hardware watches or process writes.'
path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
raise SystemExit(code)
