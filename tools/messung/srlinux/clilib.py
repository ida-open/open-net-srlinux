from s678 import *
import base64, urllib.request
class SC:
    """offene CLI-Sitzung ueber SSH"""
    def __init__(s, user, *cmds, tty=False):
        s.p = subprocess.Popen(['ssh', '-F', '/dev/null', *(['-tt'] if tty else []), '-i', KEY, '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null', '-o', 'LogLevel=ERROR', '-o', 'BatchMode=yes', f'{user}@{h}'],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        os.set_blocking(s.p.stdout.fileno(), False); s.first = s.read(1.2, .5)
        s.out = [s.do(c) for c in cmds]
    def read(s, t=6, quiet=.7):
        b = b''; e = time.monotonic() + t; last = None
        while time.monotonic() < e:
            try: d = s.p.stdout.read()
            except OSError: d = None
            if d: b += d; last = time.monotonic()
            elif last and time.monotonic() - last > quiet: break
            elif s.p.poll() is not None: b += b' [SITZUNG ENDE]'; break
            time.sleep(.02)
        return b.decode(errors='replace')
    def do(s, c, t=.9, quiet=.4):
        try: s.p.stdin.write((c + '\n').encode()); s.p.stdin.flush()
        except OSError as e: return f'SITZUNG WEG'
        return re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', s.read(t, quiet)).strip()
    def kill(s):
        s.p.kill(); s.p.wait()
        try: s.p.stdin.close()
        except OSError: pass
    def quit(s): s.do('quit', 1.2); s.kill()
def rpcj(user, upd, method='set', extra=None):
    body = {'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': {'commands': [{'action': 'update', 'path': a, 'value': b} for a, b in upd]}}
    q = urllib.request.Request(f'http://{h}/jsonrpc', json.dumps(body).encode(), {'Content-Type': 'application/json', 'Authorization': 'Basic ' + base64.b64encode(f'{user}:{PW}'.encode()).decode()})
    try: r = json.loads(urllib.request.urlopen(q, timeout=12).read())
    except Exception as e: return f'HTTP {e}'[:160]
    return 'FEHLER ' + short(r['error'].get('message', ''), 200) if 'error' in r else 'ok'
def sess(): return short(cli(N, 'info from state / system configuration session *'), 900)
T1 = 'acl acl-filter t1 type ipv4 entry'
def once(user, *c):
    x = SC(user, *c); x.kill(); return [short(o, 170) for o in x.out]
def jrpc(user, p, val):
    body = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'set', 'params': {'commands': [{'action': 'update', 'path': p, 'value': val}]}})
    r = subprocess.run(['docker', 'exec', '-u', 'root', N, 'ip', 'netns', 'exec', 'srbase-mgmt', 'curl', '-sS', '-m', '10', '-u', f'{user}:{PW}', 'http://127.0.0.1/jsonrpc', '-d', body], capture_output=True, text=True)
    return short(r.stdout + r.stderr, 230)
def free():
    """Sekunden, bis V wieder schreiben kann"""
    a = time.monotonic()
    while time.monotonic() - a < 12:
        r = gset(v, upd=[(S(20) + '/description', 'visible')])
        if r == 'ok': return f'{time.monotonic()-a:.1f}s'
        time.sleep(.2)
    return 'nach 12s NICHT frei: ' + r[:120]
def sid(): m = re.search(r'session (\d+) \{[^}]*exclusive true', cli(N, 'info from state / system configuration session *')); return m and m.group(1)
def desc(): return {a: re.sub(r'.*description "?([^";]*).*', r'\1', b) for a, b in acl().items()}
def shot(user, *c, t=25):
    r = subprocess.run(['ssh', '-F', '/dev/null', '-i', KEY, '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null', '-o', 'LogLevel=ERROR', '-o', 'BatchMode=yes', f'{user}@{h}'], input='\n'.join(c) + '\n', capture_output=True, text=True, timeout=t)
    return short(r.stdout + r.stderr, 600)
class TC(SC):
    """Sitzung mit Terminal: Eingabe endet mit CR, Cursorabfragen werden beantwortet"""
    def __init__(s, user, *cmds):
        s.p = subprocess.Popen(['ssh', '-F', '/dev/null', '-tt', '-i', KEY, '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null', '-o', 'LogLevel=ERROR', '-o', 'BatchMode=yes', f'{user}@{h}'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env={**os.environ, 'TERM': 'xterm'})
        os.set_blocking(s.p.stdout.fileno(), False); s.first = s.wait(10, '# '); s.out = [s.do(c) for c in cmds]
    def wait(s, t, mark):
        b = b''; e = time.monotonic() + t; last = time.monotonic()
        while time.monotonic() < e:
            d = s.p.stdout.read()
            if d:
                b += d; last = time.monotonic()
                if b'\x1b[6n' in d: s.p.stdin.write(b'\x1b[1;1R'); s.p.stdin.flush()
            elif mark.encode() in b and time.monotonic() - last > .6: break
            elif s.p.poll() is not None: b += b' [SITZUNG ENDE]'; break
            time.sleep(.02)
        return re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', b.decode(errors='replace')).strip()
    def do(s, c, t=5, quiet=0):
        try: s.p.stdin.write((c + '\r').encode()); s.p.stdin.flush()
        except OSError: return 'SITZUNG WEG'
        return s.wait(t, '# ')
