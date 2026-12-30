#!/usr/bin/env python3
"""Writes an invented recording, to try the views without waiting for something to go wrong.

    python3 probes/demo.py DIR [--hours 48] [--end MILLISECONDS]
    marrow --dir DIR

Nothing in it was measured. It is also a second, independent implementation of the format in
docs/STORAGE.md: if Marrow reads these files, the description is complete enough.
"""
import argparse, math, os, random, struct, time, zlib

M = (1 << 64) - 1
P1, P2, P3, P4, P5 = 11400714785074694791, 14029467366897019727, 1609587929392839161, 9650029242287828579, 2870177450012600261


def rotl(x, r):
    return ((x << r) | (x >> (64 - r))) & M


def xxh64(data):
    n, i = len(data), 0
    if n >= 32:
        v = [(P1 + P2) & M, P2, 0, -P1 & M]
        while i + 32 <= n:
            for k in range(4):
                v[k] = rotl((v[k] + int.from_bytes(data[i:i + 8], "little") * P2) & M, 31) * P1 & M
                i += 8
        h = (rotl(v[0], 1) + rotl(v[1], 7) + rotl(v[2], 12) + rotl(v[3], 18)) & M
        for x in v:
            h = ((h ^ (rotl(x * P2 & M, 31) * P1 & M)) * P1 + P4) & M
    else:
        h = P5
    h = (h + n) & M
    while i + 8 <= n:
        h = (rotl(h ^ (rotl(int.from_bytes(data[i:i + 8], "little") * P2 & M, 31) * P1 & M), 27) * P1 + P4) & M
        i += 8
    if i + 4 <= n:
        h = (rotl(h ^ (int.from_bytes(data[i:i + 4], "little") * P1 & M), 23) * P2 + P3) & M
        i += 4
    while i < n:
        h = rotl(h ^ (data[i] * P5 & M), 11) * P1 & M
        i += 1
    h = (h ^ (h >> 33)) * P2 & M
    h = (h ^ (h >> 29)) * P3 & M
    return h ^ (h >> 32)


TABLE = []
for i in range(256):
    c = i
    for _ in range(8):
        c = (c >> 1) ^ (0x82F63B78 if c & 1 else 0)
    TABLE.append(c)


def crc32c(data):
    c = 0xFFFFFFFF
    for b in data:
        c = TABLE[(c ^ b) & 255] ^ (c >> 8)
    return c ^ 0xFFFFFFFF


# ── the format ──────────────────────────────────────────────────────────────────────────────

class Block:
    """Snapshots written against the one before. A snapshot is (times, system, lists)."""

    def __init__(self):
        self.out = bytearray()
        self.put(21)
        self.put(8)
        self.last = ((0, 0, 0), [-1] * 21, ({}, {}, {}))
        self.names, self.count, self.first = {}, 0, 0

    def put(self, x):
        while x >= 0x80:
            self.out.append(x & 0x7F | 0x80)
            x >>= 7
        self.out.append(x)

    def signed(self, x):
        self.put(x << 1 if x >= 0 else (-x << 1) - 1)

    def name(self, s):
        n = self.names.get(s, 0)
        self.put(n)
        if n == 0:
            self.names[s] = len(self.names) + 1
            b = s.encode()
            self.put(len(b))
            self.out += b

    def add(self, snap):
        if self.count == 0:
            self.first = snap[0][0]
        for a, b in zip(self.last[0], snap[0]):
            self.signed(b - a)
        for a, b in zip(self.last[1], snap[1]):
            self.signed(b - a)
        for k in range(3):
            self.rows(self.last[2][k], snap[2][k], k == 0)
        self.last = snap
        self.count += 1

    def rows(self, old, new, processes):
        # Rows are {(id, start): (name, group, values)}, always in the order of their keys.
        keys = sorted(old)
        gone = [i for i, k in enumerate(keys) if k not in new]
        changed = [(i, k) for i, k in enumerate(keys) if k in new and new[k] != old[k]]
        added = sorted(k for k in new if k not in old)
        self.put(len(gone))
        at = 0
        for i in gone:
            self.put(i - at)
            at = i
        self.put(len(changed))
        at = 0
        for i, k in changed:
            self.put(i - at)
            at = i
            a, b = old[k], new[k]
            mask = (a[0] != b[0]) | (a[1] != b[1]) << 1
            for j in range(8):
                mask |= (a[2][j] != b[2][j]) << (j + 2)
            self.put(mask)
            if mask & 1:
                self.name(b[0])
            if mask & 2:
                self.name(b[1])
            for j in range(8):
                if a[2][j] != b[2][j]:
                    self.signed(b[2][j] - a[2][j])
        self.put(len(added))
        last = 0
        for k in added:
            name, group, values = new[k]
            if processes:
                self.put(k[0] - last)
                last = k[0]
                self.put(k[1])
            self.name(name)
            if processes:
                self.name(group)
            for v in values:
                self.signed(v)

    def seal(self):
        z = zlib.compressobj(6, zlib.DEFLATED, -15)
        packed = z.compress(bytes(self.out)) + z.flush()
        rest = struct.pack("<IIqq", self.count, len(self.out), self.first, self.last[0][0]) + packed
        size = struct.pack("<I", len(packed))
        return size + struct.pack("<I", crc32c(size + rest)) + rest


