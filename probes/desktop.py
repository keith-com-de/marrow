#!/usr/bin/env python3
"""desktop.py DIR OUT: tries the programs for the desktop in DIR and leaves pictures in OUT.

DIR holds marrow, marrow-tray and marrow-window. It switches the icon in the taskbar and the
recording on and off again for the user who runs this and clicks on the screen, so do not run it where
that matters. Needs psutil, on Linux xdotool too. On macOS it does not click, that needs a permission.
"""
import json, pathlib, subprocess, sys, time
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


def show_all_icons():
    """Windows hides new icons behind an arrow. This does what dragging them out does."""
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\NotifyIconSettings") as top:
        for i in range(winreg.QueryInfoKey(top)[0]):
            with winreg.OpenKey(top, winreg.EnumKey(top, i), 0, winreg.KEY_ALL_ACCESS) as k:
                winreg.SetValueEx(k, "IsPromoted", 0, winreg.REG_DWORD, 1)
    time.sleep(3)


def click(x, y):
    """Clicks at a place inside the window."""
    if sys.platform == "win32":
        import ctypes, ctypes.wintypes
        u = ctypes.windll.user32
        u.SetProcessDPIAware()
        at = ctypes.wintypes.POINT(x, y)
        u.ClientToScreen(u.FindWindowW(None, "Marrow"), ctypes.byref(at))
        u.SetCursorPos(at.x, at.y)
        time.sleep(0.3)
        u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.1); u.mouse_event(4, 0, 0, 0, 0)
    else:
        subprocess.run(["xdotool", "mousemove", str(x), str(y), "sleep", "0.3", "click", "1"], check=True)
    time.sleep(6)


def recorder():
    r = subprocess.run([programs / f"marrow{end}", "doctor", "--json"], capture_output=True, text=True, timeout=60)
    d = json.loads(r.stdout)
    return d["starts"], d["recording"]


def tray(*words):
    return subprocess.run([programs / f"marrow-tray{end}", *words], capture_output=True, text=True, timeout=60)


r = tray("--on")
time.sleep(5)
check("on: it runs", r.returncode == 0 and len(running()) == 1, r.stderr.strip())
if running():
    print("     cost of the icon:", cost(running()[0], 20))
try: second = subprocess.run([programs / f"marrow-tray{end}"], timeout=10).returncode
except subprocess.TimeoutExpired: second = "still there"
check("a second one ends by itself", second == 0 and len(running()) == 1, f"{second}, {len(running())} running")
if sys.platform == "win32": show_all_icons()
picture("taskbar")

w = subprocess.Popen([programs / f"marrow-window{end}", "--settings"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(8)
picture("settings")
alive = w.poll() is None
check("the window stays open", alive, "" if alive else f"exit {w.returncode}: {w.stdout.read().decode(errors='replace')[-600:]}")
if alive:
    print("     cost of the window:", cost(psutil.Process(w.pid), 10))
    if sys.platform != "darwin":
        # Places of the switches, seen in the pictures.
        before = recorder()
        click(624, 93)
        now = recorder()
        check("a click records", now[0] in ("login", "boot") and now[1], f"{before} -> {now}")
        click(577, 165)
        said = subprocess.run([programs / f"marrow{end}", "setup", "--json", "--mode", "login"], capture_output=True, text=True, timeout=60).stdout
        check("a click changes the size", "512" in said, said.strip()[:300])
        picture("recording")
        click(624, 93)
        check("a click stops recording", recorder()[1] is False, str(recorder()))
        click(624, 308)
        check("a click removes the icon", not running())
        click(624, 308)
        check("a click brings it back", len(running()) == 1)
    w.kill()
    w.wait()

r = tray("--off")
time.sleep(5)
check("off: it is gone", r.returncode == 0 and not running(), r.stderr.strip())
sys.exit(bad > 0)
