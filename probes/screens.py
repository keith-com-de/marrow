#!/usr/bin/env python3
"""Drives the terminal view in a real pseudo terminal on Linux, macOS and Windows and keeps what it drew.

    python3 probes/screens.py MARROW OUT [ARGUMENTS...]

Needs `pyte`, and on Windows `pywinpty`, which uses ConPTY, the layer below Windows Terminal.
Every picture is stored in OUT as text and as the raw bytes that lead to it. The text is only a
rough look, because `pyte` misreads some sequences: feed the bytes to a terminal to judge details. Fails if the view
does not draw, does not react to a key or does not end with exit code 0.
"""
import os, sys, threading, time
from concurrent.futures import ProcessPoolExecutor
import pyte

KEYS = [("start", ""), ("back", "\x1b[D" * 5), ("spike", "["), ("overview", "o"), ("help", "?")]


class Unix:
    def __init__(self, argv, cols, rows):
        import fcntl, pty, struct, termios
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            time.sleep(0.3)
            os.execv(argv[0], argv)
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))

    def read(self):
        try:
            return os.read(self.fd, 65536)
        except OSError:
            return b""

    def write(self, s):
        os.write(self.fd, s.encode())

    def code(self):
        for _ in range(100):
            pid, status = os.waitpid(self.pid, os.WNOHANG)
            if pid:
                return os.waitstatus_to_exitcode(status)
            time.sleep(0.1)
        os.kill(self.pid, 9)
        return "did not end"


class Windows:
    def __init__(self, argv, cols, rows):
        import winpty
        self.p = winpty.PtyProcess.spawn(argv, dimensions=(rows, cols), backend=winpty.Backend.ConPTY)

    def read(self):
        try:
            return self.p.read(65536).encode()
        except EOFError:
            return b""

    def write(self, s):
        self.p.write(s)

    def code(self):
        for _ in range(100):
            if not self.p.isalive():
                return self.p.exitstatus
            time.sleep(0.1)
        self.p.terminate(force=True)
        return "did not end"


def run(argv, out, cols, rows):
    term = (Windows if os.name == "nt" else Unix)(argv, cols, rows)
    got, last, started, drawn = bytearray(), [time.time()], time.time(), []

    def pump():
        while True:
            b = term.read()
            if not b:
                return
            # Every real terminal answers these two. ConPTY itself waits for the first at its start.
            seen = len(got)
            got.extend(b)
            for ask, reply in (b"\x1b[c", "\x1b[?62;22c"), (b"\x1b[6n", "\x1b[1;1R"):
                for _ in range(got.count(ask) - got.count(ask, 0, seen)):
                    term.write(reply)
            if not drawn and b" cpu " in got:
                drawn.append(time.time() - started)
            last[0] = time.time()

    threading.Thread(target=pump, daemon=True).start()
    shown, bad, before = [], [], None
    for name, keys in KEYS:
        term.write(keys) if keys else None
        # The view redraws every two seconds, so half a second of silence means it is done.
        end, last[0] = time.time() + 8, time.time() + (2 if not keys else 0)
        while time.time() < end and time.time() - last[0] < 0.5:
            time.sleep(0.05)
        raw = bytes(got)
        screen = pyte.Screen(cols, rows)
        pyte.ByteStream(screen).feed(raw)
        text = "\n".join(line.rstrip() for line in screen.display)
        at = os.path.join(out, f"{sys.platform}-{cols}x{rows}-{name}")
        open(at + ".ans", "wb").write(raw)
        open(at + ".txt", "w", encoding="utf-8").write(text)
        shown.append(f"--- {name} {cols}x{rows}, {len(raw)} bytes\n{text}")
        if not text.strip():
            bad.append(f"{name}: nothing drawn")
        elif name == "start" and (not set("▁▂▃▄▅▆▇█") & set(text) or b"38;2;" not in raw):
            bad.append(f"{name}: no blocks or not all colours")
        elif text == before:
            bad.append(f"{name}: the key changed nothing")
        before = text
    for key in "\x1b", "\x1b", "q":
        term.write(key)
        time.sleep(0.5)
    code = term.code()
    shown.append(f"--- {cols}x{rows}: first picture after {drawn[0]:.2f} s" if drawn else "--- never drawn")
    if code != 0:
        bad.append(f"exit code: {code}")
    return "\n".join(shown), [f"{cols}x{rows} {b}" for b in bad]


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    told = dict(TERM="xterm-256color", COLORTERM="truecolor", LANG="C.UTF-8")
    if os.name == "nt":
        # Windows sets none of these. Setting them here once hid that people there only got ASCII.
        for name in [*told, "LC_ALL", "LC_CTYPE", "WT_SESSION"]:
            os.environ.pop(name, None)
    else:
        os.environ.update(told)
    program, out = os.path.abspath(sys.argv[1]), sys.argv[2]
    os.makedirs(out, exist_ok=True)
    bad = []
    with ProcessPoolExecutor() as pool:
        for job in [pool.submit(run, [program] + sys.argv[3:], out, *size) for size in [(80, 24), (150, 44)]]:
            shown, wrong = job.result()
            print(shown)
            bad += wrong
    print("\n".join(bad) if bad else "all pictures drawn")
    sys.exit(1 if bad else 0)
