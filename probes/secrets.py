#!/usr/bin/env python3
"""Test 5 of docs/MVP.md with real processes: a secret in arguments and environment must not
appear in any file, log or answer. Linux only. One busy process per core for about 70 seconds.

    python3 probes/secrets.py MARROW

The load makes a real spike, so that `history` has to name the very program that holds the secrets.
The recording goes into a directory of its own, which is removed.
"""
import json, os, pathlib, signal, struct, subprocess, sys, tempfile, time, zlib

# Made up, and different in every run, so that nothing older can match.
ARGUMENT, VARIABLE = (f"{kind}-{os.urandom(12).hex()}" for kind in ("argument", "variable"))
NAME = "keeper"
WORK = f"open('/proc/self/comm', 'w').write('{NAME}')\nwhile True: pass"


def raw_blocks(file):
    """What is in a segment, decompressed. src/store.blood describes the bytes."""
    data, at = file.read_bytes(), 44
    while at < len(data):
        size = struct.unpack_from("<I", data, at)[0]
        yield zlib.decompress(data[at + 32:at + 32 + size], -15)
        at += 32 + size


def main():
    marrow, bad = os.path.abspath(sys.argv[1]), 0

    def check(what, ok):
        nonlocal bad
        bad += not ok
        print("ok  " if ok else "BAD ", what, flush=True)

    with tempfile.TemporaryDirectory() as top:
        history, log = pathlib.Path(top, "history"), pathlib.Path(top, "log")
        home = ["--dir", str(history)]
        with open(log, "wb") as f:
            recorder = subprocess.Popen([marrow, "record", "--interval", "5", *home], stdout=f, stderr=f)
        workers = []
        try:
            time.sleep(12)
            env = {**os.environ, "MARROW_PROBE": VARIABLE}
            workers = [subprocess.Popen([sys.executable, "-c", WORK, f"--password={ARGUMENT}"], env=env) for _ in range(os.cpu_count())]
            time.sleep(1)
            seen = pathlib.Path("/proc", str(workers[0].pid))
            check("the system shows both secrets", ARGUMENT.encode() in (seen / "cmdline").read_bytes() and VARIABLE.encode() in (seen / "environ").read_bytes())
            time.sleep(64)
            live = {"live --json": ["--json"], "live": ["--plain", "-n", "500"]}
            answers = {k: subprocess.run([marrow, *v, *home], capture_output=True).stdout for k, v in live.items()}
        finally:
            for w in workers:
                w.kill()
            recorder.send_signal(signal.SIGTERM)
            recorder.wait(20)
        for words in (["history"], ["history", "--json"], ["inspect", NAME], ["inspect", NAME, "--json"], ["doctor"], ["--at", "20s", "--json"], ["--at", "20s", "--plain", "-n", "500"]):
            r = subprocess.run([marrow, *words, *home], capture_output=True)
            answers[" ".join(words)] = r.stdout + r.stderr
        for name, text in answers.items():
            if name != "doctor":
                check(f"`{name}` names the program", NAME.encode() in text)
        if bad:
            print(answers["history"].decode(errors="replace"))
        check("the spike is in `history --json`", bool(json.loads(answers["history --json"])["spikes"]))
        places = {f"`{k}`": v for k, v in answers.items()} | {"the log": log.read_bytes()}
        blocks = b""
        for file in history.rglob("*"):
            if file.is_file():
                places[str(file.relative_to(history))] = file.read_bytes()
                if file.suffix == ".seg":
                    blocks += b"".join(raw_blocks(file))
        check("the recording can be searched", NAME.encode() in blocks)
        places["the decompressed recording"] = blocks
        for name, content in places.items():
            check(f"no secret in {name}", not any(s.encode() in content for s in (ARGUMENT, VARIABLE)))
    sys.exit(f"{bad} differences" if bad else None)


if __name__ == "__main__":
    main()
