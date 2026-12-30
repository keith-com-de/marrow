#!/usr/bin/env python3
"""Installs Marrow the way a person would, from a web server on this machine.

    python3 probes/install.py MARROW

The home directory is a temporary one and the questions of `marrow setup` are answered with q, so
nothing on this machine changes, except on Windows, where the Path of the user gets one more
directory. Runs on Linux, macOS and Windows.
"""
import functools, http.server, os, pathlib, shutil, subprocess, sys, tempfile, threading, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "packaging"))
from release import NAMES, render

windows = os.name == "nt"
marrow = os.path.abspath(sys.argv[1])
version = subprocess.run([marrow, "--version"], capture_output=True, text=True, check=True).stdout.split()[1]
root = pathlib.Path(tempfile.mkdtemp(prefix="marrow-install-"))
files, home = root / "files", root / "home"
files.mkdir(), home.mkdir()
for name in NAMES.values():
    shutil.copy(marrow, files / name)


class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {"": "application/octet-stream"}  # what GitHub says about every file

    def log_message(self, *a):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=files))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"
render(files, version, base)

env = {k: v for k, v in os.environ.items() if not k.startswith("XDG_") or k == "XDG_RUNTIME_DIR"}
env |= {"HOME": str(home), "LOCALAPPDATA": str(home / "local"), "APPDATA": str(home / "roaming")}
to = home / ("local/Programs/Marrow/marrow.exe" if windows else ".local/bin/marrow")
bad = 0


def check(what, ok):
    global bad
    bad += not ok
    print("ok  " if ok else "BAD ", what, flush=True)


def install(shell="powershell", script="install", more=""):
    if windows:
        words = [shell, "-NoProfile", "-Command", f"irm {base}/{script}.ps1 | iex"]
    else:
        words = ["sh", "-c", f"curl -fsSL {base}/{script}.sh | sh {more}"]
    # Without a session of its own the script would find the terminal of whoever runs this.
    r = subprocess.run(words, env=env, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL, start_new_session=not windows)
    print("   | " + (r.stdout + r.stderr).strip().replace("\n", "\n   | "))
    return r


def left():
    return sorted(p.name for p in to.parent.iterdir()) if to.parent.exists() else []


for shell in ["powershell", "pwsh"] if windows else ["sh"]:
    r = install(shell)
    check(f"{shell} installs", r.returncode == 0 and left() == [to.name] and version in r.stdout)
    check("without a terminal it says how to go on", "Nothing was started" in r.stdout and "setup" in r.stdout)
    if windows:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            path = winreg.QueryValueEx(key, "Path")[0].split(";")
        check("the directory is in the Path once", path.count(str(to.parent)) == 1)
    else:
        check("it says that the shell will not find it", str(to.parent) in r.stdout.split("Installed", 1)[1].split("\n", 1)[1])

runs = subprocess.Popen([to, "record", "--dir", str(home / "history")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(2)
check("the installed program records", runs.poll() is None)
r = install()
check("an update works while it records", r.returncode == 0 and to.name in left() and runs.poll() is None)
runs.terminate()
runs.wait(20)
install()
check("nothing is left of the old one", left() == [to.name])

before = to.read_bytes()
for name in NAMES.values():
    with open(files / name, "ab") as f:
        f.write(b"!")
r = install()
check("a changed download is refused", "damaged or was changed" in r.stdout + r.stderr and to.read_bytes() == before and left() == [to.name])
for name in NAMES.values():
    (files / name).unlink()
r = install()
check("a missing download changes nothing", "Installed" not in r.stdout and to.read_bytes() == before and left() == [to.name])
for name in NAMES.values():
    shutil.copy(marrow, files / name)

# Cut inside of the function, where a script without one would already have done half of its work.
end = ".ps1" if windows else ".sh"
text = (files / f"install{end}").read_bytes()
shutil.rmtree(to.parent)
for i, at in enumerate((len(text) // 2, len(text) * 9 // 10)):
    (files / f"cut{i}{end}").write_bytes(text[:at])
    install(script=f"cut{i}")
    check(f"a script that ends after {at} bytes does nothing", left() == [])

if not windows:
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_text("#!/bin/sh\necho something else\n")
    to.chmod(0o755)
    r = install()
    check("another program of that name stays", r.returncode == 1 and "something else" in to.read_text())
    to.unlink()

    import pty, select
    pid, fd = pty.fork()
    if pid == 0:
        os.execvpe("sh", ["sh", "-c", f"curl -fsSL {base}/install.sh | sh"], env)
    seen, sent, until = b"", False, time.monotonic() + 40
    while time.monotonic() < until:
        if select.select([fd], [], [], 1)[0]:
            try:
                got = os.read(fd, 4096)
            except OSError:
                break
            if not got:
                break
            seen += got
        if not sent and b"such as 500MB" in seen:
            os.write(fd, b"q\n")
            sent = True
    os.waitpid(pid, 0)
    seen = seen.decode(errors="replace")
    print("   | " + seen.strip().replace("\r\n", "\n   | "))
    check("in a terminal the questions follow", sent and "Cancelled. Nothing was changed." in seen)
    check("and quitting leaves only the program", not (home / ".config").exists() and left() == ["marrow"])

server.shutdown()
shutil.rmtree(root, ignore_errors=True)
sys.exit(f"{bad} differences" if bad else 0)
