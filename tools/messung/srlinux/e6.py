from elib import *
import signal
print('### Wechsel 0 -> 10 waehrend laufend Verbindungen entstehen')
def ports(): return set(re.findall(r':22\s+\S+?:(\d+)\s', subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'ss', '-tn', 'state', 'established'], capture_output=True, text=True).stdout + '\n'))
for rnd in range(3):
    fresh(); cfg(N, '/ system ssh-server mgmt timeout 0'); time.sleep(6); C = []; G = []; stop = threading.Event(); z = time.monotonic(); T = lambda: time.monotonic() - z
    def con(off):
        time.sleep(off)
        while not stop.is_set():
            t = T(); p = subprocess.Popen(SSHO + ['-v', '-N', f'k@{h}'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE); pt = None; conn = auth = None
            for line in p.stderr:
                if b'Connection established' in line: conn = T(); m = re.search(r':(\d+)\s+\S+:22\b', subprocess.run(f'ss -tnp | grep pid={p.pid},', shell=True, capture_output=True, text=True).stdout); pt = m and m.group(1)
                if b'Authenticated to' in line: auth = T(); break
            if auth: C.append((t, conn, auth, pt, p))
            else: p.kill(); C.append((t, None, None, None, None))
            time.sleep(.3)
    def rd():
        while not stop.is_set(): G.append((T(), str(k.get('/system/ssh-server[name=mgmt]/timeout', 'ALL')))); time.sleep(.01)
    th = [threading.Thread(target=con, args=(x * .1,)) for x in range(3)] + [threading.Thread(target=rd)]; [t.start() for t in th]; time.sleep(2); c0 = T(); r = cfg(N, '/ system ssh-server mgmt timeout 10'); c1 = T(); time.sleep(4); stop.set(); [t.join(10) for t in th]
    g = next((t for t, x in G if '10' in x), None); L = [x for x in C if x[4]]; [x[4].send_signal(signal.SIGSTOP) for x in L]; time.sleep(50); E = ports(); old = [x for x in L if x[3] in E]; new = [x for x in L if x[3] not in E]
    print(f'  Runde {rnd}: commit {r} {c0:.2f} bis {c1:.2f}s, gNMI zeigt 10 ab {g and round(g, 2)}s ({len(G)} Lesungen); Verbindungen {len(L)}, abgewiesen {sorted(round(x[0], 2) for x in C if not x[4])}; mit altem Wert {len(old)}, mit neuem {len(new)}')
    print('    nach gNMI=10 begonnen, aber alter Wert:', [(round(x[0] - g, 2), round(x[1] - g, 2), round(x[2] - g, 2)) for x in old if g and x[0] > g], '| letzter alter Verbindungsaufbau relativ zu gNMI', max((round(x[1] - g, 2) for x in old), default=None), '| erster neuer', min((round(x[1] - g, 2) for x in new), default=None), flush=True)
    for x in L: x[4].kill(); x[4].wait()
