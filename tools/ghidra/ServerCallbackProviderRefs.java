// Read-only xrefs and image dwords for the one known Server callback field.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionManager;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;

public class ServerCallbackProviderRefs extends GhidraScript {
    private static final long GLOBAL = 0x140891bcL;
    private static final long SLOT = GLOBAL + 0x98L;

    @Override
    public void run() throws Exception {
        long query = Long.decode(getScriptArgs()[0]);
        println("### CALLBACK DATA QUERY " + toAddr(query) + " ###");
        println("Known global=" + toAddr(GLOBAL) + " field+0x98=" + toAddr(SLOT));
        printDword(toAddr(GLOBAL));
        printDword(toAddr(SLOT));
        printReferences(toAddr(GLOBAL));
        printReferences(toAddr(SLOT));
        println("### CALLBACK DATA QUERY COMPLETE ###");
    }

    private void printDword(Address address) {
        try {
            long value = 0;
            for (int i = 0; i < 4; i++)
                value |= ((long) currentProgram.getMemory().getByte(address.add(i)) & 0xffL) << (8 * i);
            println("DWORD " + address + " = 0x" + String.format("%08x", value));
        } catch (Exception e) {
            println("DWORD " + address + " unavailable: " + e.getMessage());
        }
    }

    private void printReferences(Address target) {
        println("REFERENCES TO " + target + ":");
        ReferenceIterator references = currentProgram.getReferenceManager().getReferencesTo(target);
        FunctionManager functions = currentProgram.getFunctionManager();
        Listing listing = currentProgram.getListing();
        int count = 0;
        while (references.hasNext()) {
            Reference reference = references.next();
            count++;
            Address from = reference.getFromAddress();
            Instruction instruction = listing.getInstructionAt(from);
            Function function = functions.getFunctionContaining(from);
            println("  " + from + " type=" + reference.getReferenceType()
                + " operand=" + reference.getOperandIndex()
                + " function=" + (function == null ? "UNKNOWN" : function.getEntryPoint() + " " + function.getName())
                + " instruction=" + (instruction == null ? "NO_INSTRUCTION" : instruction.toString()));
        }
        println("REFERENCE COUNT " + target + " = " + count);
    }
}
