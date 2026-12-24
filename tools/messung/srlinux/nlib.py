import sys, ssl, json, subprocess, re, time, queue
import os
ARBEIT = os.environ.get('MESSUNG_ARBEIT', '/arbeit')
sys.path.insert(0, '/opt/gen')
import grpc
from github.com.openconfig.gnmi.proto.gnmi import gnmi_pb2 as gn, gnmi_pb2_grpc as gng
from github.com.openconfig.gnsi.pathz import pathz_pb2 as pz, pathz_pb2_grpc as pzg
from github.com.openconfig.gnsi.authz import authz_pb2 as az, authz_pb2_grpc as azg

PW = 'Reader-Test-1!'


def ip(name):
    return subprocess.run(['docker', 'inspect', '-f', '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}', name],
                          capture_output=True, text=True).stdout.strip()


def cfg(name, text, tail=4):
    r = subprocess.run(['docker', 'exec', '-u', 'root', '-i', name, 'sr_cli'],
                       input='enter candidate\n%s\ncommit now\n' % text, capture_output=True, text=True, timeout=60)
    out = [l for l in (r.stdout + r.stderr).split('\n') if l.strip()]
    ok = any('committed' in l for l in out)
    return 'ok' if ok else ' | '.join(out[-tail:])


def cli(name, cmd):
    r = subprocess.run(['docker', 'exec', '-u', 'root', name, 'sr_cli', cmd], capture_output=True, text=True, timeout=60)
    return r.stdout + r.stderr


def path(s, origin=''):
    p = gn.Path(origin=origin)
    for m in re.finditer(r'/([^/\[]+)((?:\[[^\]]*\])*)', s):
        e = p.elem.add(name=m.group(1))
        for k, v in re.findall(r'\[([^=\]]+)=([^\]]*)\]', m.group(2)):
            e.key[k] = v
    return p


def err(e):
    return 'FEHLER %s: %s' % (e.code().name, (e.details() or '')[:220])


class C:
    def __init__(s, host, user, pw=PW):
        pem = ssl.get_server_certificate((host, 57400))
        s.md = (('username', user), ('password', pw))
        s.user = user
        opts = [('grpc.ssl_target_name_override', C.name(pem))]
        s.ch = grpc.secure_channel(host + ':57400', grpc.ssl_channel_credentials(pem.encode()), options=opts)
        s.g, s.p, s.a = gng.gNMIStub(s.ch), pzg.PathzStub(s.ch), azg.AuthzStub(s.ch)

    @staticmethod
    def name(pem):
        t = subprocess.run(['openssl', 'x509', '-noout', '-subject', '-ext', 'subjectAltName'], input=pem,
                           capture_output=True, text=True).stdout
        m = re.search(r'DNS:([^,\s]+)', t) or re.search(r'CN\s*=\s*([^,/\n]+)', t)
        return m.group(1) if m else 'localhost'

    def get(s, p, typ='CONFIG', origin='', raw=False):
        try:
            r = s.g.Get(gn.GetRequest(path=[path(p, origin)], type=gn.GetRequest.DataType.Value(typ), encoding=gn.JSON_IETF),
                        metadata=s.md, timeout=10)
        except grpc.RpcError as e:
            return err(e)
        out = []
        for n in r.notification:
            for u in n.update:
                out.append(json.loads(u.val.json_ietf_val or b'null'))
        return out

    def pget(s, inst='POLICY_INSTANCE_ACTIVE'):
        try:
            return s.p.Get(pz.GetRequest(policy_instance=pz.PolicyInstance.Value(inst)), metadata=s.md, timeout=10)
        except grpc.RpcError as e:
            return err(e)

    def rotate(s, pol, version='v1', created=1, finalize=True, force=True):
        def it():
            yield pz.RotateRequest(upload_request=pz.UploadRequest(version=version, created_on=created, policy=pol), force_overwrite=force)
            q.get(timeout=10)
            if finalize:
                yield pz.RotateRequest(finalize_rotation=pz.FinalizeRequest())
        q = queue.Queue()
        try:
            for r in s.p.Rotate(it(), metadata=s.md, timeout=15):
                q.put(1)
            return 'ok'
        except grpc.RpcError as e:
            q.put(1)
            return err(e)

    def authz_get(s):
        try:
            return s.a.Get(az.GetRequest(), metadata=s.md, timeout=10)
        except grpc.RpcError as e:
            return err(e)

    def authz_rotate(s, policy, version='a1', created=1, force=True):
        q = queue.Queue()

        def it():
            yield az.RotateAuthzRequest(upload_request=az.UploadRequest(version=version, created_on=created, policy=json.dumps(policy)), force_overwrite=force)
            q.get(timeout=10)
            yield az.RotateAuthzRequest(finalize_rotation=az.FinalizeRequest())
        try:
            for r in s.a.Rotate(it(), metadata=s.md, timeout=15):
                q.put(1)
            return 'ok'
        except grpc.RpcError as e:
            q.put(1)
            return err(e)


def rule(i, p, act='PERMIT', mode='READ', user=None, group=None, origin=''):
    r = pz.AuthorizationRule(id=i, path=path(p, origin), action=pz.Action.Value('ACTION_' + act), mode=pz.Mode.Value('MODE_' + mode))
    if user:
        r.user = user
    if group:
        r.group = group
    return r


def short(x, n=420):
    if not isinstance(x, (str, list)):
        x = str(x)
    elif isinstance(x, list):
        x = json.dumps(x)
    return re.sub(r'\s+', ' ', x)[:n]


E = '/acl/acl-filter[name=t1][type=ipv4]/entry'
UX = '/system/configuration/pathz/use-exclusively'


def seqs(r):
    """Eintraege aus einer Listenantwort"""
    if isinstance(r, str):
        return r
    t = json.dumps(r)
    return sorted(int(x) for x in re.findall(r'"sequence-id": (\d+)', t))


def base(v, k='k', extra=()):
    """P: K liest Filter, Interfaces, pathz-Konfiguration; V alles"""
    P = pz.AuthorizationPolicy()
    P.rules.extend([rule('k-acl', '/acl', user=k), rule('k-if', '/interface[name=*]', user=k),
                    rule('k-pz', '/system/configuration/pathz', user=k),
                    rule('v-r', '/', user='v'), rule('v-w', '/system', mode='WRITE', user='v'), rule('v-wa', '/acl', mode='WRITE', user='v'), rule('v-wi', '/interface[name=*]', mode='WRITE', user='v')])
    P.rules.extend(extra)
    return P
