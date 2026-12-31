#!/bin/sh
# Builds Marrow for the taskbar: build.sh [OUTPUT], or build.sh check.
#
# A package may not contain links to files outside of it, so the shared modules are copied first.
set -e
cd "$(dirname "$0")"
rm -rf src/shared
mkdir -p src/shared
for f in model measure block store timeline text show record service setup; do cp "../src/$f.blood" src/shared/; done
for f in collect darwin kernel linux windows; do cp "../src/collect/$f.blood" src/shared/; done
{ echo "namespace marrow.tray"; grep "^const VERSION:" ../src/main.blood; } > src/shared/version.blood
if [ "$1" = check ]; then
    blood check
    blood lint
    blood test
    exit
fi
blood build -o "${1:-marrow-tray}"
