"""Rest, den K nicht lesen darf: Frist erst danach klein stellen (frist <Minuten> <Wartezeit>), durch den Admin entfernen (admin)
oder waehrend K es immer wieder versucht (versuche <Minuten> <Pause> <Dauer>)."""
from elib import *
Q = sys.argv[4]; D = pol(rule('d51', S(51), 'DENY', user='k'))
SET = [f'set / {T1} 51 description rest', f'set / {T1} 50 description rest50', f'delete / {T1} 53']
D3 = pol(*[rule(f'd{n}', S(n), 'DENY', user='k') for n in (50, 51, 53)])
def lage(): return shot('k', M, 'discard stay')[:150]
if Q == "versuche":
    # K oeffnet den Entwurf alle <sys.argv[6]> Sekunden und wird beim Verwerfen abgewiesen
    m, pause = sys.argv[5], float(sys.argv[6]); fresh(); print("### Frist", m, "min, K versucht es alle", pause, "s:", cfg(N, f"/ system configuration idle-timeout {m}")); rest(*SET); t = time.monotonic(); rot(D3); n = 0; o = ""
    while time.monotonic() - t < float(sys.argv[7]):
        time.sleep(pause); o = shot("k", M, "discard stay"); n += 1
        if "No authorization" not in o: break
    print(f"  Entwuerfe {NM()} nach {time.monotonic() - t:.0f}s, {n} Versuche, letzte Antwort {o[:120]!r}", flush=True)
    t = time.monotonic()
    while "netk" in NM() and time.monotonic() - t < 200: time.sleep(2)
    print(f"  ohne weitere Versuche: Entwuerfe {NM()} nach {time.monotonic() - t:.0f}s", flush=True); rot(P); cfg(N, "delete / system configuration idle-timeout")
elif Q == "frist":
    m = sys.argv[5]; cfg(N, 'delete / system configuration idle-timeout'); fresh(); rest(*SET); t0 = time.monotonic(); rot(D3); b = desc()
    print(f'### Rest liegt, K darf ihn nicht lesen, Werk 10080: {NM()}, K verwirft: {lage()!r}'); time.sleep(float(sys.argv[6])); t0b = time.monotonic()
    c = cfg(N, f'/ system configuration idle-timeout {m}'); t = time.monotonic(); print(f'  Rest liegt {t - t0:.0f}s, dann Frist {m} min: {c}, Rest {NM()}', flush=True)
    while time.monotonic() - t < 60 * float(m) + 400 and 'netk' in NM(): time.sleep(2)
    print(f'  Rest weg {"netk" not in NM()} nach {time.monotonic() - t:.0f}s ab Umstellung, {time.monotonic() - t0:.0f}s ab letztem Setzen | Geraet unveraendert {desc() == b}'); print('  K weiter ohne Leserecht: discard stay', repr(lage()), '| neuer Auftrag', repr(shot('k', M, 'discard stay', f'set / {T1} 52 description auftrag', 'commit now')), desc()); rot(P); print('  mit Recht: diff', repr(rest('diff flat')), flush=True)
    cfg(N, 'delete / system configuration idle-timeout')
else:
    fresh(); rest(*SET); shot('v', 'enter candidate private name fremd', f'set / {T1} 55 description vonV'); rot(D3); b = desc(); print('### Admin entfernt den Rest:', NM(), 'K verwirft:', repr(lage()))
    print('  V versucht es:', repr(shot('v', 'tools system configuration candidate netk clear')), NM())
    r = subprocess.run(['docker', 'exec', '-u', 'root', N, 'sr_cli', 'tools system configuration candidate netk clear'], capture_output=True, text=True); t = time.monotonic(); print('  Admin: tools system configuration candidate netk clear ->', repr(r.stdout + r.stderr), '| Entwuerfe', NM(), '| Geraet unveraendert', desc() == b)
    print('  K ohne Leserecht, neuer Auftrag:', repr(shot('k', M, 'discard stay', f'set / {T1} 52 description auftrag', 'commit now')), desc()); rot(P); print('  Entwurf von K leer:', repr(rest('diff flat')), '| fremder Entwurf unveraendert:', repr(shot('v', 'enter candidate private name fremd', 'diff flat')))
    c = SC('k', M, f'set / {T1} 51 description offen'); time.sleep(.6); print('  waehrend offener Sitzung von K:', sid(), repr(short(cli(N, 'tools system configuration candidate netk clear'), 200)), '| Sitzung', sid(), '| commit', repr(short(c.do('commit now', 3), 120)), list(acl()), flush=True); c.kill(); fresh()
