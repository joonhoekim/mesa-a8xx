ir3 has two kinds of registers. Normal registers hold one value per fiber (shader invocation); shared registers hold one value for the whole wave (the group of fibers run together). On hardware with a scalar ALU, arithmetic whose destination is a shared register runs there instead of on the vector ALU. A vector instruction that reads such a result needs the `(ss)` flag, which makes it wait until the shared register has been written.

With `has_scalar_alu` set, ir3 gives every non-divergent ALU result and phi a shared register. Without it, those values are computed in normal registers like any other.

@ src/freedreno/common/freedreno_devices.py | GPUProps(shading_rate_matches_vk = True,
The list of `GPUProps` is applied in order, so this last entry overrides `has_scalar_alu = True` from `a7xx_base`. `has_scalar_predicates`, also set in `a7xx_base`, is not changed. The two entries touched by the patch are the three-slice and two-slice configurations of the Adreno 840; other a8xx entries keep the scalar ALU.
