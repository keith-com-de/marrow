# Benchmarks

There are no Marrow results that meet the rules below yet. Each long run below is a single one on one machine, see [ROADMAP.md](ROADMAP.md#where-we-are). Single figures for the terminal view are in [probes](../probes/README.md#keys).

The early measurements in [BLOOD.md](BLOOD.md#measurements) and [STORAGE.md](STORAGE.md#measurements) come from throwaway programs. They are single runs and do not meet the rules below. Their commands and raw output are in [probes](../probes/README.md).

## Rules

- Every published number has a command, a commit, compiler versions, hardware, kernel and the date.
- Raw results go into the repository, including the ones that make us look bad.
- We compare the same work: same interval, same terminal size, same process count, same rights. Where tools differ, the difference is listed next to the number.
- Other tools run with their defaults and once with matched settings.
- Medians and 95th percentiles, at least ten runs, order shuffled. No single best runs.
- Goals are marked as goals.

## What we measure

| | Measure | How | Goal | Compared with |
|---|---|---|---|---|
| 1 | Recorder CPU | CPU time over 1 h, idle and with load | < 0.1 % of one core at 10 s | atop, below |
| 2 | Recorder memory | peak resident and proportional memory of the process after 24 h, and the peak systemd reports | < 10 MB resident, see [D29](DECISIONS.md) | atop, below |
| 3 | Wakeups | timer wakeups per minute from kernel tracing, context switches as a side value | one timer wakeup per sample | atop, below |
| 4 | Disk per day | directory size after 24 h | measured first, goal after 0.1 | atop, below |
| 5 | Written per day | `write_bytes` of the process | < 20 MB on a quiet desktop | atop, below |
| 6 | Query time | last hour, day, week and one program, cold and warm cache | < 100 ms warm for a day | atop, below |
| 7 | Live view idle | CPU and output bytes with a 1.5 s refresh | not above htop | htop, btop, bottom |
| 8 | Drawing | time and bytes per frame while scrubbing, 80×24 to 300×80 | < 16 ms per frame | none |
| 9 | Many processes | 1,000, 10,000 and 50,000 processes | grows linearly, no lost samples at 10 s | htop, btop, below |
| 10 | Start | time to exit for `--version`, `fetch` and `--at` | fetch < 10 ms | fastfetch |
| 11 | Binary | stripped size and shared libraries | < 3 MB | all |
| 12 | Long run | 30 days: memory, open files, gaps | no growth after the first day | none |

Row 11 is realistic: `bpm`, a comparable Blood terminal program, is 1.6 MB.

## First 24 hours

2026-12-30 05:10 to 2026-12-31 05:10 UTC, one Linux server in ordinary use, 6 cores, about 230 processes, one sample every 10 s, commit `dba4bc8`, which is older than the first test version. One run on one machine, without atop and below.

| | Measured | Goal |
|---|---:|---:|
| CPU | 37.0 s, 0.043 % of a core | < 0.1 % |
| Peak resident memory of the process (`VmHWM`) | 3.8 MB | < 10 MB |
| Proportional memory at the end | 2.3 MB | |
| Peak memory of the service (`MemoryPeak` of systemd) | **11.2 MB** | was < 10 MB, **missed** |
| Written (`write_bytes`) | 14.1 MB | < 20 MB, for a quiet desktop |
| History | 8.5 MB | |
| Samples | 8,639, no gaps, no restart | |

The goal did not say which memory it meant. **Counted the way systemd does, it was missed.** Of those 11.2 MB, about 9.5 MB are files that Linux keeps in memory, nearly all of them the history just written. The kernel can take them back, but the number grows with the history. Since then the goal is about the process itself, see [D29](DECISIONS.md).

### On a desktop

2026-12-31 06:53 to 2027-01-01 08:12 UTC, one Fedora desktop in ordinary use, 12 threads, Btrfs, SELinux enforcing, about 445 processes and 105 control groups, one sample every 10 s, version 0.1.0-alpha.3. One run on one machine.

| | Measured in 25.3 h | Goal |
|---|---:|---:|
| CPU | 183.3 s, **0.20 % of a core** | < 0.1 %, **missed** |
| Peak resident memory of the process (`VmHWM`) | 5.0 MB | < 10 MB |
| Peak memory of the service (`MemoryPeak` of systemd) | 16.8 MB | |
| Written (`write_bytes`) | 60.5 MB, **57 MB a day** | < 20 MB, for a quiet desktop, **missed** |
| History | 15.3 MB a day | |
| Samples | 9,116, no gaps, no restart | |

A sample took 20 ms there instead of 4.3 on the server. There are twice as many processes and groups, and reading each file costs about twice as much. Since then the recorder keeps those files open, which took a sample on the server from 4.3 to 2.5 ms (two minutes, both versions at the same time), and syncs every ten minutes, see [D37](DECISIONS.md). 

Both versions side by side on the same desktop for 30 minutes, 2027-01-01, ordinary use, [compare.sh](../probes/compare.sh):

| | CPU of one core | `write_bytes` a day |
|---|---:|---:|
| 0.1.0-alpha.3 | 0.221 % | 55.1 MB |
| commit with open files and fewer syncs (`probe/recorder-cost`) | **0.124 %, still missed** | 28.1 MB |

After that the recorder also stopped reading what cannot have changed. On the server at 10 seconds that gave about 45 % less CPU than 0.1.0-alpha.3 instead of 42 %. The same comparison on the desktop again, 30 minutes, 2027-01-01, ordinary use:

| | CPU of one core | `write_bytes` a day |
|---|---:|---:|
| 0.1.0-alpha.3 | 0.224 % | 52.3 MB |
| commit `6b48f1f` | **0.106 %, just missed** | 26.5 MB, **above the 20 MB** meant for a quiet desktop |

Its peak resident memory (`VmHWM`) was 4.7 MB. The figures per day are projected from half an hour.

0.1.0-alpha.5 in ordinary use on the same desktop, read once after 2 hours 20 minutes, 2027-01-02, 514 processes and 113 control groups, the numbers of the system for the whole time:

| | Measured | Goal |
|---|---:|---:|
| CPU | 8 s, counted in whole seconds, so **0.095 to 0.107 % of a core** | < 0.1 %, met or just missed |
| Peak resident memory | 4.9 MB | < 10 MB |
| `write_bytes`, projected to a day | **27.8 MB** | < 20 MB, for a quiet desktop, **missed** |
| Gaps | none, also none since 2026-12-31 with the version before | |

Nobody waited for a full day with this version. Whether memory keeps growing was tried with a clock that runs ahead instead, see below.

The process's own data grew from 0.93 to 1.03 MB after the first hour. That fits the list of names it has seen, which starts again after 4,096. It had seen at least 640. A longer run has to confirm that this stops.

### Two days in a few minutes

2027-01-02, the server with 6 cores and ext4, the recorder of 0.1.0-alpha.5 with a clock that runs ahead, [hurry](../probes/README.md#hurry). 48 hours each, 17,280 samples. One run each.

| | Quiet | With processes and groups that come and go |
|---|---:|---:|
| Processes, control groups at the start | 293, not counted | 581, 212 |
| Resident memory after 1, 24 and 48 hours | 3.5, 3.6, 3.6 MB | 3.9, 4.5, 4.5 MB |
| Last growth | before hour 20 | before hour 20 |
| Open files, the most seen | 644 | 906, the limit works |
| `write_bytes` a day | 9.4 MB | 11.9 MB |
| History a day | 8.7 MB | 11.2 MB |
| Gaps | none | none |

Memory stops growing. This says nothing new about the processor or the writes of the desktop above, which has Btrfs: those need real time and were measured in the half hours.

## Five incidents

2026-12-31, the [five scripts](../probes/README.md#incidents) one after the other on the same server, twice. Every script measured that its load was strong enough, so all ten runs count. Marrow is 0.1.0-alpha.3 with one sample every 10 s and without root, both times. The first time atop 2.12.1 ran next to it without root. The second time atop and below 0.11.0 ran as root, atop every 10 s and with its default of 10 minutes, below every 10 s and with its default of 5 s. Raw results of Marrow: [first](../probes/results/2026-12-31-incidents), [second](../probes/results/2026-12-31-incidents-root).

**Marrow found ten of ten and named the right culprit first every time.** The goal was four of five.

atop and below do not look for spikes by themselves. So for them we looked up the known time and chose the fitting view, which is more help than a person would have. As root, second round:

| Load | Marrow `history` | atop every 10 s | below every 5 s |
|---|---|---|---|
| one busy loop per core | `spinner` | `spinner` first in the default view | `spinner` first by CPU |
| shell loops starting `true` | `sh` | `sh` right behind two processes of below | the same by process. First by control group, with 520 to 550 % |
| parallel compile | `make`, then `cc1` | `cc1` first in the default view | `cc1` first by CPU |
| more memory than allowed | `hungry` | second when sorted by memory | second by memory. The control group shows 89 % of its time waiting for memory |
| synced writes in a container | the container | first when sorted by disk: the shells that start `dd` | first by disk: the shells, then `dd`, with their rates |

**With root, a known time and the right view, atop and below show the cause of all five as well.** For the container they say more than Marrow, which names only the container. below lists every `dd` with its rate, because it also catches programs that end between two samples.

- Without root, atop could not say who writes. below was not tried without root.
- Marrow adds up processes of the same name, the lists of the others above do not. atop can do that after a key press, below by control group.
- With atop's default of 10 minutes, two minutes of load are thinned out. The busy loops and the compile are still first. The shell loops are not among the first four, and the memory incident does not show in the default view. The container cannot be judged, because the recording ended before that interval did.

What Marrow does differently is that it finds the moment by itself, without root and at a lower cost:

| Second round, 73 minutes | CPU of one core | Peak memory of the service, as systemd counts | History |
|---|---:|---:|---:|
| Marrow, 10 s | 0.05 % | 1.9 MB | 0.5 MB |
| atop, 10 s, root | 0.65 % | 186 MB | 26 MB |
| atop, 10 min, root (default) | 0.03 % | 171 MB | 2.2 MB |
| below, 10 s, root | 0.9 % | 280 MB | 35 MB |
| below, 5 s, root (default) | 1.5 % | 157 MB | 55 MB |

Without root, in the first round, atop needed 0.5 % of a core, 28 MB and 15.6 MB of history. Both record much more about each process, among it the command line. That is why their recordings are not published.

**A mixed load showed a mistake the same day.** The five loads each strain one thing. When the processor was busy for minutes and a disk was slow for a moment, versions up to 0.1.0-alpha.4 called that a disk spike and named the programs that used the disk, or nobody. On this server that happened in two of four recorded spikes, one of them a real build of 270 seconds at up to 88.5 % CPU, which was blamed on two containers instead of `rustc`. The later rule in [MVP.md](MVP.md#how-a-spike-is-found) names `rustc`. It was tried on the recordings of all ten runs above and on this server's own, with the same answers for the ten.

This is weaker than it looks. We wrote the loads ourselves, each lasted two minutes, on one machine that was quiet before. Real slowdowns are messier. In the second round five recorders ran at the same time and saw each other.

## Workloads

- **Quiet:** a logged-in desktop doing nothing.
- **Compile:** a large parallel build.
- **Storm:** 200 short programs per second for ten minutes.
- **Crowd:** many sleeping processes, for the scan cost.
- **Replay:** a recorded `/proc` tree played back to the collector. This is the only fully repeatable one, and it is used to catch regressions.

Playback files are recorded from machines without private data and checked before publishing.

## In continuous integration

Shared runners are too noisy for time limits. There we check only what is stable: allocations per sample, bytes per recorded sample, binary size and output bytes per frame. Times are measured on one fixed machine before each release.

## Judging Blood

For each milestone we write down what the language made easy, what it made hard, compiler bugs we hit, build times and the cost of upgrades. A slower or larger result than C or Rust is a result.
