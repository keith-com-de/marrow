# Design

The terminal view exists, see the pictures in the [README](../README.md). The mockups below with their invented data are the plan it was built from, and the fetch is still only a plan. GitHub may render Braille slightly off the grid, a terminal does not.

## Idea

The bone is the frame, the marrow is what lives inside. **Bone white is structure and text. Red is load.** An idle machine is a grey and white screen. When something works hard, the marrow glows.

So red is never decoration. No red borders, no red titles. If you see red, something is busy, or it was.

## Colours

Taken from the title image.

| Role | Colour | On `#0d0708` | Used for |
|---|---|---:|---|
| bone | `#f0efef` | 17.4 | values, selected row |
| text | `#cac8c6` | 12.0 | normal text |
| muted | `#a9a6a5` | 8.3 | labels, units |
| faint | `#878483` | 5.4 | rules, hints |
| glow | `#ff5442` | 6.3 | high load, time cursor |
| marrow | `#d61822` | 3.8 | graph fill, medium load |
| deep | `#951019` | 2.3 | graph fill, low load |
| ember | `#54080f` | 1.3 | empty part of a meter |

The last column is the contrast ratio. Text needs 4.5, so **marrow, deep and ember are for shapes only and never for text.**

- The background stays the terminal's own, except behind the far timeline and the key hints. That surface is a small step from the background the terminal reports. `--flat` leaves it out, for transparent windows.
- On light terminals the bone tones flip to dark greys. The reds stay.
- With 256 or 16 colours each role maps to a fixed entry. Windows never says how many it has, so the view uses all of them there. With `NO_COLOR` the view uses bold, dim and reverse.
- Load is never shown by colour alone. A number stands next to it.

## Rules for the layout

- Few lines. Space and alignment separate things, boxes only where they help.
- Numbers are right-aligned and keep their column when they change. Nothing jumps.
- `·` means not available. `×` in a graph means not recorded. `0` means zero.
- The selected process stays selected when the order changes.
- One line of key hints at the bottom, everything else behind `?`.
- No Nerd Font needed. Three glyph sets: blocks, plain blocks for the old console window of Windows, and ASCII.
- Nothing moves without a reason. No animation, no blinking.

## What came out differently

- **Red still means load, so the network is grey.** Nobody can say how much a network can carry, and its graph is scaled to its own maximum. Memory is grey too until it gets tight, because memory is meant to be used.
- **"unexplained" is called "short-lived"** and stands above the table instead of below. It is often the most important line.
- **`·` in a graph means not recorded.** The mockups used `×`.
- **`+` after a CPU figure** means that most of it is the work of children that have already ended.
- Arrow keys move by one column of the graph, whatever the zoom. `,` and `.` move by one snapshot. `g` switches between programs, processes and control groups, `o` opens the overview.
- **Two timelines instead of one.** At the top the whole day as ribbons of heat, below it the hour around the moment, large. A bracket in the ribbons shows where that hour is. The far one shows between 1 and 30 days, at least seven times as much up to a zoom of three days. At seven days it shows about four times as much, at 30 days both are the same.
- **Graphs are solid areas, not Braille.** They show one value per column instead of two, always the highest, and are much calmer to look at.
- **The table lists programs.** Eleven compilers are one row, `rustc ×11`. Their memory is added up, so memory they share counts more than once. A bar is full when the whole machine is busy, in the list of single processes at one core.
- **From 140 columns and 22 rows on, details stand next to the table:** the processes of the selected program, and the other spikes it was behind.
- **"What changed" is one line,** two in tall windows. It keeps its place when there is nothing to say.
- Numbers are red only in `glow`, from half a core on. The darker reds are for shapes, as the table of colours demands.
- **The time cursor is bone, not red,** in the graphs too.
- **The old console window of Windows gets plainer blocks.** It takes every character from one font, and Consolas, Lucida Console and Courier New have neither eighths of a block nor heavy lines. Graphs move in half cells there. Windows Terminal shows the same as Linux.
- Not there yet: the process tree, going to a typed time inside the view, comparing two ranges.

## Terminal view

### A. Core

The timeline is the main thing, like a drill core. Below it: what changed, then the processes at the cursor.

