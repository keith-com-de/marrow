"""What the five incidents share: safety, the threshold check and the log of what really happened.

Without --run a script only says what it would do. `python3 common.py` checks this file itself
and puts no load on the machine.
"""
import argparse, fcntl, json, os, platform, shutil, signal, subprocess, sys, tempfile, time

# The rules from docs/MVP.md.
CPU_HIGH, WAIT_HIGH = 0.80, 0.10
# A spike has to last 30 s. The recorder looks every 10 s and its clock is not ours, so only a
# load of 50 s is sure to fill three whole intervals.
LONG_ENOUGH = 50
STEP = 5
HOME_DIR = os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "marrow")


def is_recording(directory):
    """Whether a recorder holds this history. It keeps a lock next to the raw data."""
    try:
        with open(os.path.join(directory, ".raw.lock")) as f:
            fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
        return False
    except BlockingIOError:
        return True
    except FileNotFoundError:
        return False


def snapshot():
    """Time, busy and possible CPU time in ticks, and the running totals of waiting in µs."""
    cpu = [int(x) for x in open("/proc/stat").readline().split()[1:]]
    s = {"at": time.monotonic(), "busy": cpu[0] + cpu[1] + cpu[2] + cpu[5] + cpu[6]}
    for what in ("memory", "io"):
        with open(f"/proc/pressure/{what}") as f:
            s[what] = int(f.readline().rsplit("total=", 1)[1])
    return s


def shares(a, b):
    """How busy the machine was between two snapshots, by the same sums as Marrow's."""
    span = b["at"] - a["at"]
    ticks = span * os.sysconf("SC_CLK_TCK") * os.cpu_count()
    return {"seconds": span, "cpu": (b["busy"] - a["busy"]) / ticks,
            "memory": (b["memory"] - a["memory"]) / 1e6 / span, "disk": (b["io"] - a["io"]) / 1e6 / span}


def longest(samples):
    """For every rule the longest time without a break above its limit, in seconds."""
    out = {}
    for rule, limit in (("cpu", CPU_HIGH), ("memory", WAIT_HIGH), ("disk", WAIT_HIGH)):
        best = run = 0
        for s in samples:
            run = run + s["seconds"] if s[rule] > limit else 0
            best = max(best, run)
        out[rule] = round(best)
    return out


def watch(seconds, process=None):
    """Measures for a while, or until `process` ends."""
    samples, last, end = [], snapshot(), time.monotonic() + seconds
    while time.monotonic() < end and (process is None or process.poll() is None):
        time.sleep(min(STEP, max(end - time.monotonic(), 0.1)))
        now = snapshot()
        samples.append(shares(last, now))
        last = now
    return samples


def available():
    """Bytes of memory that programs could still get."""
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) * 1024


def refuse(why):
    sys.exit(f"not started: {why}")


def options(doc):
    p = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", action="store_true", help="really do it, without this the plan is printed")
    p.add_argument("--dir", help="the history a recorder is writing to right now, not your own")
    p.add_argument("--seconds", type=int, default=120, help="how long the load lasts, 60 to 600 [120]")
    p.add_argument("--before", type=int, default=660, help="quiet time first, for the ten minutes Marrow compares with [660]")
    return p


