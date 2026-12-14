// Find instructions whose text contains a memory displacement [reg + 0x<disp>]
// (arg: hex disp). Normalize by stripping spaces before matching "0x<disp>]".
// Sister of FindVirtCall (which filters CALL only); this matches any mnemonic
// so field readers/writers of a struct offset can be censused.
// Note: only covers instructions present in the project listing.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;

public class FindDispRefs extends GhidraScript {
    @Override
    public void run() throws Exception {
        long disp = Long.decode(getScriptArgs()[0]);
        String needle = "0x" + Long.toHexString(disp) + "]";
        FunctionManager fm = currentProgram.getFunctionManager();
        InstructionIterator it = currentProgram.getListing().getInstructions(true);
        while (it.hasNext()) {
            Instruction ins = it.next();
            String s = ins.toString().replace(" ", "");
            if (!s.contains(needle)) continue;
            Function f = fm.getFunctionContaining(ins.getAddress());
            String where;
            if (f != null) {
                where = f.getEntryPoint() + " " + f.getName();
            } else {
                Function best = null;
                FunctionIterator fit = fm.getFunctions(true);
                while (fit.hasNext()) {
                    Function g = fit.next();
                    if (g.getEntryPoint().getOffset() <= ins.getAddress().getOffset())
                        best = g;
                    else break;
                }
                where = "NO-FUNC nearest=" + (best == null ? "none" : best.getEntryPoint());
            }
            println("DISP disp=0x" + Long.toHexString(disp) + " at " + ins.getAddress()
                    + " : " + ins.toString() + " in " + where);
        }
        println("DONE-FINDDISPREFS");
    }
}
