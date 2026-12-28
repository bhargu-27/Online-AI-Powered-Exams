"""OpenAI public-client sign-in for a local, single-learner CorePrep installation."""
import base64
import hashlib
import json
import os
import secrets
import tempfile
import threading
import time
import uuid
from contextlib import contextmanager
from importlib.util import find_spec
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.error import HTTPError

ISSUER = 'https://auth.openai.com'
BASE = 'https://api.openai.com/v1'
SCOPE = 'openid profile email offline_access resource.invoke chatgpt.tokens.use.direct'
DYNAMIC = 'dynamic_agent_client'
ROOT = None
_pending = {}
_mutex = threading.RLock()

class Problem(Exception):
    """Safe for display. Never include provider bodies or credential values."""

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

def request(url, data=None, token=None, stream=False):
    headers = {}
    if token:
        headers['Authorization'] = 'Bearer '+token
    if stream:
        headers['Content-Type']='application/json'
        headers['Accept']='text/event-stream'
        data=json.dumps(data).encode()
    elif data is not None:
        data=urlencode(data).encode()
    try:
        with build_opener(NoRedirect).open(Request(url,data,headers),timeout=120 if stream else 20) as res:
            if stream:
                return read_stream(res)
            return json.loads(res.read(2_000_000) or b'{}')
    except HTTPError as e:
        if e.code==429:
            raise Problem('Usage limit reached. Check ChatGPT usage and retry later.') from None
        raise Problem('ChatGPT request declined. Reconnect in Settings and check plan access.') from None
    except (OSError,ValueError):
        raise Problem('Could not reach ChatGPT. Check your connection and retry.') from None

def read_stream(res):
    parts=[]
    for line in res:
        if not line.startswith(b'data:'):
            continue
        data=line[5:].strip()
        if data==b'[DONE]':
            break
        event=json.loads(data)
        if event['type']=='response.output_text.delta':
            parts.append(event['delta'])
        if event['type']=='response.completed':
            return ''.join(parts) or ''.join(c['text'] for x in event['response']['output']
                for c in x.get('content',[]) if c.get('type')=='output_text')
        if event['type'] in ('response.failed','response.incomplete','error'):
            break
    raise Problem('ChatGPT returned an incomplete review. Retry from Results.')

def ready():
    return all(find_spec(m) for m in ('jwt','cryptography','filelock'))

def read():
    path=ROOT/'chatgpt-session.json'
    if path.exists():
        return json.loads(path.read_text(encoding='utf8'))
    return dict(host=uuid.uuid4().urn,active='',accounts={})

def write(data):
    fd,name=tempfile.mkstemp(dir=ROOT,prefix='.session-')
    try:
        with os.fdopen(fd,'w',encoding='utf8') as f:
            json.dump(data,f)
        os.replace(name,ROOT/'chatgpt-session.json')
    finally:
        if os.path.exists(name):
            os.unlink(name)

@contextmanager
def locked():
    if not ready():
        raise Problem('Run Setup-Feedback.bat and restart CorePrep first.')
    from filelock import FileLock
    with _mutex, FileLock(str(ROOT/'session.lock'),timeout=45):
        yield read()

def status():
    d=read()
    profiles=[dict(label=a['label'],id=i,active=i==d['active']) for i,a in d['accounts'].items()]
    return dict(accounts=profiles,connected=bool(d['active']),ready=ready())

def begin(port, account=''):
    with locked() as d:
        if account and account not in d['accounts']:
            raise Problem('Unknown account.')
        write(d)
        verifier=secrets.token_urlsafe(48)
        state=secrets.token_urlsafe(32)
        nonce=secrets.token_urlsafe(32)
        uri=f'http://127.0.0.1:{port}/auth/callback'
        _pending.clear()
        _pending[state]=(time.monotonic(),account,verifier,nonce,uri)
        params=dict(client_id=account or DYNAMIC,ext_agent_host_id=d['host'],state=state,
                    nonce=nonce,redirect_uri=uri,resource=BASE,response_type='code',scope=SCOPE,
                    code_challenge_method='S256',code_challenge=base64.urlsafe_b64encode(
                        hashlib.sha256(verifier.encode()).digest()).decode().rstrip('='))
        if not account:
            params['agent_name_hint']='CorePrep'
        return ISSUER+'/api/accounts/authorize?'+urlencode(params)

