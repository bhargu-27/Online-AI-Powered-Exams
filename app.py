"""CorePrep: one local learner, standard library only."""
import errno, socket
import argparse, itertools, contextlib, json, os, re, sqlite3, time, webbrowser, secrets, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qsl
import plan, assessment
from questions import BANK,TYPES,SKILLS,MINUTES,FORMS,EXTRA
import prompt_audio, zipfile
from review import config,inspect_audio,assess,nonempty,coach

ROOT=Path(__file__).resolve().parent
STATIC=ROOT/'static'
VOICE_DATA=json.loads((ROOT/'voices.json').read_text(encoding='utf8'))
VOICES={k:VOICE_DATA['speakers'][v] for k,v in VOICE_DATA['map'].items()}

OFFLINE_MP3=set(VOICES)
PACKED,PACK_SPEAKERS=prompt_audio.catalogue(BANK)
VOICES.update(PACK_SPEAKERS)
AUDIO_READY=all(k in VOICES for k,q in BANK.items() if 'audio' in q)

def mix_prompts(ids):
    # Reorder prompts, never pair a recording with a different question.
    # A resumed attempt uses the stored sequence, so replays stay the same.
    order=[]
    rng=secrets.SystemRandom()
    previous=None
    for _,group in itertools.groupby(ids,key=lambda k:BANK[k]['type']):
        block=list(group)
        if all(k in VOICES for k in block):
            while block:
                choices=[k for k in block if VOICES[k]['accent']!=previous] or block
                k=rng.choice(choices)
                order.append(k)
                previous=VOICES[k]['accent']
                block.remove(k)
        else:
            order.extend(block)
    return order

if (ROOT/'.env').is_file():
    for line in (ROOT/'.env').read_text(encoding='utf-8-sig').splitlines():
        if line.strip() and not line.lstrip().startswith('#') and '=' in line:
            key,val=line.strip().split('=',1)
            if key.strip().startswith(('REVIEW_','STT_')):os.environ.setdefault(key.strip(),val.strip().strip('"').strip("'"))
DATA=Path(os.getenv('COREPREP_DATA',Path.home()/'.coreprep'))
def init(recover=True):
    plan.ROOT=DATA
    DATA.mkdir(mode=0o700,parents=True,exist_ok=True)
    with db() as c:
        c.executescript("""CREATE TABLE IF NOT EXISTS attempts(id TEXT PRIMARY KEY,data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audio(id TEXT, q TEXT, wav BLOB, PRIMARY KEY(id,q));""")
        c.execute('pragma secure_delete=on')
        if not recover:return
        for (row,) in c.execute('select data from attempts').fetchall():
            d=json.loads(row)
            if d.get('job')=='running':
                d['job']='error';store(c,d)
@contextlib.contextmanager
def db(write=False):
    with contextlib.closing(sqlite3.connect(DATA/'practice.sqlite3',timeout=15)) as c:
        if write:c.execute('BEGIN IMMEDIATE')
        with c:yield c

class Error(Exception):
    def __init__(self,msg='Invalid request',status=400): self.status=status; self.msg=msg

def store(c,d):
    c.execute('insert or replace into attempts values(?,?)',(d['id'],json.dumps(d)))

def read(c,id):
    r=c.execute('select data from attempts where id=?',(id,)).fetchone()
    if not r:raise Error('Attempt no longer exists.',404)
    return json.loads(r[0])

def summary(d):
    s={k:d[k] for k in ('id','name','mode','form','skill','type','created','finished','elapsed','pos','timed','job')}
    s['extra']=d.get('extra',False)
    s.update(count=len(d['ids']),done=sum(nonempty(a) for a in d['answers'].values()))
    if d['finished']:
        for f in ('score','max'):s[f]=sum(r[f] or 0 for r in d['marks'].values())
    readings=[a['metrics'] for k,a in d['ai'].items() if BANK[k]['type']=='ra' and 'metrics' in a]
    if readings:
        s['reading']=[sum(m['content'] for m in readings),sum(m['maximum'] for m in readings),len(readings)]
    return s

