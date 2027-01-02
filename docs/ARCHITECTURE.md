# Architecture

This describes the whole design. The [table of modules](#modules) says what exists. State as of 2026-12-30.

## Overview

```
        /proc  /sys  cgroups
                │
             collect ──────────────┐
                │ snapshots        │ snapshots
             record                │
                │ blocks           │
              store                │
                │ snapshots        │
                └──── timeline ────┘
                          │ frames
             ┌────────────┼────────────┐
           view          cli        desktop (later, own binary)
```

Two ideas carry the design:

1. **A snapshot is a snapshot.** A live reading and a raw one from yesterday have the same type, and every view works for both. When only coarse data is left, the view shows a bucket and says so.
2. **Files are the only connection.** The recorder writes, everything else reads. No socket, no protocol, no shared memory. If the recorder is not running, the live view still works, because it collects for itself.

The price of the second idea is that the last minute of recorded history may not be on disk yet. The live view fills it from its own samples while it is open. Otherwise it is shown as pending.

## Modules

| Module | Does | Does not | State |
|---|---|---|---|
| `collect` | turns what the system tells into snapshots of raw counters, one file per system | compute rates, keep history | Linux: system, processes, groups, pressure, disks, networks. macOS: no groups or pressure. Windows: no groups or pressure |
| `model` | snapshot, identity, units, rates, process tree, culprit ranking | read files, draw | exists, without the process tree |
| `store` | segments, blocks, limits, recovery | know where data came from | raw series only |
| `record` | sampling loop, coarse buckets, incidents, service behaviour | talk to user interfaces | sampling loop only |
| `timeline` | time cursor, range queries, live and stored data as one series | know about cells or pixels | exists |
| `view` | terminal interface: state and keys, drawing, and a loop that is the only part reading files. The only user of Blood's `terminal` package | compute rates | exists |
| `setup` | settings file, the dialog, what has to change | change anything without a yes | exists |
| `service` | the job that starts the recorder | know about settings | systemd, launchd, Windows Task Scheduler |
| `fetch` | selected facts, logos, layout | start the terminal interface | planned |
| `main`, `show`, `inspect`, `export`, `doctor` | arguments, text and JSON output | contain logic of their own | exist |
| `text`, `when` | numbers, names and times as people write them | know where a value came from | exist |

There was a plan for a module `os` around system calls and the C interface. It does not exist: Linux needs only files, and the calls for macOS and Windows are in the file of `collect` that uses them.

These are modules in one Blood package, not ten packages. They get split only when a second program needs them. `model` has no access to the file system or the clock, so all calculations can be tested with plain data.

There is no event bus, plugin system or query language. An "event system" was considered and dropped. Load spikes are found by one function in `timeline` that runs over a series of points when reading. From 0.3 on the recorder uses the same one.

## Data model

```
Snapshot
  wall time, time since boot, boot id
  system    CPU per core, memory, swap, pressure, disks, networks, sensors
  processes identity, parent, name, user, group, CPU, memory, disk, threads
  groups    path, CPU, memory, disk, pressure
  coverage  what could not be read, and why
```

CPU per core and sensors are planned, the recorder stores the sum of all cores today.

- **Counters stay raw.** Rates are computed when reading, by one function for live and history. A first sample, a counter running backwards or a new boot gives a gap.
- **Identity** is boot id, process number and start time. Process numbers alone are reused by Linux.
- **Values** are known, not permitted, not supported or missed. Unknown is never shown as zero.
- **Unexplained load** is busy CPU time minus steal, interrupts and the sum of all processes over the same interval. Short-lived programs are one reason, uneven sampling is another. It gets its own row, is never negative and is never blamed on a program.

## Where the numbers come from

Temperatures, file system space, container names and GPUs are planned, everything else is read today.

| Data | Source | Without root |
|---|---|---|
| CPU | `/proc/stat` | yes |
| Memory, swap | `/proc/meminfo` | yes |
| Pressure | `/proc/pressure/*` | yes |
| Disks | `/proc/diskstats` | yes |
| Networks | `/proc/net/dev` | yes |
| Temperatures | `/sys/class/hwmon` | usually |
| Process CPU, memory, threads, parent | `/proc/PID/stat` | yes, unless `/proc` is mounted with `hidepid` |
| Process disk use | `/proc/PID/io` | **mostly own processes only** |
| Service and container CPU, memory, disk | cgroup v2 | usually, if the controllers are enabled |
| Container names | Docker or Podman | needs access to their socket, see O7 |
| File system space | `statvfs` | yes |
| AMD and Intel GPU | `/sys/class/drm`, `/proc/PID/fdinfo` | partly |
| NVIDIA GPU | NVML, loaded if present | usually |

On our test machine an ordinary user could read `/proc/PID/io` for 32 of 238 processes. The disk counters of every Docker container were readable through cgroups. **So cgroups can usually answer "which container causes constant disk traffic" without root and without the Docker socket.** Only the friendly name needs more. This is why groups are part of the first version and not a late extension.

It is the best source we have, not a perfect one. Delayed writes on file systems without cgroup support are charged to the root group, and files shared between groups can be charged to the wrong one. The difference to the disk total is shown as unknown. The table describes a typical system. `marrow doctor` tests what is really readable on yours.

Definitions, fixed once for all views:

- **CPU busy** is everything except idle and I/O wait. Guest time is already part of user time and is not added again. A process at 100 % uses one core.
- **Memory used** is total minus available, as reported by the kernel.
- **Process memory** is resident memory. Shared pages count for every process, so the sum can exceed the total. The exact value is expensive and not read today.
- **Network traffic per process** is not available and is not estimated.

## Recorder

`marrow record` runs in the foreground. `marrow setup` can install a job that starts it: a systemd user service, a launchd agent or a task of the Windows Task Scheduler. None of them needs administrator rights. There is no self-made daemon mode.

The settings are in `~/.config/marrow/settings`: `dir`, `limit` and `interval`, one per line. The command line wins over the file. The recorder reads it once, when it starts.

Every 10 seconds it wakes, reads, encodes and sleeps. Once a minute it writes one block, and every ten blocks it syncs. From 0.3 on it also appends finished coarse buckets and incidents, see [STORAGE.md](STORAGE.md#keeping-the-culprit). It waits for its timer and signals in one place and has no worker threads. If a sample takes too long, the missed ones are skipped and show up as a gap.

On Linux it keeps the files of processes and control groups open between samples, at most 900 and fewer if the limit for open files is low. Opening a file of the kernel costs more than reading it. An open file belongs to one process, so a reused process number cannot be mixed up. What was not kept open is opened every time, with the same result.

It also leaves out what cannot have changed:

- A control group that used no CPU time since the last sample had no process that ran. Its processes and its memory keep their values. Its disk use is still read, because the kernel can write for it later.
- A thread of the kernel that ran for less than a hundredth of a second keeps its values. `schedstat` tells that for half the price of `stat`.

Once a minute everything is read. So the memory of an idle program that was swapped out, its parent if that one ended, and the changing names of idle `kworker` threads can be up to a minute old. The user of a process is read when it is new, a minute later and then every ten minutes.

A user service sees everything in the table above marked "yes". A system service with more rights is a later option for complete disk figures and short-lived processes. Process accounting, the kernel's process events and eBPF all need privileges. Which of them is worth it depends on feasibility check 2.

A user service stops at logout unless lingering is enabled. `marrow doctor` reports this and other blind spots.

## Terminal view

It draws straight onto the cells of Blood's `terminal` package. There are three parts:

- **State** (`ui.blood`): what is on the screen and what each key does to it. No files, no clock, so tests press keys.
- **Drawing** (`paint.blood`, `graph.blood`, `look.blood`): the same state always gives the same picture. Tests paint every page at eleven sizes.
- **Loop** (`run.blood`): waits for keys or the next live snapshot, every two seconds. What the screen needs is read before a picture, explanations after it, one at a time, so that keys get their turn in between.

There is no worker task. With a week of invented history, one step takes about 3 ms close up and 15 ms zoomed out ([numbers](../probes/README.md#keys)), so it was not worth the complexity. This has to be looked at again for months of history.

The recorder writes once a minute, so the view keeps its own last two minutes in memory.

## Fetch

`marrow fetch` calls single functions of `collect` and never takes a full snapshot. It does not start the terminal interface, open the network or run other programs. If the recorder has data, it can add one line about the last 24 hours.

## Preparing for a desktop version

- `model`, `store` and `timeline` must not use anything from `view`. The window prototype is built from these modules without `view`, so its build in continuous integration fails if they do.
- Time and zoom live in `timeline` as whole numbers. Cells and pixels are the business of each view.
- Range queries return a type of their own, not snapshots. They take a number of points and keep minimum, maximum and gaps, so a graph can be 80 or 3,000 points wide.
- Colours have role names such as "load" or "muted", not terminal codes.
- The desktop version is a separate binary. The command line tool never links graphics libraries.

Nothing more is needed now. Blood's terminal and window packages share no widgets, so a common view layer would be guesswork.

## Other systems

Marrow is meant for Linux, macOS and Windows (D20). Only `collect` and `service` know the system. `collect` has one file per system, and all of them fill the same snapshot. What a system does not tell stays unknown. Pressure and control groups exist only on Linux, so the others show less and find spikes by CPU use only, until we know better sources.

- **macOS** tells CPU time, memory and disk use only for processes of the same user. The rest are names. Helpers are grouped by the application they belong to. Whole disks are counted through IOKit, in bytes only: how busy a disk is stays unknown. Mounted images are left out, because they are files on a disk that is counted already.
- **Windows** counts all input and output of a process, also from memory, pipes and devices. Whole disks and cards are counted by themselves.

`marrow doctor` says this on each system.

The Linux reader needs nothing but files, so its tests run on every system.

## Security

- Process names are chosen by programs and may contain terminal control characters. They are cleaned before display and escaped in exports.
- No network capability in the main package. See O7 for the one feature that would need it.
- Files belong to the user and are not readable by others.
- Damaged or malicious segment files must lead to an error, never a crash. The reader is fuzz-tested.
