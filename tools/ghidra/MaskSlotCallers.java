import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.scalar.Scalar;

import java.util.HashSet;
import java.util.Set;

/** Census decoded executable instructions for indirect CALL operands with a selected vtable displacement. */
public class MaskSlotCallers extends GhidraScript {
    private static final long QUERY_DISPLACEMENT = 0x64L;
    private static final long CONTROL_DISPLACEMENT = 0x6cL;

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length != 1) throw new IllegalArgumentException("supply positive-control CALL instruction address");
        long controlAddress = Long.decode(args[0]);
        FunctionManager fm = currentProgram.getFunctionManager();
        Instruction control = currentProgram.getListing().getInstructionAt(toAddr(controlAddress));
        if (control == null || !isIndirectCallWithDisplacement(control, CONTROL_DISPLACEMENT)) {
            throw new IllegalStateException("positive control lacks indirect CALL [reg+0x6C] at instruction address");
        }

        println("### HOST MASK SLOT SCAN " + toAddr(controlAddress));
        Function controlOwner = fm.getFunctionContaining(control.getAddress());
        println("POSITIVE_CONTROL " + control.getAddress() + " function="
                + (controlOwner == null ? "UNKNOWN" : controlOwner.getEntryPoint() + " " + controlOwner.getName())
                + " instruction=" + control);

        int executableInstructions = 0;
        int queryCalls = 0;
        Set<String> functions = new HashSet<>();
        InstructionIterator instructions = currentProgram.getListing().getInstructions(true);
        while (instructions.hasNext()) {
            Instruction ins = instructions.next();
            MemoryBlock block = currentProgram.getMemory().getBlock(ins.getAddress());
            if (block == null || !block.isExecute()) continue;
            executableInstructions++;
            if (!isIndirectCallWithDisplacement(ins, QUERY_DISPLACEMENT)) continue;
            Function owner = fm.getFunctionContaining(ins.getAddress());
            String ownerText = owner == null ? "UNKNOWN" : owner.getEntryPoint() + " " + owner.getName();
            println("QUERY_CALL site=" + ins.getAddress() + " function=" + ownerText + " instruction=" + ins);
            queryCalls++;
            if (owner != null) functions.add(owner.getEntryPoint().toString());
        }
        println("EXECUTABLE_INSTRUCTIONS=" + executableInstructions);
        println("QUERY_CALL_COUNT=" + queryCalls);
        println("QUERY_FUNCTION_COUNT=" + functions.size());
        println("SCAN_COMPLETE=true");
    }


    private boolean isIndirectCallWithDisplacement(Instruction ins, long displacement) {
        if (!"CALL".equalsIgnoreCase(ins.getMnemonicString()) || ins.getNumOperands() == 0) return false;
        String representation = ins.getDefaultOperandRepresentation(0).toLowerCase();
        if (!representation.contains("[")) return false;
        for (Object operand : ins.getOpObjects(0)) {
            if (operand instanceof Scalar && ((Scalar) operand).getUnsignedValue() == displacement) return true;
        }
        return false;
    }
}
