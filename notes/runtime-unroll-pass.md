NIR keeps control flow structured: a loop is a `nir_loop` node whose body is a list of blocks and ifs, and it is left through a `break` inside an if, called a terminator. A phi in the first block of the loop (the header) merges the value from before the loop with the value from the previous iteration. An induction variable is such a phi whose in-loop value is the phi itself plus a step. The trip count is the number of iterations; a lane is one of the invocations that execute together.

@ src/compiler/nir/nir_opt_loop_unroll.c | find_iv_step(nir_def *def, nir_loop *loop, nir_scalar *step)
The step has to be a constant, defined outside the loop, or defined in the header block, because the new guard is built in the header of the unrolled loop and reads it there.

@ src/compiler/nir/nir_opt_loop_unroll.c | if (!info || info->complex_loop || info->exact_trip_count_known ||
`loop->info` comes from NIR's loop analysis. Loops with a known trip count are left to `nir_opt_loop_unroll`; the `partially_unrolled` and `dont_unroll` tests keep the pass away from its own output.

@ src/compiler/nir/nir_opt_loop_unroll.c | case nir_intrinsic_elect_any_ir3:
The `NIR_INTRINSIC_SUBGROUP` and `NIR_INTRINSIC_QUADGROUP` flags tested above cover the generic subgroup operations; the cases listed here are driver intrinsics that work across lanes but do not carry the flags. The same switch sets `has_load` for memory and image loads: a loop without one is not unrolled.

@ src/compiler/nir/nir_opt_loop_unroll.c | loop_prepare_for_unroll(loop);
This existing helper lowers the header phis to registers, so the pieces can be cloned without repairing phis; `nir_lower_reg_intrinsics_to_ssa_impl` in the entry point rebuilds SSA. The loop is then cut into `hdr` (code before the exit test), `ifl` (the exit if) and `body` (the rest).

@ src/compiler/nir/nir_opt_loop_unroll.c | nir_def *stay = nir_iand(&b, nir_iand(&b, stay1, stay2), no_wrap);
`stay1` is the original condition, `stay2` the same comparison with `i + (factor - 1) * s`. A constant step was bounded in the candidate test; a run-time step gets the same bound here, so the multiply cannot overflow and comparing `last` with `iv` detects a wrap.

@ src/compiler/nir/nir_opt_loop_unroll.c | if (loop->partially_unrolled && loop->control != nir_loop_control_dont_unroll)
The remainder loop was marked `dont_unroll`, so this selects the unrolled loop. `hoist_from_ifs` walks a branch's first block in order; an instruction that was moved out counts as outside the if for the ones after it.
