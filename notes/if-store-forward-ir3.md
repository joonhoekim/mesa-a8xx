`ir3_finalize_nir` runs once per shader. At this point SSBO accesses are still the generic `load_ssbo` and `store_ssbo` intrinsics that the pass looks for; ir3 replaces them with its own `_ir3` forms later, when a variant is compiled.

@ src/freedreno/ir3/ir3_nir.c | if (OPT(s, nir_opt_if_store_forward))
Like the other loop passes, this runs for compute shaders and OpenCL kernels only. The pass only replaces loads by phis; when it made progress, `ir3_optimize_loop` reruns ir3's general NIR optimizations on the result.
