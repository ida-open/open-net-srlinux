"""Welches Recht erlaubt K, nur den eigenen Entwurf zu löschen? Je Art des Rechts eine Zeile, je Ziel das Ergebnis.

Ja: das Gerät hat den Befehl ausgeführt; nein: abgewiesen; ?: andere Antwort, sie steht dahinter."""
from elib import *
CAND = 'tools system configuration candidate {} clear'
def leg(user, name):
    if name not in NM0(): shot(user, f'enter candidate private exclusive name {name}', f'set / {T1} {50 if user == "k" else 20} description {name}')
def lage():
    for n in ('netk', 'netk2', 'xnetk'): leg('k', n)
    leg('v', 'fremd')
def urteil(o): return 'Ja' if 'Cleared' in o else 'nein' if 'No authorization' in o or 'not authorized' in o.lower() or 'denied' in o.lower() else f'? {o[:110]!r}'
def probe(was):
    lage(); r = {}
    for n in ('netk', 'netk2', 'xnetk', 'fremd', 'default'): r[n] = urteil(shot('k', CAND.format(n)))
    x = SC('v', 'enter candidate private name vsitz'); m = re.search(r'session (\d+) \{[^}]*username v', cli(N, 'info from state / system configuration session *'))
    r['Sitzung von V'] = urteil(shot('k', f'tools system configuration session {m.group(1)} clear')) if m else 'keine'; x.kill()
    r['Statistik löschen'] = urteil(shot('k', 'tools interface ethernet-1/1 statistics clear'))
    r['Eintrag 20 ändern'] = 'Ja' if 'All changes have been committed' in shot('k', 'enter candidate private name pr', f'set / {T1} 20 description vonK', 'commit now') else 'nein'
    print(f'  {was}\n     ' + ' | '.join(f'{a}: {b}' for a, b in r.items()), flush=True); fresh()
KR = '/ system configuration role kr rule '; ART = sys.argv[4]; WAS = ' '.join(sys.argv[5:]); fresh()
print(f'### Recht auf clear: {ART} {WAS}')
if ART == 'ohne': probe('ohne eigenes Recht')
if ART == 'policy':
    try: r = rot(pol(rule('clr', WAS, mode='WRITE', user='k')))
    except Exception as e: r = str(e)[:150]
    probe(f'Rotate: {r}'); rot(P)
if ART in ('rolle', 'rolle-allein'):
    if ART == 'rolle-allein': print('  use-exclusively false:', cfg(N, '/ system configuration pathz use-exclusively false'))
    print('  Regel:', cfg(N, f'{KR}"{WAS}" action write')); probe('Regel der Rolle')
    cfg(N, f'delete {KR}"{WAS}"'); cfg(N, '/ system configuration pathz use-exclusively true')
