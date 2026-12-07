A compute dispatch is a 3D grid of workgroups, and each workgroup runs `local_size` invocations of the shader. `SP_CS_WGE_CNTL` configures how the GPU launches the workgroups. According to the register description in `a6xx.xml`, the dispatcher launches workgroups in tiles of `WGTILEWIDTH` by `WGTILEHEIGHT` when both fields are non-zero and the dispatch has more than one workgroup in both x and y.

@ src/freedreno/vulkan/tu_shader.cc | bool tile_wgs = CHIP < A8XX;
`tu6_emit_cs_config` is a template over `CHIP`, so this is a compile-time constant in each instance. The branch shown here is the a7xx and later one; the a6xx branch above it writes a register layout without tile fields. `tile_height` (3, 5, 9 or 17, by the largest power of two up to 8 that divides `local_size[1]`) is still computed but only used below a8xx.

@ src/freedreno/vulkan/tu_shader.cc | .wgtilewidth = tile_wgs ? 4 : 0,
Zero in both fields turns the tiling off. This is the order of whole workgroups. The order of invocations inside a workgroup is a separate field, `WORKITEMRASTORDER` in `SP_CS_WIE_CNTL_1`, set a few lines below.