class Series:
    def __init__(self, where, boot):
        self.where, self.boot, self.number, self.file, self.size = where, boot, 0, None, 0

    def append(self, block):
        data = block.seal()
        if self.file is None or self.size + len(data) > 4 << 20:
            if self.file:
                self.file.close()
            self.number += 1
            path = f"{self.where}/{self.number:010d}-{block.first}.seg"
            self.file = os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600), "wb")
            self.file.write(b"MARROW1\n" + self.boot.encode())
            self.size = 44
        self.file.write(data)
        self.size += len(data)


# ── the invented machine ────────────────────────────────────────────────────────────────────

CORES, TOTAL = 8, 32 << 20
STEP = 10


class Program:
    def __init__(self, m, name, group, mem, threads=1, parent=1, uid=0, cpu=0.0, busy=0.0, read=0, write=0, until=None):
        m.pid += random.randint(1, 40)
        self.pid, self.start = m.pid, int(m.boot * 100)
        self.name, self.group, self.mem, self.threads, self.parent, self.uid = name, group, mem, threads, parent, uid
        self.cpu, self.busy, self.read, self.write, self.until = cpu, busy, read, write, until
        self.c = [0.0, 0.0, 0.0, 0.0]
        m.programs.append(self)


class Machine:
    def __init__(self, boot):
        self.boot, self.pid, self.programs, self.system = boot, 0, [], [0.0] * 21
        self.net = [0.0, 0.0]
        self.disk = [0.0] * 3
        self.groups = {}
        sys_ = "/system.slice/"
        P = lambda *a, **k: Program(self, *a, **k)
        P("systemd", "/init.scope", 13_000, cpu=0.002)
        for k in ["kthreadd", "rcu_preempt", "ksoftirqd/0", "kworker/0:1", "kworker/3:2", "kswapd0", "jbd2/nvme0n1p2"]:
            P(k, "/", 0, parent=0, cpu=0.001)
        for name, unit, mem, th, cpu in [("systemd-journal", "systemd-journald", 48_000, 1, .003), ("systemd-udevd", "systemd-udevd", 9_000, 1, .0005),
                                         ("systemd-resolve", "systemd-resolved", 14_000, 1, .001), ("cron", "cron", 3_100, 1, .0002), ("dbus-daemon", "dbus", 5_400, 1, .0005),
                                         ("sshd", "ssh", 8_900, 1, .0004), ("containerd", "containerd", 52_000, 14, .004), ("dockerd", "docker", 96_000, 22, .006),
                                         ("prometheus-node", "node-exporter", 21_000, 9, .004), ("chronyd", "chrony", 3_800, 1, .0002), ("fail2ban-server", "fail2ban", 31_000, 5, .003)]:
            P(name, f"{sys_}{unit}.service", mem, th, cpu=cpu)
        P("nginx", sys_ + "nginx.service", 9_800, cpu=.0002)
        master = self.pid
        self.nginx = [P("nginx", sys_ + "nginx.service", 21_000, parent=master, uid=33, busy=.045, write=22) for _ in range(4)]
        P("postgres", sys_ + "postgresql.service", 212_000, uid=113, cpu=.002, write=30)
        pg = self.pid
        self.postgres = [P("postgres", sys_ + "postgresql.service", random.randint(90_000, 380_000), parent=pg, uid=113, busy=.075, read=14, write=60) for _ in range(9)]
        P("redis-server", sys_ + "redis.service", 640_000, 5, uid=115, cpu=.012, busy=.05, write=8)
        self.api = [P("node", sys_ + "shop-api.service", 310_000, 11, uid=1001, busy=.22, write=5) for _ in range(3)]
        self.worker = P("python3", sys_ + "shop-worker.service", 420_000, 6, uid=1001, cpu=.02, busy=.12, read=20, write=40)
        P("grafana", "/system.slice/docker-" + "4be1f7a90c2d" * 5 + "9e01.scope", 188_000, 17, uid=472, cpu=.008)
        P("prometheus", "/system.slice/docker-" + "a07c55d1e3b8" * 5 + "77f3.scope", 730_000, 15, uid=65534, cpu=.02, write=90)
        P("minio", "/system.slice/docker-" + "1f3a2b9c77e0" * 5 + "c4d2.scope", 260_000, 19, uid=1000, cpu=.006, busy=.03, read=30, write=30)
        self.runner = P("runner", sys_ + "ci-runner.service", 74_000, 12, uid=1002, cpu=.003)
        self.shell = P("bash", "/user.slice/user-1000.slice/session-12.scope", 5_600, uid=1000, cpu=.0001)

    def load(self, clock):
        """Visitors: quiet at night, busy at noon and in the evening."""
        h = clock / 3600 % 24
        base = .16 + .5 * math.exp(-((h - 12.5) / 3.4) ** 2) + .62 * math.exp(-((h - 20) / 2.3) ** 2)
        return base * random.uniform(.82, 1.18)

    def step(self, clock, short):
        """`short` is CPU time of programs that start and end between two samples, by group."""
        self.boot += STEP
        load = self.load(clock)
        self.programs = [p for p in self.programs if p.until is None or p.until > self.boot]
        want = {p: (p.cpu * random.uniform(.6, 1.5) + p.busy * load * random.uniform(.7, 1.35)) for p in self.programs}
        total = sum(want.values()) + sum(short.values())
        # There are only so many cores.
        squeeze = min(1, CORES * .985 / total) if total else 1
        by_group = {}
        disk_read = disk_write = 0
        for p, w in want.items():
            w *= squeeze
            p.c[0] += w * STEP * 100
            grow = load if p.busy else 1
            r, wr = p.read * STEP * grow * random.uniform(.3, 1.7), p.write * STEP * grow * random.uniform(.3, 1.7)
            p.c[1] += r
            p.c[2] += wr
            disk_read += r
            disk_write += wr
            g = by_group.setdefault(p.group, [0, 0, 0, 0])
            g[0] += w * STEP * 100
            g[1] += p.mem
            g[2] += r
            g[3] += wr
        for (group, parent), w in short.items():
            w *= squeeze
            by_group.setdefault(group, [0, 0, 0, 0])[0] += w * STEP * 100
            parent.c[3] += w * STEP * 100
        self.net[0] += 260 * load * STEP * random.uniform(.8, 1.2)
        self.net[1] += 1900 * load * STEP * random.uniform(.8, 1.2)
        # A disk that manages about 400 MiB per second.
        use = min((disk_read + disk_write) / STEP / 400_000, 1)
        self.disk[0] += use * STEP * 100
        self.disk[1] += disk_read
        self.disk[2] += disk_write
        s = self.system
        work = total * squeeze * STEP * 100
        s[0] += work * .82
        s[2] += work * .18
        s[6] += .004 * load * CORES * STEP * 100
        s[4] += use * .5 * STEP * 100
        s[3] += max(CORES * STEP * 100 - work, 0)
        s[9] += random.randint(3, 30) + sum(short.values()) * 400
        used = 1_900_000 + sum(p.mem for p in self.programs)
        s[8], s[10], s[11], s[12], s[13] = CORES, TOTAL, max(TOTAL - used, 300_000), 8 << 20, 8 << 20
        s[14] += max(total / CORES - .55, 0) * .8 * STEP * 1e6 if total < CORES else .93 * STEP * 1e6
        tight = max(used / TOTAL - .93, 0) * 6
        s[15] += min(tight, .8) * STEP * 1e6
        s[16] += min(tight, .8) * .6 * STEP * 1e6
        s[17] += min(use * 1.15, .97) * STEP * 1e6
        s[18] += min(use * .7, .9) * STEP * 1e6
        for g, v in by_group.items():
            t = self.groups.setdefault(g, [0, 0, 0, 0])
            for i in (0, 2, 3):
                t[i] += v[i]
            t[1] = v[1]
        for g in self.groups:
            if g not in by_group:
                self.groups[g][1] = 0

    def snapshot(self, wall):
        boot = int(self.boot * 1000)
        rows = {(p.pid, p.start): (p.name, p.group, (int(p.c[0]), int(p.mem), int(p.c[1]), int(p.c[2]), p.threads, p.parent, p.uid, int(p.c[3]))) for p in self.programs}
        byname = lambda d: {(xxh64(n.encode()), 0): (n, "", v) for n, v in d.items()}
        groups = byname({g: (int(v[0]), int(v[1] * .8), int(v[2]), int(v[3]), -1, -1, -1, -1) for g, v in self.groups.items() if g != "/"})
        d, n = self.disk, self.net
        devices = byname({"disk:nvme0n1": (int(d[0]), -1, int(d[1]), int(d[2]), -1, -1, -1, -1), "net:eth0": (-1, -1, int(n[0]), int(n[1]), -1, -1, -1, -1)})
        return ((wall, boot, boot), [int(x) for x in self.system], (rows, groups, devices))


