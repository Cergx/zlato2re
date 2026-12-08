// Callers of one function address, with the calling instruction.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;

public class CallersOf extends GhidraScript {
    private static final int MAX_CALLERS = 256;

    @Override
    public void run() throws Exception {
        Address target = toAddr(Long.decode(getScriptArgs()[0]));
        FunctionManager fm = currentProgram.getFunctionManager();
        Function callee = fm.getFunctionAt(target);
        if (callee == null) callee = fm.getFunctionContaining(target);
        println("### CALLERS OF " + target + " "
                + (callee == null ? "NO FUNCTION" : callee.getName()) + " ###");
        Listing listing = currentProgram.getListing();
        int count = 0;
        for (Reference ref : currentProgram.getReferenceManager()
                .getReferencesTo(target)) {
            Address from = ref.getFromAddress();
            Instruction ins = listing.getInstructionAt(from);
            Function owner = fm.getFunctionContaining(from);
            println("CALLER " + from + " type=" + ref.getReferenceType()
                    + " function=" + (owner == null ? "UNKNOWN"
                        : owner.getEntryPoint() + " " + owner.getName())
                    + " instruction=" + (ins == null ? "NO_INSTRUCTION" : ins.toString()));
            count++;
            if (count >= MAX_CALLERS) {
                println("TRUNCATED after " + MAX_CALLERS + " callers");
                break;
            }
        }
        println("CALLER COUNT " + target + " = " + count);
        println("### CALLERS COMPLETE ###");
    }
}
