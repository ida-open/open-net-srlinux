from dlib import *
class T3(TC):
    def wait(s, t, mark):
        b = b''; e = time.monotonic() + t; last = time.monotonic()
        while time.monotonic() < e:
            d = s.p.stdout.read()
            if d:
                b += d; last = time.monotonic()
                if b'\x1b[6n' in d: s.p.stdin.write(b'\x1b[1;1R'); s.p.stdin.flush()
            elif s.p.poll() is not None: b += b' [SITZUNG ENDE]'; break
            elif b and time.monotonic() - last > .8: break
            time.sleep(.01)
        return re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', b.decode(errors='replace')).strip()
print('### 3 mit Terminal, Rueckfrage mit y beantwortet')
for l, d in (('Gegenprobe mit Recht', None), ('51 verborgen', rule('d', S(51), 'DENY', user='k'))):
    for abort in ((False,) if not d else (False, True)):
        fresh(); rest(f'set / {T1} 51 description rest'); print(' ', l, NM(), rot(pol(d) if d else P)); a = T3('k', M); y = a.do('y'); i = sid(); print('    offen, Sitzung', i, short(y, 90)); 
        for c in ('diff flat', 'discard stay') if abort else ('diff flat', 'discard stay', 'diff flat', f'set / {T1} 52 description auftrag', 'diff flat', 'commit now'): print(f'    {c}: {short(a.do(c), 260)!r} Sitzung {sid()}')
        if abort: a.kill(); time.sleep(1); print('    Connector trennt nach dem Fehler: V', gset(v, upd=[(S(20) + '/description', 'visible')]), end=' ')
        print('    ->', desc(), NM(), flush=True); a.kill()
fresh()
