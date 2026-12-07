ir3 calls one shader invocation a fiber and the group of fibers that the hardware runs together a wave (a subgroup in Vulkan terms). The NIR intrinsic `elect` is true in exactly one active fiber of the wave, so the body of `if (elect)`, the elect block, runs once per wave. `read_first_invocation` then copies a value from one fiber to all of them.

@ src/freedreno/ir3/ir3_nir.c | if (intr->def.divergent || intr->def.bit_size > 32)
`divergent` is filled in by `nir_divergence_analysis()`, called below.

@ src/freedreno/ir3/ir3_nir.c | nir_push_if(&b, nir_elect(&b, 1));
The loads are collected before this loop because inserting an `if` splits the block that is being walked. The clone goes into the then-branch, the else-branch yields an undefined value, and a phi joins the two.

@ src/freedreno/ir3/ir3_nir.c | nir_intrinsic_set_access(load, nir_intrinsic_access(load) | ACCESS_VOLATILE);
`nir_intrinsic_can_reorder()` returns false for volatile accesses, which is what stops peephole select. The divergence analysis treats a volatile load as one that may tear, so it is divergent and `is_uniform_global_load()` skips it on a later run.
