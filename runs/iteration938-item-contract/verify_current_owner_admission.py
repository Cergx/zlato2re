"""Run retained actual-byte receiver with resource-calculated current items."""
from pathlib import Path
import sys, json, hashlib, ast
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
out = assert_writable_target(ROOT / 'runs/iteration938-item-contract/current-owner-admission.json')
source = ROOT / 'runs/iteration938-item-contract/verify_native_application.py'
tree = ast.parse(source.read_text(encoding='utf-8'))
# Reuse Machine without executing its top-level cases or overwriting raw results.
tree.body = tree.body[:next(i for i, node in enumerate(tree.body) if isinstance(node, ast.Try))]
ns = {'__file__': str(source)}
exec(compile(tree, str(source), 'exec'), ns)
Machine = ns['Machine']
from unicorn.x86_const import UC_X86_REG_EAX
sys.path.insert(0, str(ROOT / 'replay'))
from inventory import initialize_fresh_hero_inventory, apply_person_item_commands
from pak_reader import Pak
pakdir = resolve_host_path('pak_data_dir')
scripts, sdb, items = [Pak(str(pakdir / name)) for name in ('scripts.pak', 'sdb.pak', 'items.pak')]
current = initialize_fresh_hero_inventory(scripts, sdb, items, world_level=0, rng_seed=1)
current = apply_person_item_commands(current, [{'command_id':0x05000004, 'person':'Hero', 'reference':'QST_1_0_51', 'amount':1}], sdb, items)
results = []
for item in current.items:
    for mode in (7, 8):
        machine = Machine(stat=10)
        pointer = machine.items[1]
        machine.w(pointer + 8, item.kind, item.raw_flags)
        machine.w(pointer + 0x34, item.stack_limit)
        machine.w(pointer + 0xa8, item.item_reference, 68, item.amount)
        data = machine.run(mode=mode)
        reached = {hex(a):machine.trace.count(a) for a in (0x1402d7e8, 0x1404a04c, 0x14044f80, 0x140455c0, 0x1404d2e0, 0x1404d04c)}
        assert reached['0x14044f80'] and not reached['0x140455c0'], reached
        assert data['before']['owners'] == data['after']['owners'], data
        assert data['before']['items'] == data['after']['items'], data
        assert not reached['0x1404d2e0'] and not reached['0x1404d04c'], reached
        results.append({'item':vars(item), 'mode':mode, 'mode_application_entries':reached, 'eax':machine.uc.reg_read(UC_X86_REG_EAX), **data})
# Positive mutation control exercises the same host/Server receiver and mutators.
machine = Machine()
control = machine.run()
assert control['after']['items']['1']['owner'] == 67
assert control['after']['items']['2']['owner'] == 67
# Remove insertion only: real receiver must now fail the mutation assertions.
machine = Machine()
original = bytes(machine.uc.mem_read(0x1404d04c, 3))
machine.uc.mem_write(0x1404d04c, b'\xc2\x04\x00')
mutant = machine.run()
red = mutant['after']['items']['1']['owner'] != 67
assert red
machine.uc.mem_write(0x1404d04c, original)
assert bytes(machine.uc.mem_read(0x1404d04c,3)) == original
restored = Machine().run()
assert restored['after']['items']['1']['owner'] == 67
report = {'status':'PASS', 'scope':'Resource-calculated fresh Hero money and Kotar grant only, received modes7/8; not a global item-use rejection. No live game, input, production mutation, or equipment implementation.', 'module_sha256':ns['expected'], 'harness_sha256':hashlib.sha256(source.read_bytes()).hexdigest(), 'cases':results, 'positive_mode6_control':control, 'insertion_ablation':{'red':red, 'bytes_restored_readback':True, 'green_after_restore':True, 'mutant':mutant}, 'calculated_inputs':[vars(i) for i in current.items], 'cleanup':{'live_processes_started':0, 'live_instrumentation':False, 'emulated_patch_restored':True}}
out.write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps({'status':'PASS', 'resource_calculated_rejection_cases':len(results), 'real_mutation_control':True, 'insertion_ablation_red_restored_green':True}))
