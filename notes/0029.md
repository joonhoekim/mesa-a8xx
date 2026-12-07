Without `restrict`, the compiler may no longer assume that a store through another pointer leaves the argument's memory alone. This step replaces that promise with two checks: one at compile time on where stores go, one at launch on which buffers are bound.

@ rusticl_nir.c | bool untraced_write = false;
Set by any store whose address cannot be traced to a kernel argument, and by every other intrinsic that writes memory visible outside the shader (`nir_intrinsic_writes_external_memory`, which does not count scratch or shared memory). One such write disqualifies all arguments that are not in `restrict_mask`.

@ rusticl/core/kernel.rs | fn buffer_unshared(
The launch half. `root` maps a sub-buffer to its parent, so two sub-buffers of one buffer count as shared even when their ranges do not overlap.

@ rusticl/core/kernel.rs | Some(KernelArgValue::SVM(_) | KernelArgValue::BDA(_)) => false,
An argument set to a raw pointer or device address could point anywhere, so any such argument makes the launch use the default build.
