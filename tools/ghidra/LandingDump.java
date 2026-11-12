// Dump decompilation and exact instruction operands for landing helpers.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;

public class LandingDump extends GhidraScript {
    @Override
    public void run() throws Exception {
        for (String arg : getScriptArgs()) {
            long entry = Long.decode(arg);
            Address a = toAddr(entry);
            Function f = currentProgram.getFunctionManager().getFunctionAt(a);
            if (f == null) f = currentProgram.getFunctionManager().getFunctionContaining(a);
            if (f == null) { println("NO FUNCTION at/containing " + a); continue; }
            println("### FUNCTION " + f.getEntryPoint() + " " + f.getName()
                    + " body " + f.getBody() + " size " + f.getBody().getNumAddresses());
            DecompInterface di = new DecompInterface();
            di.openProgram(currentProgram);
            DecompileResults dr = di.decompileFunction(f, 60, monitor);
            if (dr.decompileCompleted() && dr.getDecompiledFunction() != null) {
                println("### DECOMPILED C ###");
                println(dr.getDecompiledFunction().getC());
            } else {
                println("### DECOMPILE FAILED: " + dr.getErrorMessage());
            }
            println("### INSTRUCTIONS ###");
            InstructionIterator it = currentProgram.getListing().getInstructions(f.getBody(), true);
            while (it.hasNext()) {
                Instruction ins = it.next();
                println("  " + ins.getAddress() + "  " + ins.toString());
            }
        }
    }
}
