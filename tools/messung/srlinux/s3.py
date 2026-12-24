from nlib import *
N = sys.argv[1]; h = ip(N)
k, v = C(h, 'k'), C(h, 'v')
P = base('v')
R = 'system configuration role kr rule'
def az_rm(): return short(cli(N, 'tools system grpc-server mgmt gnsi authz-policy remove') + cli(N, 'tools system aaa authorization authz-policy remove'), 200)
def allow(name, who, paths): return {"name": name, "source": {"principals": who}, "request": {"paths": paths}}
def look(lbl, want=P):
    for ux in ('true', 'false'):
        c = cfg(N, '/ system configuration pathz use-exclusively ' + ux)
        r = k.pget()
        full = r if isinstance(r, str) else ('VOLLSTAENDIG' if r.policy == want else 'ABWEICHEND ' + short(r, 700))
        print(f'  {lbl} | {ux}{"" if c=="ok" else c}: Pathz.Get={full} | ux ' + ' '.join(f'{t}={short(k.get(UX, t), 110)}' for t in ('CONFIG', 'ALL')) + f' | Liste={seqs(k.get(E))}')
    cfg(N, '/ system configuration pathz use-exclusively true')
def pol(p, lbl): 
    r = v.rotate(p); time.sleep(.7)
    if r != 'ok': print('  Rotate', lbl, r)
print('rolle', cfg(N, '/ system aaa authorization role kr services [ cli netconf gnmi gnsi ]')); print('### 3 Grundlage'); pol(P, 'P'); look('ohne Einschraenkung')
print('### 3a ohne Authz-Policy: Rotate durch k:', k.rotate(base('v'), version='vonk')); 
r = k.pget(); print('   aktive version danach:', r if isinstance(r, str) else r.version); pol(P, 'P')
print('### 3b Rolle')
for lbl, rl in (('Rolle verbietet system configuration pathz', 'system configuration pathz'), ('Rolle verbietet ganzes system', 'system')):
    print('  cfg', cfg(N, f'/ {R} "{rl}" action deny')); look(lbl); cfg(N, f'delete / {R} "{rl}"')
print('### 3b Pathz verbietet den Pfad')
Q = base('v', extra=[rule('k-pzd', UX, 'DENY', user='k')]); pol(Q, 'Q'); look('Pathz verbietet use-exclusively', Q)
Q = pz.AuthorizationPolicy(); Q.CopyFrom(P); del Q.rules[2]; pol(Q, 'Q2'); look('Pathz ohne Erlaubnis fuer pathz', Q)
Q = pz.AuthorizationPolicy(); Q.CopyFrom(P); Q.rules[2].action = pz.ACTION_DENY; pol(Q, 'Q3'); look('Pathz verbietet pathz', Q); pol(P, 'P')
print('### 3b Rolle ohne gnsi:', cfg(N, 'delete / system aaa authorization role kr services gnsi')); time.sleep(1); look('Rolle ohne gnsi'); print('  zurueck', cfg(N, '/ system aaa authorization role kr services [ cli netconf gnmi gnsi ]')); 
print('### 3a Authz'); print('  aktiv:', short(v.authz_get()))
pathsK = ["/gnsi.pathz.v1.Pathz/Get", "/gnmi.gNMI/Get", "/gnmi.gNMI/Set"]
A1 = {"name": "a", "allow_rules": [allow("v", ["v"], ["*"]), allow("k", ["k"], pathsK)]}
print('  Authz-Rotate v:', v.authz_rotate(A1)); time.sleep(1)
print('  aktiv:', short(v.authz_get(), 600)); look('Authz: k nur Pathz.Get + gNMI')
print('  Rotate durch k:', k.rotate(base('v'), version='vonk2')); r = k.pget(); print('  version danach:', r if isinstance(r, str) else r.version)
print('  Authz.Rotate durch k:', k.authz_rotate(A1, 'x')); print('  Rotate durch v:', v.rotate(P))
A2 = {"name": "a", "allow_rules": [allow("v", ["v"], ["*"]), allow("k", ["k"], ["/gnmi.gNMI/Get", "/gnmi.gNMI/Set"])]}
print('  Authz-Rotate v (k ohne Pathz.Get):', v.authz_rotate(A2, 'a2')); time.sleep(1); look('Authz verbietet Pathz.Get')
print('### Ende', az_rm())
