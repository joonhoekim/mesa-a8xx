A syncobj is a kernel object that holds a fence and can be waited on from user space; Vulkan drivers use them for fences and semaphores. `util_sync_provider` is a table of syncobj operations, and the implementation in this file forwards each one to libdrm. This patch only acts on waits that already carry the flag; the next two patches make a driver set it.

@ util/u_sync_provider.c | drm_syncobj_wait_deadline(struct util_sync_provider *p, uint32_t *handles, uint64_t *points,
Both ioctl structures have a `deadline_nsec` field. It is not named in the initializers, so it is zero.

@ util/u_sync_provider.c | if (ret != -EINVAL)
`EINVAL` can mean the kernel does not know the flag or that some other argument is wrong. The wait is repeated without the flag; only if that second try does not return `EINVAL` is the flag blamed and `no_wait_deadline` set.
