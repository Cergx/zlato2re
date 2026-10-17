// Bounded xrefs to one caller-supplied Server global/data address.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;

public class GlobalDataRefs extends GhidraScript {
    private static final int MAX_REFERENCES = 256;

    @Override
    public void run() throws Exception {
        Address target = toAddr(Long.decode(getScriptArgs()[0]));
        println("### GLOBAL DATA REFS " + target + " ###");
        ReferenceIterator references = currentProgram.getReferenceManager().getReferencesTo(target);
        FunctionManager functions = currentProgram.getFunctionManager();
        Listing listing = currentProgram.getListing();
        int count = 0;
        while (references.hasNext()) {
            if (count == MAX_REFERENCES) {
                println("TRUNCATED after " + MAX_REFERENCES + " references");
                break;
            }
            Reference reference = references.next();
            Address from = reference.getFromAddress();
            Instruction instruction = listing.getInstructionAt(from);
            Function function = functions.getFunctionContaining(from);
            println("REF " + from + " type=" + reference.getReferenceType()
                + " operand=" + reference.getOperandIndex()
                + " function=" + (function == null ? "UNKNOWN" : function.getEntryPoint() + " " + function.getName())
                + " instruction=" + (instruction == null ? "NO_INSTRUCTION" : instruction.toString()));
            count++;
        }
        println("REFERENCE COUNT " + target + " = " + count);
        println("### GLOBAL DATA REFS COMPLETE ###");
    }
}
