#!/bin/sh
# Builds the window prototype: build.sh [OUTPUT], or build.sh check.
#
# A package may not contain links to files outside of it, so the modules shared with the command
# line program are copied first. With BLOOD_SOURCE set to a checkout of Blood v0.0.28 the program is
# built inside that checkout, which is needed when the C headers are not installed system-wide:
# Blood lets a downloaded package read system headers only.
set -e
cd "$(dirname "$0")"
mkdir -p src/shared
for f in model measure block store timeline text show; do cp "../src/$f.blood" src/shared/; done
cp ../src/collect/collect.blood ../src/collect/linux.blood src/shared/
if [ "$1" = check ]; then
    blood check
    blood lint
    blood test
    exit
fi
out=$(realpath -m "${1:-marrow-window}")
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
