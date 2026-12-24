"""Sitzung mit Terminal und cli-engine basic, wie ein Connector sie führt: ein Befehl, warten bis zum Prompt."""
from elib import *
import pty, fcntl, termios, struct, signal
OKS = (OKTXT, 'Nothing to discard. Starting new transaction.')
class Mit(RAW):
    name = 'MIT Terminal, basic'; PR = re.compile(rb'\n--\{[^\n]*\}--\[[^\n]*\]--\nA:k@\S+# $')
    def __init__(s):
        m, sl = pty.openpty(); fcntl.ioctl(sl, termios.TIOCSWINSZ, struct.pack('HHHH', 50, 250, 0, 0)); import tty; tty.setraw(sl)
        s.p = subprocess.Popen(SSHO + ['-tt', f'k@{h}'], stdin=sl, stdout=sl, stderr=sl, start_new_session=True); os.close(sl); os.set_blocking(m, False); s.m = m; s.all = b''
        s.p.stdin = os.fdopen(os.dup(m), 'wb', buffering=0); s.p.stdout = os.fdopen(m, 'rb', buffering=0); s.rd(6, quiet=1.5); s.w(b'environment cli-engine type basic\r'); s.start = s.rd(3, quiet=.8); s.w(M.encode() + b'\r'); b = s.rd(3, quiet=.6)
        if b'Are you sure?' in b: s.w(b'y\r'); b += s.rd(4, quiet=.6)
        s.open = b
    def rd(s, *a, **k):
        try: return super().rd(*a, **k)
        except OSError: return b' [ENDE]'
    def cmd(s, x, t=8):
        s.w(x.encode() + b'\r'); b = b''; e = time.monotonic() + t
        while time.monotonic() < e:
            b = (b + s.rd(.03)).replace(b'\r\n', b'\n')
            if s.PR.search(b): break
        return b
    def discard(s, t=8):
        b = s.cmd('discard stay', t); q = s.PR.search(b); return bool(q) and b[:q.start()].removeprefix(b'discard stay\n') in [o.encode() + b'\n' for o in OKS], b
def nur(s, x, t=8):
    """Antwort ohne Echo und Prompt; None, wenn der Prompt ausbleibt"""
    b = s.cmd(x, t); q = s.PR.search(b)
    return b[:q.start()].removeprefix(x.encode() + b'\n').decode(errors='replace').strip('\n') if q else None

def ipt(op, pt):
    for ch, o in (('INPUT', 'dport 22 --sport'), ('OUTPUT', 'sport 22 --dport')): subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'iptables', op, ch, '-p', 'tcp', *f'--{o} {pt} -j DROP'.split()], check=True)
def frei(a, lim=110):
    while time.monotonic() - a < lim:
        if gset(v, upd=[(S(20) + '/description', 'V-danach')], t=5) == 'ok': return f'FREI nach {time.monotonic()-a:.0f}s'
        time.sleep(1)
    return f'NICHT FREI nach {lim}s'
