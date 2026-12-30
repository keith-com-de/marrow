#!/usr/bin/env python3
"""How long the terminal view takes to start, to answer a key, and what it costs when idle.

    python3 probes/keys.py MARROW [ARGUMENTS...]

Runs it in a pseudo terminal of 140 by 44 cells and waits for the bytes it draws.
"""
import fcntl, os, pty, select, struct, sys, termios, time

pid, fd = pty.fork()
if pid == 0:
    os.environ.update(TERM="xterm-256color", COLORTERM="truecolor", LANG="C.UTF-8")
    time.sleep(0.2)
    os.execv(sys.argv[1], sys.argv[1:])
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 44, 140, 0, 0))


def drain(quiet):
    """Reads until nothing came for `quiet` seconds. Returns bytes and the time of the first and last."""
    n, first, last = 0, None, None
    while select.select([fd], [], [], quiet)[0]:
        n += len(os.read(fd, 65536))
        last = time.perf_counter()
        first = first or last
    return n, first, last


def cpu():
    f = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
    return (int(f[11]) + int(f[12])) / os.sysconf("SC_CLK_TCK")


t = time.perf_counter() + 0.2
n, first, last = drain(1.0)
print(f"start: first bytes after {1000 * (first - t):.0f} ms, settled after {1000 * (last - t):.0f} ms, {n} bytes")
for name, key, times in [("left", b"\x1b[D", 60), ("spike", b"[", 8), ("zoom out", b"-", 5), ("left, far out", b"\x1b[D", 40), ("overview", b"o", 1)]:
    took = []
    for _ in range(times):
        drain(0.03)
        t = time.perf_counter()
        os.write(fd, key)
        if select.select([fd], [], [], 0.2)[0]:
            took.append(1000 * (time.perf_counter() - t))
            os.read(fd, 65536)
    took.sort()
    if took:
        print(f"{name}: median {took[len(took) // 2]:.1f} ms, worst {took[-1]:.1f} ms, {len(took)} keys")
os.write(fd, b"\x1b")
drain(0.5)
os.write(fd, b"\x1b")
drain(0.5)
a, t = cpu(), time.perf_counter()
n = 0
while time.perf_counter() - t < 30:
    n += drain(0.5)[0]
took = time.perf_counter() - t
rss = [l for l in open(f"/proc/{pid}/status") if l.startswith("VmHWM")][0].split()[1]
print(f"live: {100 * (cpu() - a) / took:.2f}% of one core over {took:.0f} s, {n / took:.0f} bytes/s, peak memory {int(rss) / 1024:.1f} MiB")
os.write(fd, b"q")
print("exit", os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]))
