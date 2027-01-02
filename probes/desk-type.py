"""Types the line into a real PowerShell window and answers the questions. Part of desk.ps1.

    desk-type.py LINE [SIZE]

With a size it only answers that question and quits at the first one of `marrow setup`."""
import re, sys, threading, time
import winpty

sys.stdout.reconfigure(encoding="utf-8")
window = winpty.PtyProcess.spawn("powershell.exe -NoProfile", dimensions=(60, 200))
seen = []


def read():
    try:
        while True:
            seen.append(window.read(4096))
    except EOFError:
        pass


threading.Thread(target=read, daemon=True).start()


def text():
    return re.sub(r"\x1b(\[[0-9;?]*[ -/]*[@-~]|\][^\x07]*\x07)", "", "".join(seen))


def wait(what, seconds=60):
    until = time.monotonic() + seconds
    while what not in text() and time.monotonic() < until:
        time.sleep(0.2)
    time.sleep(0.5)


wait("PS ")
# Another size than the suggested one, because `marrow setup` once compared with that.
quits = [(sys.argv[1], "[M/f]"), (sys.argv[2], "500MB ["), ("q", "Cancelled")] if len(sys.argv) > 2 else None
for answer, then in quits or [(sys.argv[1], "[M/f]"), ("m", "500MB ["), ("2", "1 or 2 ["), ("2", "Go ahead?"), ("y", "then see `marrow`"), ("'here: ' + (marrow --version)", "here: marrow ")]:
    window.write(answer + "\r\n")
    wait(then, 45)
print(text())
window.terminate(force=True)
