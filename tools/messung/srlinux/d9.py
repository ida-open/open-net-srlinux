from dlib import *
class T2(TC):
    def wait(s, t, mark):
        b = b''; e = time.monotonic() + t; last = time.monotonic(); q = 0
        while time.monotonic() < e:
            d = s.p.stdout.read()
            if d:
                b += d; last = time.monotonic()
                if b'\x1b[6n' in d: s.p.stdin.write(b'\x1b[1;1R'); s.p.stdin.flush()
            elif s.p.poll() is not None: b += b' [SITZUNG ENDE]'; break
            elif b and time.monotonic() - last > s.q:
                x = re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]', b'', b).rstrip()
                if x.endswith(b':') and q < 3: q += 1; s.p.stdin.write(b'q'); s.p.stdin.flush(); last = time.monotonic(); continue
                break
            time.sleep(.01)
        return re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', b.decode(errors='replace')).strip()
    q = .8
Q = sys.argv[4]
if Q == '2':
    print('### 2 mit Terminal'); fresh(); a = T2('k', M); i = sid(); assert i, a.out; a.q = .25; R = []; stop = threading.Event()
    def loop(c, w):
        while not stop.is_set(): R.append((time.monotonic(), gset(c, upd=[(S(20) + '/description', 'luecke-' + w)], t=8)))
    th = [threading.Thread(target=loop, args=x) for x in ((v, 'v'), (k, 'k'))]; [t.start() for t in th]; good = n = inn = 0; t0 = time.monotonic(); bad = []
    while time.monotonic() - t0 < 40:
        a.do(f'set / {T1} 51 description runde{n}'); s = time.monotonic(); o = a.do('discard stay'); e = time.monotonic(); inn += sum(s <= t <= e for t, _ in list(R)); ok = 'Starting new transaction' in o; good += ok; n += 1
        if not ok: bad.append(short(o, 90))
    same = sid() == i; stop.set(); [t.join() for t in th]
    print(f'  {n} Runden, bestaetigt {good}, andere {bad[:3]}, Sitzung gleich {same}; Versuche {len(R)}, waehrend discard stay {inn}, erfolgreich {sum(r == "ok" for _, r in R)}, Fehlerarten {sorted({r[:70] for _, r in R})}'); a.do('discard now'); a.kill(); print('  Gegenprobe V', gset(v, upd=[(S(20) + '/description', 'visible')]), desc())
else:
    print('### 3 mit Terminal')
    for l, d in (('Gegenprobe mit Recht', None), ('51 verborgen', rule('d', S(51), 'DENY', user='k'))):
        fresh(); rest(f'set / {T1} 51 description rest'); print(' ', l, NM(), rot(pol(d) if d else P)); a = T2('k', M); print('    oeffnen:', short(a.out[0], 200), '| Sitzung', sid())
        for c in ('diff flat', 'discard stay', 'diff flat', f'set / {T1} 52 description auftrag', 'commit now'): print(f'    {c}: {short(a.do(c), 260)!r}')
        print('    ->', desc(), NM(), 'Sitzung', sid(), flush=True); a.kill()
fresh()
