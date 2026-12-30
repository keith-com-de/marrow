#!/usr/bin/env python3
"""Incident 1: a parallel compile, one compiler per core.

make builds thousands of objects from one generated C file and is stopped when the time is up.
"""
import os, shutil
import common


def prepare(work):
    with open(os.path.join(work, "unit.c"), "w") as f:
        f.write("#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n")
        for i in range(1500):
            f.write(f"int f{i}(int *a, int n) {{ int s = SEED + {i}; for (int i = 0; i < n; i++) "
                    f"{{ s += a[i] * {i + 3}; if (s & {1 << i % 16}) s ^= a[(i + {i}) % n]; a[i] = s >> {i % 7}; }} return s; }}\n")
    with open(os.path.join(work, "Makefile"), "w") as f:
        f.write("all: $(addsuffix .o,$(shell seq 100000))\n%.o: unit.c\n\t@$(CC) -O2 -DSEED=$* -c -o $@ $< && rm $@\n")


if __name__ == "__main__":
    args = common.options(__doc__).parse_args()
    if not (shutil.which("make") and shutil.which("gcc")):
        common.refuse("make and gcc are needed")
    # gcc does the work in cc1. make is the program a person would name.
    common.incident(args, "compile", ["cc1", "gcc", "make"], prepare=prepare,
                    command=lambda work: ["make", "-C", work, f"-j{os.cpu_count()}", "CC=gcc -pipe"])
