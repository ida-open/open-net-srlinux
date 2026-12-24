from dlib import *
print('### 4 Rest, V aendert, K verwirft und uebernimmt')
for l, c in (('nur neuer Eintrag', [f'set / {T1} 51 description rest']), ('neu, geaendert, geloescht', [f'set / {T1} 51 description rest', f'set / {T1} 50 description rest50', f'delete / {T1} 53'])):
    print(' ', l, fresh(), 'Rest', repr(rest(*c)), NM(), '| V:', gset(v, upd=[(S(20) + '/description', 'v20'), (S(50) + '/description', 'v50'), (S(55), {'description': 'v55'})]), desc())
    a = SC('k', M); print('    diff vorher', short(a.do('diff flat'), 300)); print('    discard stay', short(a.do('discard stay', 2), 150), '| diff', repr(a.do('diff flat')), '| K sieht im Entwurf', short(a.do('info flat / acl acl-filter t1 type ipv4', 2), 420))
    a.do(f'set / {T1} 52 description auftrag'); print('    diff vor commit', short(a.do('diff flat'), 200), '| commit', short(a.do('commit now', 3), 150), '->', desc(), NM(), flush=True); a.kill()
