# Benchmarks

There are no Marrow results that meet the rules below yet. The first 24-hour recording is running, the comparison with atop and below follows it, see [ROADMAP.md](ROADMAP.md#where-we-are). Single figures for the terminal view are in [probes](../probes/README.md#keys).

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

The process's own data grew from 0.93 to 1.03 MB after the first hour. That fits the list of names it has seen, which starts again after 4,096. It had seen at least 640. A longer run has to confirm that this stops.

## Five incidents

2026-12-31, the [five scripts](../probes/README.md#incidents) one after the other on the same server, Marrow 0.1.0-alpha.3 and atop 2.12.1 recording at the same time, both every 10 s and without root. One run each. Every script measured that its load was strong enough, so all five count. [Raw results](../probes/results/2026-12-31-incidents).

| Load | Marrow `history` | atop, at the right time |
|---|---|---|
| one busy loop per core | found, `spinner` first | first in the default view |
| shell loops starting `true` | found, `sh` first | first in the default view |
| parallel compile | found, `make` first, then `cc1` | `cc1` first in the default view |
| more memory than allowed | found, `hungry` first | pressure is shown. `hungry` is second when sorted by memory, and not at the top of the default view |
| synced writes in a container | found, the container first | the busy disk is shown, but not who writes. Without root it cannot read that |

**Marrow found five of five and named the right culprit first in all five.** The goal was four. Next to `spinner` it also listed two programs of an automatic system update that ran at the same moment. They did use CPU time.

This is weaker than it looks. We wrote the loads ourselves, each ran once, for two minutes, on one machine that was quiet before. Real slowdowns are messier. The comparison is not even either:

- atop does not look for spikes by itself. We looked up the known times, a person would have to find them first.
- atop is made to run as root, where it also sees who writes and programs that end between two samples. That was not tried, and neither was its default interval of ten minutes.
- below is missing. There is no ready-made program, and it could not be built on that machine.

| In 73 minutes | Marrow | atop |
|---|---:|---:|
| CPU | 1.9 s, 0.04 % of a core | 20.4 s, 0.5 % of a core |
| Peak memory of the service, as systemd counts | 2.4 MB | 28 MB |
| History | 0.4 MB | 15.6 MB |

atop records much more about each process, among it the command line.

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