def events(m, clock, day, short):
    """What goes wrong, by local time of day in seconds."""
    at = lambda h, mi: abs(clock - (h * 3600 + mi * 60)) < STEP / 2
    during = lambda h, mi, long: 0 <= clock - (h * 3600 + mi * 60) < long * 60
    sys_ = "/system.slice/"
    # The nightly backup reads everything.
    if at(2, 30):
        Program(m, "restic", sys_ + "backup.service", 610_000, 16, cpu=1.7, read=290_000, write=52_000, until=m.boot + 23 * 60)
    # One worker leaks until the kernel ends it.
    leak = m.api[1]
    if during(14, 0, 205):
        leak.mem += 19_500 * random.uniform(.4, 1.6)
    if during(16, 55, 30):
        leak.cpu = .9
    if at(17, 25):
        m.programs.remove(leak)
        m.api[1] = Program(m, "node", sys_ + "shop-api.service", 240_000, 11, uid=1001, busy=.22, write=5)
    # Builds, one of them of many programs that are gone before anyone looks.
    for h, mi, long, jobs in [(9, 42, 4, 5), (11, 17, 9, 9), (15, 31, 5, 6), (18, 8, 3, 5)]:
        if at(h, mi):
            Program(m, "cargo", sys_ + "ci-runner.service", 190_000, 9, parent=m.runner.pid, uid=1002, cpu=.12, read=900, write=2_000, until=m.boot + long * 60)
        if during(h, mi, long) and int(clock) % 20 < STEP:
            for _ in range(jobs):
                Program(m, "rustc", sys_ + "ci-runner.service", random.randint(260_000, 900_000), 8, parent=m.runner.pid, uid=1002, cpu=random.uniform(.6, 1.1), write=4_000, until=m.boot + random.choice([20, 30, 40]))
    if during(21, 47, 6):
        short[(sys_ + "ci-runner.service", m.runner)] = 7.1 * random.uniform(.9, 1.1)
    # Cleaning up a large table.
    if at(5, 12):
        Program(m, "postgres", sys_ + "postgresql.service", 260_000, parent=m.postgres[0].parent, uid=113, cpu=.85, read=61_000, write=74_000, until=m.boot + 11 * 60)
    # Somebody looks for something.
    if at(13, 21):
        Program(m, "rg", "/user.slice/user-1000.slice/session-12.scope", 88_000, 8, parent=m.shell.pid, uid=1000, cpu=5.2, read=310_000, until=m.boot + 50)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("dir")
    a.add_argument("--hours", type=float, default=48)
    a.add_argument("--end", type=int, default=int(time.time() * 1000))
    a.add_argument("--seed", type=int, default=7)
    o = a.parse_args()
    random.seed(o.seed)
    os.makedirs(o.dir + "/raw", mode=0o700)
    steps = int(o.hours * 3600 / STEP)
    wall = o.end - steps * STEP * 1000
    zone = time.localtime(o.end / 1000).tm_gmtoff
    m = Machine(3 * 86400 + 4711)
    out = Series(o.dir + "/raw", "00000000-0000-4000-8000-000000000000")
    block = Block()
    for i in range(steps):
        wall += STEP * 1000
        clock = (wall / 1000 + zone) % 86400
        short = {}
        events(m, clock, 0, short)
        m.step(clock, short)
        block.add(m.snapshot(wall))
        if block.count == 6:
            out.append(block)
            block = Block()
    if block.count:
        out.append(block)


if __name__ == "__main__":
    main()
