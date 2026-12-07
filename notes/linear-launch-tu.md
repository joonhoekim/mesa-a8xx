A compute dispatch is a 3D grid of workgroups, and each workgroup runs `local_size` invocations of the shader. `SP_CS_WGE_CNTL` configures how the GPU launches the workgroups. According to the register description in `a6xx.xml`, the dispatcher launches workgroups in tiles of `WGTILEWIDTH` by `WGTILEHEIGHT` when both fields are non-zero and the dispatch has more than one workgroup in both x and y.

@ src/freedreno/vulkan/tu_cmd_buffer.cc | bool tile_wgs = CHIP < A8XX;
`tu_cs_wge_cntl` builds the register value for a7xx and later and is a template over `CHIP`, so this is a compile-time constant in each instance. `tile_height` comes from `ir3_cs_wg_tile_height()`: the tile is sized so that, when invocations map to texels, it lines up with the 16-texel rows of a compressed (UBWC) image. It is still computed but only used below a8xx.

@ src/freedreno/vulkan/tu_cmd_buffer.cc | .wgtilewidth = tile_wgs ? 4 : 0,
Zero in both fields turns the tiling off. This is the order of whole workgroups. `WORKGROUPRASTORDERZFIRSTEN`, the field above, is left as it was. The order of invocations inside a workgroup is a separate field, `WORKITEMRASTORDER` in `SP_CS_WIE_CNTL_1`.

The measurement behind this patch was made with OpenCL kernels, which go through the Gallium driver changed by the next patch; the numbers are in its message.
