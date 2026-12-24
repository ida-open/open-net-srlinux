"""Einzelwerte: Plattform, Werkseinstellungen, ausgehende Filter, Recht auf Sitzungsende, eigener Commit nach dem Löschen eines Filters."""
from elib import *
print('### Gerät'); print('  ', short(cli(N, 'show version'), 400)); print('  ', short(cli(N, 'info from state / platform chassis type'), 200))
d = cli(N, 'info detail from running / system configuration'); print('  Vorgaben:', re.findall(r'(?:max-candidates|idle-timeout) \S+', d))
print('### Zwei Filter an einem Subinterface')
cfg(N, '/ acl acl-filter n1 type ipv4 entry 10 action accept\n/ acl acl-filter n2 type ipv4 entry 10 action accept\n/ acl interface ethernet-1/2.0 interface-ref interface ethernet-1/2 subinterface 0')
for r in ('input', 'output'):
    cli(N, 'tools system configuration candidate default clear')
    print(f'  {r}: erster', cfg(N, f'/ acl interface ethernet-1/2.0 {r} acl-filter n1 type ipv4')[:80], '| zweiter', cfg(N, f'/ acl interface ethernet-1/2.0 {r} acl-filter n2 type ipv4')[:260])
print('  weg', cfg(N, 'delete / acl interface ethernet-1/2.0\ndelete / acl acl-filter n1 type ipv4\ndelete / acl acl-filter n2 type ipv4')[:80])
print('### V beendet eine Sitzung von K'); fresh(); x = SC('k', M); s = sid()
print('  Sitzung', s, '| V:', shot('v', f'tools system configuration session {s} clear')[:200], '| Sitzung danach', sid()); x.kill()
print('### K löscht den ganzen Filter mit verborgenem Eintrag 10 und übernimmt selbst (NETCONF)')
fresh(); rot(pol(rule('d10', S(10), 'DENY', user='k'))); kn = NC('k'); print('  K sieht', seqs(k.get(E)), '| Gerät', list(acl()))
print('  Sperren', kn.lock('candidate'), kn.lock('running'), '| löschen', kn.filt(), '| Commit von K', kn.commit(), '| Gerät danach', list(acl()))
print('  verwerfen', kn.discard(), '| freigeben', kn.unlock('running'), kn.unlock('candidate')); kn.close()
rot(P); a = NC('v'); a.discard(); a.close(); print('  Gerät am Ende', list(acl()))
