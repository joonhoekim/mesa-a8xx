No new mechanism: this widens which arguments enter the pass from the two previous steps. After it, `ro_mask` means "candidate" and `restrict_mask` means "const and restrict, trusted without the launch check". The pass still drops any argument that a store goes through, so the `const` keyword is no longer needed to find the read-only ones.

@ rusticl/core/kernel.rs | CLC_KERNEL_ARG_TYPE_VOLATILE == zero
`volatile` arguments stay out, matching the pass itself, which skips loads marked `ACCESS_VOLATILE`.
