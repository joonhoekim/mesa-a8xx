`FPFastMathMode` is a SPIR-V decoration whose operand is a bit mask of permissions. NIR stores the opposite sense on each ALU instruction: `fp_math_ctrl` is a mask of restrictions (`nir_fp_no_contract`, `nir_fp_preserve_nan` and so on), and the value 0, named `nir_fp_fast_math`, means no restriction.

@ src/compiler/spirv/vtn_alu.c | b->nb.fp_math_ctrl = 0;
This callback runs once for each decoration on the result. It starts from 0 and then adds one restriction for every permission bit that is missing from the mask, which is why a mask with only `Fast` set produced all six restrictions.

@ src/compiler/spirv/vtn_alu.c | if (dec->operands[0] & SpvFPFastMathModeFastMask)
Returning here leaves `fp_math_ctrl` at 0. The caller, `vtn_handle_fp_fast_math()`, still adds `nir_fp_exact` afterwards when the result also carries `NoContraction`.
