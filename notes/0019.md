This is the same register write in the Gallium driver, which serves OpenGL compute shaders and, through rusticl, OpenCL kernels. The Vulkan driver has its own copy of the code, changed by the previous patch.

@ src/gallium/drivers/freedreno/a6xx/fd6_compute.cc | .wgtilewidth = CHIP >= A8XX ? 0 : 4,
The surrounding block is `if (CHIP >= A7XX)`, and `cs_program_emit_local_size` is a template over `CHIP`, so the choice is made at compile time: a7xx keeps 4 by `tile_height`, a8xx writes 0 in both fields, which turns workgroup tiling off.
