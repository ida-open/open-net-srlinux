from elib import *
def gs():
    r = k.get('/system/configuration/session', 'ALL'); return short(r, 260)
for rem in (None, 'sr_cli', 'sr_cli -d'):
    fresh(); rest(f'set / {T1} 51 description rest'); print(f'### ohne Terminal, {rem or "Shell"}'); a = RAW(rem); a.rd(1.5); a.w(M.encode() + b'\n'); t = time.monotonic(); f = None
    while time.monotonic() - t < 6:
        m = gs()
        if 'netk' in m: f = time.monotonic() - t; break
    print('  1 Sitzung ueber gNMI als K:', f and round(f, 2), m, '| Admin', sess()[:110], '| Ausgabe bis jetzt', a.all[-200:])
    a.w(b'discard stay\n'); b = a.rd(3); print('  2 nach discard stay, Eingabe offen:', b[-200:])
    for c in ('info flat from running / system aaa', 'info detail flat from running / system', 'info from state / system'):
        a.w(c.encode() + b'\n'); t = time.monotonic(); b = a.rd(6, until=OKTXT.encode()); print(f'    + {c}: {len(b)} Byte in {time.monotonic()-t:.1f}s, Bestaetigung {OKTXT.encode() in b}', b[:90]); 
        if OKTXT.encode() in a.all: break
    a.eof(); b = a.rd(6); print('    nach EOF:', len(b), 'Byte, Bestaetigung insgesamt', OKTXT.encode() in a.all, '| Laenge gesamt', len(a.all), b[-120:], flush=True); a.kill()
fresh()
