# Marrow in the taskbar

One program shows up to four icons next to the clock. Each is a slice of bone,
and its marrow rises with processor load, memory use, disk traffic or network
traffic. For the network it follows the two arrows.
Point at an icon for its value. Open its menu to see the busiest programs for
that measure, the last load spike and whether history is being recorded.
Network traffic is available only for the whole machine.

All four icons share a live sample, even when recording is off. The window
runs separately. When installed beside the tray, it opens from **Open Marrow**
or **Settings**. Changes to the visible icons, language (English or German)
and refresh interval take effect at the next sample. Hiding every icon ends
the program.

```sh
./build.sh
./marrow-tray          # until you quit it
./marrow-tray --on     # now and after every login, --off undoes it
```

The switch in the window does the same as `--on` and `--off`. **Quit** leaves
login settings alone. **Remove from the taskbar** switches all icons off and
removes the login entry. It appears when login startup is enabled.

Marrow asks for processor, memory, disk and network from left to right. The
desktop controls placement and can remember an earlier order.

| System | What to know |
|---|---|
| Linux | KDE and Xfce support StatusNotifierItem. GNOME needs an AppIndicator extension. The panel chooses the size and order. |
| macOS | The menu bar shows pictures without numbers. |
| Windows | Windows can hide new icons behind the arrow. Drag them out to keep them visible. |

The [native tray code](src/bar/README.md) is adapted from
[blood-menubar 0.7.0](https://github.com/lucilu1320/blood-menubar/tree/987706848d827ad9b9c4fcca89ed65311897e0d0)
([MIT](src/bar/LICENSE)). Blood builds it as local modules in `marrow.bar`.
Each icon has its own menu and native identity. The loop waits for input on
all icons together and refreshes only the parts that changed.

## Light and dark

On a light bar the bone is dark, on a dark one it is light. The marrow keeps its colour. The window can fix one of them, otherwise the icons follow the system: the taskbar setting on Windows, the look of the menu bar on macOS, and on Linux the preference the desktop reports through its portal. A desktop that reports nothing gets dark icons, and so does GNOME, whose bar is dark whatever the programs look like.

## Four icons on Linux

Tested with Xfce on Xvfb and a private session bus. The four icons appeared
on a fresh panel. Changing the settings file while the program was running
changed the set of icons and the language. Removing the startup marker or
hiding all icons ended the process. A test launcher received the expected
arguments for both window actions.

On 2026-12-31, the four-icon prototype on Ubuntu 26.04, Intel Core i7-9700K,
Blood 0.0.28, used **0.224% of one core** and **3,440 KiB resident**. Peak
resident memory reached **21,916 KiB**. CPU and peak memory exceeded the
targets. The history cursor reads entire segments. The tray returns unused
heap pages after looking for spikes.

Built with `tray/build.sh /path/to/marrow-tray` and ran
`/path/to/marrow-tray --dir /path/to/history` with a day of history,
four icons, German menus and a two-second interval. After eight seconds,
the first field of `/proc/$pid/schedstat` increased by 94,165,946 ns in
42 seconds. The coarser tick count from `/proc/$pid/stat` gave 0.24%.
Memory came from `VmRSS` and `VmHWM` in `/proc/$pid/status`. The timing
excludes the initial history read and the next five-minute history refresh.

## Earlier measurements with one icon

2026-12-31, in continuous integration: the icon appears on Ubuntu 24.04 with the Xfce panel, macOS 15 and Windows Server 2025. A second start ends by itself, and switching it off ends it.

| System | Processor, one core | Memory |
|---|---|---|
| Linux | 0.20 % | 3.5 MB |
| macOS | 0.52 % | 32 MB |
| Windows | 0.23 % | 11 MB |

Each over 20 seconds with an empty history. On a server with a day of history it was 0.21 % and 21.6 MB, above the goal of 20 MB. Reading that day is most likely what costs the memory.

Not tested: KDE, GNOME, ordinary computers, a real login, days of running.
