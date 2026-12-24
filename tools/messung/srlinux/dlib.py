from clilib import *
import threading
M = 'enter candidate private exclusive name netk'
def NM(): return re.findall(r'candidate (\S+) \{', cli(N, 'info from state / system configuration candidate *'))
def pol(*x): X = pz.AuthorizationPolicy(); X.CopyFrom(P); X.rules.extend(x); return X
def rot(X): r = v.rotate(X); time.sleep(.5); return r
def fresh():
    rot(P); i = sid()
    if i: cli(N, f'tools system configuration session {i} clear')
    for c in NM(): cli(N, f'tools system configuration candidate {c} clear')
    r = cfg(N, '\n'.join([f'delete / {T1} {n}' for n in (51, 52, 54, 55)] + [f'set / {T1} 20 description visible', f'set / {T1} 50 description eigen', f'set / {T1} 53 description eigen53']))
    return r if r == 'ok' else 'Grundstand: ' + r[:120]
def rest(*c): return shot('k', M, *c)
