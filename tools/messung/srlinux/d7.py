from dlib import *
print('### 7 system configuration idle-timeout 1 Minute'); D = pol(rule('d51', S(51), 'DENY', user='k'))
def weg(limit=200):
    t = time.monotonic()
    while time.monotonic() - t < limit:
        if 'netk' not in NM(): return f'Rest weg nach {time.monotonic()-t:.0f}s'
        time.sleep(3)
    return f'Rest noch da nach {limit}s'
Q = sys.argv[4]
if Q in 'ab':
    fresh(); print('  Wert', cfg(N, '/ system configuration idle-timeout 1')); rest(f'set / {T1} 51 description rest'); print('  Rest', NM(), 'verboten' if Q == 'a' else 'lesbar', rot(D if Q == 'a' else P)); print('  ', weg()); rot(P); print('   mit Recht: diff', repr(rest('diff flat')), desc(), flush=True)
else:
    fresh(); print('  Wert', cfg(N, '/ system configuration idle-timeout 1')); a = SC('k', M, f'set / {T1} 51 description offen'); i = sid(); print('  offene, untaetige Sitzung', i, ':', weg(150)); print('   Sitzung noch exklusiv', sid() == i, '| diff', repr(a.do('diff flat', 2)), '| V', gset(v, upd=[(S(20) + '/description', 'visible')])[:90], '| commit', repr(short(a.do('commit now', 3), 150)), desc(), flush=True); a.kill()
cfg(N, 'delete / system configuration idle-timeout')
