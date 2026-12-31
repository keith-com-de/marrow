#!/usr/bin/env python3
"""Fills the installers with the version, the address and the checksums of the programs.

    python3 packaging/release.py DIR VERSION [BASE]

DIR holds the programs and the archives for the desktop, which desktop.py makes. The installers and SHA256SUMS are written next to them. BASE is where the
files will be, the release on GitHub if left out.
"""
import hashlib, pathlib, sys

NAMES = {"LINUX": "marrow-linux-x64", "MACOS": "marrow-macos-arm64", "WINDOWS": "marrow-windows-x64.exe",
         "DESKTOP_LINUX": "marrow-desktop-linux-x64.tar.gz", "DESKTOP_MACOS": "marrow-desktop-macos-arm64.tar.gz",
         "DESKTOP_WINDOWS": "marrow-desktop-windows-x64.zip"}


def render(out, version, base=None):
    out = pathlib.Path(out)
    fill = {"VERSION": version, "BASE": base or f"https://github.com/keith-com-de/marrow/releases/download/v{version}"}
    fill |= {f"SHA_{k}": hashlib.sha256((out / name).read_bytes()).hexdigest() for k, name in NAMES.items()}
    for name in ("install.sh", "install.ps1"):
        text = (pathlib.Path(__file__).parent / name).read_text(encoding="ascii")
        for k, v in fill.items():
            text = text.replace(f"@{k}@", v)
        assert "@SHA" not in text and "@BASE" not in text and "@VERSION" not in text, name
        (out / name).write_bytes(text.encode("ascii"))
    sums = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(out.iterdir()) if p.name != "SHA256SUMS"]
    (out / "SHA256SUMS").write_bytes("".join(sums).encode("ascii"))


if __name__ == "__main__":
    render(*sys.argv[1:])