def detail(d):
    if d['finished']:
        for k in d['ids']:
            if BANK[k]['type'] in assessment.BANDS:
                d['marks'][k]=assess(BANK[k],d['answers'].get(k))
    quiz=[]
    for k in d['ids']:
        q=BANK[k].copy()
        if 'audio' in q:
            q['clip']='/audio/'+k+'.mp3' if k in OFFLINE_MP3 else '/prompts/'+k+'.mp3'
            # Old Kokoro attempts have a replacement clip, not the original speaker.
            edition=d.get('voice_edition')
            if d['finished'] and k in VOICES and (edition==3 or (k in OFFLINE_MP3 and edition==2)):
                q.update(speaker=VOICES[k]['name'],accent=VOICES[k]['accent'])
        if not d['finished']:
            for field in ('ref','answer','audio'):q.pop(field,None)
        quiz.append(q)
    return dict(d,quiz=quiz)

def new(opts):
    mode=opts.get('mode');form=opts.get('form');skill=opts.get('skill');t=opts.get('type','')
    if type(form)!=int or form not in FORMS or mode not in ('mock','practice'):raise Error()
    extra=opts.get('extra') is True
    if extra and (mode!='practice' or type(skill)!=int or skill not in EXTRA or form not in EXTRA[skill]):raise Error()
    if mode=='mock':skill=None;t=''
    elif skill not in range(4) or (t and (t not in TYPES or TYPES[t][0]!=skill)):raise Error()
    name=f'Mock test {form:02}' if mode=='mock' else (TYPES[t][1] if t else SKILLS[skill]+' practice')
    if extra:name=f"{SKILLS[skill]} {form:02} · "+(TYPES[t][1] if t else EXTRA[skill][form]['title'])
    pool=EXTRA[skill][form]['ids'] if extra else FORMS[form]
    ids=[k for k in pool if (skill is None or skill==BANK[k]['skill']) and (not t or t==BANK[k]['type'])]
    return dict(id=secrets.token_hex(12),name=name,mode=mode,form=form,skill=skill,type=t,extra=extra,ids=mix_prompts(ids),voice_edition=3,
                timed=bool(mode=='mock' or opts.get('timed')),created=int(time.time()*1000),finished=0,
                answers={},pos=0,played=[],elapsed=0,spent={},job='',ai={},rev=0)

def validate(q,a):
    t=q['type']
    if q['skill']==0:raise Error()
    if t in ('sw','em','ss','wd'):
        if not isinstance(a,str) or len(a)>6000:raise Error()
        return
    if not isinstance(a,list):raise Error()
    if t in ('rw','rb','lb'):
        if len(a)!=len(q['answer']) or not all(isinstance(v,str) and len(v)<=80 for v in a):raise Error()
    else:
        n=len(q['text'].split()) if t=='hi' else len(q['options'])
        if not all(type(i)==int and 0<=i<n for i in a) or len(set(a))!=len(a):raise Error()
        if t=='ro' and len(a)!=n:raise Error()
        if t in ('lc','rc','mw') and len(a)>1:raise Error()

def mark(d):
    d['finished']=int(time.time()*1000)
    d['marks']={k:assess(BANK[k],d['answers'].get(k)) for k in d['ids']}

def wav(c,id,k):
    row=c.execute('select wav from audio where id=? and q=?',(id,k)).fetchone()
    if not row:raise Error('Recording not found.',404)
    return row[0]

def run_job(id, single=None, client="", local_only=False):
    def update(k,patch):
        with db(True) as c:
            d=read(c,id)
            if k:d['ai'].setdefault(k,{}).update(patch)
            else:d.update(patch)
            store(c,d)
    def audio(k):
        with db() as c:return wav(c,id,k)
    try:
        with db(True) as c:d=read(c,id)
        keys=[single] if single else d['ids']
        marks=d.get('marks') or {k:assess(BANK[k],d['answers'].get(k)) for k in keys}
        coach(keys,d['answers'],marks,d['ai'],audio,update,client,local_only)
        update(None,{'job':'' if single or local_only else 'done','jobError':''})
    except Exception as e:
        update(None,{'job':'error','jobError':str(e) if isinstance(e,plan.Problem) else
                     'Review interrupted. Check your provider and retry. Saved feedback is retained.'})

