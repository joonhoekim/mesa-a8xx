# Changes

Patches are named by their id in [`patches/topics`](patches/topics).

## mesa-2026.12.07

Mesa commit `cbf238e378d2`, tree `1f80569e9588`. Tests: [testing/2026-12-07.md](testing/2026-12-07.md).

- Patches put in topic order. `uniform-global-loads` and `runtime-unroll-ir3` each take in a later fix that was a
  separate patch; the syncobj deadline patch is split into `sync-deadline-util`, `sync-deadline-vulkan` and
  `sync-deadline-tu`. Commit messages rewritten. This alone changed no code (it is the state of the tag
  `source-of-mesa-2026.11.29`); the changes below do.
- `runtime-unroll-ir3`, `strength-reduce-ir3`, `if-store-forward-ir3`: the three loop passes now run for compute
  shaders and OpenCL kernels only (strength reduction and store forwarding used to run for graphics stages as
  well, without having been measured there).
- `runtime-unroll-pass`: cross-lane intrinsics and memory loads are recognised by intrinsic, not by name. System
  values named `load_global_*` no longer count as memory loads.
- `queue-flush`: no longer rescans the pending list on every enqueue.
- `txf-restrict`: a driver reporting a texel buffer offset alignment of 0 no longer divides by zero.
- `more-waves`, `sync-deadline-util`: comments only.

## mesa-2026.11.29

Tag `source-of-mesa-2026.11.29`. Mesa main `afec8ff30389` plus the patches; Mesa tree `cdd2daf2bf33`. Built before
this repository existed, so the commit id the drivers of that release report is not the one `build.sh` gives.
