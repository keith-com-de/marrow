A system monitor that remembers. This is an early version for people who like to try things: the format of the history may still change, and Marrow can be wrong about what slowed a computer down. Nothing else has to be installed.

It was tested by programs on Windows Server 2025, macOS 15 and Ubuntu 24.04, but not yet on many real computers. Please tell us [what goes wrong](https://github.com/keith-com-de/marrow/issues), with the output of `marrow doctor`. Look through it first, it shows the path of your home directory.

**New since 0.1.0-alpha.4**

- On Linux the recorder needs about half as much. On one desktop, half an hour side by side with 0.1.0-alpha.3, it took 0.106 % of one processor core instead of 0.224, and wrote 26.5 MB a day instead of 52.3. [The measurements](https://github.com/keith-com-de/marrow/blob/main/docs/BENCHMARKS.md#on-a-desktop)
- `marrow history` no longer blames the programs that used a disk if it was slow for a moment while the processor was fully busy.
- After a power failure up to ten minutes of history can be missing, until now it was about one. If only the recorder crashes, it is still a minute at most.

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