```
marrow  studio                                                        14:32:10  replay   -3h 04m
─ timeline  9h ────────────────────────────────────────────────────────────────── 10 s samples ─
 cpu                       ⡀                            ⣶⣷⣷⣿⣶⣾                             94%
      ⣀⣀⣀⣀⣀⣀⣀⣠⣀⣀⣀⣀⣀⣀⣠⣀⣤⣄⣀⣀⣿⣧⣠⣤⣤⣀⣀⣀⣀⣠⣤⣤⣀⣀⣀⣀⣤⣠⣤⣄⣀⣀  ⣀⣀⣠⣀⣀⣀⣿⣿⣿⣿⣿⣿⣤⣀⣤⣤⣤⣤⣤⣤⣤⣀⣄⣤⣄⣠⣤⣤⣀⣀⣀⣠⣤⣄⣀⣀    peak
 mem                                                    ⣀⣀⣀⣀⣤⣤⣤⣤⣤                          74%
      ⣶⣶⣶⣶⣶⣶⣶⣶⣿⣾⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣿⣿⣿⣿⣿⣿⣿⣿⣿⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶    peak
 io                                                      ⣦⣴⣤⣤⣶⣴⣦                           81%
      ⡀⣀⣀⣀⡀  ⣶⣶⡀ ⡀ ⣀⣀⣀⣀⣀⣀ ⣀⣀ ⢀⣀⡀  ⣀⣀  ⣀ ⣀⡀⣀ ⣀⣀⣀⣀⣀⣀⣀    ⢀⣀⣿⣿⣿⣿⣿⣿⣿ ⣀⣀⣀⣀  ⡀⣀ ⣀⡀⣀ ⢀⣀⣀⣀⢀⣀⣀⣀    peak
                                                          ▲
 08:36                                                 14:32:10
─ what changed ──────────────────────────────────────── 14:14 to 14:50 against the hour before ─
 ▌ rustc ×6        +512% cpu   +3.1 GiB   in user.slice/build      first seen 14:14:20
 ▌ io pressure     41% some    was 1%     nvme0n1  612 MB/s write
 ▌ firefox         -1.2 GiB resident memory
─ processes at 14:32:10 ───────────────────────────────────────── cpu ▾   312 tasks   tree off ─
     pid  name                    cpu%      mem   read/s  write/s               cgroup
   48213  rustc                   99.1     612M        0      44M               build
   48215  rustc                   98.7     580M        0      39M               build
   48219  rustc                   97.9     541M        0      41M               build
 ▸ 48222  ld.lld                  88.0     1.4G      12M     210M               build
    2211  firefox                  6.2     2.1G        ·        ·               app-firefox
    1840  gnome-shell              3.1     340M        ·        ·               session
  unexplained               21.4        likely short-lived programs
────────────────────────────────────────────────────────────────────────────────────────────────
 ←→ step   ⇧←→ minute   ] next spike   space live   / filter   t tree   enter inspect    ? help
```

In live mode the cursor stands at the right edge and "what changed" collapses until there is something to say.

**For:** the special thing about Marrow is visible at once, and live and history are the same picture. **Against:** fewer details per component than btop.

### B. Section

A classic dashboard with panels. History is a strip at the bottom.

```
 marrow   studio   up 6d 04:11                                                   live  17:36:14
╭ cpu ─────────────────────────────── 31%  61°C ╮╭ memory and disk ─────────────────────── 43% ╮
│                       ⣼⣶⣷⣴⡇                   ││                      ⣀⣀⣀⣤⣤⣤⡄                │
│ ⣀                     ⣿⣿⣿⣿⡇                   ││ ⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣿⣿⣿⣿⣿⣿⣷⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶⣶  │
│ ⣿                     ⣿⣿⣿⣿⡇                   ││  used 13.4 of 31.2 GiB     swap 0.2 GiB     │
│ ⣿⣷⣾⣶⣄⣤⣤⣶⣾⣦⣄⣴⣶⣿⣷⣄⡀⣀⣄⣰⣦⣤⣿⣿⣿⣿⣿⣦⣶⣷⣿⣿⣿⣶⣾⣷⣶⣿⣦⣤⣴⣾⣶⣠  ││                      ⢠⣤⣤⣴⣴⡆                 │
│                                               ││ ⣀⡀⢀⣀  ⣀⢀⢀ ⣀⣀⢀⣀⣀⣀⣀⡀⡀  ⣸⣿⣿⣿⣿⡇⢀⣀⣀⡀⢀⢀ ⣀⡀ ⣀⣀⢀⣀⣀  │
│  0 █░░░░  1 █░░░░  2 ████░  3 ░░░░░           ││  nvme0n1   read 1.2 MB/s   write 18 MB/s    │
│  4 ░░░░░  5 █░░░░  6 ░░░░░  7 ██░░░           ││  pressure  cpu 2%   mem 0%   io 4%          │
╰───────────────────────────────────────────────╯╰─────────────────────────────────────────────╯
╭ processes ─────────────────────────────────────────────────────────────────────── cpu ▾  312 ╮
│     pid  name                    cpu%      mem   read/s  write/s   cgroup                    │
│    2211  firefox                  6.2     2.1G        ·        ·   app-firefox               │
│    1840  gnome-shell              3.1     340M        ·        ·   session                   │
│     911  dockerd                  1.4      88M        0      12K   docker                    │
│    3310  postgres                 1.1     210M       4K      96K   db.scope                  │
╰──────────────────────────────────────────────────────────────────────────────────────────────╯
╭ last 9 h ─────────────────────────────────────────────────────────────────────── spike 14:32 ╮
│ ⣀⣀⡀   ⢀⣀⣀ ⣀⣀  ⣀⣀⣀⣀⣀⣀⣀⣠⣤⣀⣀⣀⣀⣀  ⡀⣀⣀⣀⣀⣀⣀ ⣀⣀⣀⣀⣀⡀     ⢀⣀⡀⢀⢀⣿⣿⣿⣿⣿⣿⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⣀⡀⣀⣀⣀⣀⡀        │
│                                                         ▲ rustc ×6, io pressure 41%          │
╰──────────────────────────────────────────────────────────────────────────────────────────────╯
 1 cpu  2 mem  3 disk  4 net  5 groups   ← back in time   / filter   k signal            ? help
```

