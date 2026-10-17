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
            Address contextStart = toAddr(Math.max(0, target - 0x40));
            Address contextEnd = toAddr(target + 0x40);
            println("NEARBY LISTING " + contextStart + " .. " + contextEnd + ":");
            InstructionIterator listing = currentProgram.getListing().getInstructions(
                    new AddressSet(contextStart, contextEnd), true);
            while (listing.hasNext()) {
                Instruction ins = listing.next();
                println("   " + ins.getAddress() + " " + ins);
            }
            return;
        }
        println("NAME        : " + f.getName());
        println("ENTRY       : " + f.getEntryPoint());
        println("BODY MIN/MAX: " + f.getBody().getMinAddress() + " .. " + f.getBody().getMaxAddress());
        println("SIZE        : " + f.getBody().getNumAddresses());
        println("SIG         : " + f.getSignature());
        println("CALLERS     :");
        for (Function c : f.getCallingFunctions(monitor)) println("   " + c.getEntryPoint() + " " + c.getName());
        println("ENTRY REFERENCES:");
        ReferenceIterator refs = currentProgram.getReferenceManager().getReferencesTo(f.getEntryPoint());
        int refCount = 0;
        while (refs.hasNext()) {
            Reference ref = refs.next();
            refCount++;
            Address from = ref.getFromAddress();
            Instruction ins = currentProgram.getListing().getInstructionAt(from);
            Function source = fm.getFunctionContaining(from);
            println("   REF " + from + " TYPE=" + ref.getReferenceType()
                    + " SOURCE=" + ref.getSource()
                    + " FUNCTION=" + (source == null ? "UNKNOWN" : source.getEntryPoint())
                    + " INSN=" + (ins == null ? "NO_INSTRUCTION" : ins));
        }
        println("ENTRY_REFERENCE_COUNT=" + refCount);
        Address contextStart = toAddr(Math.max(0, target - 0x50));
        Address contextEnd = toAddr(target + 0x50);
        println("NEARBY LISTING " + contextStart + " .. " + contextEnd + ":");
        InstructionIterator context = currentProgram.getListing().getInstructions(
                new AddressSet(contextStart, contextEnd), true);
        while (context.hasNext()) {
            Instruction ins = context.next();
            println("   " + ins.getAddress() + " " + ins);
        }
    }
}