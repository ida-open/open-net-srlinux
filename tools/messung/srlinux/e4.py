from elib import *
import pty, fcntl, termios, struct, signal
OKS = (OKTXT, 'Nothing to discard. Starting new transaction.')
def ipt(op, pt):
    for ch, o in (('INPUT', 'dport 22 --sport'), ('OUTPUT', 'sport 22 --dport')): subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'iptables', op, ch, '-p', 'tcp', *f'--{o} {pt} -j DROP'.split()], check=True)
class Ohne(RAW):
    name = 'OHNE Terminal, Ausgabe nachschieben'; PUSH = b'info from state / interface *\n'
    def __init__(s): super().__init__(); s.w(M.encode() + b'\n'); time.sleep(1.5)
    def cmd(s, x): s.w(x.encode() + b'\n'); return ''
    def discard(s, t=8):
        s.w(b'discard stay\n' + s.PUSH); b = b''; e = time.monotonic() + t
        while time.monotonic() < e:
            b += s.rd(.05)
            if any(o.encode() + b'\n' in b.replace(b'\r', b'') for o in OKS): return True, b
            if s.p.poll() is not None: return False, b + s.rd(.3) + b' [ENDE]'
        return False, b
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
def val(t): r = cfg(N, f'/ system ssh-server mgmt timeout {t}'); time.sleep(5); return r
def frei(a, lim=110):
    while time.monotonic() - a < lim:
        if gset(v, upd=[(S(20) + '/description', 'V-danach')], t=5) == 'ok': return f'FREI nach {time.monotonic()-a:.0f}s'
        time.sleep(1)
    return f'NICHT FREI nach {lim}s'
pl = pz.AuthorizationPolicy(); pl.rules.extend([r for r in P.rules if r.id != 'd59']); rot(pl); cfg(N, '/ system configuration idle-timeout 10')
print('Rest fuer 10 Minuten:', repr(shot('k', 'enter candidate private exclusive name rest10', f'set / {T1} 59 description rest10')), NM0(), time.strftime('%T'), flush=True)
for W in (Mit, Ohne):
    print('######', W.name); fresh(); a = W(); i = sid(); print('  Start', getattr(a, 'open', b'')[-230:], i); assert i
    R = []; stop = threading.Event()
    def loop(c, w):
        while not stop.is_set(): R.append((time.monotonic(), gset(c, upd=[(S(20) + '/description', 'luecke-' + w)], t=8)))
    th = [threading.Thread(target=loop, args=x) for x in ((v, 'v'), (k, 'k'))]; [t.start() for t in th]; good = n = 0; L = []; bad = b''; t0 = time.monotonic()
    while time.monotonic() - t0 < 30:
        a.cmd(f'set / {T1} 51 description runde{n}'); s = time.monotonic(); o, b = a.discard(); L.append(time.monotonic() - s); good += o; n += 1
        if not o: bad = b[-300:]; break
    same = sid() == i; stop.set(); [t.join() for t in th]; print(f'  Luecke: {n} Runden, rechtzeitig bestaetigt {good}, Dauer {min(L):.2f} bis {max(L):.2f}s, Sitzung gleich {same}, Versuche {len(R)}, erfolgreich {sum(r == "ok" for _, r in R)} {bad}', flush=True); a.kill(); time.sleep(1)
    for l, c in (('ganz', [51]), ('teils', [51, 54])):
        fresh(); rest(*[f'set / {T1} {x} description rest' for x in c]); rot(pol(rule('d', S(51), 'DENY', user='k'))); a = W(); s = time.monotonic(); o, b = a.discard(); print(f'  Rest {l} verborgen: bestaetigt {o} nach {time.monotonic()-s:.2f}s, Antwort {b[-420:]!r}', flush=True); a.kill(); time.sleep(.5); print('    liegt noch', NM())
    fresh(); val(10); a = W(); a.cmd(f'set / {T1} 51 description netz'); time.sleep(.5); i = sid(); pt = re.search(r':(\d+)\s+\S+:22\b', subprocess.run(f'ss -tnp | grep pid={a.p.pid},', shell=True, capture_output=True, text=True).stdout).group(1); ipt('-I', pt); t = time.monotonic(); a.kill(); print('  Netz weg', i, frei(t), NM(), desc(), flush=True); ipt('-D', pt)
    fresh(); a = W(); a.cmd(f'set / {T1} 51 description halt'); time.sleep(.5); i = sid(); t = time.monotonic(); a.p.send_signal(signal.SIGSTOP); f = frei(t); a.w(b'commit now\r' if W is Mit else b'commit now\n'); a.p.send_signal(signal.SIGCONT); time.sleep(3); print('  STOP', i, f, '| nach CONT', a.rd(2)[-90:], a.p.poll(), desc(), 'Sitzung', sid(), flush=True); a.kill(); fresh(); val(0)
