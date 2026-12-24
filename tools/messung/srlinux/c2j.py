from clilib import *
print('  JSON-RPC an', cfg(N, '/ system json-rpc-server admin-state enable network-instance mgmt http admin-state enable')); time.sleep(2)
p = '/acl/acl-filter[name=t1][type=ipv4]/entry[sequence-id=79]/description'
print('  ohne Entwurf:', jrpc('v', p, 'x'), list(acl())); cfg(N, f'delete / {T1} 79')
c = SC('k', 'enter candidate private exclusive', f'set / {T1} 51 description neu'); print('  mit Entwurf von K:', jrpc('v', p, 'x'), list(acl())); c.do('discard now'); c.quit()
print('### 6 CLI-Rechte: Rolle verbietet 10')
def pol(*x, drop=()):
    X = pz.AuthorizationPolicy(); X.rules.extend([q for q in P.rules if q.id not in drop] + list(x)); return X
cfg(N, '/ system configuration role kr rule "acl acl-filter * type * entry 10" action deny')
for l, X, b in (('ohne Policy', None, 'true'), ('P', P, 'true'), ('P', P, 'false'), ('Policy verbietet 10', pol(rule('d', S(10), 'DENY', user='k')), 'true'), ('Policy nur READ acl', pol(rule('r', '/acl', user='k'), drop=('k-w',)), 'true')):
    if X is None: cli(N, 'tools system configuration pathz-policy remove')
    else: v.rotate(X)
    cfg(N, f'/ system configuration pathz use-exclusively {b}')
    c = SC('k', f'info flat from running / acl acl-filter t1'); s = sorted(set(re.findall(r'entry (\d+)', c.out[0]))); c.kill()
    w = {}
    for e in (20, 10): c = SC('k', 'enter candidate private exclusive'); r = c.do(f'set / {T1} {e} description probe'); w[e] = short(r, 110) or 'ok'; c.do('discard now'); c.kill()
    print(f'  {l}, ux {b}: K sieht {s}, setzt {w}', flush=True)
cfg(N, '/ system configuration pathz use-exclusively true'); v.rotate(P)