**For:** familiar, dense, looks good in screenshots. **Against:** looks like the others, and history becomes a side feature.

### C. Strata

No graphs, only layers of heat and a list of events. The view for "what happened last night".

```
 marrow                                                          yesterday 22:00 to today 04:00

  cpu             ░       ░░××▒▒░░░   ░░░   ░░░░         ██████ ░░░░░░░░░░ ░░   ░░      98%
  memory    ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒××▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▓▒▓▓▓▓▓▓▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒    79%
  disk            ░░░       ××                           ▓██████                        85%
  network     ░             ××░           ▒▒▒▒▒▒▒▒▒▒             ░ ░░                   54%
  pressure                  ××                           ▒▓▓▒▓▓▒                        65%
            ┴───────────┴───────────┴───────────┴───────────┴───────────┴───────────
            22:00       23:00       00:00       01:00       02:00       03:00

  ● 01:46   load spike, 24 min
            backup.service      cpu 380%    wrote 41 GiB    memory 6.2 GiB
            postgres            io wait 38%, normally 1%
  ● 00:31   network, 45 min
            enp5s0              received 18 GiB, program unknown
  ○ 23:20   10 min not recorded, machine asleep

  ↑↓ event   enter open that moment   c compare   e export                               ? help
```

**For:** answers the question without searching. Works well over SSH and as plain text. **Against:** useless as a live view.

### Recommendation

**A as the main screen, C as the overview for long ranges.** Zoom out in A and the graphs turn into the layers of C. Press Enter on an event and you are back in A at that moment. B stays out. Its detailed panels can come back as single full-screen pages for CPU, memory, disk and network.

### Small terminals

The mockup is the plan. As built, the height decides: below 30 rows only the processor has a far timeline, below 22 there is none, below 14 only the table is left. Below 78 columns reading and writing share a column, below 60 it is left out.

```
marrow                         14:32:10  -3h 04m
cpu           ⡀             ⣶⣶⡇             94%
    ⣀⣀⣀⣠⣀⣀⣀⣠⣤⣸⣇⣤⣀⣀⣤⣄⣀⣤⣤⣀ ⣀⣀⣀⣿⣿⣧⣀⣤⣤⣤⣠⣄⣤⣄⣀⣤⣀
mem ⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤⣴⣶⣶⣤⣤⣤⣤⣤⣤⣤⣤⣤⣤  74%
io     ⢠⡄ ⢀⡀        ⢀ ⢀⢀⡀   ⢰⣶⣶⡆⢀⡀       ⢀  81%
                             ▲
────────────────────────────────────────────────
name                 cpu%      mem
rustc                99.1     612M
rustc                98.7     580M
rustc                97.9     541M
ld.lld               88.0     1.4G
firefox               6.2     2.1G
────────────────────────────────────────────────
←→ time  / find  t tree  ? help
```

### ASCII only

For the Linux console, serial lines and screen readers that struggle with Braille. Chosen automatically when the locale is not UTF-8, or with `--ascii`. Windows has no such locale and never chooses it by itself.

```
marrow  studio                                 14:32:10  replay  -3h 04m
------------------------------------------------------------------------
cpu                                       ::::                   94%
                                          ####
                    #                     ####
     ::   :::  :::::#:#:  :::: ::#:    :  ####:::#::::#:::::::
                                           ^
------------------------------------------------------------------------
   pid  name                    cpu%      mem   write/s  cgroup
 48213  rustc                   99.1     612M       44M  build
 48215  rustc                   98.7     580M       39M  build
 48219  rustc                   97.9     541M       41M  build
>48222  ld.lld                  88.0     1.4G      210M  build
  2211  firefox                  6.2     2.1G         -  app-firefox
------------------------------------------------------------------------
left/right step   ] next spike   space live   / filter   ? help
```

### Keys

