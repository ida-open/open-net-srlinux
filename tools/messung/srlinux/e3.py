from elib import *
print('### 3 Terminal, cli-engine basic: genaue Texte'); D = lambda n: rule(f'd{n}', S(n), 'DENY', user='k')
for l, c, d in (('kein Rest', [], []), ('Rest, Recht da', [f'set / {T1} 51 description rest'], []), ('Rest ganz verborgen', [f'set / {T1} 51 description rest'], [D(51)]), ('Rest teils verborgen', [f'set / {T1} 51 description rest', f'set / {T1} 54 description rest'], [D(51)])):
    fresh(); c and rest(*c); rot(pol(*d)); a = RAW(tty=True); a.rd(6, until=b'# ', quiet=1.5); print(' ##', l)
    for x in ('environment cli-engine type basic', 'environment prompt "NETK> "', M) + (('y',) if c else ()) + ('discard stay', f'set / {T1} 52 description x', 'discard now'):
        a.w(x.encode() + b'\r'); b = a.rd(4, quiet=.7); print(f'   {x[:44]}: {b!r}'[:700], flush=True)
    a.kill(); time.sleep(.3)
fresh()
