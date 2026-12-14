import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.scalar.Scalar;
import ghidra.program.model.lang.Register;
import ghidra.program.model.mem.Memory;
import java.util.HashSet;
import java.util.Set;
import java.util.LinkedHashMap;
import java.util.Map;

/** Find direct x86 base+displacement operands for selected Server object fields. */
public class CoreFieldRefs extends GhidraScript {
    private static final long[] OFFSETS = {0x1a64L, 0x1a48L, 0x198L, 0x1500L, 0x1504L, 0x614L, 0x618L, 0xf5cL, 0xf7cL, 0xf9cL, 0xfbcL, 0x4b0L, 0x4c0L, 0x420L, 0x5f4L, 0x600L, 0x204L, 0xcL, 0x174L};
    private long[] activeOffsets = OFFSETS;

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length == 0) throw new IllegalArgumentException("supply a positive-control address");
        long controlAddress = Long.decode(args[0]);
        if (args.length > 1) activeOffsets = new long[]{Long.decode(args[1])};
        FunctionManager fm = currentProgram.getFunctionManager();
        Address controlEntry = toAddr(controlAddress);
        Function control = fm.getFunctionAt(controlEntry);
        if (control == null) control = fm.getFunctionContaining(controlEntry);
        if (control == null) throw new IllegalStateException("positive-control function missing");
        boolean controlHit = false;
        Listing listing = currentProgram.getListing();
        InstructionIterator controlInstructions = listing.getInstructions(control.getBody(), true);
        while (controlInstructions.hasNext()) {
            if (hasOffsetDisplacement(controlInstructions.next())) controlHit = true;
        }
        if (!controlHit) throw new IllegalStateException("positive-control field operand missing");
        println("### FUNCTION " + controlEntry + " control owner " + control.getEntryPoint()
                + " " + control.getName() + " body " + control.getBody());
        println("POSITIVE_CONTROL supplied instruction/function contains a target object-field displacement");

        Memory memory = currentProgram.getMemory();
        Set<String> reported = new HashSet<>();
        Map<String, Function> owners = new LinkedHashMap<>();
        int hitCount = 0;
        int instructionCount = 0;
        int emitted = 0;
        for (MemoryBlock block : memory.getBlocks()) {
            if (!block.isExecute()) continue;
            InstructionIterator it = listing.getInstructions(block.getStart(), true);
            while (it.hasNext()) {
                Instruction ins = it.next();
                if (ins.getAddress().compareTo(block.getEnd()) > 0) break;
                instructionCount++;
                long offset = matchingOffset(ins);
                if (offset == 0) continue;
                String key = ins.getAddress() + "|" + offset;
                if (!reported.add(key)) continue;
                hitCount++;
                Function f = fm.getFunctionContaining(ins.getAddress());
                String owner = f == null ? "<no function>" : f.getEntryPoint() + " " + f.getName();
                if (f != null) owners.put(f.getEntryPoint().toString(), f);
                if (emitted < 400) {
                    println("FIELD +0x" + Long.toHexString(offset) + " at " + ins.getAddress()
                            + " owner " + owner + " :: " + ins.toString());
                    emitted++;
                }
            }
        }
        println("SUMMARY executable-instructions=" + instructionCount + " direct-field-operands=" + hitCount
                + " emitted=" + emitted + " truncated=" + (hitCount > emitted));
        DecompInterface decompiler = new DecompInterface();
        decompiler.openProgram(currentProgram);
        for (Function f : owners.values()) {
            println("### CANDIDATE FUNCTION " + f.getEntryPoint() + " " + f.getName()
                    + " body " + f.getBody());
            DecompileResults result = decompiler.decompileFunction(f, 60, monitor);
            if (result.decompileCompleted() && result.getDecompiledFunction() != null) {
                println(result.getDecompiledFunction().getC());
            } else {
                println("DECOMPILE FAILED: " + result.getErrorMessage());
            }
        }
    }

    private boolean hasOffsetDisplacement(Instruction ins) {
        return matchingOffset(ins) != 0;
    }

    private long matchingOffset(Instruction ins) {
        for (int op = 0; op < ins.getNumOperands(); op++) {
            boolean hasRegister = false;
            long scalarValue = -1;
            Object[] objects = ins.getOpObjects(op);
            for (Object object : objects) {
                if (object instanceof Register) hasRegister = true;
                if (object instanceof Scalar) scalarValue = ((Scalar) object).getUnsignedValue() & 0xffffffffL;
            }
            if (!hasRegister) continue;
            for (long target : activeOffsets) if (scalarValue == target) return target;
        }
        return 0;
    }
}
