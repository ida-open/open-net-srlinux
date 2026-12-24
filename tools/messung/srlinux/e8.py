from elib import *
import signal
if 'rest10' in NM0(): cli(N, 'tools system configuration candidate rest10 clear')
pl = pz.AuthorizationPolicy(); pl.rules.extend([r for r in P.rules if r.id != 'd59']); rot(pl); c = cfg(N, '/ system configuration idle-timeout 10'); o = shot('k', 'enter candidate private exclusive name rest10', f'set / {T1} 59 description rest10'); rot(P); print('REST10', c, repr(o), NM0(), int(time.time()), flush=True)
def ports(): return set(re.findall(r':22\s+\S+?:(\d+)\s', subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'ss', '-tn', 'state', 'established'], capture_output=True, text=True).stdout + '\n'))
ALL = []
def con(rnd, g, d):
    time.sleep(d); t = time.monotonic(); p = subprocess.Popen(SSHO + ['-v', '-N', f'k@{h}'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE); pt = None; au = False
    for line in p.stderr:
        if b'Authenticated to' in line: au = True; m = re.search(r':(\d+)\s+\S+:22\b', subprocess.run(f'ss -tnp | grep pid={p.pid},', shell=True, capture_output=True, text=True).stdout); pt = m and m.group(1); break
    ALL.append((rnd, round(t - g, 3), round(time.monotonic() - g, 2), pt, p, au))
for rnd in range(8):
    cfg(N, '/ system ssh-server mgmt timeout 0'); time.sleep(3); th = threading.Thread(target=cfg, args=(N, '/ system ssh-server mgmt timeout 10')); th.start(); g = None; e = time.monotonic() + 12
    while time.monotonic() < e:
        if '10' in str(k.get('/system/ssh-server[name=mgmt]/timeout', 'ALL')): g = time.monotonic(); break
    ct = [threading.Thread(target=con, args=(rnd, g, d)) for d in (0, .03, .1, .25)]; [x.start() for x in ct]; [x.join(8) for x in ct]; th.join()
L = [x for x in ALL if x[5]]; [x[4].send_signal(signal.SIGSTOP) for x in L]; time.sleep(50); E = ports()
print('Verbindungen, die erst nach gNMI=10 begonnen haben (Runde, Beginn, angemeldet nach s):', len(ALL), 'angenommen', len(L), 'abgewiesen', len(ALL) - len(L)); print('  mit ALTEM Wert:', sorted((x[0], x[1], x[2]) for x in L if x[3] in E)); print('  mit neuem:', sorted((x[0], x[1], x[2]) for x in L if x[3] not in E), flush=True)
for x in ALL: x[4].kill(); x[4].wait()
