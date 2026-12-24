"""K löscht den eigenen Entwurf in derselben exklusiven Sitzung, nachdem discard stay abgewiesen wurde.

matrix: ganz und teilweise verborgen, neu, geändert, gelöscht, über Policy und Rolle. abriss: Verbindung endet kurz nach dem Senden."""
from tlib import *
CLR = 'tools system configuration candidate netk clear'
RECHT = rule('clr', '/tools/system/configuration/candidate[name=netk]', mode='WRITE', user='k')
KR = '/ system configuration role kr rule '
AEND = {'neu': (51, f'set / {T1} 51 description rest'), 'geändert': (50, f'set / {T1} 50 description rest50'), 'gelöscht': (53, f'delete / {T1} 53')}
def fremd(): shot('v', 'enter candidate private name fremd', f'set / {T1} 55 description vonV')
def zeile(b): return b.replace('\r', '').strip()
def fall(art, teil, c, n, sitzung):
    fresh(); rot(pol(RECHT)); fremd(); rest(c, *([f'set / {T1} 54 description offen'] if teil == 'teils' else []))
    if art == 'Policy': rot(pol(RECHT, rule('d', S(n), 'DENY', user='k')))
    if art == 'nur Schreiben': rot(pol(RECHT, rule('d', S(n), 'READ' and 'DENY', mode='WRITE', user='k')))
    if art == 'Rolle': cfg(N, '/ system configuration pathz use-exclusively false'); cfg(N, f'{KR}"acl acl-filter t1 type ipv4 entry {n}" action deny')
    vor = desc(); a = Mit(); frage = b'Are you sure? (y/[n])' in a.open; d = nur(a, 'discard stay'); lebt = a.p.poll() is None
    a.w(CLR.encode() + b'\r'); b = a.rd(5, quiet=1).decode(errors='replace'); time.sleep(.3); s = sid(); weg = 'netk' not in NM(); a.kill(); time.sleep(.4)
    gleich = desc() == vor; fr = 'vonV' in cli(N, 'info from state / system configuration candidate fremd') or 'fremd' in NM(); vs = sitzung.p.poll() is None
    a = Mit(); f2 = b'Are you sure?' in a.open; d2 = nur(a, 'discard stay'); a.cmd(f'set / {T1} 52 description auftrag'); a.w(b'commit now\r'); a.rd(4, quiet=.8); a.kill(); e = desc()
    if art == 'Rolle': cfg(N, f'delete {KR}"acl acl-filter t1 type ipv4 entry {n}"'); cfg(N, '/ system configuration pathz use-exclusively true')
    return dict(frage=frage, discard=d, antwort=zeile(b), sitzung_danach=s, weg=weg, gleich=gleich, fremder_entwurf=fr, fremde_sitzung=vs, naechster=(f2, d2), auftrag=e.get(52), rest_wirksam=any('rest' in x for x in e.values()) or (53 not in e))
if sys.argv[4] == 'matrix':
    x = SC('v', 'enter candidate private name vsitz'); erst = True
    for art in sys.argv[5].split(','):
        for teil in ('ganz', 'teils'):
            for op, (n, c) in AEND.items():
                r = fall(art.replace('-', ' '), teil, c, n, x)
                if erst: print('  Texte:', repr(r['discard']), '|', repr(r['antwort'])); erst = False
                print(f"  {art} | {teil} | {op}: Rückfrage {r['frage']} | discard abgewiesen {'No authorization' in (r['discard'] or '')}, darin Nothing {'Nothing to discard' in (r['discard'] or '')} | Cleared {'Cleared candidate' in r['antwort']}, Rest weg {r['weg']}, Sitzung danach {r['sitzung_danach']} | Gerät gleich {r['gleich']}, fremder Entwurf {r['fremder_entwurf']}, fremde Sitzung {r['fremde_sitzung']} | nächster Lauf Rückfrage {r['naechster'][0]}, {r['naechster'][1]!r}, Auftrag {r['auftrag']}, Rest wirksam {r['rest_wirksam']}", flush=True)
    x.kill()
else:
    # abriss <ms,ms,...> <Runden>: Client wird beendet; netz <ms,ms,...> <Runden>: Pakete gehen ab dann verloren, ssh-server timeout 10
    netz = sys.argv[4] == 'netz'; cfg(N, f'/ system ssh-server mgmt timeout {10 if netz else 0}'); time.sleep(5)
    print('### Verbindung endet nach clear:', 'Netz weg' if netz else 'Client beendet')
    for ms in [int(x) for x in sys.argv[5].split(',')] * int(sys.argv[6]):
        fresh(); rot(pol(RECHT)); fremd(); rest(AEND['neu'][1]); rot(pol(RECHT, rule('d', S(51), 'DENY', user='k'))); vor = desc(); a = Mit(); d = nur(a, 'discard stay')
        pt = re.search(r':(\d+)\s+\S+:22\b', subprocess.run(f'ss -tnp | grep pid={a.p.pid},', shell=True, capture_output=True, text=True).stdout).group(1)
        a.w(CLR.encode() + b'\r'); time.sleep(ms / 1000); t = time.monotonic()
        if netz: ipt('-I', pt)
        o = b''
        try: o = a.p.stdout.read() or b''
        except OSError: pass
        a.p.kill(); a.kill(); f = frei(t, 60) if netz else ''; time.sleep(.5 if netz else 2)
        if netz: ipt('-D', pt)
        roh = cli(N, 'info from state / system configuration candidate *'); n = NM(); inhalt = 'vonV' in shot('v', 'enter candidate private name fremd', 'diff')
        if 'fremd' not in n or not inhalt: print('    Rohtext:', repr(roh[:400]), '| zweites Lesen', n, '| Inhalt des fremden Entwurfs da', inhalt)
        gl = {**desc(), 20: 0} == {**vor, 20: 0}; a = Mit(); d2 = nur(a, 'discard stay'); a.kill()
        print(f'  nach {ms} ms: Antwort bis dahin {"Cleared candidate" if b"Cleared candidate" in o else "ohne Cleared"} | {f} | Rest {"liegt" if "netk" in n else "weg"}, fremder Entwurf {"fremd" in n}, Gerät sonst gleich {gl}, nächstes discard {(d2 or "").splitlines()[-1:]}', flush=True)
    cfg(N, '/ system ssh-server mgmt timeout 0')

fresh()
