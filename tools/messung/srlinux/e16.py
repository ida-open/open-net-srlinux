"""Nachprüfung zu e12, e13 und e15: fremde Sitzung am Gerät, Rolle ohne Policy, Netzabbruch vor clear, NETCONF mit dem eigenen Namen."""
from tlib import *
CLR = 'tools system configuration candidate netk clear'
RECHT = rule('clr', '/tools/system/configuration/candidate[name=netk]', mode='WRITE', user='k')
KR = '/ system configuration role kr rule '
def sitz(u): return re.findall(r'session (\d+) \{[^}]*username ' + u + r'\b', cli(N, 'info from state / system configuration session *'))
print('### Fremde Sitzung während clear')
for op, n, c in (('neu', 51, f'set / {T1} 51 description rest'), ('geändert', 50, f'set / {T1} 50 description rest50'), ('gelöscht', 53, f'delete / {T1} 53')):
    fresh(); rot(pol(RECHT)); rest(c); rot(pol(RECHT, rule('d', S(n), 'DENY', user='k')))
    x = SC('v', 'enter candidate private name vsitz', f'set / {T1} 55 description vonV'); a = Mit(); d = nur(a, 'discard stay'); vor = sitz('v'), sitz('k')
    a.w(CLR.encode() + b'\r'); o = a.rd(5, quiet=1); nach = sitz('v'), sitz('k'); a.kill()
    print(f'  {op}: discard abgewiesen {"No authorization" in (d or "")}, Cleared {b"Cleared candidate" in o} | Sitzungen von V {vor[0]} -> {nach[0]}, von K {vor[1]} -> {nach[1]} | V arbeitet weiter: diff {short(x.do("diff flat"), 90)!r}, commit {short(x.do("commit now", 3), 60)!r}, Eintrag 55 am Gerät {desc().get(55)}', flush=True); x.kill()
print('### Netz weg, bevor clear gesendet wird (ssh-server timeout 10)')
cfg(N, '/ system ssh-server mgmt timeout 10'); time.sleep(5)
fresh(); rot(pol(RECHT)); rest(f'set / {T1} 51 description rest'); rot(pol(RECHT, rule('d', S(51), 'DENY', user='k'))); a = Mit(); nur(a, 'discard stay')
pt = re.search(r':(\d+)\s+\S+:22\b', subprocess.run(f'ss -tnp | grep pid={a.p.pid},', shell=True, capture_output=True, text=True).stdout).group(1)
ipt('-I', pt); t = time.monotonic(); a.w(CLR.encode() + b'\r'); time.sleep(.3); a.kill(); print('  ', frei(t), '| Entwürfe', NM(), flush=True); ipt('-D', pt); cfg(N, '/ system ssh-server mgmt timeout 0')
print('### NETCONF action auf den eigenen Namen')
fresh(); rot(pol(RECHT)); rest(f'set / {T1} 51 description rest'); kn = NC('k')
print('  ', short(str(kn.rpc('<action xmlns="urn:ietf:params:xml:ns:yang:1"><system xmlns="urn:nokia.com:srlinux:general:system"><configuration xmlns="urn:nokia.com:srlinux:general:configuration"><candidate><name>netk</name><clear/></candidate></configuration></system></action>')), 160), '| Entwürfe', NM()); kn.close()
print('### Regeln der Rolle ohne aktive Policy')
fresh(); print('  Policy entfernt:', short(cli(N, 'tools system configuration pathz-policy remove'), 120))
def zwei():
    r = {}
    for n in ('netk', 'netk2'):
        shot('k', f'enter candidate private exclusive name {n}', f'set / {T1} 50 description {n}'); r[n] = 'Ja' if 'Cleared' in shot('k', f'tools system configuration candidate {n} clear') else 'nein'
    return r
print('  Rolle mit Schreibrecht auf /:', zwei())
print('  dazu Verbot für tools:', cfg(N, f'{KR}"tools" action deny')[:120], zwei())
print('  dazu Erlaubnis für den Namen:', cfg(N, f'{KR}"tools system configuration candidate netk" action write')[:120], zwei())
cfg(N, f'delete {KR}"tools"\ndelete {KR}"tools system configuration candidate netk"'); rot(P); fresh()