def incident(args, name, culprits, command, memory=None, prepare=None, cleanup=None, properties=()):
    """Runs `command` in a control group of its own and writes down what happened.

    `culprits` are the names that count as the right answer. `prepare` may do work before the
    quiet time and gets an empty directory on a real disk. `command` gets the same directory.
    """
    if not 60 <= args.seconds <= 600:
        refuse("--seconds takes 60 to 600")
    unit = f"marrow-incident-{name}-{os.getpid()}.scope"
    if not args.run:
        print(f"{name}: {args.before} s of quiet, {args.seconds} s of load, 90 s of quiet")
        print(f"right answers: {', '.join(culprits)}, or the group {unit}")
        print("command:", " ".join(command("DIRECTORY")))
        print("nothing was started. Add --run --dir HISTORY")
        return
    if not args.dir:
        refuse("--dir is missing")
    if os.path.realpath(args.dir) == os.path.realpath(HOME_DIR):
        refuse("this is your own history, record the incidents into another directory")
    if is_recording(HOME_DIR):
        refuse(f"a recorder is writing to {HOME_DIR}, the incident would end up in it")
    if not is_recording(args.dir):
        refuse(f"no recorder is writing to {args.dir}, start `marrow record --dir {args.dir}`")
    if not shutil.which("systemd-run"):
        refuse("systemd-run is needed to keep the load in a group that can be stopped")
    free = available()
    # Never more than half of what is free, so that nothing outside of the group has to go.
    limit = memory or free // 2
    if limit > free // 2:
        refuse(f"needs {2 * limit >> 20} MiB of available memory, there are {free >> 20}")

    # A normal end also for a closed terminal, so that the load never stays behind.
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, lambda *_: sys.exit("stopped"))
    scratch = os.path.expanduser("~/.cache")
    os.makedirs(scratch, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="marrow-incident-", dir=scratch) as work:
        try:
            if prepare:
                prepare(work)
            print(f"{name}: quiet for {args.before} s", flush=True)
            quiet = longest(watch(args.before))
            if not is_recording(args.dir):
                refuse("the recorder has stopped")
            print(f"{name}: load for {args.seconds} s", flush=True)
            start = time.time()
            p = subprocess.Popen(
                ["systemd-run", "--user", "--scope", "--quiet", "--collect", f"--unit={unit}",
                 f"--property=MemoryMax={limit}", "--property=MemorySwapMax=0", "--property=TasksMax=512",
                 # If this script is killed, systemd still ends the load.
                 f"--property=RuntimeMaxSec={args.seconds + 30}",
                 *(f"--property={x}" for x in properties), "--", *command(work)],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
            samples = watch(args.seconds, p)
            early = p.poll()
            end = time.time()
        finally:
            subprocess.run(["systemctl", "--user", "stop", unit], stderr=subprocess.DEVNULL)
            if cleanup:
                cleanup()
        p.wait()
    # The recorder writes once a minute.
    print(f"{name}: quiet for 90 s, until the recorder has written it", flush=True)
    time.sleep(90)
    still = is_recording(args.dir)
    crossed = longest(samples)
    rules = [r for r, s in crossed.items() if s >= LONG_ENOUGH]
    result = {
        "incident": name, "from_ms": round(start * 1000), "to_ms": round(end * 1000),
        "culprits": culprits, "group": unit,
        "valid": bool(rules) and early is None and still and not any(s >= 30 for s in quiet.values()),
        "rules": rules, "seconds_above": crossed, "seconds_above_before": quiet,
        "highest": {r: round(max((s[r] for s in samples), default=0), 3) for r in crossed},
        "ended_early": early, "recorder_ran": still,
        "cores": os.cpu_count(), "kernel": platform.release(),
    }
    with open(os.path.join(args.dir, "incidents.jsonl"), "a") as f:
        f.write(json.dumps(result) + "\n")
    print(json.dumps(result, indent=2))
    if not result["valid"]:
        sys.exit("this run does not count: the load was too weak, ended early, or the time before was not quiet")


def check():
    second = lambda cpu=0.0, memory=0.0, disk=0.0: {"seconds": 5, "cpu": cpu, "memory": memory, "disk": disk}
    assert longest([]) == {"cpu": 0, "memory": 0, "disk": 0}
    # Exactly at the limit is not above it, and a break starts the count again.
    assert longest([second(cpu=0.8)] * 20)["cpu"] == 0
    assert longest([second(cpu=0.9)] * 4 + [second()] + [second(cpu=0.9)] * 6)["cpu"] == 30
    assert longest([second(memory=0.2, disk=0.05)] * 10) == {"cpu": 0, "memory": 50, "disk": 0}
    a = {"at": 0.0, "busy": 0, "memory": 0, "io": 0}
    b = {"at": 10.0, "busy": 5 * os.sysconf("SC_CLK_TCK") * os.cpu_count(), "memory": 1_000_000, "io": 10_000_000}
    assert shares(a, b) == {"seconds": 10.0, "cpu": 0.5, "memory": 0.1, "disk": 1.0}
    with tempfile.TemporaryDirectory() as d:
        assert not is_recording(d)
        with open(os.path.join(d, ".raw.lock"), "w") as f:
            assert not is_recording(d)
            fcntl.flock(f, fcntl.LOCK_EX)
            assert is_recording(d)
    assert shares(snapshot(), {**snapshot(), "at": time.monotonic() + 1})["cpu"] >= 0
    assert available() > 0
    print("ok")


if __name__ == "__main__":
    check()
