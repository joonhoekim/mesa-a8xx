NIR is in SSA form: every value is defined once, and where two control flow paths join, a phi instruction in the joining block selects the value of the path that was taken. Memory is outside SSA, so a `load_ssbo` (shader storage buffer) or `load_global` (raw pointer, used for OpenCL buffers) after an if is a real memory read, even when both branches have just written that address. In NIR's structured control flow the block that follows an if is its merge block.

@ src/compiler/nir/nir_opt_if_store_forward.c | defs_equal(nir_def *a, nir_def *b, unsigned depth)
Two different SSA values are treated as equal if they are the same operation on equal inputs. Intrinsics qualify only with the static `NIR_INTRINSIC_CAN_REORDER` flag, which the memory loads handled here do not have, so an address that itself depends on a buffer read matches only when it is the same SSA value.

@ src/compiler/nir/nir_opt_if_store_forward.c | writes_memory(nir_instr *instr)
Conservative: a call, or any intrinsic without `NIR_INTRINSIC_CAN_ELIMINATE`, counts as a write. That includes stores, atomics and barriers.

@ src/compiler/nir/nir_opt_if_store_forward.c | last_store(nir_block *block)
Returns the last memory-writing instruction of a branch's final block, and only if it is a full, non-volatile store. Anything that could write after it would have been found first by the reverse walk.

@ src/compiler/nir/nir_opt_if_store_forward.c | nir_intrinsic_instr *se = st ? last_store(else_end) : NULL;
Both branches need such a store. An if without an else has an empty else block, so it never qualifies.

@ src/compiler/nir/nir_opt_if_store_forward.c | if (writes_memory(instr))
The scan of the merge block stops at the first write, so every load it reaches still sees what the branches stored. Loads of other addresses are skipped, not treated as a barrier.

@ src/compiler/nir/nir_opt_if_store_forward.c | nir_def_replace(&ld->def, &phi->def);
The stores stay. Only the load is removed, and the phi takes the stored value from whichever branch ran.
