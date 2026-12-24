"""Welchen SSH-Wert haben Verbindungen, die rund um seine Änderung entstehen? Aufruf: e10 <alt> <neu> <Runden>

Alle 0,3 s beginnt eine Verbindung, von 2 s vor bis 5 s nach dem Commit. Danach stehen alle Clients still: Eine
Verbindung mit dem Wert 10 beendet das Gerät nach rund 40 s, eine mit dem Wert 0 bleibt."""
from elib import *
import signal
alt, neu, runden = sys.argv[4], sys.argv[5], int(sys.argv[6])
W = '/system/ssh-server[name=mgmt]/timeout'
def ports():
    r = subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'ss', '-tn', 'state', 'established'], capture_output=True, text=True)
    return set(re.findall(r':22\s+\S+?:(\d+)\s', r.stdout + '\n'))
def con(rnd, z, ab, L):
    time.sleep(ab); t = time.monotonic() - z
    p = subprocess.Popen(SSHO + ['-v', '-N', f'k@{h}'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    port = None
    for line in p.stderr:
        if b'Authenticated to' in line:
            m = re.search(r':(\d+)\s+\S+:22\b', subprocess.run(f'ss -tnp | grep pid={p.pid},', shell=True, capture_output=True, text=True).stdout)
            port = m and m.group(1); break
    L.append(dict(rnd=rnd, t=t, an=time.monotonic() - z, port=port, p=p))
fresh(); rot(P); L, G = [], {}
for rnd in range(runden):
    cfg(N, f'/ system ssh-server mgmt timeout {alt}'); time.sleep(6); z = time.monotonic()
    th = [threading.Thread(target=con, args=(rnd, z, i * .3, L)) for i in range(24)]; [t.start() for t in th]
    time.sleep(2); c = threading.Thread(target=cfg, args=(N, f'/ system ssh-server mgmt timeout {neu}')); c.start()
    while time.monotonic() - z < 12:
        w = str(k.get(W, 'ALL')); a = time.monotonic() - z
        if re.search(rf'\b{neu}\b', w): G[rnd] = a; break
        time.sleep(.01)
    [t.join(15) for t in th]; c.join()
da = [x for x in L if x['port']]; [x['p'].send_signal(signal.SIGSTOP) for x in da]; time.sleep(50); E = ports()
wert = lambda x: '0' if x['port'] in E else '10'
print(f'### SSH-Wert {alt} -> {neu}: {runden} Runden, Zeiten in s, gerechnet ab der Anzeige des neuen Werts über gNMI', 'Anzeige fehlt!' if len(G) < runden else '')
rel = lambda x: round(x['t'] - G[x['rnd']], 2)
ab = sorted(rel(x) for x in L if not x['port'])
print('  Verbindungen', len(L), '| angenommen', len(da), '| abgewiesen, Beginn:', ab)
nach = [x for x in da if rel(x) > 0]
print('  nach der Anzeige begonnen und angenommen:', len(nach), '| davon mit altem Wert:', [rel(x) for x in nach if wert(x) == alt], '| frühester Beginn', min(map(rel, nach), default=None))
print('  vor der Anzeige begonnen, mit neuem Wert:', sorted(rel(x) for x in da if rel(x) <= 0 and wert(x) == neu))
print('  letzter Beginn mit altem Wert', max((rel(x) for x in da if wert(x) == alt), default=None), '| Dauer der Anmeldung', round(min(x['an'] - x['t'] for x in da), 2), 'bis', round(max(x['an'] - x['t'] for x in da), 2))
for x in L: x['p'].kill(); x['p'].wait()
cfg(N, '/ system ssh-server mgmt timeout 0')
