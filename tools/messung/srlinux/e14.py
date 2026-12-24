"""Genaue Antworten auf commit (Terminal, basic): gelungen, nichts zu übernehmen, abgewiesen, Recht inzwischen entzogen."""
from tlib import *
B = 'acl interface ethernet-1/2.0'
FAELLE = (('gelungen', [f'set / {T1} 51 description neu'], None),
          ('nichts zu übernehmen', [], None),
          ('abgewiesen, Filter fehlt', [f'set / {B} interface-ref interface ethernet-1/2 subinterface 0', f'set / {B} input acl-filter gibtsnicht type ipv4'], None),
          ('Schreibrecht nach dem Füllen entzogen', [f'set / {T1} 51 description neu'], rule('w', S(51), 'DENY', mode='WRITE', user='k')),
          ('Leserecht nach dem Füllen entzogen', [f'set / {T1} 51 description neu'], rule('r', S(51), 'DENY', user='k')))
print('### Antworten auf commit')
for ende in ('commit stay', 'commit now'):
    for l, c, d in FAELLE:
        fresh(); a = Mit(); vor = desc(); f = [nur(a, x) for x in ['discard stay'] + c]
        if d: rot(pol(d))
        a.w(ende.encode() + b'\r'); b = a.rd(5, quiet=1.2).replace(b'\r\n', b'\n'); time.sleep(.3)
        print(f'  {ende} | {l} | füllen {[x for x in f[1:] if x]}\n     {b!r}\n     Sitzung lebt {a.p.poll() is None}, Gerät geändert {desc() != vor}, Entwürfe {NM()}', flush=True); a.kill(); time.sleep(.5)
fresh()
