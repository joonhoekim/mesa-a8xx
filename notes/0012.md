NIR describes a variable access as a chain of deref instructions: `deref_var` names the variable, `deref_array` selects an element, `deref_cast` reinterprets a pointer as another type, and `deref_ptr_as_array` indexes from a pointer as C pointer arithmetic does. `nir_lower_vars_to_ssa` turns local variables into SSA values, but only when every access is a plain var, array and struct chain.

@ src/compiler/nir/nir_deref.c | if (cast->type != glsl_get_array_element(parent->type))
Only a cast to exactly the element type is a decay. A cast of `float[4]` to some other pointer type is left alone.

@ src/compiler/nir/nir_deref.c | if (cast->cast.ptr_stride != glsl_get_explicit_stride(parent->type))
A cast records the stride that pointer arithmetic on it will use. The replacement is only correct when that equals the array's own stride, so that index `n` from the pointer is element `n` of the array.

@ src/compiler/nir/nir_deref.c | nir_deref_instr *replace = nir_build_deref_array_imm(b, parent, 0);
Every user of the cast now sees `&weights[0]`. `opt_deref_ptr_as_array()`, further down in this file, handles a `ptr_as_array` whose parent is an array deref by adding the two indices and taking over the parent's parent, which gives `deref_array &weights[1]`.
