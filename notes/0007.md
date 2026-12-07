GPUs run shader invocations in groups (subgroups). NIR's divergence analysis marks every value as uniform, meaning the same in all invocations of a group, or divergent. Backends use this to keep uniform values in cheaper storage and to avoid per-invocation work.

A driver that sets `nir_divergence_uniform_load_tears` says that on its hardware a load can be interrupted by a store from another group, so even a load from a uniform address may return different values in different invocations. The analysis then treats such a load as divergent, unless the access is marked `ACCESS_NON_WRITEABLE` or the shader has `assume_no_data_races` and the load is neither atomic nor volatile. ir3 sets this option.

@ src/compiler/spirv/spirv_to_nir.c | b->shader->info.assume_no_data_races = true;
The `break` added above separates the OpenCL case from `Simple` and `GLSL450`, which keep the old behaviour. The Vulkan case below already sets the same flag.
