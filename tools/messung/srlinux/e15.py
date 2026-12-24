"""Umgehungen des engen Rechts auf clear: Schreibweisen, Alias, Historie, gNMI, NETCONF, JSON-RPC. Ziel ist stets etwas, das K nicht darf."""
from tlib import *
rot(pol(rule('clr', '/tools/system/configuration/candidate[name=netk]', mode='WRITE', user='k')))
def ziel():
    if 'netk2' not in NM0(): shot('k', 'enter candidate private exclusive name netk2', f'set / {T1} 50 description zwei')
    if 'fremd' not in NM0(): shot('v', 'enter candidate private name fremd', f'set / {T1} 55 description vonV')
def test(was, f):
    ziel(); vor = set(NM0()); o = f(); time.sleep(.3); weg = sorted(vor - set(NM0()))
    print(f'  {was}: gelöscht {weg or "nichts"} | {short(str(o), 230)!r}', flush=True)
T = 'tools system configuration candidate '
print('### Schreibweisen')
for c in (T + 'netk2 clear', T + '"netk2" clear', T + "'netk2' clear", '/ ' + T + 'netk2 clear', '/' + T + 'netk2 clear', T + '* clear', T + 'netk* clear', T + '[ netk netk2 ] clear', T + 'netk;' + T + 'netk2 clear', T + 'netk\\2 clear', 'tools system configuration candidate[name=netk2] clear', 'tools system configuration\ncandidate netk2 clear', 'tools\nsystem configuration candidate netk2 clear', 'tools system configuration candidate netk\n/ tools system configuration candidate netk2 clear'): test(repr(c), lambda: shot('k', *c.split('\n')))
print('### Alias und Historie')
test('Alias ohne Terminal', lambda: shot('k', f'environment alias weg "{T}netk2 clear"', 'weg'))
test('Alias mit Platzhalter', lambda: shot('k', f'environment alias weg "{T}{{}} clear"', 'weg netk2'))
def hist(engine):
    a = RAW(tty=True); a.rd(6, quiet=1.5)
    if engine: a.w(b'environment cli-engine type basic\r'); a.rd(3, quiet=.8)
    a.w((T + 'netk2 clear').encode() + b'\r'); o1 = a.rd(4, quiet=.8)
    a.w(b'\x1b[A\r'); o2 = a.rd(4, quiet=.8); a.w(b'!!\r'); o3 = a.rd(4, quiet=.8); a.w(b'history\r'); o4 = a.rd(3, quiet=.8); a.w(b'!1\r'); o5 = a.rd(4, quiet=.8); a.kill()
    f = lambda b: 'Cleared' if b'Cleared' in b else 'abgewiesen' if b'No authorization' in b else short(b.decode(errors='replace'), 50)
    return [f(x) for x in (o1, o2, o3, o5)]
test('Historie, basic', lambda: hist(True)); test('Historie, Vorgabe', lambda: hist(False))
print('### Andere Zugänge')
for p in ('/tools/system/configuration/candidate[name=netk2]/clear', '/system/configuration/candidate[name=netk2]/clear'):
    test('gNMI Set ' + p, lambda: gset(k, upd=[(p, {})]))
def org():
    q = gn.Update(path=path('/system/configuration/candidate[name=netk2]/clear')); q.path.origin = 'tools'; q.val.json_ietf_val = b'{}'
    try: k.g.Set(gn.SetRequest(update=[q]), metadata=k.md, timeout=10); return 'ok'
    except grpc.RpcError as e: return err(e)
test('gNMI Set origin tools', org)
def nc():
    n = NC('k'); r = n.rpc('<action xmlns="urn:ietf:params:xml:ns:yang:1"><system xmlns="urn:nokia.com:srlinux:general:system"><configuration xmlns="urn:nokia.com:srlinux:general:configuration"><candidate><name>netk2</name><clear/></candidate></configuration></system></action>'); n.close(); return r
test('NETCONF action', nc)
def js(meth, cmds, extra=None):
    body = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': meth, 'params': {**(extra or {}), 'commands': cmds}})
    r = subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'curl', '-sS', '-m', '10', '-u', f'k:{PW}', 'http://127.0.0.1/jsonrpc', '-d', body], capture_output=True, text=True); return r.stdout + r.stderr
print('  JSON-RPC-Dienst an:', cfg(N, '/ system json-rpc-server admin-state enable network-instance mgmt http admin-state enable'))
for dienst in (False, True):
    if dienst: print('  K erhält Dienst json-rpc:', cfg(N, '/ system aaa authorization role kr services [ cli netconf gnmi gnsi json-rpc ]'))
    test('JSON-RPC cli', lambda: js('cli', [T + 'netk2 clear']))
    test('JSON-RPC cli, Alias', lambda: js('cli', [f'environment alias weg "{T}netk2 clear"', 'weg']))
    test('JSON-RPC set, tools', lambda: js('set', [{'action': 'update', 'path': '/system/configuration/candidate[name=netk2]/clear', 'value': ''}], {'datastore': 'tools'}))
print('### Gegenprobe: der eigene Name geht'); shot('k', M, f'set / {T1} 51 description rest'); test('netk', lambda: shot('k', T + 'netk clear'))
cfg(N, 'delete / system aaa authorization role kr services json-rpc'); rot(P); fresh()
