from clilib import *
def pol(*x, drop=()):
    X = pz.AuthorizationPolicy(); X.rules.extend([q for q in P.rules if q.id not in drop] + list(x)); return X
for c in re.findall(r'candidate (\S+) \{', cli(N, 'info from state / system configuration candidate *')): cli(N, f'tools system configuration candidate {c} clear')
print('  aufgeraeumt', cfg(N, 'delete / acl interface *'), bind()); v.rotate(P)
print('### 8'); II = '/acl/interface[interface-id=ethernet-1/{}.0]'
ref = lambda n: (II.format(n), {'interface-ref': {'interface': f'ethernet-1/{n}', 'subinterface': 0}, 'input': {'acl-filter': [{'name': 'n0', 'type': 'ipv4'}]}})
F = ('/acl/acl-filter[name=n0][type=ipv4]', {'entry': [{'sequence-id': 10, 'description': 'n0', 'action': {'accept': {}}}]})
s = lambda: f'Filter da {"filter n0" in cli(N, "info flat from running / acl acl-filter * type ipv4")}, Bindungen 1/1 {"1/1.0 input" in bind()} 1/2 {"1/2.0 input" in bind()}'
for l, X in (('Bindung sichtbar', P), ('Bindung vor K verborgen', pol(rule('h', II.format(2), 'DENY', user='k')))):
    v.rotate(P); time.sleep(.2); print(f'  {l}:', gset(k, upd=[F, ref(1)]), gset(v, upd=[ref(2)]), s()); v.rotate(X); time.sleep(.3)
    print('    K loest Bindung und loescht Filter:', gset(k, dele=[II.format(1), F[0]])[:215], '|', s(), flush=True); cfg(N, 'delete / acl interface *\ndelete / acl acl-filter n0 type ipv4')
print('### 6 K sieht in der CLI (Rolle verbietet 10)'); cfg(N, '/ system configuration role kr rule "acl acl-filter * type * entry 10" action deny')
for l, X, b in (('ohne Policy', None, 'true'), ('P', P, 'true'), ('P', P, 'false'), ('Policy verbietet 10', pol(rule('d', S(10), 'DENY', user='k')), 'true')):
    if X is None: cli(N, 'tools system configuration pathz-policy remove')
    else: v.rotate(X)
    cfg(N, f'/ system configuration pathz use-exclusively {b}'); print(f'  {l}, ux {b}:', sorted(set(re.findall(r'entry (\d+)', shot('k', 'info flat from running / acl acl-filter t1 type ipv4')))), flush=True)
cfg(N, '/ system configuration pathz use-exclusively true'); v.rotate(P)
print('### fester Name, zuerst verwerfen'); X = pol(rule('d1', S(51), 'DENY', user='k')); M = 'enter candidate private exclusive name netk'; NM = lambda: re.findall(r'candidate (\S+) \{', cli(N, 'info from state / system configuration candidate *'))
cfg(N, f'delete / {T1} 51'); shot('k', M, f'set / {T1} 51 description rest'); print('  Rest liegt', NM()); v.rotate(X); time.sleep(.3)
print('  ohne Recht verwerfen:', shot('k', M, 'discard now')[:200], '| frei', free(), NM()); v.rotate(P); time.sleep(.3)
print('  mit Recht verwerfen:', shot('k', M, 'discard now'), NM(), '| leer verwerfen:', shot('k', M, 'discard now')); print('  dann neuer Auftrag:', shot('k', M, f'set / {T1} 52 description neu', 'commit now'), list(acl()), NM(), flush=True)
print('### Netz weg ohne Abmeldung'); v.rotate(P); cfg(N, f'delete / {T1} 51\ndelete / {T1} 52')
c = SC('k', M, f'set / {T1} 51 description netz'); time.sleep(.6); pt = re.search(r':(\d+)\s+\S+:22\b', subprocess.run(f'ss -tnp | grep pid={c.p.pid},', shell=True, capture_output=True, text=True).stdout).group(1)
for ch, o in (('INPUT', 'dport 22 --sport'), ('OUTPUT', 'sport 22 --dport')): subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'iptables', '-I', ch, '-p', 'tcp', *f'--{o} {pt} -j DROP'.split()], check=True)
a = time.monotonic(); c.kill(); r = ''
while time.monotonic() - a < float(sys.argv[4]):
    r = gset(v, upd=[(S(20) + '/description', 'visible')], t=20)
    if r == 'ok': break
    time.sleep(10)
print(f'  nach {time.monotonic()-a:.0f}s: V schreibt: {r[:150]} | K entzieht ueber gNMI: {gset(k, dele=[S(50)])[:120]} | Sitzung', sess()[:140], flush=True)
i = sid(); print('  Admin clear:', short(cli(N, f'tools system configuration session {i} clear'), 100) if i else 'nicht noetig', '| frei', free(), '| 51 da', 51 in acl())
