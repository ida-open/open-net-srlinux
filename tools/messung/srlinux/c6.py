from clilib import *
def pol(*x, drop=()):
    X = pz.AuthorizationPolicy(); X.rules.extend([q for q in P.rules if q.id not in drop] + list(x)); return X
Q = sys.argv[4]
if Q == 'json':
    print('### JSON-RPC'); print('  Dienste', cfg(N, '/ system json-rpc-server admin-state enable network-instance mgmt http admin-state enable\n/ system aaa authorization role vr services [ cli netconf gnmi gnsi json-rpc ]')); time.sleep(2)
    p = '/acl/acl-filter[name=t1][type=ipv4]/entry[sequence-id=79]/description'
    print('  ohne Entwurf:', jrpc('v', p, 'x'), 79 in acl()); cfg(N, f'delete / {T1} 79')
    c = SC('k', 'enter candidate private exclusive', f'set / {T1} 51 description neu'); print('  mit Entwurf von K:', jrpc('v', p, 'x'), 79 in acl()); c.do('discard now', 2); c.quit()
    print('### 6 Rechte in der CLI (Rolle verbietet 10)')
    cfg(N, '/ system configuration role kr rule "acl acl-filter * type * entry 10" action deny')
    for l, X, b in (('ohne Policy', None, 'true'), ('P', P, 'true'), ('P', P, 'false'), ('Policy verbietet 10', pol(rule('d', S(10), 'DENY', user='k')), 'true'), ('Policy nur READ acl', pol(rule('r', '/acl', user='k'), drop=('k-w',)), 'true')):
        if X is None: cli(N, 'tools system configuration pathz-policy remove')
        else: v.rotate(X)
        cfg(N, f'/ system configuration pathz use-exclusively {b}'); s = sorted(set(re.findall(r'entry (\d+)', shot('k', 'info flat from running / acl acl-filter t1'))))
        w = {e: shot('k', 'enter candidate private', f'set / {T1} {e} description probe', 'discard now')[:95] for e in (20, 10)}
        print(f'  {l}, ux {b}: K sieht {s}, setzt {w}', flush=True)
    cfg(N, '/ system configuration pathz use-exclusively true'); v.rotate(P)
if Q == 'namen':
    print('### eigener Name je Auftrag, Reste'); v.rotate(P)
    X = pol(rule('d1', S(50), 'DENY', user='k'), rule('d2', S(51), 'DENY', user='k'))
    for j in range(12):
        v.rotate(P); r = shot('k', f'enter candidate private exclusive name lauf{j}', f'set / {T1} 51 description rest{j}'); 
        if j in (0, 8, 9, 10, 11): print(f'  Rest {j}: {r!r}', flush=True)
        if r and j > 5: break
    print('  Entwuerfe', re.findall(r'candidate (\S+) \{', cli(N, 'info from state / system configuration candidate *')))
    print('  V schreibt danach (gNMI, CLI, NETCONF):', gset(v, upd=[(S(20) + '/description', 'visible')]), '|', shot('v', 'enter candidate private', f'set / {T1} 20 description visible', 'commit now')[:150])
    v.rotate(X); time.sleep(.3); print('  K neuer Name ohne Recht, commit:', shot('k', 'enter candidate private exclusive name neu', 'commit now')[:200], 51 in acl()); print('  K verwirft alten Rest ohne Recht:', shot('k', 'enter candidate private name lauf0', 'discard now')[:200])
    v.rotate(P); print('  K verwirft alten Rest mit Recht:', shot('k', 'enter candidate private name lauf0', 'diff flat', 'discard now')[:200]); print('  Admin raeumt auf:', short(cli(N, 'tools system configuration candidate lauf1 clear'), 200))
    print('  Entwuerfe', re.findall(r'candidate (\S+) \{', cli(N, 'info from state / system configuration candidate *')))
    for j in range(12): cli(N, f'tools system configuration candidate lauf{j} clear')
