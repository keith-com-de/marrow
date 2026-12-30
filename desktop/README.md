# Marrow in a window

A prototype, written in Blood with its `ui` package. It reads the same history as the command line program and shares its data modules. The finished desktop application is planned for after 1.0. This prototype exists to find out early whether the idea and the framework carry it.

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

You need what [`ui` needs on Linux](https://github.com/anomalyco/blood/tree/v0.0.27/pkg/ui#readme): Clang 19, a Vulkan driver, wgpu-native v29 and the development packages of Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig.

```sh
./build.sh
./marrow-window                     # your history, live
./marrow-window --dir /tmp/demo --back 600
```

`--back` starts that many minutes in the past. `./build.sh check` runs check, lint and tests, and needs none of these packages.

Blood lets a downloaded package read system headers only. If yours are somewhere else, build inside a checkout of Blood v0.0.27, with `BLOOD_CC` set to a wrapper that adds the paths:

```sh
BLOOD_SOURCE=~/src/blood BLOOD_CC=~/bin/wgpu-clang ./build.sh
```

Only this second way has been tried so far.

A picture without a window: `./marrow-window --headless-render out.png --frames 3`.

## What was tested

- 2026-12-30, Ubuntu on x86-64, in a virtual X11 screen (Xvfb) with a software Vulkan driver: opens, click, wheel, `[` and Space work, the live view runs.
- In that setup it used 4 % of one core while idle and 165 MB of memory. Every picture was drawn by the processor, so this says little about a real graphics card. The terminal view needs 0.2 to 0.6 % and 5 to 22 MB.
- Not tested: a real desktop, Wayland, a real graphics card, scaling of the screen.

## Known gaps

- No drill-down into one program, no search, no overview of a month.
- Reads the whole history once at the start and then only follows the present on its own. Data written by the recorder meanwhile appears after a restart.
- Edges of the graphs are not smoothed.
- Screen readers do not work on Linux, because `ui` does not support them there yet.
