# Storage

**Proposal:** write-once segment files with compressed blocks, no database engine. The decision becomes final after a 24-hour recording confirms it (check 1 in [BLOOD.md](BLOOD.md#feasibility-checks)).

## What the data looks like

We sampled 236 processes on a quiet server 21 times, 3 seconds apart.

- 22 processes changed between two samples on average. 14 used CPU time.
- 47 processes appeared in one minute.
- Writes are a steady trickle. Reads are rare and always ask for a time range.
- Nothing is ever updated. Old data is only made coarser or deleted.

## Measurements

The same 20 samples, encoded four ways:

| Encoding | Bytes | Relative |
|---|---:|---:|
| Fixed rows, all processes | 181,792 | 101 |
| SQLite, one row per changed process | 24,576 | 14 |
| Differences as variable-length integers, changed processes only | 4,291 | 2.4 |
| The same, compressed with Deflate | 1,806 | 1 |

This sample is far too short to predict megabytes per day. It shows the order: encoding matters more than the container around it.

So the real question is where to put blocks. We wrote 10,000 blocks of 512 bytes and kept only the newest:

| | bsqlite (pure Blood) | SQLite 3.46 in C | Plain segments |
|---|---:|---:|---:|
| Peak memory | 25.0 MB | not comparable, ran inside Python | 2.0 MB |
| CPU time | 8.5 s | 0.75 s | 0.67 s |
| Written to disk per block | 18 KB | 19 KB | 4.6 KB |
| Synced after every block | no (`synchronous=NORMAL`) | no (`synchronous=NORMAL`) | yes (`fdatasync`) |
| Release binary | 5.3 MB | needs a C library | 0.28 MB |
| Release build | 111 s | not measured | 1.1 s |

Blood 0.0.27, same machine as in [BLOOD.md](BLOOD.md#measurements), one run each. With a 256 KB cache and earlier checkpoints, bsqlite needed 13.5 MB in a development build. Files written by bsqlite passed the integrity check of the C library.

## Options

| | For | Against |
|---|---|---|
| **SQLite rows** | queries for free, known everywhere | largest on disk, most writes |
| **SQLite with compressed blocks** | safe updates and deletes, one file | memory, writes, binary size and build time above, for features we would not use |
| **Fixed ring buffer in one file** | size is exact, simple | blocks vary in size, overwriting in place makes crashes hard to survive |
| **Plain segments** | smallest cost, crash safety is easy to reason about, deleting is removing a file | we write the reader, the index and the recovery ourselves |
| **Own storage engine** | none we can measure | a project of its own |

The segments are a file format, not a database. There is no query language, no update in place, no transaction and no cache. atop and below have used append-only files for years. If we ever need one of those features, we switch to SQLite with compressed blocks instead of building it.

## Format

One directory, `~/.local/state/marrow`, mode 0700, files 0600.

```
raw/      one sample every 10 s
minute/   one bucket per minute
quarter/  one bucket per 15 minutes
```

A segment covers a fixed span of time and is a list of blocks:

```
segment   magic, format version, boot id, start time
block     length, CRC32C, time range, sample count, compressed payload
block     ...
```

- A block holds one minute. The first sample in it is complete and the others are differences, so every block can be read alone.
- Names, users and groups are written once per segment and referenced by number.
- All integers are little-endian with explicit widths, or variable-length. Golden files pin the format.
- Readers find a time by file name, then by walking block headers. An index is added only if measurements ask for one.
- Every sample carries two clocks: wall time for display, and time since boot for durations. Clock changes and sleep become visible gaps.

**One writer.** The recorder holds a lock on the directory. Readers need no lock, because blocks never change. They can start before, during or after recording.

**Crashes.** At most the current minute is lost. On start the recorder checks the last block and cuts the file at the first bad checksum. A coarser segment is written to a temporary file, synced and renamed before its source is deleted.

## Keeping the culprit

Averages hide spikes. A minimum and maximum show that there was one. Neither tells you who it was.

Every coarse bucket therefore keeps:

- for the system: average, maximum and the time of the maximum of each value
- for CPU, memory, disk read and disk write: the top five processes and the top five groups, with identity, share and peak
- everything else as one "other" row, so that the parts still add up
- how many samples were expected and how many were seen

A process is identified by boot, process number and start time. To follow a program across restarts, `inspect` groups by program name and control group.

## Limits

Provisional defaults:

| Tier | Resolution | Kept for | Share of the limit |
|---|---|---|---|
| raw | 10 s | 2 days | 50 % |
| minute | 1 min | 14 days | 30 % |
| quarter | 15 min | 1 year | 20 % |

The limit is **256 MB** in total, whichever comes first, size or age. It covers segments, temporary files and the active file. The recorder checks before it writes. If a block would not fit, it deletes the oldest segment first. If it cannot delete, it stops recording and says so. The test fills the store with a process storm and checks the directory size after every write.

## Privacy

| Recorded by default | Never recorded by default |
|---|---|
| process name (`comm`, up to 15 characters) | command-line arguments |
| numeric user id | environment variables |
| control group path | working directory, open files |
| CPU, memory, disk, thread counts | network addresses, window titles |

- Names and control group paths can still be telling. `marrow forget` for a time range or a program is planned with the long history.
- Arguments can be switched on per program name later, if people need it. There is no global switch planned.
- A test starts a process with a known secret in its arguments and environment, then searches every file, log and export for it.

## Export

JSON Lines and CSV with stable field names, units in the name (`rss_bytes`, `cpu_seconds`) and gaps marked. Export is the supported way to use the data elsewhere. The segment format may change before 1.0, and each release reads the format of the one before it.
