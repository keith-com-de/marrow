Your computer was slow three hours ago. Marrow shows what it was doing then, and which program most likely caused it. It records CPU, memory, disks, networks and programs every ten seconds, and lets you go back through them, in the terminal or in a window. Nothing leaves your machine, and command-line arguments are never recorded.

**This is a beta for people who want to try the window.** For everybody else there is [0.1.1](https://github.com/keith-com-de/marrow/releases/tag/v0.1.1).

**New in 0.2:** Marrow comes in two sizes, and the installer asks which one you want.

- **Minimal** is what 0.1 was: the recorder in the background and the terminal view.
- **Full** adds a [window](https://github.com/keith-com-de/marrow/blob/v@VERSION@/desktop/README.md) with the history and the settings, and [icons in the taskbar](https://github.com/keith-com-de/marrow/blob/v@VERSION@/tray/README.md) with numbers for processor, memory, disks and network. KDE also gets a wider display for its panel.

You can go from one to the other at any time, and the history and the settings stay. Also new: `marrow doctor` now separates the recording it looks at from the computer it runs on.

![The window of Full: nine hours as graphs, looking back at a load spike, with invented data](https://raw.githubusercontent.com/keith-com-de/marrow/v@VERSION@/docs/images/window.png)

**What you should know before**

- **Full is new, and hardly anybody has used it.** It runs on one ordinary computer, a Fedora desktop with KDE, and there it was copied by hand. The installer, GNOME, Windows and macOS were only tried by programs, on servers and in containers. Nobody has tried the window with a scaled screen.
- On Linux the window needs glibc 2.38, which means Ubuntu 24.04, Fedora 39, Debian 13 or newer, a Vulkan driver and the usual libraries of a desktop. If they are missing, the installer says so and installs Minimal. GNOME shows the icons only with the extension AppIndicator. On macOS the icons are pictures without numbers.
- The format of the history may change until 1.0. Recordings made now may then become unreadable.
- Marrow can be wrong about what slowed a computer down. It named the right program in all [ten test runs](https://github.com/keith-com-de/marrow/blob/v@VERSION@/docs/BENCHMARKS.md#five-incidents), but we wrote those loads ourselves.
- On a desktop with Linux the recorder takes about 0.1 % of one processor core and 5 MB of memory. It writes about 28 MB a day there, more than the 20 we wanted. [The measurements](https://github.com/keith-com-de/marrow/blob/v@VERSION@/docs/BENCHMARKS.md#on-a-desktop) The icons took another 0.2 % of a core in a test. The window needs far more than both while it is open, 80 to 176 MB of memory in tests without a graphics card.
- On Windows and macOS Marrow sees less than on Linux, `marrow doctor` says what.
- After a power failure up to ten minutes of history can be missing. If only the recorder crashes, it is a minute at most.

Please tell us [what goes wrong](https://github.com/keith-com-de/marrow/issues), with the output of `marrow doctor`. Look through it first, it shows the path of your home directory.

**If you have 0.1:** run the line below. It asks for the size, `marrow setup` then offers to restart the recorder, and the history stays. To go back, run it once more with `| sh -s -- --minimal` at its end, on Windows after `$env:MARROW_SIZE = 'minimal'`, and then the line of 0.1.1. The format of the history is the same.

**Linux** on x86-64 with glibc 2.34 or newer, **macOS** 15 or newer on Apple silicon:

```sh
curl -fsSL https://github.com/keith-com-de/marrow/releases/download/v@VERSION@/install.sh | sh
```

**Windows** on x86-64, in an ordinary PowerShell window, not as administrator:

```powershell
irm https://github.com/keith-com-de/marrow/releases/download/v@VERSION@/install.ps1 | iex
```

Both install for you alone, without administrator rights, and then ask whether to record. [How to check the files first, update and remove it](https://github.com/keith-com-de/marrow/blob/v@VERSION@/docs/INSTALL.md)

The programs are not signed by Apple or Microsoft. The commands above do not need that, but a file from the browser will be met with a warning.
