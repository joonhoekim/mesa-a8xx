#!/bin/sh
# build.sh -- build Mesa (Turnip Vulkan + rusticl OpenCL on freedreno) with the
# patches of this repository.
#
#   ./build.sh [WORKDIR]        default WORKDIR: ./work
#
# Run it on an arm64 Debian 13 (trixie) system or container; see README.md for
# the packages. It
#   1. fetches Mesa at the base commit named in BASE and applies patches/*.patch,
#   2. builds a static SPIRV-LLVM-Translator for LLVM 19 (Debian ships a shared one),
#   3. builds Mesa with LLVM, clang, the translator and libclc linked in,
#   4. installs into WORKDIR/stage (DESTDIR) and lists what the two drivers link to.
#
# The build downloads the translator and one Meson subproject (wayland-protocols).
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
W=${1:-$HERE/work}
BASE=$(cat "$HERE/BASE")
LLVM=${LLVM:-19}
MESA_URL=${MESA_URL:-https://gitlab.freedesktop.org/mesa/mesa.git}
TR_URL=${TR_URL:-https://github.com/KhronosGroup/SPIRV-LLVM-Translator}
# head of llvm_release_190 on 2026-12-07
TR_REV=${TR_REV:-9e6288cbe275520cac96ae75c3f1db169471082f}

mkdir -p "$W"
W=$(cd "$W" && pwd)
SRC=$W/mesa
TR=$W/SPIRV-LLVM-Translator
T=$W/spirv-static
B=$W/build
S=$W/stage

[ -d "$SRC/.git" ] || git init -q "$SRC"
# the patched tree is rebuilt whenever BASE or patches/ change, or a run was interrupted
STAMP=$(cat "$HERE/BASE" "$HERE"/patches/*.patch | sha256sum | cut -d' ' -f1)
if [ "$(cat "$W/applied" 2>/dev/null || true)" != "$STAMP" ]; then
	rm -f "$W/applied"
	git -C "$SRC" am --abort 2>/dev/null || true
	git -C "$SRC" fetch -q --depth 1 "$MESA_URL" "$BASE"
	git -C "$SRC" checkout -q -f -B a8xx FETCH_HEAD
	git -C "$SRC" clean -fdq
	# fixed committer and dates: BASE plus patches always gives the same commit id,
	# which is the id the built drivers report
	GIT_COMMITTER_NAME=build GIT_COMMITTER_EMAIL=build@localhost \
		git -C "$SRC" -c commit.gpgsign=false am -q --committer-date-is-author-date "$HERE"/patches/*.patch
	echo "$STAMP" > "$W/applied"
fi
git -C "$SRC" checkout -q -f a8xx
COMMIT=$(git -C "$SRC" rev-parse HEAD)
echo "mesa: $COMMIT $(git -C "$SRC" log --format=%s -1)"

if [ ! -f "$T/lib/libLLVMSPIRVLib.a" ] || [ "$(cat "$T/rev" 2>/dev/null || true)" != "$TR_REV" ]; then
	rm -rf "$TR" "$T"
	git init -q "$TR"
	git -C "$TR" fetch -q --depth 1 "$TR_URL" "$TR_REV"
	git -C "$TR" checkout -q FETCH_HEAD
	cmake -S "$TR" -B "$TR/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
		-DCMAKE_POSITION_INDEPENDENT_CODE=ON -DLLVM_DIR="/usr/lib/llvm-$LLVM/lib/cmake/llvm" \
		-DLLVM_SPIRV_INCLUDE_TESTS=OFF -DCMAKE_INSTALL_PREFIX="$T"
	ninja -C "$TR/build" install
	echo "$TR_REV" > "$T/rev"
fi

export PKG_CONFIG_PATH="$T/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
# bindgen loads the newest libclang it finds; with a newer clang also installed the
# rusticl bindings come out with incomplete types and fail their layout checks
export LIBCLANG_PATH="/usr/lib/llvm-$LLVM/lib"
if [ ! -f "$B/build.ninja" ]; then
	meson setup "$B" "$SRC" --prefix=/usr --libdir=lib --buildtype=release -Db_ndebug=true \
		-Dgallium-drivers=freedreno -Dvulkan-drivers=freedreno -Dgallium-rusticl=true \
		-Dllvm=enabled -Dshared-llvm=disabled -Dstatic-libclc=all \
		-Dplatforms=x11,wayland -Dglx=disabled -Degl=disabled -Dgbm=disabled \
		-Dgles1=disabled -Dgles2=disabled -Dopengl=false -Ddisplay-info=disabled \
		-Dvalgrind=disabled -Dlibunwind=disabled -Dvideo-codecs= -Dtools= -Dbuild-tests=false
fi
ninja -C "$B"
rm -rf "$S"
DESTDIR="$S" ninja -C "$B" install >/dev/null

for f in "$S/usr/lib/libvulkan_freedreno.so" "$S"/usr/lib/libRusticlOpenCL.so.*.*.*; do
	echo "== $f $(du -h "$f" | cut -f1)"
	ldd "$f" | awk '{print $1}' | grep -vE 'linux-vdso|ld-linux' | tr '\n' ' '
	echo
done

# what this build claims to be made from; the builds are not bit-for-bit reproducible
{
	echo "repository: $(git -C "$HERE" describe --tags --always --dirty 2>/dev/null || echo unknown)"
	echo "mesa base: $BASE"
	echo "mesa commit: $COMMIT"
	echo "mesa tree: $(git -C "$SRC" rev-parse 'HEAD^{tree}')"
	echo "translator: $TR_REV"
	echo "llvm: $("llvm-config-$LLVM" --version)"
	echo "rustc: $(rustc --version)"
	echo "meson: $(meson --version)"
	echo "cc: $(cc --version | head -1)"
	(cd "$S" && sha256sum usr/lib/libvulkan_freedreno.so usr/lib/libRusticlOpenCL.so.*.*.*)
} > "$S/BUILDINFO"
cat "$S/BUILDINFO"
echo "installed under $S"
