from clilib import *
PART = sys.argv[4]
if sid():
    i = sid()
    if i: print('  haengende Sitzung seit', re.findall(r'\((.*?)\)', sess())[:1], '| V kill-session', NC('v').rpc(f'<kill-session><session-id>{i}</session-id></kill-session>'), sess()[:40], '| Admin clear:', short(cli(N, f'tools system configuration session {i} clear'), 150), '|', sess()[:60], '| frei', free())
X = pz.AuthorizationPolicy(); X.CopyFrom(P); X.rules.extend([rule('d1', S(50), 'DENY', user='k'), rule('d2', S(51), 'DENY', user='k')])
cfg(N, '\n'.join(f'/ system configuration role kr rule "acl acl-filter * type * entry {i}" action deny' for i in (50, 51)))
print('### 3 bis 5:', PART)
D = 'diff flat'
for how in sys.argv[5].split(','):
    v.rotate(P); time.sleep(.2); shot('k', 'enter candidate private', 'discard now'); shot('v', 'enter candidate private', 'discard now'); cfg(N, f'delete / {T1} 51\n/ {T1} 50 description eigen'); b = desc()
    c = SC('k', 'enter candidate private exclusive', f'set / {T1} 51 description neu', f'set / {T1} 50 description neu'); time.sleep(.5); i = sid()
    e = v.rotate(X) if PART == 'policy' else ('ok' if 'removed' in cli(N, 'tools system configuration pathz-policy remove') else 'NICHT'); time.sleep(.3); y = ''
    if how == 'verwerfen': y = c.do('discard now', 4, 1)
    elif how == 'quit': y = c.do('quit', 2)
    elif how == 'trennen': c.kill()
    elif how == 'clear': y = short(cli(N, f'tools system configuration session {i} clear'), 200)
    elif how == 'kill': q = NC('v'); y = q.rpc(f'<kill-session><session-id>{i}</session-id></kill-session>'); q.close()
    else: y = c.do('commit now', 6, 2)
    f = free(); m = desc()
    if how in ('clear', 'kill'):
        gset(v, upd=[(S(20) + '/description', 'vonV')]); y += ' | K commit danach: ' + short(c.do('commit now', 5, 1.5), 170) + f' | V-Aenderung bleibt {desc().get(20) == "vonV"}, 51 da {51 in acl()}'; gset(v, upd=[(S(20) + '/description', 'visible')]); m = desc()
    c.kill()
    o = [shot('v', 'enter candidate ' + q, D, 'commit now')[:120] for q in ('private name private-k', 'name private-k', 'private', '')]
    r = short(subprocess.run(['docker', 'exec', '-u', 'root', '-i', N, 'sr_cli'], input=f'enter candidate private name private-k\n{D}\ncommit now\n', capture_output=True, text=True).stdout, 160); n = desc()
    k1 = shot('k', 'enter candidate private', D); k2 = shot('k', 'enter candidate private', 'commit now'); n2 = desc(); v.rotate(P); time.sleep(.2); k3 = shot('k', 'enter candidate private', D)
    print(f'  {how}: Sitzung {i}, Entzug {e} | {short(y, 420)} | frei nach {f} | Geraet {"unveraendert" if m == b else m}\n      V: {o} root: {r!r} -> {"unveraendert" if n == m else str(n) + " <<< WIRKT DURCH ANDERE"}\n      K danach ohne Recht: {k1!r}, commit {k2[:120]!r} -> {"unveraendert" if n2 == n else str(n2) + " <<< K UEBERNIMMT REST"} | mit Recht: {k3!r}', flush=True)
