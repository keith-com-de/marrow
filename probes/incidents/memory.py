#!/usr/bin/env python3
"""Incident 2: a program that uses more memory than there is.

The limit is that of its own control group, 512 MiB, not that of the machine. Filling the whole
machine could make the kernel end programs that have nothing to do with the test. To the kernel's
pressure figures both are the same: a program waits because memory has to be freed first.
"""
import mmap, os, sys
import common

MIB = 1 << 20
SOFT, USED, HARD = 512 * MIB, 640 * MIB, 768 * MIB


def worker():
    with open("/proc/self/comm", "w") as f:
        f.write("hungry")
    m = mmap.mmap(-1, USED, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
    while True:
        # Above the soft limit the kernel makes every new page wait. Giving the last quarter back
        # and asking for it again keeps it that way without growing into the hard limit.
        for at in range(0, USED, mmap.PAGESIZE):
            m[at] = 1
        m.madvise(mmap.MADV_DONTNEED, USED * 3 // 4, USED // 4)


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        worker()
    args = common.options(__doc__).parse_args()
    common.incident(args, "memory", ["hungry"], memory=HARD, properties=[f"MemoryHigh={SOFT}"],
                    command=lambda work: [sys.executable, os.path.abspath(__file__), "--worker"])
