`nir_opt_algebraic.py` is a table of `(search, replace, condition)` tuples from which Mesa generates a pattern matcher. In a pattern, `a` matches any value, `#b` matches a constant, and a name in parentheses such as `(is_pos_power_of_two)` is a C predicate that the constant has to pass. With b = 2^k, `('find_lsb', b)` is k and `('iadd', b, -1)` is 2^k - 1; both are folded to constants afterwards.

@ src/compiler/nir/nir_opt_algebraic.py | (('idiv', a, '#b(is_pos_power_of_two)'), ('ishr'
NIR shifts use only the low bits of the count (`src1 & (bits - 1)`), so `('ishr', a, -1)` shifts by `bits - 1` at any bit size and gives all ones for a negative `a` and 0 otherwise. For -7 / 4: -7 + 3 = -4, and -4 >> 2 = -1. The shift alone would give -2.

@ src/compiler/nir/nir_opt_algebraic.py | (('idiv', a, '#b(is_neg_power_of_two)'), ('ineg'
The same with `iabs(b)` as the divisor and the result negated. `is_neg_power_of_two` rejects the most negative integer, so `iabs(b)` does not overflow.
