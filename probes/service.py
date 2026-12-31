#!/usr/bin/env python3
"""Installs, changes and removes the real background service. Only for throwaway machines: it
uses the settings, the history and the service manager of the user who runs it.

    CI=true python3 probes/service.py MARROW

Needs `psutil`. Runs on Linux (systemd), macOS (launchd) and Windows (Task Scheduler). On Windows
it also makes a user without administrator rights and tries the same there.
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
import psutil

if os.environ.get("CI") != "true":
    sys.exit("this changes the services of this user, see the first lines")
windows, mac = os.name == "nt", sys.platform == "darwin"
marrow = os.path.abspath(sys.argv[1])
home = pathlib.Path.home()
if not windows and not mac:
    os.environ.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    job = home / ".config/systemd/user/marrow.service"
else:
    # A path that has to survive XML and quotes.
    odd = pathlib.Path(tempfile.mkdtemp()) / "Ä & b"
    odd.mkdir()
    marrow = shutil.copy2(marrow, odd)
    job = pathlib.Path(os.environ["APPDATA"], "marrow/task.xml") if windows else home / "Library/LaunchAgents/io.github.keith-com-de.marrow.plist"
task = f"Marrow {os.environ.get('USERDOMAIN')} {os.environ.get('USERNAME')}"


def call(*words):
    r = subprocess.run(words, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    return r.returncode, r.stdout + r.stderr


def setup(*words, code=0):
    began = time.monotonic()
    got, out = call(marrow, "setup", *words)
    print(f"$ marrow setup {' '.join(words)}  # {got}, {time.monotonic() - began:.1f} s\n{out}", flush=True)
    if got != code:
        look()
        sys.exit(f"expected exit code {code}")
    return json.loads(out) if "--json" in words else out


def look():
    if windows:
        print(*call("schtasks", "/Query", "/TN", task, "/V", "/FO", "LIST"))
        if job.exists():
            print(job.read_text())
    elif mac:
        print(*call("launchctl", "print", f"gui/{os.getuid()}/io.github.keith-com-de.marrow"))
    else:
        print(*call("systemctl", "--user", "status", "marrow", "--no-pager"))


def recorders():
    found = []
    for p in psutil.process_iter(["name", "cmdline"]):
        if (p.info["name"] or "").startswith("marrow") and "record" in (p.info["cmdline"] or []):
            found.append(p.pid)
    return found


def check(what, ok):
    print(("ok   " if ok else "BAD  ") + what, flush=True)
    if not ok:
        look()
        sys.exit(what)


def windows_of(pids):
    """Visible windows of these processes."""
    import ctypes
    from ctypes import wintypes
    user32, seen = ctypes.windll.user32, []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def each(window, _):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(window, ctypes.byref(pid))
        if pid.value in pids and user32.IsWindowVisible(window):
            seen.append(pid.value)
        return True

    user32.EnumWindows(each, 0)
    return seen


setup("--mode", "login")
check("a preview changes nothing", not job.exists() and not recorders())

a = setup("--mode", "login", "--limit", "64MB", "--yes", "--json")
first = recorders()
check("one recorder runs", a["recording"] and len(first) == 1)
if windows:
    p = psutil.Process(first[0])
    print("started by", p.parent())
    check("no window is open", not windows_of([p.pid, p.ppid()]))

a = setup("--mode", "login", "--limit", "64MB", "--yes", "--json")
check("a second run changes nothing", a["changes"] == [] and recorders() == first)

setup("--limit", "128MB", "--yes")
second = recorders()
check("a new limit reaches the recorder", len(second) == 1 and second != first)

# Settings that were changed by hand, or saved before a restart that failed, look right in the file.
place = job.parent / "settings" if windows else home / ".config/marrow/settings"
place.write_bytes(place.read_bytes().replace(b"128MB", b"64MB"))
a = setup("--mode", "login", "--yes", "--json")
check("a recorder with old settings is started again", a["changes"] == ["restart the recorder"] and recorders() != second)
second = recorders()
stamp = time.time() + 5
os.utime(marrow, (stamp, stamp))
a = setup("--mode", "login", "--yes", "--json")
check("a new program is started", a["changes"] == ["restart the recorder"] and recorders() != second)
second = recorders()
if not windows:
    switch = ["launchctl", "disable", f"gui/{os.getuid()}/io.github.keith-com-de.marrow"] if mac else ["systemctl", "--user", "disable", "marrow"]
    call(*switch)
    check("doctor sees that it is switched off", "switched off" in call(marrow, "doctor")[1])
    a = setup("--mode", "login", "--yes", "--json")
    check("a job that was switched off is on again", a["changes"] == ["restart the recorder"] and "switched off" not in call(marrow, "doctor")[1])
    second = recorders()

if not windows:
    shared, theirs = pathlib.Path(tempfile.mkdtemp()), pathlib.Path(tempfile.mkdtemp())
    shared.chmod(0o770)
    check("a directory of the group is refused, with the way out", "chmod go-w" in setup("--mode", "login", "--dir", str(shared), "--yes", code=1))
    subprocess.run(["sudo", "-n", "chown", "nobody", theirs], check=True)
    subprocess.run(["sudo", "-n", "chmod", "755", theirs], check=True)
    check("so is one of somebody else", "belongs to somebody else" in setup("--mode", "login", "--dir", str(theirs), "--yes", code=1))
    check("the old recorder still runs", recorders() == second and not list(shared.iterdir()))

if windows:
    call("schtasks", "/End", "/TN", task)
    time.sleep(3)
    check("a recorder ends with its task", not recorders())
    out = call(marrow, "doctor")[1]
    check("doctor knows that it is stopped", "it is stopped now" in out)
    setup("--mode", "login", "--yes")
else:
    psutil.Process(second[0]).kill()
    for _ in range(30):
        time.sleep(1)
        if recorders():
            break
third = recorders()
check("a stopped recorder comes back", len(third) == 1 and third != second)
out = call(marrow, "doctor")[1]
print(out)
check("doctor knows that it starts by itself", "Start      by itself" in out and "stopped" not in out)

setup("--mode", "manual", "--yes")
check("nothing is left", not job.exists() and not recorders())

if windows:
    call("schtasks", "/Create", "/TN", task, "/TR", "cmd /c exit", "/SC", "ONCE", "/ST", "00:00", "/F")
else:
    job.parent.mkdir(parents=True, exist_ok=True)
    job.write_text("[Unit]\n")
setup("--mode", "login", "--yes", code=4)
check("a foreign job stays", call("schtasks", "/Query", "/TN", task)[0] == 0 if windows else job.read_text() == "[Unit]\n")
if windows:
    call("schtasks", "/Delete", "/TN", task, "/F")
else:
    job.unlink()

if windows:
    # The name has a letter outside ASCII on purpose, it ends up in the task.
    place = pathlib.Path(os.environ["PUBLIC"], "Marrow Test")
    place.mkdir(exist_ok=True)
    shutil.copy2(marrow, place)
    script = place / "plain.ps1"
    script.write_text(r"""
