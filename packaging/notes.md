Your computer was slow three hours ago. Marrow shows what it was doing then, and which program most likely caused it. It records CPU, memory, disks, networks and programs every ten seconds, and lets you go back through them in the terminal. Nothing leaves your machine, and command-line arguments are never recorded.

This is the first version. Nothing else has to be installed.

**What you should know before**

- The format of the history may change until 1.0. Recordings made now may then become unreadable.
- Marrow can be wrong about what slowed a computer down. It named the right program in all [ten test runs](https://github.com/keith-com-de/marrow/blob/main/docs/BENCHMARKS.md#five-incidents), but we wrote those loads ourselves.
- On a desktop with Linux it takes about 0.1 % of one processor core and 5 MB of memory. It writes about 28 MB a day there, more than the 20 we wanted. [The measurements](https://github.com/keith-com-de/marrow/blob/main/docs/BENCHMARKS.md#on-a-desktop)
- On Windows and macOS it was only tested by programs so far, on Windows Server 2025 and macOS 15, hardly by people. There it sees less than on Linux, `marrow doctor` says what.
- After a power failure up to ten minutes of history can be missing. If only the recorder crashes, it is a minute at most.
- Nobody who does not know Marrow has tried yet how quickly they find something with it.

Please tell us [what goes wrong](https://github.com/keith-com-de/marrow/issues), with the output of `marrow doctor`. Look through it first, it shows the path of your home directory.

**If you have 0.1.0-alpha.5:** the recorder is the same. New is that an oddly named control group can no longer end the view, and that a manipulated recording can no longer use up the memory. Times now have seconds, and the answer of `history --json` is an object that also says what was recorded. To update, run the line below again. `marrow setup` then offers to restart the recorder, and the history stays.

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
