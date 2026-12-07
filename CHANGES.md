# Changes

Patches are named by their id in [`patches/topics`](patches/topics).

## mesa-2026.12.08.2

Mesa commit `3671c8a17809`, tree `0cf8d93ae277`. Tests: [testing/2026-12-08-2.md](testing/2026-12-08-2.md).

- New patch `small-const-arrays-local` (40 patches now): a lookup table declared as a `const` array inside a
  kernel function is turned into selects like a `__constant` one. Found with `bench/clbench`: its `nms` case
  took nine times as long as the same pass with `__constant` tables.

## mesa-2026.12.08

Mesa commit `cbedbf832bba`, tree `8e88c7e0ba31`. Tests: [testing/2026-12-08.md](testing/2026-12-08.md).

- Rebased from Mesa main `afec8ff30389` (2026-11-28) to `f490b6723c60` (2026-12-07). Two patches conflicted.
- `linear-launch-tu`, `linear-launch-freedreno`: upstream now computes the workgroup tile height in
  `ir3_cs_wg_tile_height()`, sized to match compressed-image rows, and writes `SP_CS_WGE_CNTL` at dispatch. The
  patches turn the tiling off on a8xx in the new place. Measured again against the new tiling, the linear launch
  is still the faster one on the A840 (numbers in the message of `linear-launch-freedreno`).
- No patch dropped. Upstream ir3 changed its multiply handling in between, so the patches it could have made
  redundant, and `linear-launch-freedreno` and `linear-dispatch-shared`, were switched off one at a time and timed; none is faster off
  (see the test record).
- `linear-dispatch-shared`: the message carries the new measurement.
- `fastmath-decorations`, `autotune-fence`: `Fixes:` tags.
- New: [`bench/clbench.c`](bench/clbench.c), the small OpenCL kernels used for these timings, and a
  [`build`](.github/workflows/build.yml) workflow that builds the drivers on a GitHub arm64 runner.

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
