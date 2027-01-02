# Storage

Append-only segment files with compressed blocks, no database engine. The first [24-hour recording](BENCHMARKS.md#first-24-hours) needed 8.5 MB, which settled it (D27 in [DECISIONS.md](DECISIONS.md)).

## What the data looks like

We sampled 234 processes on a quiet server for one minute, every 2.5 seconds.

- 21 processes changed between two samples on average.
- 63 processes appeared within the minute.
- Writes are a steady trickle. Reads are rare and always ask for a time range.
- Nothing is ever updated. Old data is only deleted.

## Measurements

Single runs of throwaway programs. Commands, raw output and source are in [probes](../probes/README.md).

The same 24 samples with all names, parents, arrivals and exits:

| Encoding | Bytes | Relative |
|---|---:|---:|
| Fixed rows | 409,368 | 25 |
| SQLite, one row per process | 176,128 | 11 |
| SQLite, one row per changed process | 49,152 | 3 |
| Compressed blocks of six samples | 16,212 | 1 |

A block of six samples took about 4 KB. One such block per minute would be roughly 6 MB per day for processes. That is a rough idea, not a forecast: a busy desktop changes more, and system and group data come on top.

Compressed blocks clearly win. The next question is what to put them in. 3,000 blocks of 512 bytes, each synced to disk, old ones deleted in batches:

| | bsqlite (SQLite format, pure Blood) | Plain segments |
|---|---:|---:|
| Peak memory | 18.5 MB | 2.0 MB |
| CPU time | 0.48 s | 0.18 s |
| Written to disk per block | 13.8 KB | 4.6 KB |
| Release binary | 5.3 MB | 0.28 MB |
| Release build | 111 s | 1.1 s |

At one block per minute, CPU time and writes are small either way. **Memory, binary size and build time are the real difference.** With bsqlite, the recorder would miss its 10 MB memory goal before doing any work.

## Options

| | For | Against |
|---|---|---|
| **SQLite rows** | queries for free, known everywhere | three times the size of blocks in our sample |
| **SQLite with compressed blocks** | atomic changes, solved recovery, one file | memory, binary size and build time above, for features we barely use |
| **Fixed ring buffer in one file** | size is exact | blocks vary in size, overwriting in place makes crashes hard to survive |
| **Plain segments** | smallest cost, deleting is removing a file | reader, recovery and retention are our own code |
| **Own storage engine** | none we can measure | a project of its own |

Segments are a file format, not a database. There is no query language, no update, no transaction and no cache. atop and below have used append-only files for years. **If we find ourselves building one of those features, we switch to SQLite with the same compressed blocks.**

## Format

One directory, `~/.local/state/marrow`, mode 0700, files 0600. On Linux and macOS the recorder refuses a directory that belongs to somebody else, or that the group or everybody may write to, because others could swap the files in it.

```
raw/         one sample every 10 s
minute/      one bucket per minute         (from version 0.3)
quarter/     one bucket per 15 minutes     (from version 0.3)
incidents/   load spikes                   (from version 0.3)
```

Each is its own series of segment files, and each segment is a list of blocks:

```
segment   magic with format version, boot id
block     length, CRC-32C, count, length before compression, time range, compressed payload
block     ...
```

This part exists. `src/store.blood` describes the bytes, `src/block.blood` the payload.

- **A block can be read alone.** The first sample in it is complete, the others are differences. Names and groups are written in the block that uses them.
- A raw block holds one minute, a minute block one hour, a quarter block one day. Unfinished coarse buckets are recalculated from raw data after a restart.
- The rate of the first sample needs the block before it. If that is gone, it is a gap.
- All integers are variable-length or little-endian with explicit widths. Golden files pin the format.
- A reader finds a time by file name, then walks the block headers. An index is added only if measurements ask for one.
- A block closes early at 1 MB and a segment at 4 MB. Above 50,000 processes the rest is only counted.

**Clocks.** Every sample stores wall time, time since boot including sleep, and time since boot without sleep. The difference between the last two is sleep. A jump of the first against the second is a clock change. Anything else is an unexplained gap.

**One writer.** The recorder holds a lock on the directory. It only ever appends to files and deletes whole ones. Next to the series it keeps `recorder`, three lines with its settings and its program, so that `marrow setup` sees whether it is up to date.

**Readers need no lock,** under these rules:

- A block counts only if it is complete and its checksum matches. A bad or half-written end means "end of file".
- Values below -1 (unknown) or above 2^50, and times after the year 2255, are damage. So are files above 64 MiB, lists with more than 65,536 rows, and blocks whose snapshots together have more than 16 million rows, or a small file could use up memory and time. File numbers have at most ten digits.
- A file that disappears while listing has expired. A file already open stays readable.
- Where several series cover the same time, the finest one wins. Totals never add two series.

**Crashes.** At most the current minute is lost. A new recorder starts a new file and leaves a damaged tail alone, because readers stop there. The same happens after a failed write and when the clock is set back, so time never runs backwards inside a file. New files become durable by syncing the file and its directory.

**Power failures.** Blocks go to the system once a minute and are synced every ten blocks, see [D37](DECISIONS.md). Until then a power failure can lose them. Linux usually writes them after about half a minute anyway, but does not promise it. A power failure was not tried.

What that saves, one block of 10,600 bytes a minute for 20 minutes, each way on a file system of its own with nothing else on it, scaled to a day. Linux 7.0 on a virtual machine of GitHub, 2027-01-01, one run, [sync.py](../probes/sync.py):

| | Synced every | `write_bytes` of the program | Written to the disk, with everything the file system adds |
|---|---|---:|---:|
| Btrfs | block | 69.3 MB | 418.5 MB |
| | 5 blocks | 31.6 MB | 286.9 MB |
| | **10 blocks** | **26.8 MB** | **304.1 MB** |
| | never | 22.1 MB | 308.8 MB |
| ext4 | block | 20.9 MB | 74.0 MB |
| | 5 blocks | 20.9 MB | 89.7 MB |
| | **10 blocks** | **20.9 MB** | **92.3 MB** |
| | never | 20.9 MB | 95.3 MB |

On ext4 the disk gets a little more this way. The last column is the worst case: in ordinary use the file system writes its own data for everybody at once.

## Keeping the culprit

Averages hide spikes. A minimum and maximum show that there was one. Neither tells you who it was.

**Coarse data is written while recording, not made from fine data later.** The recorder adds every raw sample to the open minute, quarter and incident. When one ends, it is appended to its own series. Nothing is ever rewritten or replaced, so there is no compaction step that could lose data.

This also avoids a trap: the five biggest programs of a quarter-hour cannot be worked out from the five biggest of each minute. One that ranks sixth every minute may win overall.

A bucket keeps:

- for each system value: minimum, average weighted by time, maximum and the moment of the maximum
- the five processes and five groups with the highest total, and the five at the moment of the maximum, for CPU, disk read, disk write and memory
- covered seconds and the list of gaps

An incident keeps what caused it to be reported: start, end, rule, the ten minutes before, and the programs and groups with the largest increase. **Incidents are what lets a spike from last month still name its cause,** even if a steady program used more in total.

Sums stay separate, because they mean different things:

- Processes and groups are two views of the same load and are never added together.
- Groups are counted without their children, so nothing counts twice.
- "Other" exists only for CPU time and disk. Shared memory makes process memory impossible to add up.
- What could not be read is "unknown", not "other".

A process is identified by boot, process number and start time. To follow a program across restarts, `inspect` groups by program name and control group.

## Limits

Defaults. Only the 10 seconds and the total of 256 MB are settled:

| Series | Resolution | Kept for | Share of the limit |
|---|---|---|---:|
| raw | 10 s | 7 days | 60 % |
| minute | 1 min | 30 days | 20 % |
| quarter | 15 min | 1 year | 10 % |
| incidents | | 1 year | 5 % |
| reserve | | | 5 % |

**Today** there is only the raw series. It may use the whole limit and has no age limit. Shares and ages come with 0.3.

The limit is **256 MB**, whichever comes first, size or age. It means the total length of all files in the directory, including the active ones. Before every write the recorder deletes the oldest segments until the new block fits. If a write fails, that minute is lost, the recorder says so and tries again with the next one. No temporary files are needed.

One exception is outside our control: a file that is deleted while someone still reads it takes up space until it is closed. Our own readers close files after each query.

A test in memory checks the total after every write, and [`endure.py`](../probes/README.md#endurepy) watches it during a real process storm.

## Privacy

| Recorded by default | Never recorded by default |
|---|---|
| process name (`comm`, up to 15 bytes) | command-line arguments |
| numeric user id | environment variables |
| control group path | working directory, open files |
| CPU, memory, disk, thread counts | network addresses, window titles |

- Names and control group paths can still be telling. `marrow forget` for a time range or a program is planned with the long history.
- Arguments can be switched on per program name later, if people need it. There is no global switch planned.
- A test records a process with a known secret in its arguments and environment, from files in memory. It searches the block and fails if the recorder opens `cmdline` or `environ`. [`secrets.py`](../probes/README.md#secretspy) does it with real processes on Linux and searches the files, the log and all answers.

## Export

The answers of `--at`, `history`, `inspect` and `doctor` are available with `--json` today. A complete export is planned:

JSON Lines and CSV with stable field names, units in the name (`rss_bytes`, `cpu_seconds`) and gaps marked. Names that are not valid UTF-8 are escaped. Export is the supported way to use the data elsewhere. The segment format may change before 1.0, and each release reads the format of the one before it.
