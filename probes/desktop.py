#!/usr/bin/env python3
"""desktop.py DIR OUT: tries the programs for the desktop in DIR and leaves pictures in OUT.

DIR holds marrow, marrow-tray and marrow-window. It switches the icon in the taskbar on and off
again for the user who runs this, so do not run it where that matters. Needs psutil.
"""
import pathlib, subprocess, sys, time
import psutil

programs, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
out.mkdir(exist_ok=True)
end = ".exe" if sys.platform == "win32" else ""
bad = 0


def check(what, ok, more=""):
    global bad
    bad += not ok
    print("ok  " if ok else "BAD ", what, more, flush=True)


def picture(name):
    to = str((out / f"{name}.png").resolve())
    if sys.platform == "darwin":
        cmd = ["screencapture", "-x", to]
    elif sys.platform == "win32":
        cmd = ["powershell", "-NoProfile", "-Command", "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; $s=[System.Windows.Forms.SystemInformation]::VirtualScreen; $b=New-Object System.Drawing.Bitmap $s.Width,$s.Height; [System.Drawing.Graphics]::FromImage($b).CopyFromScreen($s.Location,[System.Drawing.Point]::Empty,$s.Size); $b.Save('" + to + "')"]
    else:
        cmd = ["import", "-window", "root", to]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print("no picture:", r.stderr.strip()[:300])


def running():
    return [p for p in psutil.process_iter(["name"]) if (p.info["name"] or "").startswith("marrow-tray")]


def cost(p, seconds):
    c = p.cpu_times(); before = c.user + c.system
    time.sleep(seconds)
    c = p.cpu_times()
    return f"{(c.user + c.system - before) / seconds * 100:.2f} % of a core, {p.memory_info().rss / 1e6:.1f} MB"


def tray(*words):
    return subprocess.run([programs / f"marrow-tray{end}", *words], capture_output=True, text=True, timeout=60)


r = tray("--on")
time.sleep(5)
check("on: it runs", r.returncode == 0 and len(running()) == 1, r.stderr.strip())
if running():
    print("     cost of the icon:", cost(running()[0], 20))
subprocess.Popen([programs / f"marrow-tray{end}"])
time.sleep(3)
check("a second one ends by itself", len(running()) == 1, str(len(running())))
picture("taskbar")

w = subprocess.Popen([programs / f"marrow-window{end}", "--settings"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(8)
picture("settings")
alive = w.poll() is None
check("the window stays open", alive, "" if alive else f"exit {w.returncode}: {w.stdout.read().decode(errors='replace')[-600:]}")
if alive:
    print("     cost of the window:", cost(psutil.Process(w.pid), 10))
    w.kill()

r = tray("--off")
time.sleep(5)
check("off: it is gone", r.returncode == 0 and not running(), r.stderr.strip())
sys.exit(bad > 0)
