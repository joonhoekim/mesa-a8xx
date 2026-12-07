OpenCL has two versions of these builtins. `sin` and `cos` have accuracy requirements, and vtn implements them by calling functions from libclc, a library of OpenCL builtins that is linked in as NIR. `native_sin` and `native_cos` have implementation-defined accuracy, and vtn turns them directly into the NIR operations `fsin` and `fcos`, which a driver maps to its hardware instruction.

@ src/compiler/spirv/vtn_opencl.c | fast_math_transform_cb(struct vtn_builder *b
`vtn_foreach_decoration()` calls this for each decoration of a value. It only records whether one of them is an `FPFastMathMode` with `Fast` or `AllowTransform`.

@ src/compiler/spirv/vtn_opencl.c | glsl_get_bit_size(vtn_get_type(b, w[1])->type) == 32
`w[1]` is the result type and `w[2]`, used two lines below, the result id. Only 32-bit floats and vectors of them qualify; half and double keep the libclc path.

@ src/compiler/spirv/vtn_opencl.c | cl_opcode = cl_opcode == OpenCLstd_Sin ? OpenCLstd_Native_sin : OpenCLstd_Native_cos;
The opcode is rewritten before the `switch`, so the existing `Native_sin` and `Native_cos` cases do the work. `ext_opcode` is updated as well because that is the value passed on to the handlers.
