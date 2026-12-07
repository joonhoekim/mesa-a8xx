The local size is the OpenCL work-group size. rusticl builds each kernel into variants: `Default` works for any enqueue, `Optimized` assumes that the global offsets are zero and, if the kernel has a `work_group_size_hint`, that the local size equals the hint. A `CompilationResult` is the NIR of one build plus its argument layout.

@ src/gallium/frontends/rusticl/core/kernel.rs | if variant == NirKernelVariant::Default {
`Specialized` is treated like `Optimized` here and in the two assertions below: no base global invocation id and no base workgroup id. The enqueue code only asks for a specialized build after it has chosen `Optimized`.

@ src/gallium/frontends/rusticl/core/kernel.rs | let (key, _) = slot.get_or_init(|| {
The slots are tried in order. `get_or_init` returns the stored entry, or compiles one for this local size if the slot is still empty, so a new size takes the first free slot. If all slots hold other sizes the function returns `None` and the caller keeps `Optimized`.

@ src/gallium/frontends/rusticl/core/kernel.rs | && default_build.nir.workgroup_size_variable()
The clone is taken before `compile_nir_variant()` lowers `default_build`. `specialize()` later copies it, and `set_workgroup_size()` on the copy stores the size and clears the variable flag before the usual variant compile.
