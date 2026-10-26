from pathlib import Path
import runpy

project = Path(__file__).resolve().parents[2]
source_script = project / "runs/iteration1256-c060-client-menu-event/authoritative_capstone.py"
ns = runpy.run_path(str(source_script))
insns = ns["all_insns"]["FUN_1204cb68_input_dispatch"]
by_address = {insn.address: insn for insn in insns}

# Exact authoritative Client.dll hash, section mapping, and decoded span are
# checked by authoritative_capstone.py before this script inspects the branch.
expected = {
    0x1204cf19: ("push", 0x2b),
    0x1204cf1d: ("call", None),
    0x1204cf20: ("test", None),
    0x1204cf22: ("je", 0x1204cf32),
    0x1204cf85: ("call", 0x1205625c),
}
for address, (mnemonic, operand) in expected.items():
    insn = by_address[address]
    assert insn.mnemonic == mnemonic, (hex(address), insn.mnemonic, insn.op_str)
    if operand is not None:
        assert insn.operands[0].imm == operand, (hex(address), insn.op_str)
    print(f"{address:#010x}: {insn.bytes.hex(' '):<32} {insn.mnemonic} {insn.op_str}")

query_block = [insn for insn in insns if 0x1204cf13 <= insn.address <= 0x1204cf38]
assert query_block and query_block[0].address == 0x1204cf13
for insn in query_block:
    print(f"query_block {insn.address:#010x}: {insn.bytes.hex(' '):<32} {insn.mnemonic} {insn.op_str}")
call_targets = [
    insn.operands[0].imm for insn in query_block
    if insn.mnemonic == "call" and insn.operands[0].type == 2
]
print("query_block direct call targets:", [hex(address) for address in call_targets])
branch_target = by_address[0x1204cf32]
assert branch_target.mnemonic == "add" and branch_target.address < 0x1204cf85
assert any(insn.mnemonic.startswith("ret") for insn in insns if 0x1204cf32 <= insn.address < 0x1204cf85)
assert 0x1205625c not in call_targets
print("PASS: this input-query block returns before the separate FUN_1205625c call")
