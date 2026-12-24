from clilib import *
print('  JSON-RPC', cfg(N, '/ system json-rpc-server admin-state enable network-instance mgmt http admin-state enable')); time.sleep(2)
print('  Gegenprobe JSON-RPC ohne Entwurf:', rpcj('v', [('/' + 'acl/acl-filter[name=t1][type=ipv4]/entry[sequence-id=79]/description', 'x')]), cfg(N, f'delete / {T1} 79'), flush=True)
for mode in ('private exclusive', 'exclusive private name kp'):
    print(f'### K: enter candidate {mode}'); c = SC('k', f'enter candidate {mode}', f'set / {T1} 51 description neu', 'diff'); print('  K sieht', [short(o, 200) for o in [c.first[-60:]] + c.out])
    print('  Sitzungen', sess(), flush=True); b0 = acl(), bind()
    if mode.endswith('kp'): c.do('discard now'); c.quit(); print('  verworfen, Sitzungen', sess()[:200]); continue
    print('  K gNMI', seqs(k.get(E)), 'Pathz.Get', type(k.pget()).__name__, 'ux', k.get(UX))
    bj = {'interface-ref': {'interface': 'ethernet-1/2', 'subinterface': 0}, 'input': {'acl-filter': [{'name': 't1', 'type': 'ipv4'}]}}
    print('  V gNMI Eintrag:', gset(v, upd=[(S(72), {'description': 'v'})])); print('  V gNMI Bindung:', gset(v, upd=[('/acl/interface[interface-id=ethernet-1/2.0]', bj)]))
    print('  V JSON-RPC:', rpcj('v', [('/acl/acl-filter[name=t1][type=ipv4]/entry[sequence-id=73]/description', 'v')]), flush=True)
    n = NC('v'); print('  V NETCONF lock/edit/commit:', n.lock('running')[:110], '|', n.entry(71, 'merge', '<description>v</description>')[:130], '|', n.commit()[:130]); n.discard(); n.close()
    for m in ('', 'private', 'exclusive', 'name kp2', 'private name kp3'):
        print(f'  V CLI {m or "shared"}:', once('v', f'enter candidate {m}'.strip(), f'set / {T1} 74 description v', 'commit now', 'discard now'), flush=True)
    print('  admin CLI Bindung:', cfg(N, '/ acl interface ethernet-1/2.0 interface-ref interface ethernet-1/2 subinterface 0\n/ acl interface ethernet-1/2.0 input acl-filter t1 type ipv4', 2)[:170])
    print('  unveraendert:', (acl(), bind()) == b0, '' if (acl(), bind()) == b0 else (acl(), bind()))
    print('  K commit:', short(c.do('commit now', 6), 200), '| danach', list(acl()), '| Sitzungen', sess()[:200]); c.quit()
