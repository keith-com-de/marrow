import pty,os,time,fcntl,termios,struct,select,sys,signal
def run(cmd,secs):
    pid,fd=pty.fork()
    if pid==0:
        os.environ.update(TERM='xterm-256color',COLORTERM='truecolor',LANG='C.UTF-8'); os.execvp(cmd[0],cmd)
    fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',40,140,0,0))
    out=0;base=None;t0=time.time()
    def st():
        s=open(f'/proc/{pid}/stat').read();f=s[s.rindex(')')+2:].split();return int(f[11])+int(f[12])
    def sw(): return sum(int(l.split()[1]) for l in open(f'/proc/{pid}/status') if 'ctxt' in l)
    while time.time()-t0<secs:
        r,_,_=select.select([fd],[],[],.2)
        if r:
            try: out+=len(os.read(fd,65536))
            except OSError: break
        if base is None and time.time()-t0>4: base=(st(),time.time(),out,sw())
    e=(st(),time.time(),out,sw()); rss=[l.split()[1] for l in open(f'/proc/{pid}/status') if l.startswith('VmRSS') or l.startswith('VmHWM')]
    d=e[1]-base[1]; print('window s %.1f, cpu ticks %d, output bytes %d, switches %d'%(d,e[0]-base[0],e[2]-base[2],e[3]-base[3])); print(cmd[0].split('/')[-1],'cpu%% %.2f'%(100*(e[0]-base[0])/100/d),'HWM,RSS kB',rss,'bytes/s %d'%((e[2]-base[2])/d),'switches/s %.1f'%((e[3]-base[3])/d))
    os.kill(pid,signal.SIGTERM); time.sleep(.3); os.close(fd)
run(sys.argv[2:],float(sys.argv[1]))
