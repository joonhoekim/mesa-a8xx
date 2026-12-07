In NIR a loop is a `nir_loop` node. A phi in its first block (the header) merges the value from before the loop with the value from the previous iteration. A basic induction variable is a header phi whose in-loop value is the phi plus a loop-invariant step. Strength reduction replaces an expensive operation that is recomputed in every iteration (here `imul`) with a cheaper one that updates the previous result (an add).

@ src/compiler/nir/nir_opt_loop_strength_reduce.c | is_invariant(nir_def *def, nir_loop *loop, unsigned depth)
A value defined inside the loop still counts as invariant if it is a constant, or ALU or a load built from invariant values. The load has to pass `nir_instr_can_speculate`, because `clone_expr` later copies these instructions to before the loop, where they run even if the original was inside an if.

@ src/compiler/nir/nir_opt_loop_strength_reduce.c | is_affine(struct lsr_state *st, nir_def *def, unsigned depth, bool *uses_iv)
Affine means built from induction variables and invariants with add, subtract, negate, shift left by an invariant, and multiply by an invariant. A multiply of two varying values is rejected.

@ src/compiler/nir/nir_opt_loop_strength_reduce.c | iv_delta(struct clone_ctx *c, nir_def *def)
This walks the same expression and emits, before the loop, the amount by which it grows per iteration: the step for an induction variable, and the same operation applied to the delta for the other cases. With constant steps the result folds to a constant later.

@ src/compiler/nir/nir_opt_loop_strength_reduce.c | if (nir_block_num_preds(header) != 2)
Two predecessors mean one entry and one back edge. The in-loop predecessor is recorded as `latch`; the new add is placed at its end, so it runs once per iteration.

@ src/compiler/nir/nir_opt_loop_strength_reduce.c | nir_def_rewrite_uses(&mul->def, &phi->def);
The multiply is left without uses, for dead code elimination to remove. There is no cost test: every qualifying scalar `imul` is replaced, up to 64 per loop, including those inside ifs. Multiplies in nested loops are handled when the inner loop is visited.

@ src/compiler/nir/nir_opt_loop_strength_reduce.c | st.ivs[st.num_ivs++] = (struct lsr_iv){ &phi->def, v0, delta };
The new phi is itself registered as an induction variable (the table holds 16), so a later multiply that uses this product is affine as well.
