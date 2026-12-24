from dlib import *
print('### 3 Rest, dann Leserecht weg, neue Sitzung, discard stay')
D = lambda n, m='READ': rule(f'd{n}', S(n), 'DENY', mode=m, user='k')
K = {'neuer Eintrag 51': ([f'set / {T1} 51 description rest'], [D(51)]), 'geaenderter Eintrag 50': ([f'set / {T1} 50 description rest'], [D(50)]), 'geloeschter Eintrag 53': ([f'delete / {T1} 53'], [D(53)]),
     '51 verborgen, 54 sichtbar': ([f'set / {T1} 51 description rest', f'set / {T1} 54 description rest'], [D(51)]), '51 nur Schreiben verboten': ([f'set / {T1} 51 description rest'], [D(51, 'WRITE')]),
     '51, ganzer Filter verborgen': ([f'set / {T1} 51 description rest'], [rule('df', '/acl', 'DENY', user='k')])}
for l, (c, d) in K.items():
    for cls in (SC, TC) if l.startswith('neuer') else (SC,):
        g = fresh(); b = desc(); r = rest(*c); q = NM(); p = rot(pol(*d)); a = cls('k', M); x = short(a.do('diff flat', 2), 160); o = short(a.do('discard stay', 3), 330); y = short(a.do('diff flat', 2), 160); z = short(a.do(f'set / {T1} 52 description x', 2), 90) if cls is TC else ''; a.kill()
        same = desc() == b; rot(P); print(f'  {l} ({cls.__name__}, {g}, Policy {p}): Rest {q} {r!r}\n     diff {x!r} | discard stay {o!r}\n     danach diff {y!r} {z!r} | Geraet unveraendert {same} | Entwurf mit Recht: {rest("diff flat")!r} {NM()}', flush=True)
