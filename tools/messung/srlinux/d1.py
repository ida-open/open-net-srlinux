from dlib import *
print('### 1 zweite Sitzung von K'); fresh(); a = SC('k', M, f'set / {T1} 51 description erste'); i = sid(); print('  erste Sitzung', i, a.out, sess()[:120])
for n, e in enumerate(['private exclusive name netk', 'private name netk', 'name netk', 'exclusive name netk', 'private exclusive name netk2', 'private name netk3', 'private exclusive', 'private', 'exclusive', 'shared', '']):
    o = shot('k', f'enter candidate {e}'.strip(), f'set / {T1} 20 description zweite{n}', 'commit now'); print(f'  [{e}]: {o[:230]} -> 20={desc().get(20)}', flush=True)
print('  K ueber gNMI:', gset(k, upd=[(S(20) + '/description', 'gnmi')])[:140], '| Sitzung gleich', sid() == i, '| Entwuerfe', NM())
print('  diff der ersten:', short(a.do('diff flat'), 300), '| commit:', short(a.do('commit now', 3), 200), '|', desc(), flush=True); a.kill()
print('### 2 Luecke bei discard stay'); fresh(); a = SC('k', M); i = sid(); st = sess()[:140]; print('  leer verwerfen:', repr(a.do('discard stay')), 'Sitzung', sid() == i)
res = {'v': [], 'k': []}; stop = threading.Event()
def loop(w, c):
    while not stop.is_set(): res[w].append(gset(c, upd=[(S(20) + '/description', 'luecke-' + w)], t=8))
th = [threading.Thread(target=loop, args=x) for x in (('v', v), ('k', k))]; [t.start() for t in th]; outs = {}; t0 = time.monotonic(); n = 0
while time.monotonic() - t0 < 25:
    a.do(f'set / {T1} 51 description runde{n}', .5, .1); o = short(a.do('discard stay', 1.5, .15), 120); outs[o] = outs.get(o, 0) + 1; n += 1
same = sid() == i; stop.set(); [t.join() for t in th]
print(f'  {n} Runden, Antworten {outs}\n  Versuche', {w: (len(r), 'ok:', r.count('ok'), 'andere:', sorted({x[:60] for x in r if x != 'ok'})) for w, r in res.items()}, '| Sitzung gleich', same, sess()[:140] == st, desc())
print('  danach setzen und uebernehmen:', a.do(f'set / {T1} 52 description auftrag'), short(a.do('commit now', 3), 100), desc(), '| Gegenprobe V:', gset(v, upd=[(S(20) + '/description', 'visible')]), flush=True); a.kill()
