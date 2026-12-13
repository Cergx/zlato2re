// Find candidate vtables: aligned pointer runs in data blocks where
// both slot A and slot B (args: hexOffA hexOffB) point at defined
// function starts. Prints base, both targets.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.*;

public class FindVtableSlots extends GhidraScript {
    private long readU32(Memory m, Address a) throws Exception {
        return ((long) m.getByte(a) & 0xff)
             | (((long) m.getByte(a.add(1)) & 0xff) << 8)
             | (((long) m.getByte(a.add(2)) & 0xff) << 16)
             | (((long) m.getByte(a.add(3)) & 0xff) << 24);
    }

    @Override
    public void run() throws Exception {
        long offA = Long.decode(getScriptArgs()[0]);
        long offB = Long.decode(getScriptArgs()[1]);
        Memory m = currentProgram.getMemory();
        FunctionManager fm = currentProgram.getFunctionManager();
        for (MemoryBlock blk : m.getBlocks()) {
            if (!blk.isInitialized())
                continue;
            if (blk.getName().equals(".text") || blk.getName().equals(".text1"))
                continue;
            Address start = blk.getStart();
            Address end = blk.getEnd().subtract(3);
            // align start to 4
            long s = start.getOffset();
            if (s % 4 != 0) start = start.add(4 - (s % 4));
            for (Address a = start; a.compareTo(end) <= 0; a = a.add(4)) {
                Address slotB = a.add(offB);
                if (!m.contains(slotB.add(3))) continue;
                long tB = readU32(m, slotB);
                if (tB == 0) continue;
                Address tb = toAddr(tB);
                Function fb = fm.getFunctionAt(tb);
                if (fb == null) continue;
                Address slotA = a.add(offA);
                if (!m.contains(slotA.add(3))) continue;
                long tA = readU32(m, slotA);
                if (tA == 0) continue;
                Address ta = toAddr(tA);
                Function fa = fm.getFunctionAt(ta);
                if (fa == null) continue;
                // require a run: previous slot also points into code
                long tPrev = readU32(m, a.subtract(4));
                if (tPrev != 0 && fm.getFunctionAt(toAddr(tPrev)) == null) continue;
                println("VTABLE base=" + a + " slot+" + Long.toHexString(offA)
                        + "=" + ta + " (" + fa.getName() + " size "
                        + fa.getBody().getNumAddresses() + ") slot+"
                        + Long.toHexString(offB) + "=" + tb + " (" + fb.getName()
                        + " size " + fb.getBody().getNumAddresses() + ")");
            }
        }
        println("DONE-FINDVTABLESLOTS");
    }
}
