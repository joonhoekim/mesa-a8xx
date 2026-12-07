`ir3_finalize_nir` runs once per shader, before any variant is compiled. `OPT` runs a NIR pass and returns whether it changed anything. `ir3_optimize_loop` repeats ir3's set of general NIR optimizations (copy propagation, CSE, constant folding, `nir_opt_loop_unroll` and others) until none of them makes progress.

@ src/freedreno/ir3/ir3_nir.c | if (mesa_shader_stage_is_compute(s->info.stage)) {
`mesa_shader_stage_is_compute` is true for `MESA_SHADER_COMPUTE` and `MESA_SHADER_KERNEL` (OpenCL). The later patches that add loop passes put them in this block too, so graphics shaders are compiled as before.

@ src/freedreno/ir3/ir3_nir.c | ir3_optimize_loop(compiler, &loop_options, s);
The unroller only accepts a loop whose exit test compares a header phi, updated by a single `iadd`, with a loop-invariant value; that is the form loops have after this cleanup.

@ src/freedreno/ir3/ir3_nir.c | if (OPT(s, nir_opt_loop_unroll_runtime, 4, 80))
4 is the number of body copies and 80 the limit for the `instr_cost` that NIR's loop analysis computes. `ir3_nir_lower_uniform_global_loads`, later in this function, runs `nir_divergence_analysis` itself (it marks values that can differ between the invocations of a wave), so it sees the unrolled loops.
