"""Local diagnostics, key-based marking, and opt-in model adapters."""
from collections import Counter
import io, json, os, re, secrets, wave, array, sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from questions import BANK
import assessment, plan

def words(s):
    return re.findall(r"[\w]+(?:['’\-][\w]+)*",s.lower())

def nonempty(a):
    return any(str(v).strip() for v in a) if isinstance(a,list) else bool(str(a or '').strip())

def inspect_audio(blob):
    with wave.open(io.BytesIO(blob),'rb') as w:
        if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,2,16000) or not 1000<=w.getnframes()<=16000*45:
            raise ValueError()
        samples=array.array('h',w.readframes(w.getnframes()))
        if sys.byteorder!='little': samples.byteswap()
        if len(samples)!=w.getnframes(): raise ValueError()
    peak=max(map(abs,samples))
    blocks=[max(map(abs,samples[i:i+1600])) for i in range(0,len(samples),1600)]
    audible=sum(x>max(300,peak*.045) for x in blocks)
    return dict(duration=round(len(samples)/16000,1),quiet=audible<3 or peak<500,
                active=round(audible/len(blocks)*100))

def assess(q,a):
    t=q['type']
    r={'attempted':nonempty(a),'score':None,'max':None}
    if q['skill']==0:
        if a:
            r.update(a)
            r['tip']=('Very little sound detected. Check your microphone and listen back.' if a['quiet'] else
                f"{a['duration']} seconds saved. Sound detected in {a['active']}% of the clip. "+
                {'as':'Compare your short answer with the reference. Equivalent words can work.',
                 'di':'Listen for an overview, two figures and a comparison.',
                 'rt':'Check whether you spoke directly to the listener and made a clear request.',
                 'rs':'Check short function words and word order against the sentence.',
                 'ra':'Listen for omissions, word endings and pauses between phrases.'}[t])
        return r
    if t in ('ss','sw','em'):
        if a:
            n=len(words(a))
            r["form"]=assessment.form(t,a,n)
            notes=[]
            if q['low']<=n<=q['high']: notes.append('Within the practice target.')
            elif t=='em' and 50<=n<80: notes.append('Within the form band. Aim for 80–120 words to develop the points.')
            elif n<q['low']: notes.append(f"Add {q['low']-n} words to reach the practice target.")
            else: notes.append(f"Cut {n-q['high']} words to reach the practice target.")
            if not re.search('[.?!]',a) or a.isupper():notes.append('Use sentence case and complete, punctuated sentences.')
            if t=='em':
                if not re.match(r'(?i)\s*(dear|hi|hello|good morning|good afternoon)\b',a):notes.append('Check your opening greeting.')
                if not re.search(r'(?i)\b(regards|sincerely|faithfully|best|thanks|wishes|cheers|see you)\b',a[-95:]):notes.append('Check the closing and add your name.')
                notes.append('Check each of the three requested points against your email.')
            else:
                if any(' '.join(words(a)[i:i+10]) in ' '.join(words(q.get('text') or q.get('audio'))) for i in range(n-9)):
                    notes.append('A long phrase matches the source. Try paraphrasing it.')
                notes.append('Compare the main idea and supporting details with the sample.')
            r['tip']=f"{n} words. "+' '.join(notes)
        return r
    key=q['answer']
    if t=='wd':
        ref=words(key); missing=Counter(ref)-Counter(words(a or ''))
        top=len(ref); points=top-sum(missing.values())
        tip=('Missing or misspelled words — '+', '.join(missing.elements())+'.') if missing else ('Check the word order or extra words.' if ref!=words(a or '') else 'All words in order.')
    elif t in ('rb','rw','lb'):
        top=len(key);points=sum(x.lower()==y.strip().lower() for x,y in zip(key,a or []))
        tip='One point per correct gap.'
    elif t=='ro':
        pairs=set(zip(key,key[1:]));top=len(pairs)
        points=sum(pair in pairs for pair in zip(a,a[1:])) if a else 0
        tip='One point per adjacent pair in the correct order.'
    else:
        right=set(key);given=set(a or []); top=len(right)
        points=max(0,len(right&given)-len(given-right))
        tip='Wrong selections cancel correct ones, down to zero.' if t in ('rm','lm','hi') else 'One point for the best answer.'
    return dict(r,score=points,max=top,tip=tip)

def api_key(url,base,speech=False):
    key=os.getenv('REVIEW_API_KEY','').strip()
    if speech:
        return os.getenv('STT_API_KEY','').strip() or (key if url==base else '')
    return key

