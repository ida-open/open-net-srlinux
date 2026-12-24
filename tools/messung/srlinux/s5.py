from nlib import *
import threading, random
N, VER, MODE, DUR = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
h = ip(N); k, v, v2 = C(h, 'k'), C(h, 'v'), C(h, 'v')
cfg(N, '/ system configuration pathz use-exclusively true')
P = base('v'); D = base('v', extra=[rule('d', E + '[sequence-id=10]', 'DENY', user='k')])
assert v.rotate(P) == 'ok'; time.sleep(1)
RM = ['tools system configuration pathz-policy remove', 'tools system aaa authorization pathz-policy remove']
stop = False; ev = []; bad = []
def setux(val):
    u = gn.Update(path=path(UX)); u.val.json_ietf_val = val.encode()
    v.g.Set(gn.SetRequest(update=[u]), metadata=v.md, timeout=10)
def flip(i):
    if MODE == 'ux': setux('false' if i % 2 == 0 else 'true'); return 'ok'
    if MODE == 'policy': return v.rotate(D if i % 2 == 0 else P)
    if i % 2 == 0: return next((o.strip() for o in (cli(N, c) for c in RM) if 'removed' in o), 'NICHT ENTFERNT')
    return v.rotate(P)
def writer():
    i = 0
    while not stop or i % 2:
        a = time.monotonic()
        try: r = flip(i)
        except Exception as e: r = str(e)[:200]
        if r != 'ok' and 'removed' not in r: bad.append(r)
        ev.append((a, time.monotonic())); i += 1; time.sleep(random.uniform(.05, .6))
def obs():
    r = k.pget(); u = k.get(UX, 'CONFIG'); return (r if isinstance(r, str) else r.SerializeToString(deterministic=True)), json.dumps(u)
def good(o):
    if o[1] != '[true]' or isinstance(o[0], str): return False
    pol = pz.GetResponse.FromString(o[0]).policy
    return any(r.id == 'k-acl' for r in pol.rules) and not any(r.action == pz.ACTION_DENY and r.mode == pz.MODE_READ for r in pol.rules)
t = threading.Thread(target=writer); t.start(); t0 = time.monotonic()
n = miss = ok_full = unproved_full = viol = aba = errs = 0; ex = []; lat = []
while time.monotonic() - t0 < DUR:
    a = time.monotonic(); o1 = obs(); r = seqs(k.get(E)); m = time.monotonic(); o2 = obs(); b = time.monotonic()
    n += 1; lat.append(b - a)
    if isinstance(r, str): errs += 1; ex.append(r[:100]); continue
    proof = o1 == o2 and good(o1)
    if 10 not in r:
        miss += 1
        if proof:
            flips = [e for e in list(ev) if e[0] < b and e[1] > a]
            if len(flips) >= 2: aba += 1
            else: viol += 1; ex.append(f'VERLETZUNG a={a-t0:.3f} b={b-t0:.3f} letzte Wechsel={[(round(x-t0,3),round(y-t0,3)) for x,y in ev[-3:]]}')
    elif proof: ok_full += 1
    else: unproved_full += 1
stop = True; t.join()
lat.sort()
print(f'{VER} {MODE}: Laeufe={n} Wechsel={len(ev)} | 10 fehlt={miss} davon trotz Beleg={viol} (hin und zurueck={aba}) | 10 da, belegt={ok_full}, unbelegt={unproved_full} | Fehler={errs} | Dauer median {lat[len(lat)//2]*1000:.0f} ms max {lat[-1]*1000:.0f} ms | Schreibfehler={len(bad)} {bad[:2]}')
for x in ex[:6]: print('   ', x)
cfg(N, '/ system configuration pathz use-exclusively true'); print('   Ende', v.rotate(P))
