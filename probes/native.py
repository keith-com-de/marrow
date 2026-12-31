#!/usr/bin/env python3
"""Records this machine with Marrow and compares the numbers with those of `psutil`.

    python3 probes/native.py MARROW DIR

Needs `psutil`. Starts one busy loop and one program that writes to the disk, records for half a
minute, and asks Marrow about it. Runs on Linux, macOS and Windows.
"""
import json, os, signal, subprocess, sys, time
import psutil

marrow, home = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
bad = []


def check(what, ok, seen):
    print(("ok   " if ok else "BAD  ") + what + ": " + seen, flush=True)
    if not ok:
        bad.append(what)


def near(what, ours, theirs, share, slack=0):
    ok = ours is not None and abs(ours - theirs) <= share * abs(theirs) + slack
    check(what, ok, f"marrow {ours}, psutil {theirs}")


def ask(*words):
    return subprocess.run([marrow, *words, "--dir", home], capture_output=True, text=True, encoding="utf-8")


WRITER = "import os,sys,time\nf=open(sys.argv[1],'wb')\nwhile 1: f.seek(0);f.write(os.urandom(4<<20));f.flush();os.fsync(f.fileno());time.sleep(.4)"
flags = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {}
recorder = subprocess.Popen([marrow, "record", "--interval", "2", "--dir", home], **flags)
busy = subprocess.Popen([sys.executable, "-c", "while 1: pass"])
# Next to the recording, because the usual place for temporary files may be in memory.
scratch = home + ".written"
writer = subprocess.Popen([sys.executable, "-c", WRITER, scratch])
try:
    time.sleep(8)
    # A program started through a small launcher does its work in a child.
    kids = lambda p: [q.pid for q in [psutil.Process(p.pid)] + psutil.Process(p.pid).children(recursive=True)]
    of_busy, of_writer = kids(busy), kids(writer)
    time.sleep(22)
    cost = psutil.Process(recorder.pid)
    c = cost.cpu_times()
    print(f"cost of the recorder: {c.user + c.system:.2f} s of CPU in 30 s at one snapshot every 2 s, {cost.memory_info().rss / 1e6:.1f} MB")
    memory = psutil.virtual_memory()
    rss = sum(psutil.Process(p).memory_info().rss for p in of_busy)
    count = len(psutil.pids())
finally:
    if os.name == "nt":
        recorder.send_signal(signal.CTRL_BREAK_EVENT)
    else:
        recorder.terminate()
    try:
        check("the recorder ends when asked", recorder.wait(10) == 0, f"exit code {recorder.returncode}")
    except subprocess.TimeoutExpired:
        recorder.kill()
        check("the recorder ends when asked", False, "it had to be killed")
    # The children too: on Windows they outlive the launcher for a moment and keep the file open.
    helpers = [q for p in (busy, writer) for q in [psutil.Process(p.pid)] + psutil.Process(p.pid).children(recursive=True)]
    for q in helpers:
        try: q.kill()
        except psutil.NoSuchProcess: pass
    psutil.wait_procs(helpers, timeout=10)
    os.remove(scratch)

a = ask("--at", "3s", "--json")
if a.returncode:
    print(a.stdout, a.stderr)
    sys.exit("no answer about the recorded time")
m = json.loads(a.stdout)
print(json.dumps({k: v for k, v in m.items() if k not in ("processes", "groups")}, indent=1))
rows = {p["pid"]: p for p in m["processes"]}
print("top:", [(p["name"], p["group"], p["cpu_percent"], p["memory_bytes"]) for p in m["processes"][:8]])


def total(pids, key):
    got = [rows[p][key] for p in pids if p in rows and rows[p][key] is not None]
    return sum(got) if got else None


near("CPU of the busy loop in %", total(of_busy, "cpu_percent"), 100, 0.15)
near("memory of the busy loop", total(of_busy, "memory_bytes"), rss, 0.1, 1e6)
check("the use of all cores is known", m["machine"]["cpu_percent"] is not None, f"{m['machine']['cpu_percent']} %")
# On a Mac psutil also counts memory that programs have not touched for a while.
near("memory in use in %", m["machine"]["memory_percent"], 100 * (1 - memory.available / memory.total), 0, 15 if sys.platform == "darwin" else 8)
near("number of processes", len(rows), count, 0.1, 5)
w = total(of_writer, "write_bytes_per_second")
check("the writer writes", w is not None and 2e6 < w < 2e7, f"{w} bytes per second")
d = m["machine"]["disk_bytes_per_second"]
check("the disk is busy", d is not None and d > 2e6, f"{d} bytes per second")
n = m["machine"]["network_bytes_per_second"]
check("the network is known", n is not None, f"{n} bytes per second")
starts = subprocess.run([marrow, "doctor", "--dir", home], capture_output=True, text=True, encoding="utf-8")
print(starts.stdout, starts.stderr)
check("doctor", starts.returncode == 0 and "damaged" not in starts.stdout, f"exit code {starts.returncode}")
sys.exit(f"{len(bad)} differences: {', '.join(bad)}" if bad else 0)
