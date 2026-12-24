from dlib import *
import signal
def val(t):
    r = cfg(N, f'/ system ssh-server mgmt timeout {t}'); time.sleep(5); return r
def frei(a, limit):
    r = ''
    while time.monotonic() - a < limit:
        r = gset(v, upd=[(S(20) + '/description', 'V-danach')], t=5)
        if r == 'ok': return f'FREI nach {time.monotonic()-a:.0f}s'
        time.sleep(1)
    return f'NICHT FREI nach {time.monotonic()-a:.0f}s'
def halt(l, a, limit, late=True):
    i = sid(); t = time.monotonic(); a.p.send_signal(signal.SIGSTOP); f = frei(t, limit)
    if late: a.p.stdin.write(b'commit now\n'); a.p.stdin.flush()
    print(f'  {l} (Sitzung {i}): {f} | Geraet', desc(), NM()); a.p.send_signal(signal.SIGCONT); time.sleep(3); o = short(a.read(3, 1), 200); time.sleep(1)
    print('    nach CONT mit wartendem commit:', repr(o), 'Prozess beendet', a.p.poll(), '->', desc(), 'Sitzung', sid(), flush=True)
    if sid(): cli(N, f'tools system configuration session {sid()} clear')
    a.kill()
Q = sys.argv[4]
if Q == '5':
    print('### 5 Prozess angehalten, SSH-Wert 10'); fresh(); print('  Wert', val(10)); a = SC('k', M, f'set / {T1} 51 description angehalten'); halt('STOP', a, 100)
    print('  naechster Lauf:', shot('k', M, 'discard stay', 'diff flat'), NM())
else:
    print('### 6 Wert bei offener Verbindung aendern')
    for old, new, lim in ((0, 10, 80), (10, 0, 80)):
        fresh(); val(old); a = SC('k'); r = val(new); alive = a.p.poll() is None; o = [short(a.do(c), 100) for c in (M, f'set / {T1} 51 description alt{old}')]
        print(f'  {old} -> {new} ({r}): Verbindung lebt {alive}, {o}'); halt(f'STOP nach Aenderung {old}->{new}', a, lim)
    fresh(); val(0); r = cfg(N, '/ system ssh-server mgmt timeout 10'); t = time.monotonic(); s = []
    while time.monotonic() - t < 8: x = shot('k', 'info flat from running / system name'); s.append((round(time.monotonic() - t, 1), x[:50])); time.sleep(.2)
    print('  Anmeldungen nach Aenderung:', s[:4], '...', s[-1:])
