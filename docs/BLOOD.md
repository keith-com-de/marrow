# Blood

Can Marrow be written in Blood today? We read Blood 0.0.27 (commit `635fdfc`) and ran small throwaway programs against it on 2026-12-30.

**Yes, for the collector, the recorder and the terminal view.** The measured cost is low and the needed interfaces exist. The risk is change: Blood is early pre-alpha and promises no compatibility before 1.0.

## Measurements

Single runs on one busy virtual machine with throwaway code. They answer "is this possible at all", nothing finer. Commands, raw output and source are in [probes](../probes/README.md).

| Question | Result |
|---|---|
| Read `/proc/PID/stat` of 237 processes | 1.6 ms CPU per scan, 2.0 MB peak memory |
| Binary size of that program | 265 KB, dynamically linked to glibc only |
| Start and exit | 0.68 ms median, `/bin/true` 0.56 ms |
| Release build | 1.6 s |
| `bpm`, an existing Blood process monitor, 1.5 s refresh, 140×40 | 0.4 % of one core, 4.1 MB memory |
| `bpm` waiting for its next refresh, 40 s | no CPU tick, no context switch, no output |
| `bpm` binary, start | 1.6 MB, 0.77 ms for `--help` |
| htop, 1.5 s refresh, for orientation | 0.9 % of one core, 6.8 MB memory |

The htop row is not a comparison of quality. The two programs show different things.