| Key | Does |
|---|---|
| `←` `→` | one column of the graph back or forward |
| `Shift` + `←` `→` | ten columns |
| `[` `]` | previous or next spike |
| `+` `-` | zoom |
| `Space` | stop here, or back to live |
| `↑` `↓` `j` `k` | move in the table |
| `/` | filter |
| `,` `.` | one snapshot back or forward |
| `g` | programs, processes or control groups |
| `o` | overview |
| `s` or `c` `m` `d` `n` | sort |
| `Enter` | the program over time |
| `?` `q` | help, quit |

Everything works without a mouse. With one, you can drag the cursor.

Ending processes from Marrow is left out at first. A tool that looks at the past should not offer to kill something that has long since been replaced. If it comes, then only in live mode and only after checking the identity again.

## Fetch

### 1. Full

```
       .:=*####*=:.          ada@studio
    .+#@@@@%%%%@@@@#+.
  .*@@%*oO8&8O&8Oo*%@@*.     os        Fedora Linux 43
 .%@%*o8&@8&O8@&8&Oo*%@%.    kernel    6.17.4 x86_64
 #@%*O&8O@&88@O8&@8&O*%@#    up        6 days, 4 h
 #@%*o8&@8O&@8&O@&8Oo*%@#
 |#@%*oO&8&@8O&8&Oo*%@#;|    cpu       Ryzen 7 7700  8c 16t
 ||*@@%*+oO8O8Oo+*%@@*;;|    gpu       Radeon RX 7800 XT  16 GiB
 |||!#@@@%%%%%%%@@@#;;:;|    memory    13.4 of 31.2 GiB
  #||!!|H@@@@@@@@|;;;:;#     disk      412 of 931 GiB  btrfs
   *#||!!||||||;;;;:;#*
     '*##||!!|;;:##*'        shell     fish 4.1
         '*####*'            terminal  ghostty 1.2
                             desktop   GNOME 49  wayland
```

The logo is a small redraw of the title image: a pale ring, red inside, the cut side below. Bone characters use the bone colours, the inside and the drip use the reds.

### 2. Minimal

For the start of a shell. At most four lines, no slow checks.

```
 .=*##*=.
 #@o8&8o@#   ada@studio   Fedora Linux 43   6.17.4
 |#@oo@#;|   Ryzen 7 7700   31.2 GiB   up 6d 4h
 '*#||;#*'
```

### 3. With memory

The one fetch nobody else can print. The last two lines appear only when the recorder has data.

```
       .:=*####*=:.
    .+#@@@@%%%%@@@@#+.
  .*@@%*oO8&8O&8Oo*%@@*.     ada@studio
 .%@%*o8&@8&O8@&8&Oo*%@%.    Fedora Linux 43  6.17.4  up 6d 4h
 #@%*O&8O@&88@O8&@8&O*%@#
 #@%*o8&@8O&@8&O@&8Oo*%@#    cpu     ██████░░░░░░░░░░░░░░  31%  61°C
 |#@%*oO&8&@8O&8&Oo*%@#;|    memory  ████████░░░░░░░░░░░░  13.4 / 31.2 GiB
 ||*@@%*+oO8O8Oo+*%@@*;;|    disk    ████████░░░░░░░░░░░░  412 / 931 GiB
 |||!#@@@%%%%%%%@@@#;;:;|
  #||!!|H@@@@@@@@|;;;:;#     last 24 h  ⣀ ⡀⡀⣀⣀⣄⣀ ⣀⣀⣀⡀ ⡀⣿⣿⣀⣀⣀⣀⣀⣀⡀
   *#||!!||||||;;;;:;#*                 peak 14:32  rustc ×6
     '*##||!!|;;:##*'
         '*####*'
```

**Recommendation:** 1 as the default, 2 as `--minimal`, and the last two lines of 3 added to both when history exists.

The logo is original artwork. Distribution logos are optional, drawn by us and checked for trademark rules first. The title image itself is 116 characters wide and stays in the README.

## Voice

Short and concrete, in the words of the user.

| Instead of | Write |
|---|---|
| Anomalous resource utilization detected | Load spike, 24 min |
| Insufficient privileges for I/O accounting | Disk use of other users' processes needs root |
| No data available for the selected interval | Not recorded: machine was asleep |
| Root cause: rustc | Most CPU: rustc ×6 |

Marrow reports who used what. It does not claim to know why.

## Desktop, later

Same roles, same rules, same time cursor. The far timeline with its bracket and the wheel work as in the terminal, the window only glides from one span to the next. A program that is followed takes the place of the machine in the graphs, and nothing else on the screen moves. The overview is a field of heat with one row for a program. It adds a wider range on one screen and several graphs side by side. It uses the system font for text and a monospaced one for numbers. It does not imitate a terminal. A [prototype](../desktop/README.md) follows these rules.
