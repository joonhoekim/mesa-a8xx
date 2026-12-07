A `txf` result in NIR is always four 32-bit channels. The previous steps used that directly; here the view format carries the element size, and the channels are cut back down after the fetch.

@ rusticl_nir.c | if (args[loc].bits && args[loc].bits != intr->def.bit_size)
One argument gets one view format, so loads of different sizes from the same argument (a `uchar*` also read through a cast to `uint*`, for example) rule it out.

@ rusticl_nir.c | if (args[i].bits < 32 && args[i].loads < 2 && !args[i].in_loop)
`loads` counts load instructions in the shader, not executions, which is why a single load inside a loop is tested separately with `in_loop`.

@ rusticl_nir.c | nir_u2uN(
The UINT view zero-extends each element to 32 bits; this truncates it to the size the replaced load produced.

@ rusticl/core/kernel.rs | let texels = (buffer.size - offset) / (bits as usize / 8 * comps as usize);
The element count checked against the driver limit now depends on the element size: a byte buffer has four times as many texels as the same buffer viewed as 32-bit.
