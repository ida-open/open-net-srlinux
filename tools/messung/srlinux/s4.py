from nlib import *
N = sys.argv[1]; h = ip(N)
k, v = C(h, 'k'), C(h, 'v'); E10 = E + '[sequence-id=10]'
print('cfg', cfg(N, '/ system configuration pathz use-exclusively true'))
def t(lbl, extra=(), groups=(), P=None):
    P = P or base('v', extra=extra)
    for g, us in groups:
        x = P.groups.add(name=g)
        for u in us: x.users.add(name=u)
    r = v.rotate(P); time.sleep(.7)
    if r != 'ok': print(f'  {lbl}: Rotate abgewiesen: {r}'); return
    q = k.pget(); full = q if isinstance(q, str) else ('vollst.' if q.policy == P else 'ABWEICHEND ' + short(q, 900))
    print(f'  {lbl}: Liste={seqs(k.get(E))} einzeln10={short(k.get(E10), 60)} | Pathz.Get {full}')
print('### 4'); t('ohne Verbot')
D = lambda **a: [rule('d', a.pop('p', E10), 'DENY', a.pop('mode', 'READ'), **a)]
t('Verbot fuer k', D(user='k'))
t('Verbot fuer Gruppe g1 mit k', D(group='g1'), [('g1', ['k'])])
t('Verbot fuer Gruppe g1 ohne k', D(group='g1'), [('g1', ['v'])])
t('Verbot fuer Gruppe kr (Rollenname), nicht definiert', D(group='kr'))
t('Verbot fuer Gruppe kr (Rollenname), definiert ohne k', D(group='kr'), [('kr', ['v'])])
t('Verbot fuer Gruppe kr (Rollenname), leer definiert', D(group='kr'), [('kr', [])])
t('Platzhalter sequence-id=*', D(user='k', p='/acl/acl-filter[name=t1][type=ipv4]/entry[sequence-id=*]'))
t('Platzhalter name=* type=*, 10', D(user='k', p='/acl/acl-filter[name=*][type=*]/entry[sequence-id=10]'))
t('ohne Schluessel, entry', D(user='k', p='/acl/acl-filter/entry'))
t('Element *', D(user='k', p='/acl/*/entry[sequence-id=10]'))
t('Element ...', D(user='k', p='/.../entry[sequence-id=10]'))
for o in ('openconfig', 'srl_nokia', 'native', 'cli', 'rfc7951', 'unsinn'):
    t(f'Origin {o}', D(user='k', origin=o))
t('Verbot nur Schreiben', D(user='k', mode='WRITE'))
t('Benutzer * verboten', D(user='*'))
t('Verbot Feld description in 10', D(user='k', p=E10 + '/description'))
t('Verbot fuer k und Erlaubnis Gruppe', D(user='k') + [rule('e', E10, group='g1')], [('g1', ['k'])])
P = base('v'); del P.rules[0]; t('ohne Erlaubnis fuer acl', P=P)
P = base('v'); del P.rules[0]; P.rules.extend([rule('e20', E + '[sequence-id=20]', user='k')]); t('nur Eintrag 20 erlaubt', P=P)
P = base('v'); del P.rules[0]; P.rules.extend([rule('eg', '/acl', group='kr')]); t('Erlaubnis nur fuer Gruppe kr, undefiniert', P=P)
print('  Ruecksetzen', v.rotate(base('v')))
print('### Rollenregel hinter true:', short(cli(N, 'info flat from running / system configuration role kr'), 300))