def discovery(field):
    meta=request(ISSUER+'/.well-known/openid-configuration')
    if meta.get('issuer')!=ISSUER or not meta[field].startswith(ISSUER+'/'):
        raise Problem('Unexpected identity configuration.')
    return meta[field]

def verify(raw,client,nonce):
    import jwt
    keys=jwt.PyJWKSet.from_dict(request(discovery('jwks_uri')))
    key=keys[jwt.get_unverified_header(raw)['kid']]
    claims=jwt.decode(raw,key.key,algorithms=['RS256'],issuer=ISSUER,audience=client,
                      options={'require':['exp','sub','nonce','iat']})
    if not secrets.compare_digest(claims['nonce'],nonce):
        raise Problem('Sign-in validation failed.')
    return claims

def renew(profile, grant, **params):
    data=request(ISSUER+'/api/accounts/oauth/token',
        dict(grant_type=grant,client_id=profile['client'],resource=BASE,**params))
    scopes=data['scope'].split() if 'scope' in data else profile.get('scopes',[])
    if 'chatgpt.tokens.use.direct' not in scopes or data.get('token_type','').lower()!='bearer':
        raise Problem('Plan access was not granted. Check eligibility and grant plan usage.')
    profile.update(access=data['access_token'],refresh=data.get('refresh_token') or profile.get('refresh'),
                   expires=time.time()+int(data['expires_in']),scopes=scopes)
    if not profile['refresh']:
        raise Problem('Missing renewal permission. Sign in again.')
    return data

def complete(query):
    with locked() as d:
        pending=_pending.pop(query.get('state',''),None)
        if not pending or time.monotonic()-pending[0]>600 or 'error' in query:
            raise Problem('Sign-in cancelled or expired.')
        _,account,verifier,nonce,uri=pending
        client=query.get('client_id',account)
        if not client or client==DYNAMIC or (account and account!=client):
            raise Problem('Invalid client registration.')
        p={'client':client}
        tokens=renew(p,'authorization_code',code=query['code'],code_verifier=verifier,redirect_uri=uri)
        claims=verify(tokens['id_token'],client,nonce)
        old=d['accounts'].get(client)
        if old and old['subject']!=claims['sub']:
            raise Problem('The selected account changed.')
        p.update(subject=claims['sub'],label=(claims.get('email') or 'ChatGPT')+' · '+client[-6:],
                 identity=tokens['id_token'])
        d['accounts'][client]=p
        d['active']=client
        first=not d.get('welcomed')
        d['welcomed']=True
        write(d)
        return first

def disconnect():
    with locked() as d:
        _pending.clear()
        if not d['active']:
            return True
        p=d['accounts'][d['active']]
        d['active']=''
        token=p.get('refresh')
        d['accounts'][p['client']]={k:p[k] for k in ('client','subject','label')}
        write(d)
        try:
            request(discovery('revocation_endpoint'),dict(token=token,
                token_type_hint='refresh_token',client_id=p['client']))
            return True
        except Exception:
            return False

def current():
    return read()['active']

def respond(client, instructions, items):
    with locked() as d:
        if not client or d['active']!=client:
            raise Problem('Account changed. Reopen Results and retry.')
        p=d['accounts'][client]
        if p['expires']<time.time()+90:
            renew(p,'refresh_token',refresh_token=p['refresh'])
            write(d)
        token=p['access']
    models=request(BASE+'/models',token=token)['models']
    slug=next((m['slug'] for m in models if m.get('visibility')=='list'),None)
    if not slug:
        raise Problem('No eligible ChatGPT models. Check your plan.')
    payload=dict(model=slug,instructions=instructions,store=False,stream=True,
                 input=[dict(role='user',content=json.dumps(items,ensure_ascii=False))])
    return request(BASE+'/responses',payload,token,True)
