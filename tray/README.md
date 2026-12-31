# Marrow in the taskbar

An experiment. A small program that shows the load next to the clock, and in its menu the busiest programs, the last load spike and what caused it. It measures for itself, so it also works while nothing is recorded. It links no graphics library, the window is a program of its own.

```sh
./build.sh
./marrow-tray          # until you quit it
./marrow-tray --on     # now and after every login, --off undoes it
```

The switch in the window does the same as `--on` and `--off`.

| System | What to know |
|---|---|
| Linux | Desktops that show app icons, such as KDE and Xfce. GNOME needs the AppIndicator extension, which Ubuntu has built in. `--on` also puts a small icon into `~/.local/share/icons`, `--off` removes it |
| macOS | The number is in the menu bar |
| Windows | The number is the icon. Windows hides new icons behind the small arrow, drag it out |

The icon and the menu come from [blood-menubar](https://github.com/lucilu1320/blood-menubar) (MIT). It is young, so it is pinned to the one commit we read in full.
