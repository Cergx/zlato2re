// Find instructions whose operand contains an immediate/scalar equal to arg (hex disp/value).
// Sister of FindDispRefs/CoreFieldRefs: catches ADD reg,imm and LEA base computation
// that displacement-only censuses miss. Prints owner function per hit.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.scalar.Scalar;

public class FindImm extends GhidraScript {
    @Override
    public void run() throws Exception {
        long target = Long.decode(getScriptArgs()[0]);
        FunctionManager fm = currentProgram.getFunctionManager();
        InstructionIterator it = currentProgram.getListing().getInstructions(true);
        int count = 0;
        while (it.hasNext()) {
            Instruction ins = it.next();
            boolean hit = false;
            for (int op = 0; op < ins.getNumOperands() && !hit; op++) {
                for (Object o : ins.getOpObjects(op)) {
                    if (o instanceof Scalar && (((Scalar) o).getUnsignedValue() & 0xffffffffL) == target) { hit = true; break; }
                }
            }
            if (!hit) continue;
            count++;
            Function f = fm.getFunctionContaining(ins.getAddress());
            String where = (f != null) ? f.getEntryPoint() + " " + f.getName() : "<no function>";
            println("IMM 0x" + Long.toHexString(target) + " at " + ins.getAddress() + " owner " + where + " :: " + ins.toString());
        }
        println("DONE-FINDIMM count=" + count);
    }
}
