#!/bin/sh
# check-series.sh [WORKDIR] [N...] -- after build.sh, build the tree as of each patch N
# (default: every patch) to see that the series compiles at every step. Slow.
set -eu
HERE=$(cd "$(dirname "$0")/.." && pwd)
W=${1:-$HERE/work}
W=$(cd "$W" && pwd)
[ $# -gt 0 ] && shift
SRC=$W/mesa
TOTAL=$(ls "$HERE"/patches/*.patch | wc -l)
[ $# -gt 0 ] || set -- $(seq 1 "$TOTAL")
export LIBCLANG_PATH="/usr/lib/llvm-${LLVM:-19}/lib"
trap 'git -C "$SRC" checkout -q -f a8xx' EXIT INT TERM
fail=0
for n in "$@"; do
	git -C "$SRC" checkout -q -f "a8xx~$((TOTAL - n))"
	if ninja -C "$W/build" >"$W/check-$n.log" 2>&1; then
		echo "$n ok   $(git -C "$SRC" log --format=%s -1)"
	else
		echo "$n FAIL $(git -C "$SRC" log --format=%s -1)"
		fail=1
	fi
done
exit $fail
