from nlib import *
N = sys.argv[1]; h = ip(N); k, v = C(h, 'k'), C(h, 'v'); E10 = E + '[sequence-id=10]'
def st(c, p, val):
    u = gn.Update(path=path(p)); u.val.json_ietf_val = val.encode()
    try: c.g.Set(gn.SetRequest(update=[u]), metadata=c.md, timeout=10); return 'ok'
    except grpc.RpcError as e: return e.code().name
print('cfg', cfg(N, '/ system configuration pathz use-exclusively true'))
R = lambda i, p='/acl', a='PERMIT', m='READ', **q: rule(i, p, a, m, **(q or {'user': 'k'}))
def t(lbl, rs, groups=()):
    P = pz.AuthorizationPolicy(); P.rules.extend([*rs, rule('v-r', '/', user='v')])
    for g, us in groups:
        x = P.groups.add(name=g)
        for u in us: x.users.add(name=u)
    r = v.rotate(P); time.sleep(.5)
    if r != 'ok': print(f'  {lbl}: {r[:160]}'); return
    q = k.pget(); d = any(x.action == pz.ACTION_DENY and x.mode == pz.MODE_READ for x in q.policy.rules)
    s = seqs(k.get(E))
    print(f'  {lbl}: Liste={s} Leseverbot={d} schreiben20={st(k, E + "[sequence-id=20]/description", chr(34) + "visible" + chr(34))}{"   <<< 10 FEHLT OHNE LESEVERBOT" if 10 not in s and not d else ""}')
G = [('g1', ['k'])]
t('READ /acl, dann WRITE /acl', [R('r'), R('w', m='WRITE')])
t('WRITE /acl, dann READ /acl', [R('w', m='WRITE'), R('r')])
t('nur WRITE /acl', [R('w', m='WRITE')])
t('READ /acl, WRITE-Verbot /acl', [R('r'), R('w', a='DENY', m='WRITE')])
t('WRITE-Verbot /acl, READ /acl', [R('w', a='DENY', m='WRITE'), R('r')])
t('READ /acl, WRITE Eintrag 10', [R('r'), R('w', E10, m='WRITE')])
t('READ /acl, WRITE-Verbot Eintrag 10', [R('r'), R('w', E10, 'DENY', 'WRITE')])
t('READ /acl, WRITE Eintrag *', [R('r'), R('w', E + '[sequence-id=*]', m='WRITE')])
t('READ /acl Gruppe, WRITE-Verbot /acl Benutzer', [R('r', group='g1'), R('w', a='DENY', m='WRITE')], G)
t('READ /acl Benutzer, WRITE-Verbot Eintrag 10 Gruppe', [R('r'), R('w', E10, 'DENY', 'WRITE', group='g1')], G)
t('READ /acl Gruppe, WRITE Eintrag 10 Benutzer', [R('r', group='g1'), R('w', E10, m='WRITE')], G)
t('READ /acl, READ Eintrag 20', [R('r'), R('r2', E + '[sequence-id=20]')])
t('READ /acl, READ description in 10', [R('r'), R('r2', E10 + '/description')])
t('READ /acl fuer k und fuer v mit Verbot auf 10', [R('r'), R('d', E10, 'DENY', user='v')])
t('READ nur /acl/acl-filter[*][*]', [R('r', '/acl/acl-filter[name=*][type=*]')])
t('READ / und WRITE /acl', [R('r', '/'), R('w', m='WRITE')])
t('READ / und WRITE-Verbot /acl', [R('r', '/'), R('w', a='DENY', m='WRITE')])
t('READ /acl origin native + WRITE-Verbot 10 ohne origin', [rule('r', '/acl', user='k', origin='native'), R('w', E10, 'DENY', 'WRITE')])
t('READ-Regel ohne Aktion auf 10', [R('r'), pz.AuthorizationRule(id='u', path=path(E10), user='k', mode=pz.MODE_READ)])
t('Verbot auf 10 ohne Modus', [R('r'), pz.AuthorizationRule(id='u', path=path(E10), user='k', action=pz.ACTION_DENY)])
t('Regel auf 10 ohne Aktion und Modus', [R('r'), pz.AuthorizationRule(id='u', path=path(E10), user='k')])
t('Verbot auf 10 ohne Benutzer', [R('r'), pz.AuthorizationRule(id='u', path=path(E10), action=pz.ACTION_DENY, mode=pz.MODE_READ)])
t('doppelte Kennung', [R('r'), R('r', E10, 'PERMIT')])
print('Ende', v.rotate(base('v')))
