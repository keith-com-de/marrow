#!/usr/bin/env python3
"""Incident 5: one busy loop per core."""
import os, sys
import common


def worker():
    with open("/proc/self/comm", "w") as f:
        f.write("spinner")
    for _ in range(os.cpu_count() - 1):
        if os.fork() == 0:
            break
    while True:
        pass


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        worker()
    args = common.options(__doc__).parse_args()
    common.incident(args, "busy", ["spinner"], command=lambda work: [sys.executable, os.path.abspath(__file__), "--worker"])
