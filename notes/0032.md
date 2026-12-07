A wave is the set of shader invocations the GPU runs together; ir3 can compile a shader for the base wave size or for twice that. `api_wavesize` is the size the shader may observe (as its subgroup size), `real_wavesize` the size ir3 may actually use. Both start as `IR3_SINGLE_OR_DOUBLE`, which lets a heuristic in ir3 (`ir3_should_double_threadsize`) decide per shader.

@ ir3/ir3_gallium.c | uses_subgroups(nir_shader *nir)
The `NIR_INTRINSIC_SUBGROUP` flag covers the subgroup operations (ballot, reductions and so on). The system values and the subgroup-scoped barrier do not carry that flag and are listed by hand.

@ ir3/ir3_gallium.c | if (!is_compute || !ctx->screen->info->props.has_dual_wave_dispatch ||
When this condition is false nothing is assigned, so both options keep `IR3_SINGLE_OR_DOUBLE`. The patch allows the doubled size; it does not force it. `is_compute` is true for GL compute shaders as well as OpenCL kernels.
