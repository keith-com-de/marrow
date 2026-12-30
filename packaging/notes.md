A system monitor that remembers. This is an early version: the format of the history may still change, and Marrow can be wrong about what slowed a computer down.

**Linux** on x86-64 with glibc 2.34 or newer, **macOS** 15 or newer on Apple silicon:

```sh
curl -fsSL https://github.com/keith-com-de/marrow/releases/latest/download/install.sh | sh
```

**Windows** on x86-64, in PowerShell:

```powershell
irm https://github.com/keith-com-de/marrow/releases/latest/download/install.ps1 | iex
```

Both install one program for you alone, without administrator rights, and then ask whether to record. [How to check the files first, update and remove it](https://github.com/keith-com-de/marrow/blob/main/docs/INSTALL.md)

The programs are not signed by Apple or Microsoft. The commands above do not need that, but a file from the browser will be met with a warning.
