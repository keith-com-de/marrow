# Marrow in a window

Part of Marrow Full since 0.2, and still young. Written in Blood with its `ui` package. It reads the same history as the command line program and shares its data modules. Settings opens a separate process for recording, [taskbar icons](../tray/README.md) and language. Open history from General. The language choice applies to settings.

![Nine hours in the window, looking back at a load spike, with invented data](../docs/images/window.png)

![A week of every program, with invented data](../docs/images/window-overview.png)

![A day of one of them, with invented data](../docs/images/window-program.png)

![The settings, on the page for recording](../docs/images/settings.png)

| Input | Does |
|---|---|
| click or drag on a graph | goes to that moment |
| click or drag on the far timeline at the top | goes there and brings the bracket along |
| wheel above the table, `+` and `-` | goes through the spans from 10 minutes to 30 days, as in the terminal. The cursor keeps its place |
| horizontal wheel, or Shift with the wheel | moves through time. Blood reports no horizontal wheel on Linux |
| wheel over the table | scrolls through all processes |
| `←` `→`, with Shift further | one step |
| `[` `]` | load spike before or after |
| click on a load spike | goes there |
| click on a column title | sorts |
| click on a row | follows that program through time: the graphs, and what it did altogether |
| `/` or Ctrl+F | searches by name, group or process number. Enter opens the first one |
| `o` | overview: who did how much in a day, a week or a month. Click on a place to go there |
| Space | back to the present |
| Escape | one step back: search, overview, program, past |

Rows of the table stay where they are while the pointer is over it, so that none jumps away under a click.

A program is its name and its group. Running numbers that systemd gives to every start of an application are left out of the group, so Firefox stays Firefox after a restart. The terminal keeps them.

Brightness in the overview is the square root of the load, because most programs need little and that should still be seen. The brightest is one busy core, 100 MB/s, or the most memory of all.

## Build

You need what [`ui` needs on Linux](https://github.com/anomalyco/blood/tree/v0.0.28/pkg/ui#readme): Clang 19, a Vulkan driver, wgpu-native v29 and the development packages of Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig.

```sh
./build.sh
./marrow-window --settings          # opens on Taskbar
./marrow-window                     # your history, live
./marrow-window --dir /tmp/demo --back 600
```

`--back` starts that many minutes in the past. `./build.sh check` runs check, lint and tests, and needs none of these packages.

Blood lets a downloaded package read system headers only. If yours are somewhere else, build inside a checkout of Blood v0.0.28, with `BLOOD_CC` set to a wrapper that adds the paths:

```sh
BLOOD_SOURCE=~/src/blood BLOOD_CC=~/bin/wgpu-clang ./build.sh
```

Continuous integration uses the first way, the second was tried on one Ubuntu machine.

A picture without a window: `./marrow-window --headless-render out.png --frames 3`.

There is one settings window at a time. A new one closes the old one, because not every desktop lets a program bring a window to the front.

Settings requests 1040 × 610 points. On Windows and macOS it removes resizing and zoom from the native window. On X11 it asks the window manager for equal minimum and maximum sizes. Wayland has only a minimum through Blood. When a larger window is imposed, the panel stays centered. History remains resizable.

## What was tested

- 2027-01-02, Ubuntu on x86-64, Intel i7-9700K, in Xvfb with software rendering, with this machine's own history of 82 hours and about 200 programs: the first overview of a week took 2.9 s until everything was there, newest first and with the window usable meanwhile, and 3.9 s of processor time. Opened again it took 0.3 s. Memory went from 193 to 274 MiB. A program over 3 hours was there after 0.4 s, over 9 hours after 0.7 s. A full month was not measured, there is none yet.
- 2027-01-02, Ubuntu on x86-64 in Xvfb with software rendering: the far timeline, dragging on both timelines, the wheel over both and over a table of 234 processes. One move of the pointer cost about 65 ms of processor time, nearly all of it for drawing without a graphics card, and the window kept up with 60 moves a second. Not tried yet on an ordinary desktop or with a touchpad.
- 2026-12-31, settings on Xvfb with software rendering. Checked both X11 size hints, centering after forced enlargement, opening each window from the other, keyboard control of an icon, refresh and language. The new native sizing code on Windows and macOS and the Wayland fallback still need a trial.

- 2026-12-30, Ubuntu on x86-64, in a virtual X11 screen (Xvfb) with a software Vulkan driver: opens, click, wheel, `[` and Space work, the live view runs.
- In that setup it used 4 % of one core while idle and 165 MB of memory. Every picture was drawn by the processor, so this says little about a real graphics card. The terminal view needs 0.2 to 0.6 % and 5 to 22 MB.
- 2026-12-31, continuous integration on Ubuntu 24.04, macOS 15 and Windows Server 2025: it opens on all three. On Linux and Windows [a script](../probes/desktop.py) clicks the switches and looks whether the recorder and the icon really start and end. On macOS nobody clicked yet. While idle it used 3.4 % of a core and 176 MB on Linux, 0.5 % and 80 MB on macOS, 6.3 % and 114 MB on Windows, all without a real graphics card.
- 2027-01-02, one Fedora desktop with KDE: it opens and works. Load and memory were not measured there.
- 2027-01-02, continuous integration on Windows Server 2025: an ordinary account at a screen installs it and answers the questions, see [desk.ps1](../probes/README.md#deskps1).
- Not tested: a real desktop with GNOME, Windows or macOS, scaling of the screen.

## Known gaps

- The overview has no list of load spikes yet.
- Reads the whole history once at the start and then only follows the present on its own. Data written by the recorder meanwhile appears after a restart.
- Edges of the graphs are not smoothed.
- Screen readers do not work on Linux, because `ui` does not support them there yet.
