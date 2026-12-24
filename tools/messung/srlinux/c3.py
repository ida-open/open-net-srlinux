from clilib import *
X = pz.AuthorizationPolicy(); X.CopyFrom(P); X.rules.extend([rule('d1', S(50), 'DENY', user='k'), rule('d2', S(51), 'DENY', user='k')])
cfg(N, '\n'.join(f'/ system configuration role kr rule "acl acl-filter * type * entry {i}" action deny' for i in (50, 51)))
PART = sys.argv[4]
print('### 3 bis 5, Recht waehrend des Entwurfs entzogen:', PART)
for how in ('verwerfen', 'quit', 'trennen', 'Prozess', 'V beendet', 'commit'):
    v.rotate(P); cfg(N, f'delete / {T1} 51\n/ {T1} 50 description eigen'); b = desc()
    c = SC('k', 'enter candidate private exclusive', f'set / {T1} 51 description neu', f'set / {T1} 50 description neu', f'delete / {T1} 20'); i = sid()
    e = v.rotate(X) if PART == 'policy' else ('ok' if 'removed' in cli(N, 'tools system configuration pathz-policy remove') else 'NICHT'); time.sleep(.3); y = ''
    if how == 'verwerfen': y = c.do('discard now')
    elif how == 'quit': y = c.do('quit', 1.5); 
    elif how == 'trennen': c.kill()
    elif how == 'Prozess': y = subprocess.run(['docker', 'exec', '-u', 'root', N, 'bash', '-c', 'pkill -9 -u k; echo rc=$?'], capture_output=True, text=True).stdout
    elif how == 'V beendet': y = once('v', f'tools system configuration session {i} disconnect')[0]
    else: y = c.do('commit now', 5)
    f = free(); m = desc(); ss = sess()[:120]
    if how == 'V beendet': y += ' | K commit danach: ' + short(c.do('commit now', 4), 150)
    o = [once('v', f'enter candidate {q}', 'diff', 'commit now')[1:] for q in ('private', 'name private-k', 'private name private-k')]
    n = desc(); c.kill()
    print(f'  {how}: Sitzung {i}, Entzug {e} | {short(y, 230)} | frei nach {f} | Sitzungen [{ss.strip()}] | Geraet {"unveraendert" if m == b else m} | V oeffnet und uebernimmt {o} -> {"unveraendert" if n == m else str(n) + "  <<< WIRKT SPAETER"}', flush=True)
    if 20 not in n: reset()
v.rotate(P)
