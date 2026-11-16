// Organizer validation script: assert the released ELF exposes readable decode logic.
// Run via the official Ghidra analyzeHeadless -postScript PrintDecode.java.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;

public class PrintDecode extends GhidraScript {
    @Override
    protected void run() throws Exception {
        DecompInterface decompiler = new DecompInterface();
        try {
            if (!decompiler.openProgram(currentProgram)) throw new Exception("Unable to open program");
            FunctionIterator functions = currentProgram.getFunctionManager().getFunctions(true);
            while (functions.hasNext()) {
                Function function = functions.next();
                if (!function.getName().equals("decode_message")) continue;
                DecompileResults result = decompiler.decompileFunction(function, 30, monitor);
                if (!result.decompileCompleted()) throw new Exception("Decode function failed to decompile");
                String code = result.getDecompiledFunction().getC();
                if (!code.contains("^") || !(code.contains("0x5a") || code.contains("90"))) {
                    throw new Exception("Expected readable XOR/index mask absent");
                }
                println("DECODE_VALIDATED\n" + code);
                return;
            }
            throw new Exception("Named decode_message function absent");
        } finally {
            decompiler.dispose();
        }
    }
}
