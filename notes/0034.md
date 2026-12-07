For a short `if`/`else` whose condition differs between invocations, ir3 can skip the branch: it emits both blocks one after the other and brackets them with predicate instructions, so that each instruction only takes effect in the invocations where the condition matches. This is predication. `block_can_be_predicated` decides whether a block qualifies; it already refuses blocks of more than 32 instructions for the reason this patch extends.

@ ir3/ir3_compiler_nir.c | case nir_op_frsq:
The test is on NIR opcodes, before instruction selection, so it covers these seven operations as they appear in NIR.

@ ir3/ir3_compiler_nir.c | if (is_sfu_alu(instr)) {
Both sides of the `if` go through this function, so one such instruction in either block makes the whole `if` a real branch.
