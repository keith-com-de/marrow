"""What one appended block a minute costs, by how often it is synced. Needs root.
usage: sync.py MINUTES FILE_SYSTEM..."""
import os, subprocess, sys, time
BLOCK = 10_600
EVERY = [1, 5, 10, 0]  # sync every n blocks, 0 = never
minutes, kinds = int(sys.argv[1]), sys.argv[2:]
run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True).stdout.strip()
jobs = []
for kind in kinds:
    for every in EVERY:
        at = f'/mnt/{kind}-{every}'; image = at + '.img'
        os.makedirs(at)
        with open(image, 'wb') as f: f.truncate(1 << 30)
        run(f'mkfs.{kind}', *(['-F'] if kind == 'ext4' else []), image)
        loop = run('losetup', '--show', '-f', image)
        run('mount', loop, at)
        run('sync')
        r, w = os.pipe()
        jobs.append((kind, every, at, os.path.basename(loop), r, w))
def sectors(loop): return int(open(f'/sys/block/{loop}/stat').read().split()[6])
time.sleep(40)
before = [sectors(j[3]) for j in jobs]
for kind, every, at, loop, r, w in jobs:
    if os.fork() == 0:
        for i in range(minutes):
            fd = os.open(at + '/x.seg', os.O_WRONLY | os.O_CREAT | os.O_APPEND)
            os.write(fd, os.urandom(BLOCK))
            if every and (i + 1) % every == 0: os.fdatasync(fd)
            os.close(fd)
            time.sleep(60)
        own = [l for l in open('/proc/self/io') if l.startswith('write_bytes')][0].split()[1]
        os.write(w, own.encode()); os._exit(0)
for _ in jobs: os.wait()
print(run('uname', '-r'), f'{minutes} blocks of {BLOCK} bytes, one a minute')
print('file system  synced every   write_bytes/day   disk/day')
for (kind, every, at, loop, r, w), b in zip(jobs, before):
    own = int(os.read(r, 99)); disk = (sectors(loop) - b) * 512
    day = 1440 / minutes / 1e6
    print(f'{kind:11}  {every or "never":>12}   {own * day:11.1f} MB   {disk * day:5.1f} MB')