def api(path,post,body):
    def data():
        p=json.loads(body or b'{}')
        if not isinstance(p,dict):raise Error()
        return p
    with db(post) as c:
        if path=='/api/home' and not post:
            history=[summary(json.loads(r[0])) for r in c.execute('select data from attempts')]
            types=[{'key':t,'skill':s,'name':n,'guide':g,'count':sum(BANK[k]['type']==t for k in FORMS[1])} for t,(s,n,g) in TYPES.items()]
            return dict(history=sorted(history,key=lambda a:a['finished'] or a['created'],reverse=True),types=types,
                        skills=SKILLS,minutes=MINUTES,config=config(),forms=list(FORMS),extras=[[x['title'] for x in EXTRA[i].values()] for i in range(4)],mockVoices=AUDIO_READY)
        if path=='/api/start' and post:
            d=new(data());store(c,d);return detail(d)
        match=re.fullmatch(r'/api/([0-9a-f]{24})(?:/(save|finish|delete|review|audio)(?:/([0-9a-z]+))?)?',path)
        if not match:raise Error('Unknown request',404)
        id,action,k=match.groups();d=read(c,id)
        if not post:
            if not action:return detail(d)
            if action=='audio':return wav(c,id,k)
            raise Error()
        if action=='delete':
            if d['job']=='running':raise Error('Wait for coaching to finish.')
            c.execute('delete from audio where id=?',(id,))
            c.execute('delete from attempts where id=?',(id,))
            return {}
        if action=='review':
            p=data()
            local=p.get('local') is True
            client=plan.current()
            if d['job']=='running':raise Error('Review in progress.')
            if not d['finished'] and (d['mode']!='practice' or not k):raise Error('Submit first.')
            if k and (k not in d['ids'] or BANK[k]['skill']!=0 or not d['answers'].get(k) or d['answers'][k]['quiet']):
                raise Error('Choose a saved recording with audible speech.')
            if local and not assessment.available():raise Error('Run Setup-Feedback.bat and restart.')
            if not local and (not config()['model'] or p.get('account','')!=client or (k and not client)):
                raise Error('Check your review settings and reload.')
            d.update(job='running',jobError='')
            store(c,d)
            threading.Thread(target=run_job,args=(id,k,client,local),daemon=True).start()
            return detail(d)
        if d['finished']:raise Error('Already submitted. Open Results to view this attempt.',409)
        if action=='audio':
            if k not in d['ids'] or BANK[k]['skill']!=0:raise Error()
            if d['mode']=='mock' and k in d['answers']:raise Error('Your mock response is already saved.')
            if d['job']=='running':raise Error('Wait for feedback before replacing a recording.')
            d['ai'].pop(k,None)
            stats=inspect_audio(body)
            c.execute('insert or replace into audio values(?,?,?)',(id,k,body))
            d['answers'][k]=stats;store(c,d)
            return stats
        if action not in ('save','finish'):raise Error()
        p=data()
        if p.get('rev')!=d['rev']: raise Error('This attempt changed in another tab. Reload to continue.',409)
        if p.get('pos') not in range(len(d['ids'])):raise Error()
        for k,v in p.get('answers',{}).items():
            if k not in d['ids']:raise Error()
            validate(BANK[k],v);d['answers'][k]=v
        d['pos']=p['pos']
        for k,v in p.get('spent',{}).items():
            if k not in d['ids'] or not isinstance(v,int) or not 0<=v<=31536000:raise Error()
            d['spent'][k]=max(d['spent'].get(k,0),v)
        d['elapsed']=sum(d['spent'].values())
        d['played']=list(set(d['played']) | (set(p.get('played',[]))&set(d['ids'])))
        d['rev']+=1
        if action=='finish':mark(d)
        store(c,d)
        return detail(d) if d['finished'] else {'rev':d['rev']}

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,status,b,mime):
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Permissions-Policy','microphone=(self), camera=()')
        self.send_header('Content-Security-Policy',"default-src 'self'; base-uri 'none'; frame-ancestors 'none'; object-src 'none'; style-src 'self' 'unsafe-inline'; media-src 'self' blob:; img-src 'self' data:")
        self.end_headers();self.wfile.write(b)
    def handle_request(self,post):
        try:
            host=self.headers.get('Host','')
            if host not in (f'localhost:{self.server.server_port}',f'127.0.0.1:{self.server.server_port}'):raise Error('Use the local app address.',403)
            path=urlsplit(self.path).path
            if path=='/auth/callback' and not post and host.startswith('127.0.0.1:'):
                try:
                    first=plan.complete(dict(parse_qsl(urlsplit(self.path).query)))
                    result='welcome' if first else 'connected'
                except Exception:
                    result='failed'
                self.send_response(303)
                self.send_header('Location','/#'+result)
                self.send_header('Referrer-Policy','no-referrer')
                self.send_header('Cache-Control','no-store')
                self.end_headers()
                return
            if not post and path.startswith('/prompts/'):
                match=re.fullmatch(r'/prompts/([a-z0-9]+)\.mp3',path)
                k=match[1] if match else ''
                if k not in PACKED:raise Error('Unknown recording',404)
                try:
                    data=prompt_audio.read(PACKED[k])
                except (OSError,KeyError,zipfile.BadZipFile):
                    raise Error('Restore the voicepacks folder and restart CorePrep.',503)
                return self.send(200,data,'audio/mpeg')
            if path.startswith('/api/'):
                if post:
                    if self.headers.get('X-CorePrep')!='1':raise Error('App request required.',403)
                    if self.headers.get('Origin','http://'+host)!='http://'+host:raise Error('Invalid origin.',403)
                n=int(self.headers.get('Content-Length','0'))
                if not 0<=n<=1800000:raise Error('Response too large.',413)
                body=self.rfile.read(n) if post else b''
                if post and path=='/api/connect':
                    result={'url':plan.begin(self.server.server_port,json.loads(body).get('account',''))}
                elif post and path=='/api/disconnect':
                    result={'revoked':plan.disconnect()}
                else:
                    result=api(path,post,body)
                if isinstance(result,bytes):return self.send(200,result,'audio/wav')
                return self.send(200,json.dumps(result).encode(),'application/json')
            p=(STATIC/(path.lstrip('/') or 'index.html')).resolve()
            if post or STATIC not in p.parents or not p.is_file():raise Error('Not found',404)
            mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css','.woff2':'font/woff2','.svg':'image/svg+xml','.mp3':'audio/mpeg','.wav':'audio/wav'}.get(p.suffix,'text/plain')
            return self.send(200,p.read_bytes(),mime)
        except plan.Problem as e:status,msg=400,str(e)
        except Error as e:status,msg=e.status,e.msg
        except (BrokenPipeError,ConnectionResetError):return
        except (ValueError,TypeError,KeyError,AttributeError,EOFError):status,msg=400,'Invalid data. Check your response and try again.'
        except Exception:status,msg=500,'Could not complete the request. Check local storage and try again.'
        self.send(status,json.dumps(dict(error=msg)).encode(),'application/json')
    def do_GET(self):self.handle_request(False)
    def do_POST(self):self.handle_request(True)

