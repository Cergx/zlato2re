// Find the function containing a target address, plus its entry/body range.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;

public class FuncAt extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        long target = Long.decode(args[0]);
        Address a = toAddr(target);
        FunctionManager fm = currentProgram.getFunctionManager();
        Function f = fm.getFunctionContaining(a);
        println("=== query for " + a);
        if (f == null) {
            println("NO FUNCTION CONTAINING " + a);
            // nearest preceding function start, for context only
            FunctionIterator it = fm.getFunctions(true);
            Function best = null;
            while (it.hasNext()) {
                Function g = it.next();
                if (g.getEntryPoint().getOffset() <= target) best = g; else break;
            }
            if (best != null)
                println("NEAREST PRECEDING FUNCTION: " + best.getEntryPoint() + " " + best.getName()
                        + " body " + best.getBody());
            return;
        }
        println("NAME        : " + f.getName());
        println("ENTRY       : " + f.getEntryPoint());
        println("BODY MIN/MAX: " + f.getBody().getMinAddress() + " .. " + f.getBody().getMaxAddress());
        println("SIZE        : " + f.getBody().getNumAddresses());
        println("SIG         : " + f.getSignature());
        println("CALLERS     :");
        for (Function c : f.getCallingFunctions(monitor)) println("   " + c.getEntryPoint() + " " + c.getName());
    }
}