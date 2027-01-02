#!/usr/bin/env python3
"""Packs the two programs for the desktop into one archive for the system this runs on.

    python3 packaging/desktop.py APP OUT VERSION

APP holds marrow-tray and marrow-window. On Windows both get their icon here, on macOS the window becomes
an app. The icon is the slice of bone that the window draws, read from its source.
"""
import pathlib, plistlib, re, shutil, struct, subprocess, sys, tarfile, tempfile, zipfile, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLORS = {"w": 0xFFF3E0, "r": 0xE81A00, "h": 0xFF4632, "d": 0x7A6D63, "l": 0x988A7E}
SLICE = re.findall(r'^    "([.wrhdl]{28})",$', (ROOT / "desktop/src/art.blood").read_text(encoding="utf-8"), re.M)
assert len(SLICE) == 25


def pixels(side):
    """The slice in the middle of a square, as rows of (red, green, blue, opacity)."""
    # Whole pixels stay sharp. Small icons are averaged from four times four samples for each pixel.
    zoom = max(side // 28, 1) if side >= 56 or side in (28, 32) else side / 28
    left, top = (side - 28 * zoom) / 2, (side - 25 * zoom) / 2

    def at(x, y):
        i, j = int((x - left) // zoom), int((y - top) // zoom)
        return COLORS.get(SLICE[j][i]) if 0 <= i < 28 and 0 <= j < 25 else None

    rows = []
    for y in range(side):
        row = []
        for x in range(side):
            hits = [c for c in (at(x + (a + .5) / 4, y + (b + .5) / 4) for a in range(4) for b in range(4)) if c is not None]
            row.append(tuple(sum(c >> s & 255 for c in hits) // len(hits) for s in (16, 8, 0)) + (len(hits) * 255 // 16,) if hits else (0, 0, 0, 0))
        rows.append(row)
    return rows


def png(side):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    raw = b"".join(b"\0" + bytes(v for p in row for v in p) for row in pixels(side))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", side, side, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def icns():
    parts = b"".join(kind + struct.pack(">I", len(data) + 8) + data for kind, data in
                     ((k, png(n)) for k, n in ((b"ic11", 32), (b"ic12", 64), (b"ic07", 128), (b"ic08", 256), (b"ic09", 512), (b"ic10", 1024))))
    return b"icns" + struct.pack(">I", len(parts) + 8) + parts


def windows_icon(side):
    """One picture the way Windows keeps it: large ones as PNG, others as a bitmap from the bottom up."""
    if side >= 256:
        return png(side)
    rows = pixels(side)[::-1]
    mask = b"".join(bytes(sum((row[x + i][3] == 0) << 7 - i for i in range(8) if x + i < side) for x in range(0, side, 8)).ljust((side + 31) // 32 * 4, b"\0") for row in rows)
    return struct.pack("<3I2H6I", 40, side, side * 2, 1, 32, 0, 0, 0, 0, 0, 0) + bytes(v for row in rows for r, g, b, a in row for v in (b, g, r, a)) + mask


def give_icon(program):
    """Writes the icon into a program. The window takes number 1 for its title and the taskbar."""
    import ctypes
    from ctypes import wintypes as w
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.BeginUpdateResourceW.restype = w.HANDLE
    k.BeginUpdateResourceW.argtypes = [w.LPCWSTR, w.BOOL]
    k.UpdateResourceW.argtypes = [w.HANDLE, ctypes.c_void_p, ctypes.c_void_p, w.WORD, ctypes.c_char_p, w.DWORD]
    k.EndUpdateResourceW.argtypes = [w.HANDLE, w.BOOL]
    h = k.BeginUpdateResourceW(str(program), False)
    sides, group = (16, 20, 24, 32, 40, 48, 64, 256), b""

    def put(kind, number, data):
        # 1033 is the language, which every Windows falls back to.
        if not h or not k.UpdateResourceW(h, kind, number, 1033, data, len(data)):
            raise ctypes.WinError(ctypes.get_last_error())
    for i, side in enumerate(sides, 1):
        data = windows_icon(side)
        put(3, i, data)
        group += struct.pack("<4B2HIH", side % 256, side % 256, 0, 0, 1, 32, len(data), i)
    put(14, 1, struct.pack("<3H", 0, 1, len(sides)) + group)
    if not k.EndUpdateResourceW(h, False):
        raise ctypes.WinError(ctypes.get_last_error())


def app(at, window, version):
    """Marrow.app, signed without a certificate, as every program on Apple silicon has to be."""
    inside = at / "Marrow.app" / "Contents"
    (inside / "MacOS").mkdir(parents=True)
    (inside / "Resources").mkdir()
    shutil.copy(window, inside / "MacOS" / "marrow-window")
    (inside / "MacOS" / "marrow-window").chmod(0o755)
    (inside / "Resources" / "marrow.icns").write_bytes(icns())
    number = version.split("-")[0]
    (inside / "Info.plist").write_bytes(plistlib.dumps({
        "CFBundleIdentifier": "io.github.keith-com-de.marrow", "CFBundleName": "Marrow", "CFBundleExecutable": "marrow-window",
        "CFBundleIconFile": "marrow", "CFBundlePackageType": "APPL", "CFBundleShortVersionString": number, "CFBundleVersion": number,
        "LSMinimumSystemVersion": "15.0", "NSHighResolutionCapable": True}))
    subprocess.run(["codesign", "--force", "--sign", "-", at / "Marrow.app"], check=True)
    subprocess.run(["codesign", "--verify", "--strict", at / "Marrow.app"], check=True)


def pack(source, out, version):
    source, out = pathlib.Path(source), pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        if sys.platform == "win32":
            to = out / "marrow-desktop-windows-x64.zip"
            with zipfile.ZipFile(to, "w", zipfile.ZIP_DEFLATED) as z:
                for name in ("marrow-tray.exe", "marrow-window.exe"):
                    shutil.copy(source / name, t / name)
                    give_icon(t / name)
                    z.write(t / name, name)
            return to
        shutil.copy(source / "marrow-tray", t)
        if sys.platform == "darwin":
            to = out / "marrow-desktop-macos-arm64.tar.gz"
            app(t, source / "marrow-window", version)
        else:
            to = out / "marrow-desktop-linux-x64.tar.gz"
            shutil.copy(source / "marrow-window", t)
            (t / "marrow.png").write_bytes(png(256))
            shutil.copytree(ROOT / "plasma", t / "plasma")
        for name in ("marrow-tray", "marrow-window"):
            if (t / name).exists():
                (t / name).chmod(0o755)

        def nobody(i):
            i.uid = i.gid = 0
            i.uname = i.gname = ""
            return i
        with tarfile.open(to, "w:gz") as z:
            for p in sorted(t.iterdir()):
                z.add(p, p.name, filter=nobody)
        return to


if __name__ == "__main__":
    print(pack(*sys.argv[1:4]))
