An OpenCL `global` pointer argument is a buffer the kernel reads with `load_global_offset`, a NIR intrinsic that takes a 64-bit base address and an offset. A texel buffer is the same memory bound as a one-dimensional texture with a pixel format, and `txf` (texel fetch) reads one texel of it by integer index, without filtering. This patch teaches rusticl, the OpenCL frontend, to turn the first into the second.

rusticl compiles each kernel several times: a `Default` build that works for any launch, and `Optimized` and `Specialized` builds that assume more. Only the latter two get the rewrite, so the default build is always there to fall back to.

@ rusticl/core/kernel.rs | RoTexture(usize, u8),
`compiled_args` is the list the launch code walks to fill the kernel's inputs. The new entry tells it to bind one more sampler view for an argument that is also passed as an address in the usual way.

@ rusticl/core/kernel.rs | fn ro_textures_usable(
Runs at every launch, on the actual argument values. The count at the top is the number of image views the launch will bind first; each texel buffer must land on the texture index the shader was compiled with.

@ rusticl/core/kernel.rs | if variant != NirKernelVariant::Default && nir_options.prefer_txf_for_restrict_global {
The qualifiers come from the SPIR-V argument metadata. The mask is 64 bits wide, so arguments past the 64th are left alone.

@ rusticl_nir.c | ro_tex_texel_comps(nir_intrinsic_instr *load)
A load can use a texel of `c` components only if its offset is known to be a multiple of the texel size. The argument gets the smallest `c` over all its loads.

@ rusticl_nir.c | ro_tex_base_loc(nir_def *base)
Finds which kernel argument an address comes from. Addresses that went through anything else (a select, pointer arithmetic on the base) give -1 and their loads stay as they are.

@ rusticl_nir.c | nir_def *coord = nir_ushr_imm
Byte offset to texel index. A load wider than one texel becomes several fetches at consecutive indices, reassembled with `nir_vec`.
