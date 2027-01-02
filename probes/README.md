# Probes

Throwaway programs that answered planning questions on 2026-12-30. They are not part of Marrow. `demo.py`, `keys.py` and `incidents` came later and are kept working, the rest is not maintained. The numbers are single runs on a busy virtual machine and show orders of magnitude, nothing finer.

Machine: 6 virtual cores on an Intel i7-9700K, 10 GiB RAM, Linux 7.0, ext4, about 240 processes. Blood 0.0.27, release builds unless noted, SQLite 3.46.1 where noted.

Each `.blood` file is the `main.blood` of its own package (`blood new NAME`). `sqlite_blocks` also needs `blood pkg add bsqlite --caps Clock,Fs,Random,Stdio`.

## scan

`scan 200` reads `/proc/PID/stat` of all processes 200 times.

```
procs=237 peak_rss=2052096    real 0.311 s  user 0.048 s  sys 0.263 s
binary 264,608 bytes, build 1.6 s
start and exit without scanning, median of 100: 0.68 ms (/bin/true: 0.56 ms)
```

## desktop.py

Starts the icon in the taskbar and the window, measures both, takes pictures and, except on macOS, clicks the switches. It changes the settings of the user who runs it, so it belongs into continuous integration or a throwaway account.

```sh
python3 probes/desktop.py DIRECTORY-WITH-THE-PROGRAMS PICTURES
```

## sizing

`python3 sizing.py` samples all processes for one minute, stores the samples in four ways and decodes the block format again to prove that nothing is lost.

```
24 samples, 2.5 s apart, 234 processes, 63 arrivals, 20.7 processes changed per sample
fixed rows                        409,368 bytes
SQLite, every process             176,128
SQLite, changed processes          49,152
compressed blocks of 6 samples     16,212   (4328 + 4107 + 3915 + 3862)
```

## Block stores

Both write 3,000 blocks of 512 bytes, one commit each, and delete old ones every 500 blocks.

`sqlite_blocks v.db 3000 1500 500 NORMAL`, then `FULL`, and `segments dir 3000 500 3`:

```
                        peak memory  CPU      written      real
bsqlite, NORMAL         18,501,632   0.11 s   29,159,424   0.25 s   (not synced per block)
bsqlite, FULL           18,468,864   0.48 s   41,381,888   9.44 s   (synced per block)
segments                 1,970,176   0.18 s   13,836,288   8.46 s   (synced per block)

binary   bsqlite 5,331,360 bytes   segments 276,896 bytes
build    bsqlite 111 s             segments 1.1 s
```

An earlier run deleted after every block. bsqlite then used 25 MB and 8.5 s of CPU for 10,000 blocks. The C library, called from Python, used 0.75 s for the same work.

## idle

`python3 idle.py 44 PROGRAM ARGS` runs a terminal program at 140×40 and measures it after a four second warm-up. Three programs ran at the same time.

```
                          window   CPU ticks (10 ms)   output bytes   context switches   memory
bpm --interval 60000      40.1 s   0                   0              0                  3,940 kB
bpm (1.5 s refresh)       40.1 s   15                  90,328         28                 4,072 kB
htop -d 15 (1.5 s)        39.9 s   35                  73,661         91                 6,832 kB
```

`bpm` was built from `apps/bpm` of the Blood repository at `v0.0.27`: 1,640,864 bytes, `--help` in 0.77 ms.

## keys

`python3 keys.py MARROW ARGS` runs the terminal view at 140×44, presses keys and waits for the first bytes. With an invented week from `demo.py WEEK --hours 168` (60,480 snapshots, 24 MB, 45 to 60 processes):

```
start: first bytes after 2 ms, settled after 536 ms, 10663 bytes
left: median 2.7 ms, worst 2.9 ms, 60 keys
spike: median 3.3 ms, worst 3.8 ms, 8 keys
zoom out: median 10.2 ms, worst 24.7 ms, 5 keys
left, far out: median 15.2 ms, worst 23.6 ms, 40 keys
overview: median 8.3 ms, worst 8.3 ms, 1 keys
live: 0.89% of one core over 30 s, 939 bytes/s, peak memory 19.8 MiB
```

