# Roadmap

Planned order of work. There are no dates. A milestone is done when its test passes.

## Two ways to install it

The goal is one Marrow in two sizes, and a choice when installing. See D38 in [DECISIONS.md](DECISIONS.md).

| | **Minimal** | **Full** |
|---|---|---|
| For | servers, and everybody who wants it small | desktops |
| Contains | the recorder in the background, the terminal view and the answers as text and JSON | everything in Minimal, plus a window with the history and the settings, and a monitor in the taskbar |
| Size | one program of about 2 MB, no graphics libraries | two more programs that draw |
| State | released as 0.1.1 | a beta, [0.2.0-beta.1](https://github.com/keith-com-de/marrow/releases/tag/v0.2.0-beta.1). Used on one ordinary desktop, elsewhere only tried by programs |
| Planned for | **0.1** | **0.2** |

Both record the same way into the same files. One can go from Minimal to Full and back without losing history.

## Where we are

As of 2027-01-02. **0.1.0 is the first version**, and 0.1.1 corrects one mistake in it. [0.2.0-beta.1](https://github.com/keith-com-de/marrow/releases/tag/v0.2.0-beta.1) is a trial of the version with a window, and its work is on the branch `probe/desktop`. 0.1.0 went out with one goal missed, the data written on a desktop, and without the trial with three people, see D44 in [DECISIONS.md](DECISIONS.md).

| Part | Works | Missing |
|---|---|---|
| Recorder | system, processes, control groups, pressure, disks, networks. Size limit, damaged files, `setup` with a background job on all three systems | fewer writes on Btrfs, many days of ordinary use on a desktop |
| Answers as text | `history`, `--at`, `inspect`, `doctor` | a trial with incidents nobody planned |
| JSON | `history`, `--at`, `inspect`, `doctor` | |
| Terminal view | live and past on one screen, a far and a near timeline, details of a program in wide windows, day and month overview, one program over time, sorting, filter, mouse, narrow and ASCII layouts | process tree, trial with new users, a week of real data |
| Window | [prototype](../desktop/README.md) with graphs, spikes and process table. On the branch `probe/desktop` also the settings, icons with numbers in the taskbar, a wider display for the panel of KDE, and an installer that goes from Minimal to Full and back. Window, icons and the display for KDE run on a first ordinary computer, a Fedora desktop with KDE | trials on other computers, above all GNOME, Windows and macOS, the installer outside of continuous integration, a release that is no beta |
| macOS and Windows | recording, answers, terminal view and background job. Continuous integration compares the numbers with `psutil` and installs, changes and removes the job | long runs, somebody using it, a restart after a crash on Windows, which can take ten minutes and is not tested |
| Installer, releases | scripts of one line, [a page](INSTALL.md) for people and coding agents, and a workflow that drafts a release from a tag. Continuous integration installs from a local web server on all three systems, on Windows also as an ordinary account at a screen | trials on ordinary computers, above all Windows and macOS |
| Long memory, fetch, GPU, temperatures, container names | | not started |

The six tests of [MVP.md](MVP.md#it-works-when):

| | Test | State |
|---|---|---|
| 1 | Five scripted incidents | [passed](BENCHMARKS.md#five-incidents) twice, with the right culprit first in all ten runs. atop and below ran next to it as root |
| 2 | 24 hours of recording | [done on a server](BENCHMARKS.md#first-24-hours): CPU and the memory of the process are within the goal, the memory systemd counts is not. [On a desktop](BENCHMARKS.md#on-a-desktop) there were no gaps and the memory fits, but CPU and written data missed their goals by a factor of two and three. Both were worked on since. Half an hour next to the old version showed 0.106 % of a core instead of 0.224, and 26.5 MB written a day instead of 52.3. In ordinary use after that it took 0.095 to 0.107 %, and 27.8 MB a day, above the 20 MB. [48 hours with a clock that runs ahead](BENCHMARKS.md#two-days-in-a-few-minutes) showed no growing memory and no gaps |
| 3 | Size limit | passed on Linux, in memory after every write and in a [real storm](../probes/README.md#endurepy) of 600 processes that change their names and about 200 programs per second. The size was looked at every few milliseconds there, not after every write |
| 4 | `kill -9`, full disk, cut-off file | passed on Linux with [real processes](../probes/README.md#endurepy) and a small file system. A power failure was not tried |
| 5 | Secrets | passed on Linux with [real processes](../probes/README.md#secretspy), for the recording, the log and all answers. On macOS and Windows not tested |
| 6 | Three people look for an incident | postponed to 0.3 |

**Next, in this order:**

1. Done on 2027-01-02: 0.1.0-alpha.5 was looked at in ordinary use on a desktop, and [two days were recorded with a clock that runs ahead](BENCHMARKS.md#two-days-in-a-few-minutes).
2. Done on 2027-01-02: 0.1.0 as the minimal version, see D44 in [DECISIONS.md](DECISIONS.md).
3. Done on 2027-01-02: 0.1.1, in which a made-up recording with figures as high as the format allows can no longer end the program.
4. Done on 2027-01-02: 0.2.0-beta.1 with Blood 0.0.28 and the desktop part. It is a beta because nobody has tried it on ordinary computers with GNOME, Windows or macOS.
5. Collect what people report about both and correct it.
6. Merge the desktop part. That becomes 0.2.0.

O5 decides whether fetch comes before 0.3.

## What changed from the first idea

The first draft started with hardware detection and fetch, then built collection, the live view, recording and replay one after another. History would have worked in the fifth release.

We turned that around, for three reasons:

1. **The risk is in the history.** Fetch and live views exist many times and we know they can be built. Whether a small recorder without root really names the culprit is unknown.
2. **Recording shapes the data model.** Collectors written for a live view tend to throw away what history needs: raw counters, identity, gaps.
3. **A vertical slice is cheap.** Text output is enough to test the idea.

Containers move forward as well. Their figures come from control groups, which are the best source of disk activity without root. GPU support stays late, because it depends on vendor libraries and special hardware.

## Milestones

| Version | Contents | Done when |
|---|---|---|
| **0.1 Minimal** | record, terminal view, history, `--at`, inspect, doctor, size limit, `setup`, installer | all tests in [MVP.md](MVP.md) pass. Released with the exceptions in D44 |
| **0.2 Full** | a window with the history and the settings, a monitor in the taskbar, and the choice between Minimal and Full in the installer | on an ordinary Linux, macOS and Windows computer somebody installs either one, switches the taskbar on and off and goes from one to the other without help. The taskbar monitor stays below 20 MB and 0.2 % of a core on Linux |
| **0.3 Time machine and long memory** | what the terminal view still lacks: process tree. A week can be scrubbed without visible delay, and three new users find an incident without help. Minute and quarter-hour data, stored incidents that keep culprits, compare two ranges, CSV export, `forget` | a spike from three weeks ago still names its cause, inside the same size limit |
| **0.4 Fetch** | `marrow fetch`, logos, minimal and JSON output, 24-hour line | starts fast enough for a shell login, see [BENCHMARKS.md](BENCHMARKS.md) |
| **0.5 Hardware and containers** | container names, temperatures, AMD, Intel and NVIDIA GPUs, arm64 | missing hardware or rights never break the rest |
| **0.6 Full sight** | optional privileged helper for complete disk figures and short-lived programs | unexplained load in the shell loop test drops clearly |
| **0.7 to 0.9** | themes, layout options, packages, documentation, long runs, fixes | 30 days of recording without intervention |
| **1.0** | stable file format and command line | see below |

macOS and Windows have no milestone of their own. The first release with ready-made programs is meant to be for all three systems, see D20 in [DECISIONS.md](DECISIONS.md).

**Fetch can move.** It is small and depends only on parts of `collect`. If we want something shareable earlier, it can follow 0.1 directly. It should not come before it.

**The first public announcement is 0.2.** 0.1 is public in the repository, but it is an experiment.

## What 1.0 means

- Files written by 1.0 stay readable by every 1.x.
- The JSON output and the command line do not break.
- Blood has a stability promise, or we have carried at least three compiler upgrades without trouble and decide knowingly.

The desktop programs are not part of that promise. Blood's window framework is young, and Blood calls it experimental on Windows.

## First steps

Each step is one reviewable change. All of them are done. The terminal view was built early, see D16 in [DECISIONS.md](DECISIONS.md).

1. Project skeleton, pinned toolchain, continuous integration with tests, check and lint.
2. `collect` for system and processes, tested with stored `/proc` files.
3. Control groups and pressure.
4. `store`: blocks, segments, damaged files, golden files.
5. `record` with the size limit, then the first 24-hour run.
6. `--at` and `history`.
7. `inspect`, `doctor` and the service.
8. The incident tests, also against atop and below. Publish the results.

After step 5 we stop and look at the numbers. If the size or the load is off, we fix that before going on.
