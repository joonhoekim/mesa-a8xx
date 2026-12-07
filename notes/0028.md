`ldg` is the ir3 instruction emitted for `load_global_offset`: a load from a GPU address. `isam` is the instruction emitted for `txf`. This patch turns on the rewrite added in the previous one for the Adreno backend.

@ ir3/ir3_compiler.c | .prefer_txf_for_restrict_global = true,
`ir3_base_options` is the table every generation starts from, which is why the option is not limited to a8xx.
