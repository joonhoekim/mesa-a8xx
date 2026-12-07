# Mesa patches for Adreno 8xx compute (Turnip and rusticl)

40 patches on upstream [Mesa](https://gitlab.freedesktop.org/mesa/mesa) that make Vulkan compute (Turnip) and
OpenCL (rusticl on freedreno) faster on the Adreno 840, plus a few fixes found on the way. They are the source of
the `mesa-*` releases of [tb323fu-linux](https://github.com/joonhoekim/tb323fu-linux) (Linux on the Lenovo Y700
Gen 5, TB323FU), which until now were published as binaries only. This repository says what is in those binaries
and lets you build them yourself.

- **Read them:** <https://joonhoekim.github.io/mesa-a8xx/> shows each patch with notes next to the code. The
  site is built from this repository (`python3 tools/site.py`).
- **Base:** Mesa `main` at the commit in [`BASE`](BASE) (27.0.0-devel, 2026-12-07).
- **Releases:** the tag `source-of-mesa-2026.11.29` is what the `mesa-2026.11.29` release was built from (Mesa
  tree `cdd2daf2bf33`). Each later release is built from the tag of this repository that has the release's
  name; see
  [CHANGES.md](CHANGES.md).
- **Upstream:** none of this has been sent to Mesa yet. Most of it is not specific to one device (see the table);
  the plan is to send it as merge requests in the groups the patches form.
- **Measured on** an Adreno 840 only (Snapdragon 8 Elite Gen 5). The results per release are in the
  [release notes](https://github.com/joonhoekim/tb323fu-linux/releases) and in
  [Performance](https://github.com/joonhoekim/tb323fu-linux/blob/main/docs/performance.md).

## Build

On an arm64 Debian 13 (trixie) system or container:

```sh
apt install build-essential git ca-certificates pkg-config meson ninja-build cmake bison flex \
  python3-mako python3-yaml python3-packaging python3-ply glslang-tools spirv-tools \
  llvm-19-dev libclang-19-dev libclang-cpp19-dev clang-19 libclc-19-dev libclc-19 libpolly-19-dev zstd \
  rustc cargo bindgen cbindgen rustfmt \
  libdrm-dev libexpat1-dev libudev-dev libzstd-dev zlib1g-dev libelf-dev libxml2-dev libffi-dev \
  libwayland-dev wayland-protocols libwayland-egl-backend-dev \
  libx11-dev libx11-xcb-dev libxcb1-dev libxcb-dri3-dev libxcb-present-dev libxcb-sync-dev \
  libxcb-shm0-dev libxcb-randr0-dev libxcb-xfixes0-dev \
  libxshmfence-dev libxrandr-dev libxext-dev libxfixes-dev
./build.sh
```

Mesa at this base asks for rustc 1.85 or newer, which is what trixie has. The releases and the
[`build`](.github/workflows/build.yml) workflow use the rustc of trixie-backports (1.96 in December 2026);
trixie's own 1.85 was tried once in that workflow and built. If a newer LLVM is installed next to 19, check that
`llvm-config` is the one from LLVM 19.

[`build.sh`](build.sh) fetches Mesa at the base commit, applies the patches, builds a static SPIRV-LLVM-Translator
for LLVM 19 and then Mesa with LLVM, clang and libclc linked in, the way the release is built. The result is in
`work/stage`: `usr/lib/libvulkan_freedreno.so` and `usr/lib/libRusticlOpenCL.so.*`, with their ICD files under
`usr/share/vulkan/icd.d` and `etc/OpenCL/vendors`. To try them without installing, copy the two ICD files, put
the full path of the library in each copy, and point `VK_DRIVER_FILES` and `OCL_ICD_VENDORS` at the copies. rusticl
also needs `RUSTICL_ENABLE=freedreno`. The build takes about half an hour on the Y700 Gen 5 itself and downloads
the translator and one Meson subproject (wayland-protocols).

`build.sh` applies the patches with a fixed committer and fixed dates, so the base plus the patches always give
the same Mesa commit id. That id is what the drivers report (`vulkaninfo`, `clinfo`), and it is in the
`BUILDINFO` file of a build, and of each release after mesa-2026.11.29, next to the tool versions and the checksums of the two libraries.
The binaries themselves are not bit-for-bit reproducible: the toolchain is whatever Debian has at the time. So
`BUILDINFO` says which source a binary claims to be built from; it does not prove it.

[`bench/clbench.c`](bench/clbench.c) times a few small OpenCL kernels written for this repository (an image pass,
a tiled matrix multiply, a convolution, signed divisions) and prints a checksum of the output; the numbers in
some patch messages come from it. [`bench/cltables.c`](bench/cltables.c) checks lookup tables in a kernel against
the same code on the CPU.

To use the patches on another Mesa tree: `git am patches/*.patch` on the base commit, then rebase.

## Patches

In topic order, from [`patches/topics`](patches/topics). The numbers in the file names only give the order.
The series was built and tested as a whole; a topic taken alone may need the ones before it.

<!-- PATCHES -->
### Fixes

Bugs that are independent of the rest.

| Patch | Applies to |
|---|---|
| [spirv: read the fast-math decorations of OpenCL.std results](patches/0001-spirv-read-the-fast-math-decorations-of-OpenCL.std-r.patch) | fix |
| [spirv: treat FPFastMathMode Fast as allowing everything](patches/0002-spirv-treat-FPFastMathMode-Fast-as-allowing-everythi.patch) | fix |
| [freedreno/a6xx: actually write the autotune fence on a7xx+](patches/0003-freedreno-a6xx-actually-write-the-autotune-fence-on-.patch) | a7xx and a8xx, fix |

### OpenCL fast math

Honour `-cl-fast-relaxed-math` in division, sin and cos.

| Patch | Applies to |
|---|---|
| [nir/scale_fdiv: leave fast-math divisions alone](patches/0004-nir-scale_fdiv-leave-fast-math-divisions-alone.patch) |  |
| [spirv: optionally lower fast-math OpenCL sin and cos to fsin/fcos](patches/0005-spirv-optionally-lower-fast-math-OpenCL-sin-and-cos-.patch) |  |
| [rusticl: use native sin and cos under fast relaxed math](patches/0006-rusticl-use-native-sin-and-cos-under-fast-relaxed-ma.patch) |  |

### Uniform global loads

Load a value that every fiber reads from the same address once per wave.

| Patch | Applies to |
|---|---|
| [spirv: assume no data races for the OpenCL memory model](patches/0007-spirv-assume-no-data-races-for-the-OpenCL-memory-mod.patch) |  |
| [ir3: load uniform global values in one fiber](patches/0008-ir3-load-uniform-global-values-in-one-fiber.patch) |  |

### Local-size variants

Compile an OpenCL kernel for the local size it is enqueued with.

| Patch | Applies to |
|---|---|
| [rusticl/kernel: compile a variant for the local size of the enqueue](patches/0009-rusticl-kernel-compile-a-variant-for-the-local-size-.patch) |  |

### Buffer memory

CPU reads of OpenCL buffers no longer go through write-combined memory.

| Patch | Applies to |
|---|---|
| [freedreno: allocate global buffers cached-coherent](patches/0010-freedreno-allocate-global-buffers-cached-coherent.patch) |  |

### Adreno 840 scalar ALU

A device setting.

| Patch | Applies to |
|---|---|
| [freedreno: disable the scalar ALU on Adreno 840](patches/0011-freedreno-disable-the-scalar-ALU-on-Adreno-840.patch) | Adreno 840 |

### Private arrays and constant tables

Keep small arrays and lookup tables out of memory.

| Patch | Applies to |
|---|---|
| [nir/deref: turn array-to-pointer decay casts into array derefs](patches/0012-nir-deref-turn-array-to-pointer-decay-casts-into-arr.patch) |  |
| [nir: add a pass that turns small constant table lookups into selects](patches/0013-nir-add-a-pass-that-turns-small-constant-table-looku.patch) |  |
| [rusticl: lower small constant arrays to selects](patches/0014-rusticl-lower-small-constant-arrays-to-selects.patch) |  |
| [nir/lower_small_const_arrays: handle tables that are local arrays](patches/0015-nir-lower_small_const_arrays-handle-tables-that-are-.patch) |  |

### Run-time loop unrolling

Unroll loops whose trip count is only known at run time.

| Patch | Applies to |
|---|---|
| [nir: add a pass that partially unrolls loops with a run-time trip count](patches/0016-nir-add-a-pass-that-partially-unrolls-loops-with-a-r.patch) |  |
| [ir3: unroll loops with run-time trip counts by four](patches/0017-ir3-unroll-loops-with-run-time-trip-counts-by-four.patch) |  |

### Signed division

Divide by powers of two without a multiply.

| Patch | Applies to |
|---|---|
| [nir/algebraic: divide signed values by powers of two with shifts](patches/0018-nir-algebraic-divide-signed-values-by-powers-of-two-.patch) |  |

### Compute dispatch order on a8xx

Launch workgroups and work-items in linear order where that is faster.

| Patch | Applies to |
|---|---|
| [tu: launch compute workgroups linearly on a8xx](patches/0019-tu-launch-compute-workgroups-linearly-on-a8xx.patch) | a8xx |
| [freedreno/a6xx: launch compute workgroups linearly on a8xx](patches/0020-freedreno-a6xx-launch-compute-workgroups-linearly-on.patch) | a8xx |
| [ir3: dispatch a8xx compute shaders with shared memory in linear order](patches/0021-ir3-dispatch-a8xx-compute-shaders-with-shared-memory.patch) | a8xx |

### Loop strength reduction

Replace integer multiplies in loops by induction variables.

| Patch | Applies to |
|---|---|
| [nir: add a strength reduction pass for integer multiplies in loops](patches/0022-nir-add-a-strength-reduction-pass-for-integer-multip.patch) |  |
| [ir3: reduce the strength of integer multiplies in loops](patches/0023-ir3-reduce-the-strength-of-integer-multiplies-in-loo.patch) |  |

### ir3 code generation for compute

Register pressure and SSBO loads at uniform addresses.

| Patch | Applies to |
|---|---|
| [ir3: aim for more waves for a8xx compute shaders](patches/0024-ir3-aim-for-more-waves-for-a8xx-compute-shaders.patch) | a8xx |
| [ir3: load SSBO values at uniform addresses with ldib, not isam](patches/0025-ir3-load-SSBO-values-at-uniform-addresses-with-ldib-.patch) |  |

### Store forwarding

A load after an if that stores in both branches takes the stored value.

| Patch | Applies to |
|---|---|
| [nir: add nir_opt_if_store_forward](patches/0026-nir-add-nir_opt_if_store_forward.patch) |  |
| [ir3: forward stores at if merges to loads](patches/0027-ir3-forward-stores-at-if-merges-to-loads.patch) |  |

### Texel-buffer reads

Read OpenCL buffers nothing writes through the texture path, which caches them.

| Patch | Applies to |
|---|---|
| [rusticl: read const restrict global buffers through texel buffers](patches/0028-rusticl-read-const-restrict-global-buffers-through-t.patch) |  |
| [ir3: read const restrict OpenCL buffers through texel buffers](patches/0029-ir3-read-const-restrict-OpenCL-buffers-through-texel.patch) |  |
| [rusticl: read const global buffers that share no buffer through texel buffers](patches/0030-rusticl-read-const-global-buffers-that-share-no-buff.patch) |  |
| [rusticl: read 8- and 16-bit const global data through texel buffers](patches/0031-rusticl-read-8-and-16-bit-const-global-data-through-.patch) |  |
| [rusticl: read unwritten global buffers through texel buffers without const](patches/0032-rusticl-read-unwritten-global-buffers-through-texel-.patch) |  |

### Double wavesize

Let compute shaders on dual-wave GPUs use the doubled wave size.

| Patch | Applies to |
|---|---|
| [freedreno: allow double wavesize for compute on dual-wave devices](patches/0033-freedreno-allow-double-wavesize-for-compute-on-dual-.patch) | a8xx |

### Unroll limit

Unroll longer loops when that lets their loads be issued together.

| Patch | Applies to |
|---|---|
| [ir3: unroll loops whose loads can be pipelined more aggressively](patches/0034-ir3-unroll-loops-whose-loads-can-be-pipelined-more-a.patch) |  |

### Predication

Branch around expensive instructions that a wave may skip.

| Patch | Applies to |
|---|---|
| [ir3: do not predicate blocks with transcendental instructions](patches/0035-ir3-do-not-predicate-blocks-with-transcendental-inst.patch) |  |

### rusticl queue

Start work before the application flushes.

| Patch | Applies to |
|---|---|
| [rusticl/queue: hand work to the queue thread before the application flushes](patches/0036-rusticl-queue-hand-work-to-the-queue-thread-before-t.patch) |  |

### GPU clock while the CPU waits

Tell the kernel when someone is blocked on a fence.

| Patch | Applies to |
|---|---|
| [freedreno/drm: ask for wait boost when waiting on a fence](patches/0037-freedreno-drm-ask-for-wait-boost-when-waiting-on-a-f.patch) |  |
| [util/u_sync_provider: pass a wait deadline to the kernel when asked](patches/0038-util-u_sync_provider-pass-a-wait-deadline-to-the-ker.patch) |  |
| [vulkan/drm_syncobj: ask for a wait deadline on blocking waits](patches/0039-vulkan-drm_syncobj-ask-for-a-wait-deadline-on-blocki.patch) |  |
| [tu: ask for a syncobj wait deadline with the msm backend](patches/0040-tu-ask-for-a-syncobj-wait-deadline-with-the-msm-back.patch) |  |
<!-- /PATCHES -->

"Applies to" names a GPU generation where the code is gated on one. The other patches are not gated: changes to
existing spirv and nir code reach every driver, new nir passes and the Vulkan runtime option only the drivers
that use them, the rusticl patches every rusticl driver (the texel-buffer ones only where the driver opts in),
and the freedreno and ir3 ones every generation those code paths cover.

## Limits

- Measured and tested on an Adreno 840 only. The patches that are not gated were not tried on other GPUs or
  other drivers.
- The wait-boost and wait-deadline patches need kernel support (Linux 6.4 and 6.8); without it they do nothing.
- What was run, and the results: [`testing/`](testing/).
- Problems: open an issue here, or in tb323fu-linux if it is about a release.

Every patch carries `Assisted-by: LLM`: the changes were developed and written with an LLM, and measured and
checked on the device.

## License

The patches change Mesa and are under the licenses of the files they touch (MIT for all of them); the new files
carry `SPDX-License-Identifier: MIT`. The scripts and notes in this repository are MIT as well, see [LICENSE](LICENSE).
