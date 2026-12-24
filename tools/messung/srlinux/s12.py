from nlib import *
N = sys.argv[1]
K_KEY = open(f"{ARBEIT}/{sys.argv[2]}/id.pub").read().strip()
O = 'services [ cli netconf gnmi gnsi ] netconf allowed-operations [ get-config get edit-config validate lock unlock commit discard-changes close-session ]'
print('setup:', cfg(N, f'''/ system grpc-server mgmt rate-limit 65535
/ system aaa authorization role kr {O}
/ system aaa authorization role vr {O}
/ system aaa authentication user k password {PW} role [ kr ] ssh-key [ "{K_KEY}" ]
/ system aaa authentication user v password {PW} role [ vr ] ssh-key [ "{K_KEY}" ]
/ system configuration role vr rule "/" action write
/ system configuration role kr rule "/" action write
/ system configuration role kr rule "acl acl-filter * type * entry 10" action deny
/ system configuration pathz use-exclusively true'''))
h = ip(N)
k, v = C(h, 'k'), C(h, 'v')


def state(lbl):
    print(f'-- {lbl}: k Liste={seqs(k.get(E))} v Liste={seqs(v.get(E))} | ux k: ' +
          ' '.join(f'{t}={short(k.get(UX, t), 90)}' for t in ('CONFIG', 'STATE', 'ALL')))


print('### 1a true ohne Policy')
state('ohne Policy')
for i in ('ACTIVE', 'SANDBOX'):
    print(f'   Pathz.Get {i} k:', short(k.pget('POLICY_INSTANCE_' + i)) or '<leer>')
print('   Pathz.Get ACTIVE v:', short(v.pget()) or '<leer>')
print('### 1b P aktivieren')
print('   Rotate v:', v.rotate(base('v')))
time.sleep(1)
r = k.pget()
print('   Pathz.Get k:', short(r, 1500))
print('   vollstaendig:', not isinstance(r, str) and r.policy == base('v'))
state('mit P, true')
print('   k Interfaces:', short(k.get('/interface[name=*]/admin-state'), 160))
print('   k fremder Pfad /system/name:', short(k.get('/system/name')))
print('### 2 false')
print('   cfg false:', cfg(N, '/ system configuration pathz use-exclusively false'))
state('mit P, false')
print('   cfg geloescht:', cfg(N, 'delete / system configuration pathz use-exclusively'))
state('mit P, Wert nicht gesetzt')
print('   cfg true:', cfg(N, '/ system configuration pathz use-exclusively true'))
state('mit P, true')
print('   k Container pathz:', {t: short(k.get('/system/configuration/pathz', t), 160) for t in ('CONFIG', 'STATE', 'ALL')})
print('   einzeln10 k:', short(k.get(E + '[sequence-id=10]')))
