# Probes

Throwaway programs that answered planning questions on 2026-12-30. They are not part of Marrow and are not maintained. The numbers are single runs on a busy virtual machine and show orders of magnitude, nothing finer.

Machine: 6 virtual cores on an Intel i7-9700K, 10 GiB RAM, Linux 7.0, ext4, about 240 processes. Blood 0.0.27, release builds unless noted, SQLite 3.46.1 where noted.

Each `.blood` file is the `main.blood` of its own package (`blood new NAME`). `sqlite_blocks` also needs `blood pkg add bsqlite --caps Clock,Fs,Random,Stdio`.

## scan

`scan 200` reads `/proc/PID/stat` of all processes 200 times.

```
procs=237 peak_rss=2052096    real 0.311 s  user 0.048 s  sys 0.263 s
binary 264,608 bytes, build 1.6 s
start and exit without scanning, median of 100: 0.68 ms (/bin/true: 0.56 ms)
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