class LocalServer(ThreadingHTTPServer):
    # Prevent Windows from routing requests to either of two listeners.
    allow_reuse_address = os.name != 'nt'

    def server_bind(self):
        if os.name == 'nt':
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def open_server(port=None):
    requested=8765 if port is None else port
    try:
        return LocalServer(('127.0.0.1',requested),Handler),False
    except OSError as exc:
        if port is not None or (exc.errno!=errno.EADDRINUSE and getattr(exc,'winerror',None) not in (10048,10013)):
            raise
    # Let the OS choose and bind a free port in one operation.
    return LocalServer(('127.0.0.1',0),Handler),True


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,help='Require this exact port. Otherwise try 8765 first.')
    parser.add_argument('--no-browser',action='store_true')
    args=parser.parse_args()
    try:
        server,fallback=open_server(args.port)
    except OSError as exc:
        parser.exit(1,f'Could not start CorePrep. {exc}\n')
    if fallback:
        print('Port 8765 is busy. Close old exam tabs and use the new address below.',flush=True)
    init(recover=not fallback)
    settings=config()
    if 'plan' not in settings:
        server.server_close()
        parser.exit(1,'CorePrep files are from different versions. Extract a complete, current copy into a new folder.\n')
    print('Local speech:', 'installed' if settings['local'] else 'run feedback setup to enable')
    print('ChatGPT sign-in:', 'available' if settings['plan']['ready'] else 'run feedback setup to enable')
    url='http://127.0.0.1:'+str(server.server_port)
    print('CorePrep is running at '+url+'\nKeep this window open. Press Ctrl+C to stop.',flush=True)
    if not args.no_browser:threading.Timer(.45,webbrowser.open,args=(url,)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
