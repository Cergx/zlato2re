// Dump decompiled C + the inlined-compare tag ladder for a function.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.Memory;

public class DispatchDump extends GhidraScript {
    @Override
    public void run() throws Exception {
        long entry = Long.decode(getScriptArgs()[0]);
        Address a = toAddr(entry);
        Function f = currentProgram.getFunctionManager().getFunctionAt(a);
        if (f == null) f = currentProgram.getFunctionManager().getFunctionContaining(a);
        if (f == null) { println("NO FUNCTION at/containing " + a); return; }

        println("### FUNCTION " + f.getEntryPoint() + " " + f.getName()
                + " body " + f.getBody() + " size " + f.getBody().getNumAddresses());

        // 1. decompiled C
        DecompInterface di = new DecompInterface();
        di.openProgram(currentProgram);
        DecompileResults dr = di.decompileFunction(f, 60, monitor);
        if (dr.decompileCompleted() && dr.getDecompiledFunction() != null) {
            println("### DECOMPILED C ###");
            println(dr.getDecompiledFunction().getC());
        } else {
            println("### DECOMPILE FAILED: " + dr.getErrorMessage());
        }

        // 2. every string literal referenced, with the instruction that pushes it
        println("### STRING XREFS IN BODY ###");
        Memory mem = currentProgram.getMemory();
        Listing lst = currentProgram.getListing();
        InstructionIterator it = lst.getInstructions(f.getBody(), true);
        while (it.hasNext()) {
            Instruction ins = it.next();
            for (int r = 0; r < ins.getNumOperands(); r++) {
                Object[] ops = ins.getOpObjects(r);
                for (Object o : ops) {
                    if (o instanceof Address) {
                        Address ad = (Address) o;
                        try {
                            String s = readString(ad);
                            if (s != null && s.length() > 0 && s.length() < 40)
                                println("  " + ins.getAddress() + "  " + ins.toString()
                                        + "   -> " + ad + "  \"" + s + "\"");
                        } catch (Exception ignored) { }
                    }
                }
            }
        }
    }

    private String readString(Address ad) throws Exception {
        Memory m = currentProgram.getMemory();
        if (!m.contains(ad)) return null;
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < 40; i++) {
            int v = m.getByte(ad.add(i)) & 0xff;
            if (v == 0) break;
            sb.append((char) v);
        }
        return sb.length() == 0 ? null : sb.toString();
    }
}