def config():
    info=plan.status()
    local=assessment.available()
    common=dict(plan=info,local=local)
    if info['connected']:
        return dict(common,model='ChatGPT plan',host='api.openai.com',
                    speech='Whisper' if local else '',speechHost='this computer')

    base=os.getenv('REVIEW_BASE_URL','').rstrip('/')
    stt=(os.getenv('STT_BASE_URL') or base).rstrip('/')
    def ready(url,speech=False):
        return url and (urlsplit(url).hostname!='api.openai.com' or api_key(url,base,speech))
    return dict(common,model=os.getenv('REVIEW_MODEL','') if ready(base) else '',host=urlsplit(base).hostname,
        speech=os.getenv('STT_MODEL','') if ready(stt,True) else '',speechHost=urlsplit(stt).hostname)

def remote(path,payload,*,speech=False,ctype='application/json'):
    base=os.environ['REVIEW_BASE_URL'].rstrip('/')
    url=((os.environ.get('STT_BASE_URL') or base) if speech else base).rstrip('/')
    parts=urlsplit(url)
    if parts.scheme!='https' and not (parts.scheme=='http' and parts.hostname in ('localhost','127.0.0.1','::1')):
        raise ValueError('Use HTTPS or loopback')
    key=api_key(url,base,speech)
    headers={'Content-Type':ctype}
    if key: headers['Authorization']='Bearer '+key
    req=Request(url+path,data=payload,headers=headers)
    with urlopen(req,timeout=150) as res: return json.loads(res.read(2_000_000))

def transcribe(audio):
    b='CorePrep'+secrets.token_hex(12)
    body=(f'--{b}\r\nContent-Disposition: form-data; name="model"\r\n\r\n'+config()['speech']+
          f'\r\n--{b}\r\nContent-Disposition: form-data; name="file"; filename="answer.wav"\r\nContent-Type: audio/wav\r\n\r\n').encode()+audio+f'\r\n--{b}--\r\n'.encode()
    txt=remote('/audio/transcriptions',body,speech=True,ctype='multipart/form-data; boundary='+b)['text'].strip()
    if not txt: raise ValueError()
    return txt[:4000]

def model_review(items,client):
    if client:
        raw=plan.respond(client,assessment.RUBRIC,items)
    else:
        payload={'model':config()['model'],'messages':[{'role':'system','content':assessment.RUBRIC},
                 {'role':'user','content':json.dumps(items,ensure_ascii=False)}]}
        raw=remote('/chat/completions',json.dumps(payload).encode())['choices'][0]['message']['content']
    result=json.loads(raw[raw.index('{'):raw.rindex('}')+1])
    for item in items:
        value=assessment.parse_rating(item,result[item['id']])
        if not value['feedback']:
            raise ValueError()
        yield item['id'],value

def coach(ids,answers,marks,old,load,save,client='',local_only=False):
    batch=[]
    failed_speech=False
    for k in ids:
        cache=old.get(k,{})
        if not marks[k]['attempted'] or (cache.get('feedback') and not local_only):
            continue
        q=BANK[k]
        a=answers[k]
        if q['skill']==0:
            if a['quiet']:
                continue
            if local_only or client:
                if not assessment.available() and not local_only:
                    continue
                if not assessment.available():
                    raise plan.Problem('Install local speech support using Setup-Feedback.bat.')
                if not cache.get('metrics'):
                    try:
                        patch=assessment.analyze(q,load(k))
                    except Exception:
                        raise plan.Problem('Could not transcribe. Check playback and run feedback setup again.') from None
                    save(k,patch)
                    cache.update(patch)
                a=cache['transcript']
            elif config()['speech']:
                try:
                    a=cache.get('transcript') or transcribe(load(k))
                except Exception:
                    failed_speech=True
                    continue
                save(k,{'transcript':a})
            else:
                continue
        elif marks[k]['max'] and marks[k]['max']==marks[k]['score']:
            continue
        if local_only:
            continue
        brief={n:q[n] for n in ('id','title','guide','text','goals','audio','ask','answer','ref','options','chart') if n in q}
        brief['candidateTranscript' if q['skill']==0 else 'candidateResponse']=a
        brief['criteria']=assessment.TRAITS.get(q['type'],{})
        if q['type'] in assessment.BANDS:
            brief['form']=assessment.form(q['type'],a,len(words(a)))
        brief['indexing']='zero based for option indices and highlight word positions'
        batch.append(brief)
    for pos in range(0,len(batch),4):
        if plan.current()!=client:
            raise plan.Problem('Account changed. Reopen Results and retry.')
        for key,value in model_review(batch[pos:pos+4],client):
            save(key,value)
    if failed_speech:
        raise ValueError('Transcription unavailable')
