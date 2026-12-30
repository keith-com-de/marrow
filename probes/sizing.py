"""Sizing probe: the same process history in four encodings. Not product code.

Samples /proc for one minute, encodes every sample completely (names, parents,
arrivals, exits, timestamps) and decodes the block format again to prove that
nothing is lost. Prints sizes in bytes.
"""
import json, os, sqlite3, struct, tempfile, time, zlib
N, DT, PER_BLOCK = 24, 2.5, 6

def snap():
    out = {}
    for p in filter(str.isdigit, os.listdir('/proc')):
        try: s = open(f'/proc/{p}/stat', 'rb').read()
        except OSError: continue
        r = s.rindex(b')'); f = s[r + 2:].split()
        rd = wr = -1                                   # -1: not permitted
        try:
            for l in open(f'/proc/{p}/io'):
                if l.startswith('read_bytes'): rd = int(l.split()[1])
                if l.startswith('write_bytes'): wr = int(l.split()[1])
        except OSError: pass
        out[(int(p), int(f[19]))] = (int(f[11]) + int(f[12]), int(f[21]), rd, wr, int(f[17]), int(f[1]), s[s.index(b'(') + 1:r])
    return out

def uv(x):
    b = bytearray()
    while x > 127: b.append(x & 127 | 128); x >>= 7
    b.append(x); return bytes(b)
def zz(x): return uv(x << 1 if x >= 0 else (-x << 1) - 1)

def block(samples):
    """First sample complete, the rest as differences. Readable alone."""
    o = bytearray(uv(len(samples))); prev = {}; names = {}; pt = 0
    for t, s in samples:
        o += zz(t - pt); pt = t
        gone = sorted(prev.keys() - s.keys()); new = sorted(s.keys() - prev.keys())
        diff = sorted(k for k in s.keys() & prev.keys() if s[k] != prev[k])
        for keys, full in ((gone, None), (new, True), (diff, False)):
            o += uv(len(keys)); last = 0
            for k in keys:
                o += zz(k[0] - last) + uv(k[1]); last = k[0]
                if full is None: continue
                old = prev.get(k, (0,) * 6 + (b'',))
                for j in range(6): o += zz(s[k][j] - old[j])
                nm = s[k][6]
                if nm in names: o += uv(names[nm])
                else: names[nm] = len(names) + 1; o += uv(0) + uv(len(nm)) + nm
        prev = s
    return zlib.compress(bytes(o), 6)

def unblock(z):
    b = zlib.decompress(z); i = 0
    def u():
        nonlocal i
        x = n = 0
        while True:
            c = b[i]; i += 1; x |= (c & 127) << n; n += 7
            if c < 128: return x
    def sz():
        x = u(); return -((x + 1) >> 1) if x & 1 else x >> 1
    out = []; prev = {}; names = []; t = 0
    for _ in range(u()):
        t += sz(); s = dict(prev)
        for kind in range(3):
            last = 0
            for _ in range(u()):
                last += sz(); k = (last, u())
                if kind == 0: del s[k]; continue
                old = prev.get(k, (0,) * 6 + (b'',)); v = tuple(old[j] + sz() for j in range(6)); r = u()
                if r == 0: n = u(); names.append(b[i:i + n]); i += n; r = len(names)
                s[k] = v + (names[r - 1],)
        out.append((t, s)); prev = s
    return out

S = []; t0 = time.time()
for i in range(N):
    S.append((int(time.time() * 1000), snap())); time.sleep(max(0, t0 + (i + 1) * DT - time.time()))

fixed = sum(8 + sum(struct.calcsize('<IQQQqqIII16s') for _ in s) for _, s in S)
blocks = [block(S[i:i + PER_BLOCK]) for i in range(0, N, PER_BLOCK)]
assert [x for z in blocks for x in unblock(z)] == S, 'round trip failed'

def rows(only_changed):
    d = tempfile.mkdtemp(); p = d + '/a.db'; c = sqlite3.connect(p); ids = {}; prev = {}
    c.execute('create table p(id integer primary key, pid, start, name)')
    c.execute('create table s(t integer, id integer, cpu, rss, rd, wr, thr, ppid, gone, primary key(t,id)) without rowid')
    for t, s in S:
        for k, v in sorted(s.items()):
            if (k, v[6]) not in ids: ids[(k, v[6])] = len(ids) + 1; c.execute('insert into p values(?,?,?,?)', (len(ids), *k, v[6]))
            if only_changed and prev.get(k) == v: continue
            c.execute('insert into s values(?,?,?,?,?,?,?,?,0)', (t, ids[(k, v[6])], *v[:6]))
        for k in prev.keys() - s.keys(): c.execute('insert into s values(?,?,0,0,0,0,0,0,1)', (t, ids[(k, prev[k][6])]))
        prev = s
    c.commit(); c.execute('vacuum'); c.close(); z = os.path.getsize(p); os.remove(p); os.rmdir(d); return z

ch = [sum(1 for k, v in S[i][1].items() if S[i - 1][1].get(k) != v) for i in range(1, N)]
print(json.dumps({'samples': N, 'seconds_between': DT, 'processes_last': len(S[-1][1]),
  'arrivals': sum(len(S[i][1].keys() - S[i - 1][1].keys()) for i in range(1, N)), 'changed_avg': round(sum(ch) / len(ch), 1),
  'bytes': {'fixed rows': fixed, 'sqlite, every process': rows(False), 'sqlite, changed processes': rows(True), 'compressed blocks of 6 samples': sum(map(len, blocks))},
  'block_sizes': [len(b) for b in blocks]}, indent=1))