Measured on 2026-12-30 with the two timelines. The view with a single one, run at the same time, took 9.7 ms for a step far out and 0.60 % when live.

"First bytes" includes the terminal setup, the picture follows. The week is read after the first picture, and keys wait for that once. With half an hour of real history of about 250 processes the live view used 0.16 % of one core and 4.8 MiB.

## demo

`python3 demo.py DIR` writes an invented recording of two days. It is also a second implementation of the [format](../docs/STORAGE.md#format), written in Python.

## service.py

`CI=true python3 service.py MARROW` installs the real background service with `marrow setup`, changes it, removes it and checks each step, on Linux, macOS and Windows. On Windows it also tries this as a user without administrator rights. It uses the settings and the history of the user who runs it, so it is only for throwaway machines.

## install.py

`python3 install.py MARROW` serves a program and the filled installers from a web server on this machine and installs them into a temporary home directory: first time, update during a recording, damaged and missing download, script that breaks off. On Linux and macOS also the questions in a pseudo terminal. With the archive of `packaging/desktop.py` as a second argument it also goes from Minimal to Full and back while the icons and a recorder run, and looks for anything left behind. On Windows it also adds a directory to the `Path` of the user. It changes nothing else.

## hurry

`hurry/run.sh [HOURS] [quiet]` records two days in a few minutes. It is the real recorder with the real files of this machine and a real disk. Only the clock is another one: instead of waiting ten seconds it is set forward by them. Next to it about 200 processes stay, others with changing names come and go all the time, and so do control groups. It prints memory, open files and bytes written for every few hours, and looks for gaps.

It answers what depends on the number of samples: memory that grows, files that are never closed, gaps. It does not answer what depends on real time: the processor time of a day, what a file system adds to the writes, sleep and waking up. Linux with systemd only.

## hurry

`hurry/run.sh [HOURS] [quiet]` records two days in a few minutes. It is the real recorder with the real files of this machine and a real disk. Only the clock is another one: instead of waiting ten seconds it is set forward by them. Next to it about 200 processes stay, others with changing names come and go all the time, and so do control groups. It prints memory, open files and bytes written for every few hours, and looks for gaps.

It answers what depends on the number of samples: memory that grows, files that are never closed, gaps. It does not answer what depends on real time: the processor time of a day, what a file system adds to the writes, sleep and waking up. Linux with systemd only.

## desk.ps1

`$env:CI = 'true'; probes\desk.ps1 MARROW.EXE` makes an ordinary account on a throwaway Windows machine, signs it in at a screen through remote desktop and installs there with and without "Run as administrator", with typed answers and the virus scanner on. Then it signs out and in again, and tries the account of somebody else, which has to fail with a reason. The machines of GitHub run everything as the built-in administrator, for whom Windows makes exceptions, so the other tests cannot see such problems. The first testers found three of them on 2026-12-30.

With the archive of `packaging/desktop.py` as a second argument it tries the size Full instead: it types the answer `f` in an administrator's window and in an ordinary one, signs out and in again, and asks Windows which rights the icons got. They must never have those of an administrator.

## secrets.py

`python3 secrets.py MARROW` starts one busy program per core with made-up secrets in its arguments and its environment, and records it for a good minute into a directory of its own. `history` has to name that program, and the secrets must not be in any answer, the log, or the files, also after decompressing them. Linux only. It runs in continuous integration.

## endure.py

`python3 endure.py MARROW [--small DIR]` kills a recorder with `kill -9`, cuts its files at random places, fills up the small file system `DIR` during a recording, and starts a storm of processes while the history is close to its limit. Afterwards nothing but the last minute may be missing, and the limit must have held. Linux only, about four minutes. It runs in continuous integration on ext4. On 2026-12-31 on a server with 6 cores:

```
kill: 20 s lost, killed 20 s after a write, the next recorder went on in a new file
cut:  everything before the damage was readable in 20 of 20 cases
full: 60 s missing, one half-written block skipped, recording again once there was room
storm: at most 9,846,579 of 10,000,000 bytes, the oldest file had to go
```

## compare.sh

`bash compare.sh PROGRAM [MINUTES]` runs another recorder next to the installed one and compares CPU time and written data, for 30 minutes if nothing else is said. It records into a directory of its own and deletes it afterwards. Linux with the systemd service only.

## sync.py

`sudo python3 sync.py MINUTES FILE_SYSTEM...` appends one block a minute to new file systems in files under `/mnt`, synced after every block, every five, every ten and never, and shows what was written. The result is in [STORAGE.md](../docs/STORAGE.md). It leaves the file systems mounted, so use a machine that is thrown away.

## screens.py

`python3 screens.py MARROW OUT [ARGS]` drives the terminal view in a real pseudo terminal on Linux, macOS and Windows and keeps what it drew. It fails if the view falls back to ASCII or to few colours. On Windows it sets no variables, as nobody else does.

## native.py

`python3 native.py MARROW DIR` records the machine for half a minute next to a busy loop and a program that writes, and compares Marrow with `psutil`. It runs in continuous integration on Linux, macOS and Windows. On 2026-12-30, at commit `c3561a0` on GitHub's `windows-2025`:

```
cost of the recorder: 0.05 s of CPU in 30 s at one snapshot every 2 s, 5.1 MB
CPU of the busy loop in %: marrow 100.0, psutil 100
memory of the busy loop: marrow 14143488, psutil 14118912
memory in use in %: marrow 15.9, psutil 15.97
number of processes: marrow 149, psutil 150
```

On a Mac the memory in use differs by about ten points, because `psutil` also counts memory that programs have not touched for a while. Marrow counts applications, the kernel and what is compressed.

## incidents

The five incidents of [test 1](../docs/MVP.md#it-works-when). All five were strong enough when they first ran on 2026-12-31. [What came out](../docs/BENCHMARKS.md#five-incidents), and the raw results of [round one](results/2026-12-31-incidents) and [round two](results/2026-12-31-incidents-root).

| | Load | Right answer |
|---|---|---|
| `compile.py` | `make` with one `gcc` per core | `cc1`, `gcc` or `make` |
| `memory.py` | a program that wants 640 MiB in a group that may have 512 | `hungry` |
| `container.py` | two `dd` writing synced blocks in a Docker container | `dd` or the container |
| `shells.py` | one shell loop per core that starts `/bin/true` | the shell, short-lived programs, or their group |
| `busy.py` | one busy loop per core | `spinner` |

Without `--run` a script only prints its plan. They need Linux with systemd, a user session, and a recording of their own:

```sh
marrow record --dir ~/incidents                          # in one terminal
python3 probes/incidents/busy.py --run --dir ~/incidents # in another, one after the other
```

Each takes about 15 minutes: 11 minutes of quiet for the comparison, 2 minutes of load, then a pause until the recorder has written. The machine is slow during the load. `container.py` keeps writing to the disk and needs `docker pull debian:stable-slim` first, or another image with `--image`. The first run used `debian:trixie-slim`.

They refuse to start while a recorder writes to your own history. The load runs in a control group with a limit on memory, tasks and time, and is stopped with the script. The container gets limits of its own from Docker.

A script measures by itself whether a threshold was crossed for 50 seconds, and appends time, right answers and measurements to `incidents.jsonl` in the recording. `valid` is false if the load was too weak or the time before was not quiet. Such a run counts neither for nor against Marrow. Comparing this file with `marrow history --json` is not automated yet. `python3 probes/incidents/common.py` checks the shared part without any load.