if Q == 'filter':
    print('### 7 mehrere Filter an einem Interface'); v.rotate(P)
    II = '/acl/interface[interface-id=ethernet-1/{}.0]'
    ref = lambda n, fs: {'interface-ref': {'interface': f'ethernet-1/{n}', 'subinterface': 0}, 'input': {'acl-filter': [{'name': f, 'type': t} for f, t in fs]}}
    F = lambda f, d='accept': (f'/acl/acl-filter[name={f}][type=ipv4]', {'entry': [{'sequence-id': 10, 'description': f, 'match': {'ipv4': {'protocol': 'icmp'}}, 'action': {d: {}}}]})
    for m in (1, 2, 3, 4, 6):
        fs = [f'n{i}' for i in range(m)]; print(f'  {m} neue Filter + Bindung in einem Set (K):', gset(k, upd=[F(f) for f in fs] + [(II.format(1), ref(1, [(f, 'ipv4') for f in fs]))]), '|', bind()[-150:], flush=True); cfg(N, 'delete / acl interface ethernet-1/1.0\n' + '\n'.join(f'delete / acl acl-filter {f} type ipv4' for f in fs))
    print('  Einzeln dazu: erster', gset(k, upd=[F('n0'), (II.format(1), ref(1, [('n0', 'ipv4')]))]), '| zweiter', gset(k, upd=[F('n1'), (II.format(1), ref(1, [('n1', 'ipv4')]))]), '|', bind()[-260:])
    print('  Modell:', short(subprocess.run(['docker', 'exec', '-u', 'root', N, 'bash', '-c', "f=$(find /opt/srlinux/models -name 'srl_nokia-acl.yang'); grep -n -B2 -A28 'list acl-filter' $f | grep -n -i -A14 'description\\|max-elements\\|ordered-by\\|key' | head -90"], capture_output=True, text=True).stdout, 2600))
    cfg(N, 'delete / acl interface ethernet-1/1.0\ndelete / acl acl-filter n0 type ipv4\ndelete / acl acl-filter n1 type ipv4')
    print('### 8 Entzug, wenn V den Filter an ein zweites Interface gebunden hat')
    for l, X in (('K sieht alles', P), ('Bindung an 1/2 vor K verborgen', pol(rule('h', II.format(2), 'DENY', user='k')))):
        v.rotate(P); time.sleep(.2); a = gset(k, upd=[F('n0'), (II.format(1), ref(1, [('n0', 'ipv4')]))]); b = gset(v, upd=[(II.format(2), ref(2, [('n0', 'ipv4')]))]); v.rotate(X); time.sleep(.3); g0 = bind()
        s = lambda: f'Filter da {"n0" in cli(N, "info flat from running / acl acl-filter n0")}, Bindungen 1/1 {"1/1.0 input" in bind()} 1/2 {"1/2.0 input" in bind()}'
        print(f'  {l}: angelegt {a}, V bindet {b}'); print('    K loest eigene Bindung und loescht Filter:', gset(k, dele=[II.format(1), '/acl/acl-filter[name=n0][type=ipv4]']), '|', s())
        print('    K loest nur Bindungseintrag + Filter:', gset(k, dele=[II.format(1) + '/input/acl-filter[name=n0][type=ipv4]', '/acl/acl-filter[name=n0][type=ipv4]']), '|', s())
        cfg(N, 'delete / acl interface ethernet-1/1.0\ndelete / acl interface ethernet-1/2.0\ndelete / acl acl-filter n0 type ipv4')
        v.rotate(P); time.sleep(.2); gset(k, upd=[F('n0'), (II.format(1), ref(1, [('n0', 'ipv4')]))]); print('    Gegenprobe ohne zweite Bindung:', gset(k, dele=[II.format(1), '/acl/acl-filter[name=n0][type=ipv4]']), '|', s(), flush=True); cfg(N, 'delete / acl acl-filter n0 type ipv4')