History storage was measured separately, see [STORAGE.md](STORAGE.md#measurements). The one warning sign was there: the SQLite package adds 5 MB and almost two minutes to a release build.

## What Blood gives us

References are paths in the Blood repository at `v0.0.27`.

| Need | Status | Where |
|---|---|---|
| Read `/proc` files that report size 0 | native, tested by us | `std/sys/fs.blood:127-131` |
| Reuse buffers between reads (`read_into`), open relative to a directory, read directories in chunks | native, untested | `std/sys/fs.blood:131`, `std/os/fd/dir.blood`, `std/os/fd/dirent.blood` |
| Memory safety without garbage collection, scratch memory per sample | native | `docs/guide/ownership.md`, `std/mem.blood` |
| Wait for a timer or a signal without polling | native, `signalfd` and `epoll` | `std/sys/signals.blood`, `std/sys/poll.blood` |
| Append, `fdatasync`, atomic rename, file locks | native, append and sync tested by us | `std/sys/fs.blood` |
| Checksums, variable-length integers, Zstd | native | `std/hash.blood:2525`, `std/bind/scalars.blood`, `std/compress/zstd` |
| Command line, JSON, CSV, TOML | native | `std/cli`, `std/json`, `pkg/csv`, `pkg/toml` |
| Local time | native | `std/time.blood:404` |
| Replace the file system in tests | native, `std.sys.MemFs` | `README.md` |
| Terminal: raw mode, restore on signals, resize, true colour, synchronized output | native | `pkg/terminal` |
| Layout, tables, mouse, canvas for own drawing | native | `pkg/tui` |
| Braille graphs | cell functions exist, the chart is ours to write | `pkg/terminal/subcell.blood` |
| Free space of a file system | missing, one C function (`statvfs`) through the C interface | none found |
| Clock ticks and page size | no public function, readable from `/proc/self/auxv` | none found |
| User names | no public function, `/etc/passwd` first, C interface later | none found |
| NVIDIA and other vendor libraries | possible through the C interface, untested | `docs/guide/ffi.md` |
| Unix socket for Docker | transport native, HTTP over it untested | `std/sys/unix.blood` |
| Native window | exists, see below | `pkg/ui` |

Details that will bite:

- `put_braille` only draws Braille when the glyph policy is `Octant`. Otherwise it falls back to quadrants or ASCII (`pkg/terminal/subcell.blood:105-112`). We choose the glyph set ourselves.
- `Vec.get` copies. Views and indexing do not.
- Deferred cleanup does not run after a trap. The recorder must survive a crash at any point.
- Package capabilities let us build Marrow without network access. This holds for Blood code only, C code is not sandboxed. Unix sockets count as network, so looking up container names through Docker would need that permission. See open decision O7 in [DECISIONS.md](DECISIONS.md#open).

## Native desktop interface

`pkg/ui` is real and draws on the GPU, but it is not ready to be a dependency for us. On Linux it needs Clang 19, Vulkan and wgpu-native v29. Its documentation reports 128 MiB of reserved GPU memory. Screen reader support on Linux is switched off (`pkg/ui/README.md:66-102`, `pkg/ui/linux/a11y_linux.c`). A canvas holds 256 strokes, so long graphs need meshes.

It shares no widgets with the terminal package. We therefore share data and logic between terminal and desktop, not views. The desktop application becomes a separate binary, so the command line tool never links graphics libraries.

A [prototype](../desktop/README.md) built with it on 2026-12-30 opened a window, took mouse and keyboard input and drew the graphs as meshes. What it cost us: headers outside the system paths only work from inside a checkout of Blood, and shared modules have to be copied into the package.

## Maturity

- Nine releases between 22 and 30 December 2026, roughly one per day.
- The README says "early pre-alpha" and "no backward compatibility before 1.0".
- 0.0.26 renamed colour types used by terminal programs and changed the output of a standard hash function. 0.0.27 changed how the Enter and Ctrl-J keys arrive.
- The ownership checker has known gaps, listed by the project itself. Cryptography and TLS are unaudited. Marrow uses neither.
- Linux binaries need a CPU from about 2013 or newer unless built with `BLOOD_CPU=generic`.

## Upgrade policy

**Pin exactly.** `toolchain: "0.0.28"` in `package.blood`, and `package.lock` in Git. Continuous integration downloads the release archive and checks its SHA-256.

**Upgrade for a reason.** A fix we need, a feature we need, or at most once a month to stay close. Never because a release exists.

**Upgrade alone.** One branch, one commit, nothing else in it:

1. Read `UPGRADE.md` of every skipped release.
2. Preview `blood rewrite --to X.Y.Z`, then apply it.
3. Update the lock file and review the diff.
4. Run tests, check, lint, the golden files and the benchmarks.
5. Write down what broke in the log below.

**Keep the surface small.** Only `view` touches `terminal`. C functions get a module of their own when the first one is needed. A breaking change then hits one module.

**Never let the language define our files.** The history format is written byte by byte by our own code and pinned by golden files. No derived encoders and no standard hash function whose output may change. CRC32C is a fixed algorithm and is fine.

**Have a way out.** If a Blood problem blocks us for more than two weeks, we report it upstream, work around it in the wrapper module, or stay on the old version. The file format is documented so that another implementation could read it.

| From | To | What broke | Time spent |
|---|---|---|---|
| | 0.0.27 | first version | |
| 0.0.27 | 0.0.28 | nothing, no line of source changed. On Linux both builds name the same spikes and culprits in three recordings | under an hour, 2026-12-31 |

## Feasibility checks

Done, with the results above: process scan, binary size and start, idle terminal program, block store in SQLite format, block store in plain segments, size of process history.

Next, in order of how much they could change the plan:

| | Question | Passes when |
|---|---|---|
| 1 | Does a day of real recording stay small and name the culprit? | 24 h of real data fits the budget in STORAGE.md, and scripted spikes are attributed |
| 2 | How much load do short-lived processes hide without root? | the unexplained share is measured for a compile, a shell loop and a container start |
| 3 | Does the recorder survive `kill -9`, a full disk and a torn write? | every closed block stays readable, nothing else is lost |
| 4 | Is the sampler quiet, and can it read both boot clocks? | one timer wakeup per sample, stops within 100 ms of SIGTERM, sleep is recognised |
| 5 | Can the terminal view scrub through a week? | a step is drawn within 50 ms at the 95th percentile |
| 6 | Is the terminal restored after signals, and do glyphs work in tmux and on the Linux console? | checked through a pseudo-terminal and by eye |
| 7 | Do `statvfs`, `/proc/self/auxv` and user lookup work on x86-64 and arm64? | same results as `df`, `getconf` and `id` |
| 8 | Does a static musl build work? | runs on an old distribution without glibc problems |
| 9 | Is an upgrade affordable? | 0.0.27 to the then current release, time recorded |
| 10 | Can NVML be loaded at run time and be absent? | works on a machine with and without the library |
| 11 | Can the native window draw a week of history? | 1,920 points on X11 and Wayland, no dropped strokes |

State on 2026-12-30:

- **1** is under way, the recording runs. The scripted spikes are missing.
- **3** passed on Linux with real processes, see [`endure.py`](../probes/README.md#endurepy).
- **5** passes with an invented week: 10 ms per step in the worst zoom ([numbers](../probes/README.md#keys)). Real data is missing.
- The others are open.

Checks 1 to 4 belong to the first milestone. The rest are done when their milestone starts.
