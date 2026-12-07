`vk_drm_syncobj_wait_many` is the common Vulkan runtime function that waits on DRM syncobjs. It builds the wait flags and calls `device->sync->wait` or `timeline_wait`, the provider functions changed in the previous patch.

@ runtime/vk_drm_syncobj.c | if (device->syncobj_wait_deadline && abs_timeout_ns > os_time_get_nano() &&
A timeout that has already passed is a poll: the caller is only checking, so there is no reason to speed the GPU up. `VK_SYNC_WAIT_PENDING` waits for work to be attached to the syncobj, not for it to finish, and is left out for the same reason.
