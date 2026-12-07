`nir_opt_loop_unroll` unrolls a loop completely when its trip count is at most `max_unroll_iterations` and its estimated cost (instruction cost times trip count) is at most 26 times that limit. With 32 the budget is 832; the loop in the commit message costs about 29 times 31 or 32.

@ ir3/ir3_compiler.c | .max_unroll_iterations_aggressive = 128,
This value replaces the limit, and with it the cost budget, in two cases the pass checks itself: the trip count is exact and the body is straight-line code containing a load at a non-constant address or a texture fetch with a non-constant source, or the trip count is exact and every `if` in the body becomes constant once the loop is unrolled. Other loops keep the limit of 32.
