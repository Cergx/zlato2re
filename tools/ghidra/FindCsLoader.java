// Find candidate .cs consumers: functions whose body reads a u32, compares it
// against a supplied size, reads another u32, then loops / consumes NUL strings.
// Requires a real function boundary (Ghidra) and reports callers for reachability.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.symbol.*;

public class FindCsLoader extends GhidraScript {
    @Override
    public void run() throws Exception {
        println("### PROGRAM " + currentProgram.getName()
                + "  base=" + currentProgram.getImageBase());
        Listing lst = currentProgram.getListing();
        FunctionManager fm = currentProgram.getFunctionManager();
        FunctionIterator it = fm.getFunctions(true);
        int scanned = 0, hits = 0;

        while (it.hasNext()) {
            Function f = it.next();
            scanned++;
            if (f.getBody().getNumAddresses() > 4000) continue;   // container readers are small
            InstructionIterator ins = lst.getInstructions(f.getBody(), true);
            int ld4 = 0, cmp = 0, ld4b = 0, loopish = 0, nulish = 0;
            while (ins.hasNext()) {
                Instruction x = ins.next();
                String o = x.toString();
                String mn = x.getMnemonicString();
                if ((mn.equals("MOV") || mn.equals("CMP")) && o.contains("dword")) {
                    if (mn.equals("MOV")) ld4++;
                    else cmp++;
                }
                if (mn.equals("CMP") && o.contains("dword") && x.getNumOperands() > 1)
                    cmp++;
                if (mn.equals("CMP") && (o.contains("0") || o.contains("x")))
                    cmp++;
                if (mn.startsWith("J") || mn.equals("LOOP")) loopish++;
                if (mn.equals("CMP") && o.contains("0x0")) nulish++;
            }
            // signature: >=3 dword MOVs, some CMP, some loop
            if (ld4 >= 3 && cmp >= 1 && loopish >= 2) {
                hits++;
                println(String.format(
                    "  CAND %s  entry=%s size=%d  dwordMove=%d cmp=%d loop=%d",
                    f.getName(), f.getEntryPoint(), f.getBody().getNumAddresses(),
                    ld4, cmp, loopish));
                StringBuilder c = new StringBuilder("      callers:");
                int n = 0;
                for (Function k : f.getCallingFunctions(monitor)) {
                    if (n++ > 5) { c.append(" ..."); break; }
                    c.append(' ').append(k.getEntryPoint()).append('/').append(k.getName());
                }
                if (n == 0) c.append(" NONE");
                println(c.toString());
            }
            if (hits >= 40) { println("  ... stopping at 40 candidates"); break; }
        }
        println("### scanned " + scanned + " functions, " + hits + " candidates");
    }
}