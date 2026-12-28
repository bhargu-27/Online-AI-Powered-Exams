"""Run with python -m unittest -v. Uses an isolated database and fake providers."""
import io, json, os, tempfile, unittest, wave, struct, math
from pathlib import Path
from unittest.mock import patch
import app, review
from questions import BANK, TYPES, FORMS, WRITING

def wav(silent=False):
    data=io.BytesIO()
    with wave.open(data,'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(16000)
        f.writeframes(b''.join(struct.pack('<h',0 if silent else int(9000*math.sin(i*.16))) for i in range(16000)))
    return data.getvalue()

def call(path,data=None):
    return app.api('/api/'+path,data is not None,data if isinstance(data,bytes) else json.dumps(data).encode())

class CorePrepTests(unittest.TestCase):
    def setUp(self):
        env=patch.dict(os.environ,{'REVIEW_BASE_URL':'','REVIEW_MODEL':'','STT_BASE_URL':'','STT_MODEL':''})
        env.start();self.addCleanup(env.stop)
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path=patch.object(app,'DATA',Path(folder.name))
        path.start();self.addCleanup(path.stop)
        app.init()

    def test_all_complete_forms_and_answer_keys(self):
        self.assertEqual(len(TYPES),19)
        self.assertEqual(len(BANK),2490)
        for form in FORMS:
            a=call('start',dict(form=form,mode='mock'))
            self.assertEqual(len(a['quiz']),62)
            self.assertTrue(a['timed'])
            self.assertEqual(set(q['type'] for q in a['quiz']),set(TYPES))
            answers={}
            for q in a['quiz']:
                k=q['id'];original=BANK[k]
                self.assertFalse(set(q)&{'answer','ref','audio'})
                if 'audio' in original:
                    if form<=2:
                        self.assertGreater((app.STATIC/q['clip'][1:]).stat().st_size,7000)
                    else:
                        self.assertEqual(q['clip'],'/prompts/'+k+'.mp3')
                if 'answer' in original:
                    answers[k]=original['answer']
                    if q['type']=='rw':
                        for i,x in enumerate(answers[k]):self.assertIn(x,q['options'][i])
                    if q['type']=='rb':
                        self.assertTrue(set(answers[k]).issubset(q['options']))
                    if q['type']=='lb':
                        s=q['text']
                        for x in answers[k]:s=s.replace('___',x,1)
                        self.assertEqual(s,original['audio'])
                elif q.get('low'):
                    answers[k]=original['ref']
                    self.assertTrue(q['low']<=len(review.words(answers[k]))<=q['high'])
            d=call(a['id']+'/finish',dict(pos=61,rev=0,answers=answers))
            self.assertTrue(d['finished'])
            self.assertGreater(app.summary(d)['max'],80)
            self.assertEqual(app.summary(d)['score'],app.summary(d)['max'])
            for m in d['marks'].values():self.assertEqual(m['score'],m['max'])
            with self.assertRaises(app.Error):call(a['id']+'/save',dict(pos=1,rev=1))

    def test_module_practice(self):
        seen=set()
        for q in BANK.values():
            fingerprint=(q['type'],str(q.get('audio') or q.get('text') or q.get('chart') or sorted(q['options'])))
            self.assertNotIn(fingerprint,seen)
            seen.add(fingerprint)
        for skill,size in enumerate([6,3,5,7]):
            for f in range(1,31):
                d=call('start',dict(mode='practice',form=f,skill=skill,extra=True))
                self.assertEqual(len(d['ids']),size)
                self.assertEqual({q['type'] for q in d['quiz']},{t for t in TYPES if TYPES[t][0]==skill})
                self.assertFalse(set(d['ids'])&set(FORMS[f]))
                answers={k:BANK[k]['answer'] for k in d['ids'] if 'answer' in BANK[k]}
                result=call(d['id']+'/finish',dict(pos=0,answers=answers,rev=0))
                self.assertEqual(app.summary(result)['score'],app.summary(result)['max'])
                for q in result['quiz']:
                    if q['type']=='lb':
                        line=q['text']
                        for word in q['answer']:line=line.replace('___',word,1)
                        self.assertEqual(line,q['audio'])
                    if q['type']=='hi':
                        self.assertEqual([i for i,(a,b) in enumerate(zip(q['audio'].split(),q['text'].split())) if a!=b],q['answer'])
        for skill in (0,1,2,3):
            with self.assertRaises(app.Error):
                call('start',dict(mode='mock',form=1,skill=skill,extra=True))

    def test_writing_bank(self):
        self.assertEqual(len(call('home')['extras'][1]),30)
        prompts={q.get('text') for k,q in BANK.items() if not k.startswith('w')}
        for n in WRITING:
            for t,size in [('',3),('sw',1),('em',2)]:
                d=call('start',dict(form=n,skill=1,mode='practice',type=t,extra=True,timed=True))
                self.assertEqual(len(d['ids']),size)
                self.assertTrue(all(k.startswith('w') for k in d['ids']))
                self.assertFalse(any('ref' in q for q in d['quiz']))
                if t:continue
                self.assertEqual(sum(q['seconds'] for q in d['quiz']),28*60)
                answers={}
                for key in d['ids']:
                    q=BANK[key]
                    self.assertNotIn(q['text'],prompts)
                    prompts.add(q['text'])
                    self.assertTrue(q['low']<=len(review.words(q['ref']))<=q['high'])
                    answers[key]=q['ref']
                result=call(d['id']+'/finish',dict(pos=2,rev=0,answers=answers))
                self.assertTrue(all(m['form']==2 for m in result['marks'].values()))
        self.assertTrue(call('home')['history'][0]['extra'])
        with self.assertRaises(app.Error):
            call('start',dict(form=1,mode='mock',extra=True))

    def test_form_integrity(self):
        self.assertEqual(call('home')['forms'],list(range(1,31)))
        seen=set()
        scripts=set()
        for f,keys in FORMS.items():
            self.assertEqual([sum(BANK[k]['skill']==s for k in keys) for s in range(4)],[28,3,15,16])
            self.assertEqual(sum(k in app.VOICES for k in keys),35)
            for k in keys:
                q=BANK[k]
                fingerprint=q['type'],str(q.get('audio') or q.get('text') or q.get('chart') or sorted(q['options']))
                self.assertNotIn(fingerprint,seen)
                seen.add(fingerprint)
                if 'audio' in q:
                    self.assertNotIn(q['audio'],scripts)
                    scripts.add(q['audio'])
                if q['type']=='hi':
                    self.assertEqual([i for i,(a,b) in enumerate(zip(q['audio'].split(),q['text'].split())) if a!=b],q['answer'])
                if q['type'] in ('rb','rw','lb'):
                    self.assertEqual(q['text'].count('___'),len(q['answer']))
                if q['type']=='rb':
                    self.assertEqual(len(set(q['options'])),len(q['options']))
                if q['type']=='rw':
                    for opts in q['options']:self.assertEqual(len(opts),len(set(opts)))
        for f in (0,31,True,1.5,'1'):
            with self.assertRaises(app.Error):call('start',dict(mode='mock',form=f))
        for f in (3,10,20,30):
            for t,(skill,_,_) in TYPES.items():
                d=call('start',dict(mode='practice',skill=skill,type=t,form=f))
                self.assertEqual(set(d['ids']),{k for k in FORMS[f] if BANK[k]['type']==t})
                self.assertEqual(d['ids'],call(d['id'])['ids'])

    def test_voice_surprise_and_resume(self):
        self.assertEqual(set(app.VOICES),{k for k,v in BANK.items() if 'audio' in v})
        self.assertEqual(len({app.VOICES[k]['name'] for k in app.OFFLINE_MP3}),12)
        self.assertEqual(len({app.VOICES[k]['accent'] for k in app.OFFLINE_MP3}),7)
        self.assertNotIn('accents',call('home'))
        for f in (1,2,3,30):
            for mode,skill in (('mock',None),('practice',0),('practice',3)):
                session=call('start',dict(mode=mode,form=f,skill=skill))
                expected=[k for k,q in BANK.items() if k in FORMS[f] and (skill is None or skill==q['skill'])]
                self.assertEqual(set(session['ids']),set(expected))
                self.assertEqual([q['type'] for q in session['quiz']],[BANK[k]['type'] for k in expected])
                for q in session['quiz']:
                    self.assertFalse({'accent','speaker','voice_id'}&set(q))
                    if 'clip' in q:self.assertEqual(q['clip'],('/audio/' if f<=2 else '/prompts/')+q['id']+'.mp3')
                self.assertEqual(session['quiz'],call(session['id'])['quiz'])
                result=call(session['id']+'/finish',dict(pos=0,rev=0))
                for q in result['quiz']:
                    if 'clip' in q:
                        self.assertEqual(q['speaker'],app.VOICES[q['id']]['name'])
                        self.assertEqual(q['accent'],app.VOICES[q['id']]['accent'])

    def test_packed_prompts(self):
        self.assertTrue(call('home')['mockVoices'])
        self.assertEqual(len(app.PACKED),1310)
        self.assertEqual(len({v['voice_id'] for v in app.VOICES.values()}),33)
        for k,location in app.PACKED.items():
            self.assertEqual(location[1],app.prompt_audio.member(k,BANK[k]['audio']))
            data=app.prompt_audio.read(location)
            self.assertGreater(len(data),4000)
            self.assertTrue(data.startswith(b'ID3'))
        for f in range(3,31):
            speakers=[app.VOICES[k] for k in FORMS[f] if k in app.VOICES]
            self.assertEqual(len({v['accent'] for v in speakers}),7)
            self.assertEqual(len({v['voice_id'] for v in speakers}),21)
        for f in range(1,31):
            keys=[k for skill in (0,3) for k in app.EXTRA[skill][f]['ids'] if k in app.PACKED]
            self.assertEqual(len(keys),11)
            self.assertEqual(len({app.VOICES[k]['voice_id'] for k in keys}),11)
            self.assertEqual(len({app.VOICES[k]['accent'] for k in keys}),7)

    def test_legacy_mock_replay(self):
        session=app.new(dict(mode='mock',form=3))
        session.update(voice_edition=2,finished=1,marks={})
        quiz=app.detail(session)['quiz']
        for q in quiz:
            if 'clip' in q:
                self.assertNotIn('speaker',q)
                self.assertEqual(q['clip'],'/prompts/'+q['id']+'.mp3')

    def test_preexisting_attempt_keeps_order(self):
        session=app.new(dict(mode='mock',form=1))
        session.pop('voice_edition')
        session['ids']=list(FORMS[1])
        session['answers']['1em1']='A previous draft'
        with app.db(True) as db:app.store(db,session)
        data=call(session['id'])
        self.assertEqual(data['ids'],session['ids'])
        self.assertEqual(data['answers']['1em1'],'A previous draft')
        result=call(session['id']+'/finish',dict(pos=0,rev=0))
        self.assertFalse(any('speaker' in q for q in result['quiz']))

    def test_each_module_and_type(self):
        for i,size in enumerate([28,3,15,16]):
            a=call('start',dict(mode='practice',form=1,skill=i))
            self.assertEqual(len(a['ids']),size)
        for t,(i,_,_) in TYPES.items():
            a=call('start',dict(mode='practice',form=2,type=t,skill=i,timed=True))
            self.assertTrue(a['ids'])
            self.assertTrue(all(q['type']==t for q in a['quiz']))

    def test_save_resume_and_delete(self):
        a=call('start',dict(mode='practice',skill=1,form=2))
        id=a['id'];text='Dear Team,\n\nA short practice answer.'
        payload=dict(pos=1,rev=0,answers={'2em1':text},spent={'2em1':32})
        call(id+'/save',payload)
        with self.assertRaises(app.Error):call(id+'/save',payload)
        self.assertEqual(call(id)['answers']['2em1'],text)
        self.assertEqual(call('home')['history'][0]['elapsed'],32)
        call(id+'/delete',{})
        self.assertEqual(call('home')['history'],[])
        with self.assertRaises(app.Error):call(id)

    def test_partial_credit_and_skips(self):
        self.assertEqual(review.assess(BANK['1rm1'],[0,1,2])['score'],1)
        self.assertEqual(review.assess(BANK['1rm1'],[1,3])['score'],0)
        self.assertEqual(review.assess(BANK['1ro1'],[2,3,1,0])['score'],1)
        self.assertEqual(review.assess(BANK['1wd1'],'the library library')['score'],2)
        self.assertEqual(review.assess(BANK['1rw1'],['expand','','','during'])['score'],2)
        for q in BANK.values():
            m=review.assess(q,None)
            self.assertFalse(m['attempted'])
            self.assertIn(m['score'],[None,0])

    def test_recording_roundtrip_and_deletion(self):
        a=call('start',dict(mode='mock',form=1));id=a['id'];clip=wav()
        self.assertTrue(review.inspect_audio(wav(True))['quiet'])
        self.assertFalse(call(id+'/audio/1ra1',clip)['quiet'])
        with self.assertRaises(app.Error):call(id+'/audio/1ra1',clip)
        self.assertEqual(call(id+'/audio/1ra1'),clip)
        d=call(id+'/finish',dict(pos=0,rev=0))
        self.assertTrue(d['marks']['1ra1']['attempted'])
        self.assertEqual(d['marks']['1ra1']['duration'],1)
        self.assertEqual(call(id+'/audio/1ra1'),clip)
        call(id+'/delete',{})
        with app.db() as c:self.assertEqual(c.execute('select count(*) from audio').fetchone()[0],0)

    def test_openai_template(self):
        lines=Path(__file__).with_name('.env.example').read_text().splitlines()
        settings=dict(line.split('=',1) for line in lines if line.startswith(('STT_','REVIEW_')))
        with patch.dict(os.environ,settings),patch('review.urlopen') as send:
            self.assertFalse(review.config()['model'])
            self.assertFalse(review.config()['speech'])
            os.environ['REVIEW_API_KEY']='test-only'
            self.assertNotIn('test-only',json.dumps(review.config()))
            send.side_effect=[io.BytesIO(b'{"text":"Hello"}'),io.BytesIO(json.dumps(
                {'choices':[{'message':{'content':'{"q":"Good greeting"}'}}]}).encode())]
            self.assertEqual(review.transcribe(wav()),'Hello')
            self.assertEqual(dict(review.model_review([{'id':'q'}],'')),{'q':{'feedback':'Good greeting'}})
            audio,chat=[c.args[0] for c in send.call_args_list]
            for req in (audio,chat):
                self.assertEqual(req.get_header('Authorization'),'Bearer test-only')
            self.assertEqual(audio.full_url,'https://api.openai.com/v1/audio/transcriptions')
            self.assertIn(b'gpt-transcribe',audio.data)
            self.assertNotIn(b'name="language"',audio.data)
            self.assertEqual(chat.full_url,'https://api.openai.com/v1/chat/completions')
            self.assertEqual(json.loads(chat.data)['model'],'gpt-5.4-mini')

    def test_review_transcription_coaching_and_failure(self):
        a=call('start',dict(mode='mock',form=1));id=a['id']
        call(id+'/audio/1ra1',wav())
        call(id+'/finish',dict(pos=0,rev=0,answers={'1sw1':'A library summary.'}))
        with self.assertRaises(app.Error):call(id+'/review',{})
        requests=[]
        def fake(req,timeout):
            requests.append(req)
            if req.full_url.endswith('/transcriptions'):
                response={'text':'An imperfect transcript.'}
            else:
                response={'choices':[{'message':{'content':json.dumps({'1sw1':'Include the changed hours.','1ra1':'Check the opening words.'})}}]}
            return io.BytesIO(json.dumps(response).encode())
        with patch.dict(os.environ,REVIEW_BASE_URL='http://localhost:1234/v1',REVIEW_MODEL='demo',STT_MODEL='speech',STT_BASE_URL='http://localhost:4321/v1',REVIEW_API_KEY='example-only'),patch('review.urlopen',fake):
            app.run_job(id)
            result=call(id)
            self.assertEqual(result['job'],'done')
            self.assertEqual(result['ai']['1ra1']['transcript'],'An imperfect transcript.')
            self.assertIn('changed hours',result['ai']['1sw1']['feedback'])
            self.assertEqual(len(requests),2)
            self.assertNotIn('example-only',str(call('home')))
            self.assertNotIn('Authorization',requests[0].headers)
            self.assertIn(b'RIFF',requests[0].data)
            self.assertNotIn(b'RIFF',requests[1].data)
            a=call('start',dict(mode='practice',skill=1,form=1))
            call(a['id']+'/finish',dict(pos=0,rev=0,answers={'1em1':'Please fix the heating.'}))
            with patch('review.urlopen',side_effect=TimeoutError):
                app.run_job(a['id'])
            data=call(a['id'])
            self.assertEqual(data['job'],'error')
            self.assertEqual(data['answers']['1em1'],'Please fix the heating.')

if __name__=='__main__':unittest.main()
