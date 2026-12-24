"""Schritte 6 bis 8. K liest ueber gNMI und schreibt ueber gNMI (6) bzw. NETCONF (7, 8)."""
from nlib import *
import threading, os
N, VER, STEP = sys.argv[1], sys.argv[2], sys.argv[3]
h = ip(N); KEY = f'{ARBEIT}/{VER}/id'
NS = 'xmlns="urn:ietf:params:xml:ns:netconf:base:1.0"'
A = 'xmlns="urn:nokia.com:srlinux:acl:acl"'
I = 'xmlns="urn:nokia.com:srlinux:chassis:interfaces"'


class NC:
    """offene NETCONF-Sitzung"""
    def __init__(s, user):
        s.p = subprocess.Popen(['ssh', '-F', '/dev/null', '-i', KEY, '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=no',
                                '-o', 'UserKnownHostsFile=/dev/null', '-o', 'LogLevel=ERROR', '-o', 'BatchMode=yes', '-s', f'{user}@{h}', 'netconf'],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        os.set_blocking(s.p.stdout.fileno(), False)
        s.n = 0; s.buf = b''
        s.p.stdin.write(b'<hello xmlns="urn:ietf:params:xml:ns:netconf:base:1.0"><capabilities><capability>urn:ietf:params:netconf:base:1.0</capability></capabilities></hello>]]>]]>\n')
        s.p.stdin.flush(); s.read(10)

    def read(s, t):
        e = time.monotonic() + t
        while time.monotonic() < e:
            d = s.p.stdout.read()
            if d:
                s.buf += d
            if b']]>]]>' in s.buf:
                a, s.buf = s.buf.split(b']]>]]>', 1)
                return a.decode(errors='replace')
            if s.p.poll() is not None:
                return 'SITZUNG ENDE'
            time.sleep(.02)
        return 'KEINE ANTWORT'

    def rpc(s, body, t=12, raw=False):
        s.n += 1
        try:
            s.p.stdin.write(f'<rpc message-id="{s.n}" {NS}>{body}</rpc>]]>]]>\n'.encode()); s.p.stdin.flush()
        except OSError as e:
            return f'SITZUNG WEG {e}'
        r = s.read(t)
        if raw:
            return r
        if '<ok' in r:
            return 'ok'
        tag = re.search(r'error-tag>([^<]*)', r); m = re.search(r'error-message[^>]*>([^<]*)', r)
        return f"FEHLER {tag.group(1) if tag else ''}: {short(m.group(1), 170) if m else short(r, 170)}"

    def lock(s, ds): return s.rpc(f'<lock><target><{ds}/></target></lock>')
    def unlock(s, ds): return s.rpc(f'<unlock><target><{ds}/></target></unlock>')
    def commit(s): return s.rpc('<commit/>', 25)
    def discard(s): return s.rpc('<discard-changes/>')

    def edit(s, cfg_xml):
        return s.rpc(f'<edit-config><target><candidate/></target><default-operation>merge</default-operation><config>{cfg_xml}</config></edit-config>')

    def entry(s, seq, op='merge', inner='', f='t1'):
        return s.edit(f'<acl {A}><acl-filter><name>{f}</name><type>ipv4</type><entry xmlns:nc="urn:ietf:params:xml:ns:netconf:base:1.0" nc:operation="{op}"><sequence-id>{seq}</sequence-id>{inner}</entry></acl-filter></acl>')

    def filt(s, op='delete', f='t1'):
        return s.edit(f'<acl {A}><acl-filter xmlns:nc="urn:ietf:params:xml:ns:netconf:base:1.0" nc:operation="{op}"><name>{f}</name><type>ipv4</type></acl-filter></acl>')

    def kill(s):
        s.p.kill(); s.p.wait()

    def close(s):
        s.rpc('<close-session/>'); s.p.kill(); s.p.wait()


def acl():
    """Bestand im Geraet, unabhaengig von den Konten"""
    t = cli(N, 'info flat from running / acl acl-filter t1 type ipv4')
    d = {}
    for m in re.finditer(r'entry (\d+)(?: (.*))?', t):
        d.setdefault(int(m.group(1)), []).append((m.group(2) or '').strip())
    return {a: '; '.join(sorted(x for x in b if x)) for a, b in sorted(d.items())}


def bind():
    return short(cli(N, 'info flat from running / acl interface *'), 400)


def gset(c, upd=(), dele=(), rep=(), t=12):
    def u(p, val):
        x = gn.Update(path=path(p)); x.val.json_ietf_val = json.dumps(val).encode(); return x
    try:
        c.g.Set(gn.SetRequest(update=[u(*x) for x in upd], replace=[u(*x) for x in rep], delete=[path(p) for p in dele]), metadata=c.md, timeout=t)
        return 'ok'
    except grpc.RpcError as e:
        return err(e)[:230]


def reset():
    print('  Grundstand', cfg(N, f'''/ system aaa authorization role kr services [ cli netconf gnmi gnsi ] netconf allowed-operations [ get-config get edit-config validate lock unlock commit discard-changes close-session ]
/ system aaa authorization role vr services [ cli netconf gnmi gnsi ] netconf allowed-operations [ get-config get edit-config validate lock unlock commit discard-changes close-session kill-session ]
/ system configuration pathz use-exclusively true
delete / acl acl-filter t1 type ipv4
/ acl acl-filter t1 type ipv4 entry 10 description hidden action accept
/ acl acl-filter t1 type ipv4 entry 20 description visible action drop
/ acl acl-filter t1 type ipv4 entry 50 description eigen action accept
/ interface ethernet-1/1 admin-state enable subinterface 0
/ interface ethernet-1/2 admin-state enable subinterface 0'''))


P = pz.AuthorizationPolicy()
P.rules.extend([rule('k-w', '/acl', mode='WRITE', user='k'), rule('k-if', '/interface[name=*]', user='k'), rule('k-pz', '/system/configuration/pathz', user='k'),
                rule('v-r', '/', user='v'), rule('v-wa', '/acl', mode='WRITE', user='v'), rule('v-wi', '/interface[name=*]', mode='WRITE', user='v'),
                rule('v-ws', '/system', mode='WRITE', user='v')])
k, v = C(h, 'k'), C(h, 'v')
reset()
r = v.rotate(P); time.sleep(.6)
print('  Policy', r, '| Bestand', acl())
S = lambda n: f'{E}[sequence-id={n}]'


def vcand(txt):
    """V legt offene Aenderung im geteilten Entwurf ab (NETCONF, ohne Uebernahme)"""


if STEP == '6':
    print('### 6 gNMI Set')
    print('  gueltig + ungueltig:', gset(k, upd=[(S(60), {'description': 'gut'}), (S(61), {'description': 5, 'gibtsnicht': 1})]), '| danach', list(acl()))
    print('  Entzug 50 + ungueltiges Loeschen/Wert:', gset(k, dele=[S(50)], upd=[(S(62) + '/match/ipv4/protocol', 'unsinn')]), '| danach', list(acl()))
    print('  Entzug 50 + unerlaubt (/system/name):', gset(k, dele=[S(50)], upd=[('/system/name/host-name', 'x')]), '| danach', list(acl()))
    vn = NC('v')
    print('  V offen im Entwurf:', vn.entry(70, 'merge', '<description>von V</description>'))
    print('  K Set loescht 50:', gset(k, dele=[S(50)]), '| danach', acl())
    c = vn.rpc(f'<get-config><source><candidate/></source><filter type="subtree"><acl {A}><acl-filter><name>t1</name><type>ipv4</type></acl-filter></acl></filter></get-config>', raw=True)
    print('  Entwurf von V enthaelt:', re.findall(r'sequence-id>(\d+)', c), '| V commit:', vn.commit(), '| danach', list(acl()))
    print('  V offene Loeschung von 20:', vn.entry(20, 'delete'), '| K Set 63:', gset(k, upd=[(S(63), {'description': 'k'})]), '| danach', list(acl()), '| V verwirft', vn.discard(), list(acl()))
    vn.close()
    print('  -- Verbindung waehrend Set trennen')
    res = []
    for i, d in enumerate((.002, .01, .02, .04, .06, .09, .13, .18, .25, .4)):
        c2 = C(h, 'k'); c2.get(UX)
        big = [(S(1000 + 100 * i + j), {'description': f'lauf{i}'}) for j in range(60)]
        fut = c2.g.Set.future(gn.SetRequest(update=[(lambda x, val: (x.val.__setattr__('json_ietf_val', json.dumps(val).encode()), x)[1])(gn.Update(path=path(p)), val) for p, val in big]), metadata=c2.md, timeout=10)
        time.sleep(d); fin = fut.done(); fut.cancel(); c2.ch.close(); time.sleep(.8)
        m = len([x for x in acl() if 1000 + 100 * i <= x < 1100 + 100 * i])
        vn = NC('v'); cm = vn.entry(80, 'merge', f'<description>v{i}</description>'), vn.commit(); vn.close()
        m2 = len([x for x in acl() if 1000 + 100 * i <= x < 1100 + 100 * i])
        res.append(f'{d*1000:.0f}ms fertig={fin} im Geraet={m} nach V-commit={m2} {"" if cm == ("ok", "ok") else cm}')
    print('   ' + '\n   '.join(res))

if STEP == '7':
    print('### 7 Sperren'); kn = NC('k')
    print('  K lock candidate', kn.lock('candidate'), '| running', kn.lock('running')); b0 = acl(), bind()
    print('  K liest gNMI:', seqs(k.get(E)), '| ux', k.get(UX))
    vn = NC('v')
    print('  V NETCONF edit:', vn.entry(71, 'merge', '<description>v</description>')); print('  V NETCONF commit:', vn.commit(), '| lock', vn.lock('running'))
    b = f'<acl {A}><interface><interface-id>ethernet-1/2.0</interface-id><interface-ref><interface>ethernet-1/2</interface><subinterface>0</subinterface></interface-ref><input><acl-filter><name>t1</name><type>ipv4</type></acl-filter></input></interface></acl>'
    print('  V NETCONF Bindung:', vn.edit(b), '| commit', vn.commit())
    print('  V gNMI Set:', gset(v, upd=[(S(72), {'description': 'v'})]))
    bj = {'interface-ref': {'interface': 'ethernet-1/2', 'subinterface': 0}, 'input': {'acl-filter': [{'name': 't1', 'type': 'ipv4'}]}}
    print('  V gNMI Bindung:', gset(v, upd=[('/acl/interface[interface-id=ethernet-1/2.0]', bj)]))
    print('  CLI (admin) Eintrag:', cfg(N, '/ acl acl-filter t1 type ipv4 entry 73 description cli', 2)[:200])
    print('  CLI (admin) Bindung:', cfg(N, '/ acl interface ethernet-1/2.0 interface-ref interface ethernet-1/2 subinterface 0\n/ acl interface ethernet-1/2.0 input acl-filter t1 type ipv4', 2)[:200])
    for mode, close in (('private', ''), ('exclusive', '')):
        x = subprocess.run(['docker', 'exec', '-u', 'root', '-i', N, 'sr_cli'], input=f'enter candidate {mode}\n/ acl acl-filter t1 type ipv4 entry 74 description {mode}\ncommit now\n', capture_output=True, text=True, timeout=40)
        print(f'  CLI {mode}:', short(x.stdout + x.stderr, 200))
    print('  unveraendert waehrend Sperre:', (acl(), bind()) == b0, '| K liest', seqs(k.get(E)))
    print('  K edit 51:', kn.entry(51, 'create', '<description>k neu</description>'), '| commit', kn.commit(), '| danach', acl(), '|', bind())
    print('  K unlock', kn.unlock('running'), kn.unlock('candidate')); kn.close()
    print('  V NETCONF commit nach Freigabe:', vn.commit(), '| danach', list(acl()), '|', bind()); vn.discard(); vn.close()

if STEP == '8':
    print('### 8 verborgener Eintrag, ganzer Filter')
    for hid in ('rolle', 'nichts'):
        # NETCONF kennt nur die Rollenregeln; Rolle kr verbietet Eintrag 10
        cfg(N, ('' if hid == 'rolle' else 'delete ') + '/ system configuration role kr rule "acl acl-filter * type * entry 10"' + (' action deny' if hid == 'rolle' else ''))
        for how in ('discard', 'unlock', 'trennen', 'close-session'):
            kn = NC('k'); l = kn.lock('candidate'), kn.lock('running')
            e = kn.filt(); val = kn.rpc('<validate><source><candidate/></source></validate>')
            if how == 'discard': x = kn.discard(); u = kn.unlock('running'), kn.unlock('candidate'); kn.close()
            elif how == 'unlock': x = kn.unlock('candidate'), kn.unlock('running'); u = ''; kn.close()
            elif how == 'trennen': kn.kill(); x = u = ''
            else: kn.close(); x = u = ''
            time.sleep(1); vor = list(acl())
            vn = NC('v'); vc = vn.entry(90, 'merge', f'<description>{how}</description>'), vn.commit(); time.sleep(.3); nach = acl()
            print(f'  verborgen={hid} {how}: lock {l} | Filter loeschen {e} | validate {val} | {how} {x} {u} | vorher {vor} | V {vc} | danach {list(nach)}{"" if 10 in nach and 20 in nach else "  <<< VERLUST"}')
            vn.discard(); vn.close()
            if 10 not in nach or 20 not in nach: reset()
    cfg(N, '/ system configuration role kr rule "acl acl-filter * type * entry 10" action deny')

if STEP == '9':
    print('### 7 Gegenprobe ohne Sperre')
    bj = {'interface-ref': {'interface': 'ethernet-1/2', 'subinterface': 0}, 'input': {'acl-filter': [{'name': 't1', 'type': 'ipv4'}]}}
    print('  V gNMI Bindung:', gset(v, upd=[('/acl/interface[interface-id=ethernet-1/2.0]', bj)]), '|', bind()); print('  weg', cfg(N, 'delete / acl interface ethernet-1/2.0'))
    kn = NC('k'); print('  K sperrt', kn.lock('candidate'), kn.lock('running'), kn.entry(52, 'create', '<description>k</description>'))
    sid = re.search(r'session id (\d+)', gset(v, upd=[(S(75), {'description': 'v'})]))
    vn = NC('v'); print('  V kill-session', vn.rpc(f'<kill-session><session-id>{sid.group(1)}</session-id></kill-session>') if sid else 'keine id')
    time.sleep(1); print('  K commit danach:', kn.commit(), '|', list(acl()), '| V commit', vn.commit(), list(acl())); vn.close(); kn.kill()

if STEP == '10':
    print('### 8 Sichtbarkeit und Varianten')
    print('  Rolle kr:', short(cli(N, 'info flat from running / system configuration role kr'), 500)); print('  Konto k:', short(cli(N, 'info flat from running / system aaa authentication user k role'), 200))
    GL = f'<get-config><source><running/></source><filter type="subtree"><acl {A}><acl-filter><name>t1</name><type>ipv4</type></acl-filter></acl></filter></get-config>'
    def see(ds='running'):
        q = NC('k'); r = q.rpc(GL.replace('<running/>', f'<{ds}/>'), raw=True); q.close(); return re.findall(r'sequence-id>(\d+)', r)
    RL = '/ system configuration role kr rule '
    for lbl, c in (('deny 10', RL + '"acl acl-filter * type * entry 10" action deny'), ('dazu deny Feld in 20', RL + '"acl acl-filter * type * entry 20 description" action deny')):
        print(f'  {lbl}:', cfg(N, c), '| K sieht ueber NETCONF', see())
        for dop in ('merge', 'none'):
            for op in ('delete', 'remove', 'replace'):
                kn = NC('k'); l = kn.lock('candidate'), kn.lock('running')
                e = kn.rpc(f'<edit-config><target><candidate/></target><default-operation>{dop}</default-operation><config><acl {A}><acl-filter xmlns:nc="urn:ietf:params:xml:ns:netconf:base:1.0" nc:operation="{op}"><name>t1</name><type>ipv4</type></acl-filter></acl></config></edit-config>')
                x = kn.discard(); u = kn.unlock('running'), kn.unlock('candidate'); kn.close()
                vn = NC('v'); c2 = vn.commit(); vn.close(); b = list(acl())
                print(f'    {dop}/{op}: lock {l} edit {e[:110]} | discard {x[:110]} | unlock {u} | V commit {c2[:80]} | {b}{"" if 10 in b and 20 in b else "  <<< VERLUST"}')
                if 10 not in b or 20 not in b: reset()
    print('  weg', cfg(N, 'delete ' + RL + '"acl acl-filter * type * entry 20 description"'))

if STEP in ('11', '12'):
    GL = f'<get-config><source><running/></source><filter type="subtree"><acl {A}><acl-filter><name>t1</name><type>ipv4</type></acl-filter></acl></filter></get-config>'
    def see():
        q = NC('k'); r = q.rpc(GL, raw=True); q.close(); return [int(x) for x in re.findall(r'sequence-id>(\d+)', r)] if '<data' in r else short(r, 200)
    def ux(b): return cfg(N, f'/ system configuration pathz use-exclusively {b}')
    def rm(): return 'removed' in cli(N, 'tools system configuration pathz-policy remove')
    def cp(*extra, drop=()):
        X = pz.AuthorizationPolicy(); X.rules.extend([x for x in P.rules if x.id not in drop] + list(extra)); return X
    D10 = rule('d10', S(10), 'DENY', user='k')
    cfg(N, '/ system configuration role kr rule "acl acl-filter * type * entry 10" action deny')
if STEP == '11':
    print('### NETCONF: welche Regeln gelten? Rolle verbietet 10; Policy je Zeile')
    for lbl, X in (('ohne Policy', None), ('Policy P (kein Verbot)', P), ('Policy verbietet 10', cp(D10)), ('Policy ohne acl', cp(drop=('k-w',))), ('Policy nur READ acl', cp(rule('kr', '/acl', user='k'), drop=('k-w',)))):
        pr = rm() if X is None else v.rotate(X); time.sleep(.5)
        for b in ('true', 'false'):
            u = ux(b); kn = NC('k'); w = kn.entry(20, 'merge', '<description>visible</description>'); kn.discard(); kn.close()
            print(f'  {lbl} ({pr}) | ux {b} {u}: NETCONF {see()} | gNMI {seqs(k.get(E))} | NETCONF schreiben20 {w[:90]}')
    ux('true'); print('  Ende', v.rotate(P))
if STEP == '12':
    print('### 8 mit wirklich verborgenem Eintrag 10')
    for lbl, X, b in (('Rolle, ohne Policy', None, 'true'), ('Rolle, P, ux false', P, 'false'), ('Policy verbietet 10, ux true', cp(D10), 'true')):
        if X is None: rm()
        else: v.rotate(X)
        ux(b); time.sleep(.5); print(f'  {lbl}: K sieht {see()}')
        for how in ('discard', 'unlock', 'trennen'):
            kn = NC('k'); l = kn.lock('candidate'), kn.lock('running'); e = kn.filt(); val = kn.rpc('<validate><source><candidate/></source></validate>')
            if how == 'discard': x = kn.discard(); u = kn.unlock('running'), kn.unlock('candidate'); kn.close()
            elif how == 'unlock': x = kn.unlock('candidate'), kn.unlock('running'); u = ''; kn.close()
            else: kn.kill(); x = u = ''
            time.sleep(1); vor = list(acl()); vn = NC('v'); c2 = vn.commit(); nach = list(acl()); vn.discard(); vn.close()
            print(f'    {how}: lock {l} | loeschen {e[:120]} | validate {val[:60]} | {str(x)[:150]} {u} | vorher {vor} | V commit {c2[:90]} | danach {nach}{"" if 10 in nach and 20 in nach else "  <<< VERLUST"}')
            if 10 not in nach or 20 not in nach: ux('true'); reset(); ux(b)
    ux('true'); print('  Ende', v.rotate(P))

if STEP == '13':
    X = pz.AuthorizationPolicy(); X.CopyFrom(P); X.rules.append(rule('d10', S(10), 'DENY', user='k')); v.rotate(X); time.sleep(.5)
    print('### 13 nur eigene Eintraege, 10 per Policy verborgen; K sieht', seqs(k.get(E)))
    for how in ('discard', 'unlock', 'trennen'):
        kn = NC('k'); l = kn.lock('candidate'), kn.lock('running'); e = kn.entry(51, 'create', '<description>neu</description>'), kn.entry(50, 'delete')
        if how == 'discard': x = kn.discard(); kn.unlock('running'); kn.unlock('candidate'); kn.close()
        elif how == 'unlock': x = kn.unlock('candidate'), kn.unlock('running'); kn.close()
        else: kn.kill(); x = ''
        time.sleep(1); vn = NC('v'); c2 = vn.commit(); vn.close(); print(f'  {how}: {l} {e} -> {x} | V commit {c2} | {list(acl())}')
    v.rotate(P); time.sleep(.5); kn = NC('k'); print('  gNMI Set von K unter eigener NETCONF-Sperre:', kn.lock('candidate'), kn.lock('running'), gset(k, upd=[(S(76), {'description': 'k'})]), list(acl())); kn.unlock('running')
    print('  dasselbe, nur candidate gesperrt:', gset(k, upd=[(S(77), {'description': 'k'})]), list(acl())); kn.close()

if STEP == '14':
    PART = sys.argv[4]
    print(f'### 14 Rechteaenderung waehrend der Sperre, Teil {PART}', flush=True)
    KR = '/ system configuration role kr rule '
    print('  Rolle vorab', cfg(N, '\n'.join(f'{KR}"acl acl-filter * type * entry {i}" action deny' for i in (50, 51))))
    def pol(*x):
        X = pz.AuthorizationPolicy(); X.CopyFrom(P); X.rules.extend(x); return X
    GC = f'<get-config><source><candidate/></source><filter type="subtree"><acl {A}><acl-filter><name>t1</name><type>ipv4</type></acl-filter></acl></filter></get-config>'
    def cand():
        q = NC('v'); r = q.rpc(GC, raw=True); q.close()
        return {int(a): d for a, d in re.findall(r'sequence-id>(\d+)</[^>]*>(?:(?!<[^>]*sequence-id).)*?description>([^<]*)', r, re.S)}
    def desc(): return {a: re.sub(r'.*description "?([^";]*).*', r'\1', b) for a, b in acl().items()}
    CH = {'Leseverbot': lambda: v.rotate(pol(rule('d1', S(50), 'DENY', user='k'), rule('d2', S(51), 'DENY', user='k'))),
          'Schreibverbot': lambda: v.rotate(pol(rule('d1', S(50), 'DENY', 'WRITE', user='k'), rule('d2', S(51), 'DENY', 'WRITE', user='k'))),
          'Policy entfernt, Rolle verbietet': lambda: 'ok' if 'removed' in cli(N, 'tools system configuration pathz-policy remove') else 'NICHT'}
    ED = {'aendern50': lambda n: n.entry(50, 'merge', '<description>neu</description>'), 'anlegen51': lambda n: n.entry(51, 'create', '<description>neu</description>'), 'loeschen50': lambda n: n.entry(50, 'delete')}
    if PART == 'konfig':
        kn = NC('k'); print('  Sperren', kn.lock('candidate'), kn.lock('running'), kn.entry(50, 'merge', '<description>neu</description>'))
        vn = NC('v'); print('  V Rolle ueber NETCONF/gNMI/CLI:', gset(v, upd=[('/system/configuration/role[name=kr]/rule[path-reference=acl]', {'action': 'deny'})])[:150], '|', cfg(N, KR + '"acl" action deny', 2)[:150])
        print('  V use-exclusively gNMI/CLI:', gset(v, upd=[(UX, False)])[:120], '|', cfg(N, '/ system configuration pathz use-exclusively false', 2)[:120]); vn.close(); print('  K discard', kn.discard()); kn.unlock('running'); kn.unlock('candidate'); kn.close()
    else:
        cl = {'1': 'Leseverbot', '2': 'Schreibverbot', '3': 'Policy entfernt, Rolle verbietet'}[PART]
        for el, ef in ED.items():
            for how in ('discard', 'unlock', 'trennen', 'commit'):
                v.rotate(P); time.sleep(.3)
                if desc() != {10: 'hidden', 20: 'visible', 50: 'eigen'}: cfg(N, 'discard now'); reset()
                b = desc(); kn = NC('k'); l = kn.lock('candidate'), kn.lock('running'); e = ef(kn); c = CH[cl](); time.sleep(.4)
                if how == 'discard': x = kn.discard(); y = kn.unlock('running'), kn.unlock('candidate'); kn.close()
                elif how == 'unlock': x = kn.unlock('candidate'), kn.unlock('running'); y = ''; kn.close()
                elif how == 'commit': x = kn.commit(); y = kn.discard(), kn.unlock('running'), kn.unlock('candidate'); kn.close()
                else: kn.kill(); x = y = ''
                time.sleep(.7); m = desc(); cd = cand(); vn = NC('v'); vc = vn.commit(); vn.close(); n = desc()
                flag = ('  <<< BLEIBT IM ENTWURF' if cd != m else '') + ('  <<< WIRKT SPAETER' if n != m else '')
                print(f'  {el} | {cl} waehrend Sperre: {c} | {"" if l == ("ok", "ok") and e == "ok" else (l, e)} {how}: {str(x)[:130]} {str(y)[:120]} | Geraet {"unveraendert" if m == b else "geaendert " + str(m)} | V commit {vc[:60]}{flag}', flush=True)
    v.rotate(P); print('  Ende', flush=True)

if STEP == '15':
    X = pz.AuthorizationPolicy(); X.CopyFrom(P); X.rules.append(rule('d1', S(50), 'DENY', user='k'))
    cl = lambda: ('neu' in str(acl()))
    for lbl in ('V verwirft', 'Recht zurueck, K verwirft in derselben Sitzung', 'Recht zurueck, K verwirft in neuer Sitzung'):
        v.rotate(P); time.sleep(.3); kn = NC('k'); kn.lock('candidate'), kn.lock('running'); e = kn.entry(50, 'merge', '<description>neu</description>'); r = v.rotate(X); time.sleep(.3); d = kn.discard()
        if 'derselben' in lbl: v.rotate(P); time.sleep(.3); z = kn.discard(); kn.unlock('running'); kn.unlock('candidate'); kn.close()
        else:
            kn.kill(); time.sleep(.5)
            if lbl[0] == 'R': v.rotate(P); time.sleep(.3)
            n = NC('v' if lbl[0] == 'V' else 'k'); z = n.discard(); n.close()
        vn = NC('v'); c = vn.commit(); vn.close(); print(f'  {lbl}: edit {e}, erstes discard {d[:50]}, zweites {z[:60]} | V commit {c} | spaeter wirksam: {cl()}', flush=True)
        if cl(): reset()
    v.rotate(P)
