# Research

Read from source and documentation on 2026-12-30. We built none of these tools, so nothing here compares their speed. Paths are relative to the commit listed for each project. "Not found" means we did not find it in the code we read, which is not proof that it is missing.

| Project | Commit | Language | License |
|---|---|---|---|
| atop | `2d4efb8` | C | GPL-2.0-or-later |
| below | `4c6c9d0` | Rust, eBPF in C | Apache-2.0 |
| netdata | `84a2f3e` | C, Go | GPL-3.0-or-later, dashboard under NCUL1 |
| btop | `58d661e` | C++ | Apache-2.0 |
| bottom | `10e36ec` | Rust | MIT |
| htop | `88236e0` | C | GPL-2.0-or-later |
| procs | `3103937` | Rust | MIT |
| fastfetch | `a8b9d1d` | C | MIT |
| neofetch | `ccd5d9f` | Bash, archived | MIT |

## Short version

- **Replay in a terminal is not new.** atop and below both do it. So does Performance Co-Pilot.
- **Downsampling that keeps peaks is not new.** netdata stores minimum and maximum in every tier.
- **Comparing two time ranges is not new.** Performance Co-Pilot has `pmdiff`, netdata has Metric Correlations.
- **What we did not find in one tool:** a spike that still names its processes after the detailed data has expired, on a desktop, without root, with arguments left out by default and a hard size limit.

That combination is the opening for Marrow. It is a narrow one, and it has to be proven.

## Tools with history

### atop

- Records raw samples and replays them with `atop -r`. `t` and `T` step through time, `b` jumps to a time (`man/atop.1:1051-1067`).
- The packaged service samples every 600 seconds and keeps 28 days (`atop.default`).
- Kernel process accounting catches processes that start and exit between two samples (`man/atop.1:372-385`). This is its biggest strength.
- Stores the first 255 bytes of each command line (`photoproc.h:30`).
- Old data is deleted by age. We found no size limit and no downsampling. Issue [#377](https://github.com/Atoptool/atop/issues/377) asks for tiered compaction.

### below

- The closest relative. Default interval 5 seconds, replay with `below replay -t "3m ago"`, export to JSON and CSV (`below/src/record.rs:142`, `docs/below_dump.md`).
- An eBPF program collects exiting processes. This needs privileges.
- Frames are CBOR, optionally Zstd-compressed, in one data and one index file per 24 hours, both with checksums (`below/store/src/lib.rs:57-88`).
- Has a size limit, but it is only checked when a new daily file starts, so the current file can exceed it (`below/src/record.rs:152-160`).
- Reads up to 4096 bytes of each command line into the recorded data (`below/procfs/src/lib.rs:811-826`).
- cgroup v2 only. We found no downsampling and no comparison of two ranges.

### netdata

- Three tiers: one second, one minute, one hour. Higher tiers keep sum, count, minimum, maximum and anomaly rate (`src/database/engine/README.md:27-36`).
- Limits are 1 GiB per tier by default, about 4 GiB in total, described as a soft target (`docs/netdata-agent/sizing-netdata-agents/disk-requirements-and-retention.md:48-64`).
- History is kept per application group, user and container. The process table is live only (`docs/functions/processes.md`).
- The dashboard runs in a browser. History is also available through an HTTP interface. Built to grow into many hosts.

### sysstat and Performance Co-Pilot

Read from their manual pages only. `sar` keeps daily system-wide files. [Performance Co-Pilot](https://man7.org/linux/man-pages/man1/pcp-atop.1.html) can do nearly everything on our list through separate programs: archives, `pcp atop` replay, `pmlogreduce` for coarser archives, [`pmdiff`](https://man7.org/linux/man-pages/man1/pmdiff.1.html) for two windows. The obstacle is setup and learning effort.

### Feature matrix

| | atop | below | netdata | PCP | Marrow (planned) |
|---|---|---|---|---|---|
| Replay in the terminal | yes | yes | not found | yes | yes |
| History per process | yes | yes | per group | if configured | yes |
| Processes between samples | accounting | eBPF | partly | depends | as unexplained load, more later |
| Automatic downsampling | not found | not found | yes | separate tool | yes |
| Keeps culprits when coarse | not found | not found | per group | not found | yes |
| Compare two ranges | not found | not found | yes | yes | yes |
| Hard size limit | not found | soft | soft | not by itself | yes |
| Arguments left out by default | no, 255 bytes | no, 4096 bytes | live view restricted | depends | yes |
| Useful without root | partly | not established | partly | partly | yes |

## Live monitors

- **btop, bottom, htop** keep graph data in memory only. btop trims it to twice the panel width (`btop/src/linux/btop_collect.cpp:1185`).
- They disagree on basic numbers. btop and fastfetch report memory as total minus available. htop subtracts free memory, cache, buffers and reclaimable slab. Marrow has to define each number and show the definition.
- Several identify a process by its number alone. Linux reuses numbers, so a new process can inherit the past of an old one. Marrow uses boot, number and start time.
- None shows network traffic per process, because `/proc` does not have it. Neither will Marrow until there is a reliable source.
- **procs** maps containers through the Docker socket, which usually equals root access.

[`bpm`](https://github.com/anomalyco/blood/tree/v0.0.27/apps/bpm) is a live process monitor in the Blood repository itself. Marrow is therefore not the first system monitor in Blood. `bpm` is useful proof that the terminal stack works, and it is MIT licensed.

## Fetch tools

- neofetch is archived. fastfetch is its de facto successor: broad, fast and actively maintained.
- fastfetch runs only the requested checks, prefers reading files over starting programs, and caches package counts (`src/detection/packages/packages.c:23-40`). Some checks still start programs, such as desktop versions (`src/detection/de/de_linux.c`).
- Marrow will not beat it on coverage and should not try. It has no recorder of its own, so what we can add is the past: "peak in the last 24 hours, caused by X".
- Distribution logos are trademarks of their projects. The MIT license of a fetch tool does not settle that. We draw our own artwork and record where every logo comes from.

## Claims we must not make

- First monitor with history, first time travel in a terminal, first process replay.
- First to keep spikes after downsampling, first to compare time ranges.
- First system monitor in Blood.
- Lightest, fastest or most accurate, without a published measurement.

## Risks to the idea

- below could add downsampling and private defaults. It would then cover most of this list.
- Users may accept "I missed it" and never go back in time.
- Without root, Marrow sees fewer short-lived processes than atop and below. If the cause of a slowdown is usually a swarm of tiny processes, our answer is weaker.

The last point is the most serious one and is tested first, see [MVP.md](MVP.md).
