#!/bin/sh
# Two days of recording in a few minutes: run.sh [HOURS] [quiet]
#
# Builds the recorder of this checkout with a clock that runs ahead, and lets it record into a temporary
# directory next to processes and groups that come and go. Linux with systemd, Blood and a C compiler.
set -eu
here=$(cd "$(dirname "$0")" && pwd); root=$here/../..; hours=${1:-48}
t=$(mktemp -d "${XDG_CACHE_HOME:-$HOME/.cache}/marrow-hurry.XXXXXX")
trap 'kill $jobs 2> /dev/null || true; rm -rf "$t"' EXIT
jobs=
mkdir "$t/p" && cp -r "$root/src" "$root/package.blood" "$root/package.lock" "$root/blood-lint.json" "$t/p/"
cp "$here/hurry.blood" "$t/p/src/"
sed -i 's/entry: "marrow.main"/entry: "marrow.hurry.main"/' "$t/p/package.blood"
(cd "$t/p" && blood build -o "$t/hurry")
(cd "$root" && blood build -o "$t/marrow" > /dev/null)
if [ "${2:-}" != quiet ]; then
    cc -O2 -o "$t/storm" "$here/storm.c"
    "$t/storm" 200 600 & jobs=$!
    (while :; do systemd-run --user --scope -q sleep 20 > /dev/null 2>&1 & sleep 0.3; done) & jobs="$jobs $!"
    sleep 20
fi
echo "processes $(ps -e | wc -l), groups $(find /sys/fs/cgroup -type d | wc -l)"
"$t/hurry" "$t/h" "$hours" 1 2>&1 | awk '/^hour/ { if ($2 < 3 || $2 % 4 == 0) print; next } { print }'
"$t/marrow" doctor --dir "$t/h" | head -5
