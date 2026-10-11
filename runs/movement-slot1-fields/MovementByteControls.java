import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressRange;
import ghidra.program.model.listing.Function;

public class MovementByteControls extends GhidraScript {
    private void emit(Address start, int length) throws Exception {
        byte[] bytes = new byte[length];
        if (currentProgram.getMemory().getBytes(start, bytes) != length)
            throw new Exception("Incomplete mapped read at " + start);
        StringBuilder hex = new StringBuilder();
        for (byte value : bytes) hex.append(String.format("%02x", value & 255));
        println("CONTROL_BYTES " + start + " " + length + " " + hex);
    }
    public void run() throws Exception {
        for (String argument : getScriptArgs()) {
            Address entry = toAddr(argument);
            Function function = getFunctionAt(entry);
            if (function == null) throw new Exception("Missing exact function entry " + entry);
            println("CONTROL_FUNCTION " + entry + " " + function.getBody());
            for (AddressRange range : function.getBody().getAddressRanges())
                emit(range.getMinAddress(), (int)range.getLength());
        }
        emit(toAddr("0x1408E4A8"), 56);
        emit(toAddr("0x14092EA0"), 64);
    }
}
