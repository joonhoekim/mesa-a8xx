`ir3_finalize_nir` runs once per shader; `OPT` returns whether the pass changed anything, and `ir3_optimize_loop` repeats ir3's general NIR optimizations until they stop making progress.

@ src/freedreno/ir3/ir3_nir.c | if (OPT(s, nir_opt_loop_strength_reduce))
This sits inside the block for compute shaders and OpenCL kernels. The pass leaves the replaced `imul` instructions without uses and emits the per-iteration deltas as unfolded expressions before the loop; the `ir3_optimize_loop` run removes the former and folds the latter. Running before the unroller means the unrolled copies of the body contain the additions, not the multiplies.
