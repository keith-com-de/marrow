#!/usr/bin/env python3
"""Incident 4: one shell loop per core, starting tiny programs.

Every `true` is gone long before the next snapshot. Marrow may call it short-lived programs, name
the shell that starts them, or their group. Blaming any other program is wrong.
"""
import os
import common

if __name__ == "__main__":
    args = common.options(__doc__).parse_args()
    # A path, because `true` alone is built into the shell and starts nothing.
    loops = f"for i in $(seq {os.cpu_count()}); do while :; do /bin/true; done & done; wait"
    common.incident(args, "shells", ["sh", "true", "(short-lived)"], command=lambda work: ["sh", "-c", loops])
