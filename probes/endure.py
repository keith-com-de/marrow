#!/usr/bin/env python3
"""Tests 3 and 4 of docs/MVP.md with real processes: a recorder that is killed, a full disk and a
storm of processes at the size limit. Linux only. Takes about four minutes.

    python3 probes/endure.py MARROW [--small DIR]

DIR has to be on a small file system of its own, because it gets filled up completely. Without it
the full disk is left out. Everything else happens in a temporary directory.
"""
import argparse, json, os, pathlib, random, shutil, signal, subprocess, sys, tempfile, threading, time

HERE = pathlib.Path(__file__).parent
LIMIT = 10_000_000
results = []


def check(what, ok, more=""):
    results.append(bool(ok))
    print("ok  " if ok else "BAD ", what, more, flush=True)


def until(true, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if true():
            return True
        time.sleep(0.2)
    return False


class Recorder:
    """Takes a snapshot every second, so that a minute has something in it."""

    def __init__(self, where, *more):
        self.log = pathlib.Path(where, "log")
        self.dir = pathlib.Path(where, "history")
        with open(self.log, "ab") as f:
            self.p = subprocess.Popen([marrow, "record", "--interval", "1", "--dir", self.dir, *more], stdout=f, stderr=f)

    def end(self, how=signal.SIGTERM):
        self.p.send_signal(how)
        return self.p.wait(20)

    def says(self, text):
        return text in self.log.read_text()


def files(directory):
    return sorted(pathlib.Path(directory, "raw").glob("*.seg"))


def history(directory):
    r = subprocess.run([marrow, "doctor", "--json", "--dir", directory], capture_output=True, text=True)
    return json.loads(r.stdout)["history"] if r.returncode == 0 else None


def blocks(file):
    """Where each block of a segment ends."""
    data, at, ends = file.read_bytes(), 44, []
    while at < len(data):
        at += 32 + int.from_bytes(data[at:at + 4], "little")
        ends.append(at)
    return ends


def killed(top):
    r = Recorder(top)
    written = lambda n: bool(files(r.dir)) and len(blocks(files(r.dir)[0])) >= n
    check("kill: two minutes are written", until(lambda: written(2), 140))
    time.sleep(20)
    r.end(signal.SIGKILL)
    at, before = time.time() * 1000, history(r.dir)
    lost = (at - before["to_ms"]) / 1000
    check("kill: at most one minute is lost", lost <= 61, f"{lost:.0f} s")
    check("kill: the rest is readable", before["snapshots"] >= 110 and before["damaged_blocks"] == 0, f"{before['snapshots']} snapshots")
    first = files(r.dir)[0]
    old = first.read_bytes()
    r = Recorder(top)
    time.sleep(8)
    r.end()
    after = history(r.dir)
    check("kill: the next recorder goes on in a new file", len(files(r.dir)) == 2 and first.read_bytes() == old and after["snapshots"] > before["snapshots"])
    ends, good = blocks(first), 0
    cuts = [random.randrange(ends[0] + 1, ends[1]) for _ in range(20)]
    for cut in cuts:
        with tempfile.TemporaryDirectory(dir=top) as d:
            (pathlib.Path(d) / "raw").mkdir()
            (pathlib.Path(d) / "raw" / first.name).write_bytes(old[:cut])
            h = history(d)
            good += h is not None and h["snapshots"] >= 55 and h["damaged_blocks"] == 1
    check("cut: everything before the damage is readable", good == len(cuts), f"{good} of {len(cuts)}")


def full(small):
    r = Recorder(small)
    try:
        check("full: a minute is written", until(lambda: files(r.dir), 80))
        filler = pathlib.Path(small, "filler")
        with open(filler, "wb", buffering=0) as f:
            for size in (1 << 16, 1 << 12, 1):
                try:
                    while True:
                        f.write(bytes(size))
                except OSError:
                    pass
        check("full: the recorder says so", until(lambda: r.says("cannot write"), 150))
        check("full: it goes on", r.p.poll() is None)
        held = history(r.dir)
        check("full: the history is readable meanwhile", held and held["snapshots"] >= 55)
        filler.unlink()
        check("full: it writes again", until(lambda: r.says("writing again"), 80))
    finally:
        r.end()
    h = history(r.dir)
    check("full: only what did not fit is missing", h["gaps"] >= 1 and h["missing_ms"] <= 130_000 and h["damaged_blocks"] <= 1, json.dumps(h))


def storm(top):
    """The history is nearly full before the storm, so that old files have to go."""
    raw = pathlib.Path(top, "history", "raw")
    raw.mkdir(parents=True, mode=0o700)
    raw.parent.chmod(0o700)
    # Eight hours are about 1.1 MB. Together it is a little less than the limit.
    now, made = int(time.time() * 1000), []
    for i in range(9, 0, -1):
        d = pathlib.Path(top, f"old{i}")
        made.append((subprocess.Popen([sys.executable, HERE / "demo.py", d, "--hours", "8" if i > 1 else "5", "--end", str(now - i * 9 * 3_600_000)]), d))
    number = 0
    for p, d in made:
        p.wait()
        for f in files(d):
            number += 1
            f.rename(raw / f"{number:010}-{f.name.split('-')[1]}")
    size = lambda: sum(e.stat().st_size for e in os.scandir(raw))
    began, start = size(), files(raw.parent)
    load = subprocess.Popen([sys.executable, "-c", STORM], start_new_session=True)
    most = seen = 0
    r = Recorder(top, "--limit", str(LIMIT))
    try:
        end = time.monotonic() + 200
        while time.monotonic() < end:
            try:
                most = max(most, size())
                seen += 1
            except FileNotFoundError:
                pass
            time.sleep(0.005)
        alive = r.p.poll() is None
    finally:
        os.killpg(load.pid, signal.SIGKILL)
        r.end()
    gone = [f for f in start if not f.exists()]
    h = history(r.dir)
    check("storm: the limit held", most <= LIMIT and size() <= LIMIT, f"at most {most:,} of {LIMIT:,} bytes, looked {seen:,} times")
    check("storm: old files had to go", len(gone) >= 1 and gone == start[:len(gone)], f"{len(gone)} of {len(start)}, {began:,} bytes before")
    check("storm: the recorder kept up", alive and not r.says("cannot write") and h["damaged_blocks"] == 0, f"{h['snapshots']} snapshots in all")
    new = [f for f in files(r.dir) if f not in start]
    check("storm: it was recorded", sum(f.stat().st_size for f in new) > 500_000, f"{sum(f.stat().st_size for f in new):,} bytes")


# 600 processes that rename themselves every second, and about 200 programs per second.
STORM = """
import os, subprocess, time
for _ in range(600):
    if os.fork() == 0:
        while True:
            with open('/proc/self/comm', 'w') as f: f.write(os.urandom(7).hex())
            time.sleep(1)
while True:
    for _ in range(20): subprocess.Popen(['/bin/true'])
    time.sleep(0.1)
    try:
        while os.waitpid(-1, os.WNOHANG)[0]: pass
    except ChildProcessError: pass
"""

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("marrow")
    p.add_argument("--small", metavar="DIR")
    p.add_argument("--only", choices=["killed", "full", "storm"])
    a = p.parse_args()
    marrow = os.path.abspath(a.marrow)
    if a.small and shutil.disk_usage(a.small).total > 100 << 20:
        sys.exit("--small wants a file system of at most 100 MB, it will be filled up")
    with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
        work = [(killed, one), (storm, two)] + ([(full, a.small)] if a.small else [])

        work = [w for w in work if a.only in (None, w[0].__name__)]

        def safe(what, where):
            try:
                what(where)
            except Exception as e:
                check(f"{what.__name__} came to its end", False, repr(e))

        threads = [threading.Thread(target=safe, args=w) for w in work]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    sys.exit(None if all(results) else "there are differences")
