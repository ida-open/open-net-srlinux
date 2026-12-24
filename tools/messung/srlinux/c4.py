from clilib import *
i = sid(); print('  haengende Sitzung', i, '| root trennt:', short(cli(N, f'tools system configuration session {i} disconnect'), 150) if i else '', '|', sess()[:150])
print('### ueberlebt ein privater Entwurf das Sitzungsende?')
v.rotate(P)
for u in ('k', 'v'): print(f'  Alt {u}:', shot(u, 'enter candidate private', 'diff flat', 'discard now'))
for m in ('private', 'private exclusive', 'private name kq', 'private name kq exclusive'):
    a = shot('k', f'enter candidate {m}', f'set / {T1} 51 description rest')
    print(f'  K {m}: fuellen und Ende [{a}] | Sitzungen [{sess()[:100].strip()}] | K wieder private: {shot("k", "enter candidate " + m, "diff flat")!r} | V {m}: {shot("v", "enter candidate " + m, "diff flat")!r} | V name private-k: {shot("v", "enter candidate private name private-k", "diff flat")!r} | K commit: {shot("k", "enter candidate " + m, "commit now")!r} {51 in acl()}', flush=True)
    cfg(N, f'delete / {T1} 51')
c = SC('k', 'enter candidate private exclusive', f'set / {T1} 51 description neu', 'diff', tty=True); print('### Terminal-Sitzung', [short(o, 200) for o in c.out]); c.do('discard now'); c.quit(); print('  Sitzungen', sess()[:100])
