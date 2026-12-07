rusticl is Mesa's OpenCL implementation, written in Rust on top of the gallium drivers (freedreno for Adreno). It compiles OpenCL C to SPIR-V and then calls vtn to get NIR.

@ src/gallium/frontends/rusticl/mesa/compiler/clc/spirv.rs | opencl_native_fast_sincos: true,
This struct literal fills `spirv_to_nir_options` for every kernel, with no device check, so the option is on for all drivers. It has no effect on kernels built without fast relaxed math: vtn only switches a `sin` or `cos` call whose result carries the `FPFastMathMode` decoration with `Fast` or `AllowTransform`.
