#!/usr/bin/env python3
"""Incident 3: synced writes in a container.

Two dd in a Docker container write 64 KiB blocks over and over into the same 64 MiB and wait for the
disk after each. The image needs a dd that knows oflag=dsync, and is never downloaded by itself:
docker pull debian:stable-slim
"""
import os, subprocess
import common

LOOP = "while :; do dd if=/dev/zero of=/data-$1 bs=64k count=1024 conv=notrunc oflag=dsync 2>/dev/null; done"

if __name__ == "__main__":
    p = common.options(__doc__)
    p.add_argument("--image", default="debian:stable-slim", help="[debian:stable-slim]")
    args = p.parse_args()
    box = f"marrow-incident-{os.getpid()}"
    docker = lambda *a: subprocess.run(["docker", *a], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if args.run and docker("image", "inspect", args.image).returncode != 0:
        common.refuse(f"Docker has no image {args.image}, or you may not use Docker")
    # Docker runs the container in a group of its own, outside of ours. So it gets its own limits,
    # an end of its own, and is removed by name. In the results its group is `docker` with an id.
    common.incident(
        args, "container", ["dd", "docker"],
        command=lambda work: ["docker", "run", "--rm", "--init", "--pull=never", "--network=none", "--name", box,
                              "--memory=256m", "--pids-limit=32", args.image, "timeout", str(args.seconds + 30),
                              "sh", "-c", f"w() {{ {LOOP}; }}; w 1 & w 2 & wait"],
        cleanup=lambda: docker("rm", "--force", box))