$word = 'Pr0be-' + [guid]::NewGuid()
$secret = ConvertTo-SecureString $word -AsPlainText -Force
New-LocalUser 'Jörg Test' -Password $secret | Out-Null
Add-LocalGroupMember -SID S-1-5-32-545 -Member 'Jörg Test' -ErrorAction SilentlyContinue
$who = New-Object System.Management.Automation.PSCredential('.\Jörg Test', $secret)
$here = Split-Path $MyInvocation.MyCommand.Path
icacls $here /grant '*S-1-5-32-545:(OI)(CI)M' | Out-Null
$inner = '"' + "$here\inner.cmd" + '"'
$p = Start-Process cmd.exe -ArgumentList '/d','/c',$inner -Credential $who -LoadUserProfile -WorkingDirectory $here -Wait -PassThru
exit $p.ExitCode
""", encoding="utf-8-sig")
    (place / "inner.cmd").write_text(r"""@echo off
cd /d "%~dp0"
call :all > out.txt 2>&1
exit /b
:all
whoami /groups | findstr /c:"S-1-5-32-544" && echo is an administrator
marrow.exe setup --mode login --limit 64MB --yes
echo setup %errorlevel%
schtasks /Query /TN "Marrow %USERDOMAIN% %USERNAME%" /XML
echo made %errorlevel%
marrow.exe doctor
marrow.exe setup --mode manual --yes
echo removed %errorlevel%
schtasks /Query /TN "Marrow %USERDOMAIN% %USERNAME%"
echo gone %errorlevel%
""")
    print(*call("powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)))
    out = (place / "out.txt").read_text(encoding="utf-8", errors="replace")
    print(out)
    # The recorder does not start here: such a task runs only while its user is logged in at a screen.
    check("a user without administrator rights can make and remove the task",
          "is an administrator" not in out and "Written by" in out and all(w in out for w in ("made 0", "removed 0", "gone 1")))
print("the service was installed, changed and removed")
