"""Überleben Änderungen und Entzüge einen Neustart?

lesen, speichern, fehler, betreiber, abweichung: ohne Neustart. neustart <Fall,…>: Der Container wird hart beendet und neu gestartet."""
from elib import *
AS = '/system/configuration/auto-save'; CJ = '/etc/opt/srlinux/config.json'
def sh(x): r = subprocess.run(['docker', 'exec', '-u', 'root', N, 'bash', '-c', x], capture_output=True, text=True, timeout=60); return (r.stdout + r.stderr).strip()
def auto(b): return cfg(N, f'/ system configuration auto-save {b}')
def start():
    """Beschreibungen der Einträge im gespeicherten Stand, aus der Datei gelesen; None ohne lesbare Datei"""
    try: d = json.loads(sh(f'cat {CJ}'))
    except ValueError: return None
    f = [x for x in d.get('srl_nokia-acl:acl', {}).get('acl-filter', []) if x['name'] == 't1']
    return {e['sequence-id']: e.get('description') for e in f[0].get('entry', [])} if f else {}
def sichern(): return short(cli(N, 'tools system configuration save'), 60)
def kpol(*extra): X = pz.AuthorizationPolicy(); X.CopyFrom(P); X.rules.extend(extra); r = v.rotate(X); time.sleep(.6); return r
def ex(*c): return shot('k', 'enter candidate private exclusive name netk', *c)
def grund():
    """laufend und gespeichert gleich: 20, 40 und 50 vorhanden, auto-save aus"""
    a = auto('false'), cfg(N, 'delete / acl acl-filter t1 type ipv4\n' + '\n'.join(f'/ {T1} {n} description {d}' for n, d in ((20, 'visible'), (40, 'alt-cli'), (50, 'alt-gnmi'))))
    print('  Grundstand:', *a, '|', sichern(), '| gespeichert', start())
def aendern():
    a = gset(k, dele=[S(50)], upd=[(S(51), {'description': 'neu-gnmi'})]); b = ex(f'delete / {T1} 40', f'set / {T1} 41 description neu-cli', 'commit now')
    print('  K: gNMI Set', a, '| CLI', b[-90:], '| laufend', desc(), '| gespeichert', start())
def da():
    """Container hart beenden, neu starten, warten bis CLI und gNMI antworten; andere Adresse oder keine Antwort beendet den Lauf"""
    global k, v
    a = time.monotonic(); subprocess.run(['docker', 'restart', '-t', '0', N], check=True, capture_output=True)
    while time.monotonic() - a < 120:
        try:
            if 'description visible' in cli(N, 'info from running / acl'):
                k, v = C(h, 'k'), C(h, 'v'); r = v.get(UX)
                if not isinstance(r, str) or 'UNAVAILABLE' not in r: return f'{time.monotonic()-a:.0f}s'
        except OSError: pass
        if ip(N) not in ('', h): sys.exit('FEHLER: Gerät hat nach dem Neustart eine andere Adresse')
        time.sleep(1)
    sys.exit('FEHLER: Gerät nach 120 s nicht bereit')
def neben():
    """ganze Policy, verbotenes Schreiben und Lesen durch k, Schalter und Entwürfe"""
    p = v.pget(); return dict(policy=p if isinstance(p, str) else p.SerializeToString(deterministic=True).hex(), schreiben59=gset(k, upd=[(S(59), {'description': 'x'})])[:60], name=k.get('/system/name'), schalter=short(cli(N, 'info flat from running / system configuration pathz'), 90), entwuerfe=NM())
def zeig(n): return f"Policy {len(n['policy']) // 2} Byte, k schreibt 59 (verboten): {n['schreiben59']!r}, liest /system/name (nicht erlaubt): {n['name']} | {n['schalter']} | Entwürfe {n['entwuerfe']}"
def adm(*c):
    """eine Sitzung des lokalen Admins ohne Terminal"""
    r = subprocess.run(['docker', 'exec', '-u', 'root', '-i', N, 'sr_cli'], input='\n'.join(c) + '\n', capture_output=True, text=True, timeout=60); return short(r.stdout + r.stderr, 700)

W = sys.argv[4]; print('  Policy für k:', kpol())
if W == 'lesen':
    print('### auto-save als k über gNMI lesen')
    for lbl, c in (('false', '/ system configuration auto-save false'), ('true', '/ system configuration auto-save true'), ('nicht gesetzt', 'delete / system configuration auto-save')):
        print(f'  {lbl}:', cfg(N, c), {t: k.get(AS, t) for t in ('CONFIG', 'STATE', 'ALL')})
    auto('true'); print('  true, für k verboten:', kpol(rule('das', AS, 'DENY', user='k')), {t: k.get(AS, t) for t in ('CONFIG', 'STATE', 'ALL')}); kpol()
    print('### Gespeicherten Stand als k lesen; 50 laufend gelöscht, noch gespeichert'); grund(); print('  Set', gset(k, dele=[S(50)]))
    for hid in (False, True):
        if hid: print('  50 für k verboten:', kpol(rule('d50', S(50), 'DENY', user='k')))
        q = NC('k')
        for ds in ('running', 'startup'):
            r = q.rpc(f'<get-config><source><{ds}/></source><filter type="subtree"><acl {A}><acl-filter><name>t1</name><type>ipv4</type></acl-filter></acl></filter></get-config>', raw=True)
            print(f'  NETCONF {ds}:', re.findall(r'sequence-id>(\d+)', r) or short(r, 260))
        q.kill()
        for c in (f'info from startup / {T1} *', 'diff startup'): print(f'  CLI {c}:', shot('k', c)[-200:])
    kpol()
