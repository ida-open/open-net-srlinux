from dlib import *
import dlib
H59 = rule('d59', S(59), 'DENY', user='k')
P.rules.extend([H59, rule('ks', '/system/configuration', user='k'), rule('kt', '/system/ssh-server[name=mgmt]/timeout', user='k')])
NM0 = NM
def NM(): return [c for c in NM0() if c != 'rest10']
dlib.NM = NM
SSHO = ['ssh', '-F', '/dev/null', '-i', KEY, '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=no', '-o', 'UserKnownHostsFile=/dev/null', '-o', 'LogLevel=ERROR', '-o', 'BatchMode=yes']
OKTXT = 'All changes have been discarded. Starting new transaction.'
class RAW:
    """Sitzung, die jede Ausgabe mit Ankunftszeit festhaelt; rem = Befehl statt Shell"""
    def __init__(s, rem=None, tty=False):
        s.p = subprocess.Popen(SSHO + (['-tt'] if tty else ['-T']) + [f'k@{h}'] + ([rem] if rem else []), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); os.set_blocking(s.p.stdout.fileno(), False); s.all = b''
    def rd(s, t, until=None, quiet=None):
        e = time.monotonic() + t; b = b''; last = time.monotonic()
        while time.monotonic() < e:
            d = s.p.stdout.read()
            if d:
                b += d; last = time.monotonic()
                if b'\x1b[6n' in d: s.w(b'\x1b[1;1R')
            elif s.p.poll() is not None: break
            if until and until in b: break
            if quiet and b and time.monotonic() - last > quiet: break
            time.sleep(.01)
        s.all += b; return b
    def w(s, x):
        try: s.p.stdin.write(x); s.p.stdin.flush(); return True
        except OSError: return False
    def eof(s):
        try: s.p.stdin.close()
        except OSError: pass
    def kill(s):
        s.p.kill(); s.p.wait(); s.eof()
