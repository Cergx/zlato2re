// Create a function at an exact address (when the analyzer left it undefined)
// and print its decompiled C. Read-only analysis of a disposable project copy.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;

public class CreateAndDump extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        Address a = toAddr(Long.decode(args[0]));
        FunctionManager fm = currentProgram.getFunctionManager();
        Function f = fm.getFunctionAt(a);
        if (f == null) {
            disassemble(a);
            f = createFunction(a, "FUN_" + a);
        }
        if (f == null) {
            println("CREATE FAILED at " + a);
            return;
        }
        println("### FUNCTION " + a + " " + f.getName() + " body " + f.getBody());
        DecompInterface dec = new DecompInterface();
        dec.openProgram(currentProgram);
        DecompileResults res = dec.decompileFunction(f, 60, monitor);
        if (!res.decompileCompleted()) {
            println("DECOMPILE FAILED: " + res.getErrorMessage());
            return;
        }
        println("### DECOMPILED C ###");
        println(res.getDecompiledFunction().getC());
    }
}
