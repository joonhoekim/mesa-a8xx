A backend may compute `a / b` as `a * (1 / b)`. For a very small or very large `b` the reciprocal can flush to zero even though the quotient is representable, so this pass multiplies both operands by a constant first: by 0.25 when `|b|` is above 2^126 and by 2^24 when it is below 2^-126. Per 32-bit division that adds an absolute value, two compares, four multiplies and four selects, which the context lines below show.

@ src/compiler/nir/nir_scale_fdiv.c | if (alu->fp_math_ctrl == nir_fp_fast_math)
`nir_fp_fast_math` is 0, so this is true only when the division has no restriction bit at all. A division that merely allows some transformations still has other bits set and is scaled as before. The 16-bit case above is not touched; it converts to 32 bits and divides there.
