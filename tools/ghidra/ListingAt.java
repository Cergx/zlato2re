import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import ghidra.app.cmd.disassemble.DisassembleCommand;
import ghidra.app.decompiler.*;

public class ListingAt extends GhidraScript {
  @Override public void run() throws Exception {
    Address a = toAddr(Long.decode(getScriptArgs()[0]));
    println("target=" + a + " mem=" + currentProgram.getMemory().contains(a));
    Function f = currentProgram.getFunctionManager().getFunctionAt(a);
    if (f == null) f = currentProgram.getFunctionManager().getFunctionContaining(a);
    println("function=" + (f == null ? "none" : f.getEntryPoint()+" "+f.getName()+" body="+f.getBody()));
    ReferenceIterator refs = currentProgram.getReferenceManager().getReferencesTo(a);
    while (refs.hasNext()) {
      Reference r=refs.next();
      println("xref " + r.getFromAddress() + " type="+r.getReferenceType()+" operand="+r.getOperandIndex());
      Instruction refIns=currentProgram.getListing().getInstructionAt(r.getFromAddress());
      if(refIns!=null) println("  "+refIns);
    }
    if(currentProgram.getListing().getInstructionAt(a)==null) {
      println("no instruction at target; disassembling");
      new DisassembleCommand(a,null,true).applyTo(currentProgram,monitor);
    }
    if (f == null) {
      f = createFunction(a, null);
      println("created_function=" + (f == null ? "failed" : f.getEntryPoint()+" "+f.getBody()));
    }
    if (f != null) {
      DecompInterface di = new DecompInterface();
      di.openProgram(currentProgram);
      DecompileResults dr = di.decompileFunction(f, 60, monitor);
      if (dr.decompileCompleted() && dr.getDecompiledFunction() != null)
        println("### DECOMPILED ###\n" + dr.getDecompiledFunction().getC());
      else println("decompile_failed=" + dr.getErrorMessage());
    }
    Address cur=a;
    for(int i=0;i<100;i++) {
      Instruction ins=currentProgram.getListing().getInstructionAt(cur);
      if(ins==null) { println("no instruction at "+cur); break; }
      println(ins.getAddress()+"  "+ins);
      cur=ins.getMaxAddress().add(1);
      if(ins.getFlowType().isTerminal()) break;
    }
  }
}
