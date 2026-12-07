An SSBO (shader storage buffer object) is a buffer that a shader reads and writes by offset. ir3 has two ways to read one: `isam`, the texel fetch instruction, used when the load may be reordered (`ACCESS_CAN_REORDER`), and `ldib`, the load used for writable buffers and images. NIR's divergence analysis, which ir3 runs right before translating NIR, marks a value `divergent` when it can differ between the invocations that execute together.

@ src/freedreno/ir3/ir3_compiler_nir.c | (!intr->def.divergent && intr->def.bit_size == 32 &&
The `if` lists the cases that are sent to `ctx->funcs->emit_intrinsic_load_ssbo`, the `ldib` path in `ir3_a6xx.c`; the code after it emits `isam`. The new case has no generation check, so it applies wherever `has_isam_ssbo` is set, and it also takes vector loads.

@ src/freedreno/ir3/ir3_compiler_nir.c | nir_intrinsic_base(intr) < 128)) {
`base` is the constant part of the offset, kept on the intrinsic to be encoded as an immediate. The `ldib` path calls `ir3_lower_imm_offset` with 7 bits, which asserts `base < 128`; the `isam` path below passes 8.
