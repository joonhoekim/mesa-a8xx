In NIR an OpenCL `__constant` array is a variable with mode `nir_var_mem_constant` and its values in `constant_initializer`. A read is a `load_deref` through a deref chain, here `deref_var` followed by `deref_array` with the index. `bcsel(c, a, b)` is the select operation: `a` where `c` is true, otherwise `b`. The pass is only added here; nothing calls it yet.

@ src/compiler/nir/nir_lower_small_const_arrays.c | nir_src_is_const(deref->arr.index))
Only loads with a run-time index directly into the variable are handled. A trivial cast between the load and the array deref is skipped first.

@ src/compiler/nir/nir_lower_small_const_arrays.c | len < 2 || len > max_len)
Elements must be scalars, so arrays of vectors, structs or arrays are left in memory. The caller chooses `max_len`.

@ src/compiler/nir/nir_lower_small_const_arrays.c | res = nir_bcsel(b, nir_ieq_imm(b, index, i), val, res);
The chain starts with element 0 and wraps one compare and select around it for each further element, `len - 1` of each in total. An index that matches none of them falls through to element 0.
