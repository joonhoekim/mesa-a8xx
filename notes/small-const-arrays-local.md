The pass added two patches earlier only sees tables declared `__constant` at file scope. The same table written as a `const` array inside the kernel function looks different in NIR: clang makes it a local variable (`nir_var_function_temp`) and fills it with one `memcpy_deref` from an unnamed constant, and the lookups read the local variable. This patch lets the pass treat such a local array as the constant it was copied from. The lookup itself is moved into `build_lookup()`, shared by both cases.

@ src/compiler/nir/nir_lower_small_const_arrays.c | nir_variable *var = whole_var(&cpy->src[0], nir_var_function_temp);
First step: collect the candidates. A candidate is a local variable that is the destination of a `memcpy_deref` as a whole (the deref is the variable itself, not an element or a cast). The source must be a whole constant variable with the same element type, and the size must be exactly the array. A second memcpy into the same variable disqualifies it.

@ src/compiler/nir/nir_lower_small_const_arrays.c | return nir_block_dominates(cpy->instr.block, instr->block);
Second step: every other use of the variable must be a load of one element, and the memcpy must dominate that load, so that the load cannot run before the array is filled. Inside one block the instructions after the memcpy are walked instead. If the array is also stored to, passed to a call, cast to another type or copied, the pass leaves it alone: its contents are then not known to be the constant's.

@ src/compiler/nir/nir_lower_small_const_arrays.c | is_same_type_cast(nir_deref_instr *deref)
clang puts a cast between the element and the load that only states the alignment (`align_mul=4`). It does not change the type, so it is looked through; any other cast disqualifies the array.

@ src/compiler/nir/nir_lower_small_const_arrays.c | nir_instr_remove(&tables[i].cpy->instr);
Last step: each load becomes the select chain over the initializer, and the memcpy, which now writes an array nobody reads, is removed. The local variable itself goes away in the dead-variable pass that rusticl runs next.
