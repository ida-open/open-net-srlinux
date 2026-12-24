from clilib import *
M = 'enter candidate private exclusive name netk'; NM = lambda: re.findall(r'candidate (\S+) \{', cli(N, 'info from state / system configuration candidate *'))
def ipt(op, pt):
    for ch, o in (('INPUT', 'dport 22 --sport'), ('OUTPUT', 'sport 22 --dport')): subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'iptables', op, ch, '-p', 'tcp', *f'--{o} {pt} -j DROP'.split()], check=True)
def case(lbl, idle=600, ssh=0, env=None, tty=False, drop=True, limit=150):
    cc = cfg(N, f'/ system aaa authentication idle-timeout {idle}\n/ system ssh-server mgmt timeout {ssh}\ndelete / {T1} 51')
    time.sleep(5); c = (TC if tty else SC)('k', *([f'environment session-idle-timeout {env}'] if env is not None else []), M, f'set / {T1} 51 description rest'); a = time.monotonic(); time.sleep(.6); i = sid(); pt = None; assert i, c.out
    if drop:
        pt = re.search(r':(\d+)\s+\S+:22\b', subprocess.run(f'ss -tnp | grep pid={c.p.pid},', shell=True, capture_output=True, text=True).stdout).group(1); ipt('-I', pt); c.kill()
    r = ''
    seen = []
    while time.monotonic() - a < limit:
        r = gset(k, upd=[(S(50) + '/description', 'eigen')], t=20)
        if r == 'ok': break
        time.sleep(2)
        if not drop:
            z = c.read(.3, .1)
            if 'logout' in z or 'idle' in z or 'ENDE' in z: seen.append((round(time.monotonic() - a), short(re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', z), 70)))
    t = time.monotonic() - a; d = gset(k, dele=[S(50)]); gset(k, upd=[(S(50), {'description': 'eigen'})]) if d == 'ok' else 0; s = sess()[:90]
    if r != 'ok' and i: cli(N, f'tools system configuration session {i} clear')
    o = '' if drop else short(c.read(1, .4), 200); c.kill()
    if pt: ipt('-D', pt)
    print('   Meldungen', seen[:4], seen[-1:])
    print(f'  {lbl} (cfg {cc}, Sitzung {i}): {"FREI" if r == "ok" else "NICHT FREI"} nach {t:.0f}s | gNMI-Entzug {d[:60]} | Sitzung danach [{s.strip()}] {o} | Rest {NM()} 51 im Geraet {51 in acl()} | K diff {shot("k", M, "diff flat")!r} | K discard {shot("k", M, "discard now")!r} -> {NM()}', flush=True)
Q = sys.argv[4]
if Q == 'a':
    case('Terminal, Verbindung steht, 60 s', idle=60, tty=True, drop=False, limit=420)
    case('Terminal, Netz weg, 60 s', idle=60, tty=True, limit=420)
elif Q == 'b': case('ohne Terminal, Netz weg, WERK', limit=1080)
elif Q == 'c': case('Terminal, Netz weg, WERK, K setzt eigene Grenze 0', tty=True, env=0, limit=1080)
elif Q == 'kurz2':
    v.rotate(P); time.sleep(.3)
    case('Terminal, Netz weg, 60 s', idle=60, tty=True); case('Terminal, Verbindung steht, untaetig, 60 s', idle=60, tty=True, drop=False); case('Terminal, Netz weg, 60 s, K setzt eigene Grenze 0', idle=60, tty=True, env=0, limit=180)
    case('ohne Terminal, Netz weg, SSH-Grenze 10', ssh=10, limit=120); case('ohne Terminal, Verbindung steht, SSH-Grenze 10', ssh=10, drop=False, limit=90); case('ohne Terminal, Netz weg, SSH-Grenze 60', ssh=60, limit=330)
elif Q == 'kurz':
    print('### 4 und 5: Lesen und Aendern durch K')
    X = pz.AuthorizationPolicy(); X.CopyFrom(P); v.rotate(X); time.sleep(.3)
    G = ('/system/aaa/authentication/idle-timeout', '/system/ssh-server[name=mgmt]/timeout', '/system/configuration/max-candidates')
    print('  gNMI ohne Erlaubnis:', [short(k.get(g, 'ALL')) for g in G]); X.rules.extend([rule(f'g{i}', g, user='k') for i, g in enumerate(G)]); v.rotate(X); time.sleep(.3)
    print('  gNMI mit Erlaubnis, ALL:', [short(k.get(g, 'ALL')) for g in G], 'CONFIG:', [short(k.get(g, 'CONFIG')) for g in G])
    print('  CLI:', shot('k', 'info from running detail / system aaa authentication idle-timeout')); print('  K aendert idle-timeout:', shot('k', 'enter candidate private', 'set / system aaa authentication idle-timeout 0', 'commit now')[:160])
    print('  Umgebung:', re.findall(r'session-idle-timeout\W+value = (\S+)', shot('k', 'environment show').replace(']', ' ')), '| nach Setzen', shot('k', 'environment session-idle-timeout 0', 'environment show')[-0:][:0], re.findall(r'session-idle-timeout\W+value = (\S+)', subprocess.run(['ssh', '-F', '/dev/null', '-i', KEY, '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null', '-o', 'BatchMode=yes', f'k@{h}'], input='environment session-idle-timeout 0\nenvironment show\n', capture_output=True, text=True).stdout.replace(']', ' ')))
    c = SC('k', 'enter candidate private'); print('  Zustand der Sitzung:', short(cli(N, 'info from state / system aaa authentication session *'), 700)); c.kill()
    v.rotate(P); time.sleep(.3)
    case('Netz weg, 60 s', idle=60); case('Netz weg, 60 s, Terminal', idle=60, tty=True); case('Verbindung steht, untaetig, 60 s', idle=60, drop=False)
    case('Netz weg, 60 s, K setzt eigene Grenze 0', idle=60, env=0); case('Netz weg, Werk 600 s, K setzt eigene Grenze 30', env=30); case('Netz weg, Werk 600 s, SSH-Grenze 60', ssh=60)
else: case('Netz weg, WERKSEINSTELLUNG' + (', Terminal' if Q == 'tty' else ''), tty=Q == 'tty', limit=1080)
