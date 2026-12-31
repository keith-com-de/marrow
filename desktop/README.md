# Marrow in a window

A prototype, written in Blood with its `ui` package. It reads the same history as the command line program and shares its data modules. The desktop version is planned as 0.2. The button Settings leads to the switches for the recording and for the [icon in the taskbar](../tray/README.md).

![Nine hours in the window, looking back at a load spike, with invented data](../docs/images/window.png)

| Input | Does |
|---|---|
| click on a graph | goes to that moment |
| wheel, `+` and `-` | zooms, the wheel around the pointer |
| horizontal wheel | moves through time |
| `←` `→`, with Shift further | one step |
| `[` `]` | load spike before or after |
| click on a load spike | goes there |
| click on a column title | sorts |
| Space or Escape | back to the present |

## Build

You need what [`ui` needs on Linux](https://github.com/anomalyco/blood/tree/v0.0.28/pkg/ui#readme): Clang 19, a Vulkan driver, wgpu-native v29 and the development packages of Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig.

```sh
./build.sh
./marrow-window                     # your history, live
./marrow-window --dir /tmp/demo --back 600
```

`--back` starts that many minutes in the past. `./build.sh check` runs check, lint and tests, and needs none of these packages.

Blood lets a downloaded package read system headers only. If yours are somewhere else, build inside a checkout of Blood v0.0.28, with `BLOOD_CC` set to a wrapper that adds the paths:

```sh
BLOOD_SOURCE=~/src/blood BLOOD_CC=~/bin/wgpu-clang ./build.sh
```

Only this second way has been tried so far.

A picture without a window: `./marrow-window --headless-render out.png --frames 3`.

## What was tested

- 2026-12-30, Ubuntu on x86-64, in a virtual X11 screen (Xvfb) with a software Vulkan driver: opens, click, wheel, `[` and Space work, the live view runs.
- In that setup it used 4 % of one core while idle and 165 MB of memory. Every picture was drawn by the processor, so this says little about a real graphics card. The terminal view needs 0.2 to 0.6 % and 5 to 22 MB.
- 2026-12-31, continuous integration on Ubuntu 24.04, macOS 15 and Windows Server 2025: it opens on all three. On Linux and Windows [a script](../probes/desktop.py) clicks the switches and looks whether the recorder and the icon really start and end. On macOS nobody clicked yet. While idle it used 3.4 % of a core and 176 MB on Linux, 0.5 % and 80 MB on macOS, 6.3 % and 114 MB on Windows, all without a real graphics card.
- Not tested: a real desktop, Wayland, a real graphics card, scaling of the screen.

## Known gaps

- No drill-down into one program, no search, no overview of a month.
- Reads the whole history once at the start and then only follows the present on its own. Data written by the recorder meanwhile appears after a restart.
- Edges of the graphs are not smoothed.
- Screen readers do not work on Linux, because `ui` does not support them there yet.