if W == 'speichern':
    print('### Zeitpunkt des Speicherns'); print('  auto-save false'); grund(); aendern(); print('  auto-save true', auto('true'))
    for i in range(5):
        r = gset(k, upd=[(S(60), {'description': f'r{i}'})]); s = (start() or {}).get(60); print(f'  Set {r}, sofort danach gespeichert: {s!r}, erwartet r{i}')
    print('### Darf k selbst speichern?')
    for lbl, c, X in (('tools save, ohne Recht', ('tools system configuration save',), ()), ('tools save, WRITE auf /tools/system/configuration/save', ('tools system configuration save',), (rule('sv', '/tools/system/configuration/save', mode='WRITE', user='k'),))):
        grund(); print('  V ändert, ohne zu speichern:', gset(v, upd=[(S(70), {'description': 'vonV'})]), '| Policy', kpol(*X)); print(f'  {lbl}:', shot('k', *c)[-200:], '| gespeichert', start())
    kpol()
if W == 'fehler':
    print('### Speichern scheitert, auto-save true'); grund(); auto('true')
    print('  Datei nur lesbar eingehängt:', sh(f'mount --bind {CJ} {CJ} && mount -o remount,ro,bind {CJ} && grep -c config.json /proc/mounts; echo x >> {CJ}'))
    print('  Set', gset(k, dele=[S(50)]), '| laufend', desc(), '| gespeichert', start())
    print('  CLI', ex(f'delete / {T1} 40', 'commit now')[-400:], '| laufend', desc(), '| gespeichert', start())
    print('  Alarme:', short(cli(N, 'info from state / system alarms'), 300)); print('  ausgehängt, übrige Einhängungen:', sh(f'umount {CJ}; grep -c config.json /proc/mounts')); auto('false')
if W == 'neustart':
    for fall in sys.argv[5].split(','):
        print('### Neustart, Fall', fall); grund()
        shot('v', 'enter candidate private name fremd', f'set / {T1} 55 description vonV')
        if fall in ('auto', 'sofort'): print('  auto-save true', auto('true'))
        vor = neben(); print('  vorher:', zeig(vor))
        if fall == 'sofort': print('  K: gNMI Set', gset(k, dele=[S(50)], upd=[(S(51), {'description': 'neu-gnmi'})]), '| ohne Pause Neustart')
        else: aendern()
        if fall == 'gespeichert': print('  danach', sichern())
        print('  bereit nach', da()); print('  nachher: laufend', desc(), '| gespeichert', start()); nach = neben(); print('  nachher:', zeig(nach), '| ganze Policy gleich', nach['policy'] == vor['policy']); kpol()
if W == 'betreiber':
    print('### Einschalten von auto-save; v hat 70 übernommen, aber nicht gespeichert, und 71 im gemeinsamen Entwurf nicht übernommen')
    for lbl, auf in (('Entwurf default', 'enter candidate'), ('privater Entwurf', 'enter candidate private')):
        grund(); gset(v, upd=[(S(70), {'description': 'vonV'})]); q = NC('v'); print(f'  {lbl}: v füllt 71', q.entry(71, 'merge', '<description>offen</description>')); q.close()
        print('    diff startup:', adm('diff startup')); print('    diff im Entwurf:', adm(auf, 'set / system configuration auto-save true', 'diff'))
        if auf == 'enter candidate': adm('enter candidate', 'delete / system configuration auto-save')
        print('    commit save:', adm(auf, 'set / system configuration auto-save true', 'commit save')[-60:], '| laufend', desc(), '| gespeichert', start(), '| auto-save', v.get(AS, 'ALL'))
        q = NC('v'); q.discard(); q.close()
    print('### Dasselbe mit commit now, ohne 71'); grund(); gset(v, upd=[(S(70), {'description': 'vonV'})]); print('  gespeichert vorher', start(), '|', adm('enter candidate private', 'set / system configuration auto-save true', 'commit now')[-60:], '| gespeichert nachher', start()); auto('false')
if W == 'abweichung':
    print('### auto-save an, gespeicherter Stand weicht durch Änderung der Datei ab')
    def beide(lbl):
        q = NC('k'); o = []
        for ds in ('running', 'startup'):
            r = q.rpc(f'<get-config><source><{ds}/></source><filter type="subtree"><acl {A}><acl-filter><name>t1</name><type>ipv4</type></acl-filter></acl></filter></get-config>', raw=True); o.append(f"{ds} {re.findall(r'sequence-id>([0-9]+)', r) or short(r, 200)}")
        q.kill(); print(f'  {lbl}: k liest über NETCONF', ' | '.join(o), '| auto-save', k.get(AS, 'ALL'))
    grund(); sh(f'cp -p {CJ} /tmp/alt.json'); print('  Set', gset(k, dele=[S(50)])); beide('auto-save aus, k hat 50 entzogen')
    auto('true'); beide('auto-save eingeschaltet')
    sh(f"cp -p {CJ} /tmp/neu.json; sed 's/\"auto-save\": false/\"auto-save\": true/' /tmp/alt.json > /tmp/x.json; cat /tmp/x.json > {CJ}"); beide('Datei auf den Stand vor dem Entzug gesetzt')
    print('  gespeichert laut Datei', start(), '| laufend', desc()); print(' ', sichern()); beide('gespeichert'); auto('false')
