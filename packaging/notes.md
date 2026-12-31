A system monitor that remembers. This is an early version for people who like to try things: the format of the history may still change, and Marrow can be wrong about what slowed a computer down. Nothing else has to be installed.

It was tested by programs on Windows Server 2025, macOS 15 and Ubuntu 24.04, but not yet on many real computers. Please tell us [what goes wrong](https://github.com/keith-com-de/marrow/issues), with the output of `marrow doctor`. Look through it first, it shows the path of your home directory.

**New since 0.1.0-alpha.2**

- On Windows, settings can be changed in an ordinary window again after Marrow was updated as administrator. If you did that before, install this version once in a window with administrator rights too.
- If Windows refuses a new background task, the old one is restored.
- On Linux and macOS a directory for the history is refused if the group may write to it or if it belongs to somebody else. Marrow makes its own directory private, so this only concerns one that you made yourself. The message says how to change it.
- `marrow setup` estimates how many days fit from a full day of recording. The [numbers of that day](https://github.com/keith-com-de/marrow/blob/main/docs/BENCHMARKS.md#first-24-hours) are published, also the one that missed its goal.

**Linux** on x86-64 with glibc 2.34 or newer, **macOS** 15 or newer on Apple silicon:

```sh
curl -fsSL https://github.com/keith-com-de/marrow/releases/download/v@VERSION@/install.sh | sh
```

**Windows** on x86-64, in an ordinary PowerShell window, not as administrator:

```powershell
irm https://github.com/keith-com-de/marrow/releases/download/v@VERSION@/install.ps1 | iex
```

Both install one program for you alone, without administrator rights, and then ask whether to record. [How to check the files first, update and remove it](https://github.com/keith-com-de/marrow/blob/main/docs/INSTALL.md)

The programs are not signed by Apple or Microsoft. The commands above do not need that, but a file from the browser will be met with a warning.
