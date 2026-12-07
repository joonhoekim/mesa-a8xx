A fence here is the kernel's handle for "this submitted GPU work has finished". The gallium driver waits on one through `fd_pipe_wait`, which ends in the `DRM_MSM_WAIT_FENCE` ioctl. The request structure has a `flags` field that Mesa left at zero.

@ drm/freedreno_drmif.h | FD_VERSION_WAIT_BOOST = 11,
The values of this enum are minor versions of the msm kernel driver; `fd_device_version` returns the minor version read when the device was opened.

@ drm/msm/msm_common.h | uint32_t flags)
This helper is shared by the gallium driver and Turnip, so the new parameter touches both callers.

@ drm/msm/msm_pipe.c | MSM_WAIT_FENCE_BOOST : 0;
Only the native msm backend is changed. The virtio backend has its own wait function.
