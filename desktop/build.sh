#!/bin/sh
# Builds the window prototype: build.sh [OUTPUT], or build.sh check.
#
# A package may not contain links to files outside of it, so the modules shared with the command
# line program are copied first. With BLOOD_SOURCE set to a checkout of Blood v0.0.28 the program is
# built inside that checkout, which is needed when the C headers are not installed system-wide:
# Blood lets a downloaded package read system headers only.
set -e
cd "$(dirname "$0")"
rm -rf src/shared
mkdir -p src/shared
for f in model measure block store timeline text show record service setup doctor; do cp "../src/$f.blood" src/shared/; done
for f in startup icons look; do cp "../tray/src/$f.blood" src/shared/; done
{ echo "namespace marrow.desktop"; grep "^const VERSION:" ../src/main.blood; } > src/shared/version.blood
for f in collect darwin kernel linux windows; do cp "../src/collect/$f.blood" src/shared/; done
if [ "$1" = check ]; then
    blood check
    blood lint
    blood test
    exit
fi
out=${1:-marrow-window}
case "$out" in /* | ?:*) ;; *) out="$PWD/$out" ;; esac
if [ -n "$BLOOD_SOURCE" ]; then
    app="$BLOOD_SOURCE/apps/marrow_window"
    mkdir -p "$app"
    cp -R src "$app/"
    sed '/toolchain:/d; s/, source: \.Blood//; s/, allow_callbacks: [^]]*]//' package.blood > "$app/package.blood"
    cd "$BLOOD_SOURCE"
    blood build marrow.desktop.main -o "$out"
else
    blood build -o "$out"
fi
