// Find functions containing CMPs against both immediate A and B
// (args: hexA hexB). Utility for locating vk/action dispatchers.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.scalar.Scalar;

import java.util.*;

public class FindCmpPair extends GhidraScript {
    @Override
    public void run() throws Exception {
        long a = Long.decode(getScriptArgs()[0]);
        long b = Long.decode(getScriptArgs()[1]);
        Map<String, Set<Long>> seen = new HashMap<>();
        Map<String, List<String>> sites = new HashMap<>();
        InstructionIterator it = currentProgram.getListing().getInstructions(true);
        while (it.hasNext()) {
            Instruction ins = it.next();
            if (!ins.getMnemonicString().equalsIgnoreCase("CMP")) continue;
            for (int r = 0; r < ins.getNumOperands(); r++) {
                for (Object o : ins.getOpObjects(r)) {
                    if (o instanceof Scalar) {
                        long v = ((Scalar) o).getUnsignedValue();
                        if (v == a || v == b) {
                            Function f = getFunctionContaining(ins.getAddress());
                            String key = f == null ? "?" : f.getEntryPoint().toString();
                            seen.computeIfAbsent(key, k -> new HashSet<>()).add(v);
                            sites.computeIfAbsent(key, k -> new ArrayList<>())
                                 .add(ins.getAddress() + " " + ins + " [" + f + "]");
                        }
                    }
                }
            }
        }
        for (Map.Entry<String, Set<Long>> e : seen.entrySet()) {
            if (e.getValue().size() == 2) {
                println("MATCH fn=" + e.getKey());
                for (String s : sites.get(e.getKey())) println("  " + s);
            }
        }
        println("DONE-FINDCMPPAIR");
    }
}
