import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.Memory;

public class VtableSlotDump extends GhidraScript {
    @Override
    public void run() throws Exception {
        Address table = toAddr(Long.decode(getScriptArgs()[0]));
        Address slot = table.add(0x0c);
        Memory memory = currentProgram.getMemory();
        if (!memory.contains(table) || !memory.contains(slot.add(3)))
            throw new Exception("vtable slot +0x0c is outside mapped memory: " + slot);

        long target = readU32(memory, slot);
        Address targetAddress = toAddr(target);
        println("### VTABLE QUERY " + table);
        println("slot+0x0c bytes=" + bytes(memory, slot) + " target=" + targetAddress);
        if (!memory.contains(targetAddress)) {
            println("TARGET_NOT_MAPPED " + targetAddress);
            println("QUERY_OK");
            return;
        }

        int transaction = currentProgram.startTransaction("temporary vtable target analysis");
        try {
            Function function = currentProgram.getFunctionManager().getFunctionAt(targetAddress);
            if (function == null)
                function = currentProgram.getFunctionManager().getFunctionContaining(targetAddress);
            if (function == null) {
                println("TARGET_HAS_NO_DEFINED_FUNCTION; creating temporary boundary from pointer target");
                function = createFunction(targetAddress, null);
            }
            if (function == null) {
                println("TEMPORARY_FUNCTION_CREATION_FAILED " + targetAddress);
                println("QUERY_OK");
                return;
            }

            println("TARGET_FUNCTION entry=" + function.getEntryPoint()
                    + " name=" + function.getName()
                    + " body=" + function.getBody()
                    + " size=" + function.getBody().getNumAddresses());
            InstructionIterator instructions =
                    currentProgram.getListing().getInstructions(function.getBody(), true);
            while (instructions.hasNext()) {
                Instruction instruction = instructions.next();
                println("INSN " + instruction.getAddress() + " " + instruction
                        + " flow=" + instruction.getFlowType());
            }
            DecompInterface decompiler = new DecompInterface();
            decompiler.openProgram(currentProgram);
            DecompileResults result = decompiler.decompileFunction(function, 60, monitor);
            if (result.decompileCompleted() && result.getDecompiledFunction() != null) {
                println("### TARGET DECOMPILED C ###");
                println(result.getDecompiledFunction().getC());
            } else {
                println("TARGET_DECOMPILE_FAILED " + result.getErrorMessage());
            }
            println("QUERY_OK");
        } finally {
            currentProgram.endTransaction(transaction, false);
        }
    }

    private long readU32(Memory memory, Address start) throws Exception {
        long value = 0;
        for (int i = 0; i < 4; i++)
            value |= (long)(memory.getByte(start.add(i)) & 0xff) << (8 * i);
        return value;
    }

    private String bytes(Memory memory, Address start) throws Exception {
        StringBuilder result = new StringBuilder();
        for (int i = 0; i < 4; i++) {
            if (i != 0) result.append(' ');
            result.append(String.format("%02x", memory.getByte(start.add(i)) & 0xff));
        }
        return result.toString();
    }
}
