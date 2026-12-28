import io
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qsl, urlsplit

import app
import assessment as rubric
import plan
from test_coreprep import call, wav

class Feedback(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for module,field in [(app,'DATA'),(plan,'ROOT')]:
            change=patch.object(module,field,Path(folder.name))
            change.start()
            self.addCleanup(change.stop)
        app.init()

    def test_form_boundaries(self):
        for key,(minimum,start,end,maximum) in rubric.BANDS.items():
            for n,score in [(minimum-1,0),(minimum,1),(start-1,1),(start,2),(end,2),(end+1,1),(maximum,1),(maximum+1,0)]:
                self.assertEqual(rubric.form(key,'Words '*n+'.',n),score)
        for text in ['WORDS '*30+'.','word '*30,'- test.\n'*30]:
            self.assertEqual(rubric.form('sw',text,30),0)

    def test_content(self):
        a=rubric.alignment('I take the train home','I took the train')
        self.assertEqual((a['errors'],a['content']),(2,3))
        self.assertEqual(rubric.alignment('a b c','a b b c')['errors'],1)
        self.assertEqual(rubric.alignment('in fifteen minutes','well um in 15 minutes thanks',True)['content'],3)
        self.assertEqual(rubric.alignment('a b c d','a b',True)['content'],2)
        self.assertEqual(rubric.alignment('a b c d','something else',True)['content'],0)

    def test_traits(self):
        item={'criteria':rubric.TRAITS['em'],'form':2}
        result={'feedback':'Check the topic.','traits':{'Content':{'points':0,'reason':'Off topic'}}}
        self.assertTrue(rubric.parse_rating(item,result)['gated'])
        result['traits']['Content']['points']=4
        with self.assertRaises(ValueError):
            rubric.parse_rating(item,result)

    def test_stream(self):
        self.assertEqual(plan.read_stream(io.BytesIO(
            b'data: {"type":"response.output_text.delta","delta":"Hello"}\n\ndata: {"type":"response.completed"}\n')),'Hello')
        with self.assertRaises(plan.Problem):
            plan.read_stream(io.BytesIO(b'data: [DONE]\n'))

    def test_saved_audio_and_retry(self):
        session=call('start',dict(form=1,mode='practice',skill=0,type='ra'))
        i=session['id']
        call(i+'/audio/1ra1',wav())
        with patch('assessment.analyze',return_value=dict(transcript='hello',metrics={'content':1,'maximum':4})), patch('assessment.available',return_value=True), patch('review.urlopen',side_effect=AssertionError):
            app.run_job(i,'1ra1',local_only=True)
            self.assertEqual(call(i)['ai']['1ra1']['transcript'],'hello')
            call(i+'/audio/1ra1',wav())
            self.assertEqual(call(i)['ai'],{})
            call(i+'/finish',dict(pos=0,rev=0))
            app.run_job(i,local_only=True)
            self.assertEqual(call('home')['history'][0]['reading'],[1,4,1])
            with patch('plan.current',return_value='user'),patch('plan.respond',return_value='{"1ra1":{"feedback":"Try again","traits":{}}}') as respond:
                app.run_job(i,client='user')
                self.assertNotIn('RIFF',str(respond.call_args))
                self.assertEqual(call(i)['ai']['1ra1']['feedback'],'Try again')

    def test_no_mock_leak(self):
        i=call('start',dict(form=1,mode='mock'))['id']
        call(i+'/audio/1ra1',wav())
        with self.assertRaises(app.Error):
            call(i+'/review/1ra1',dict(local=True))

    @unittest.skipUnless(plan.ready(),'Install optional feedback dependencies')
    def test_login_refresh_logout(self):
        import jwt
        from cryptography.hazmat.primitives.asymmetric import rsa
        key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        public=json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key()))
        public['kid']='example'
        params=dict(parse_qsl(urlsplit(plan.begin(8765)).query))
        self.assertEqual(params['redirect_uri'],'http://127.0.0.1:8765/auth/callback')
        self.assertEqual(params['code_challenge_method'],'S256')
        with self.assertRaises(plan.Problem):
            plan.complete({'state':'unexpected'})
        claims=dict(iss=plan.ISSUER,sub='test',aud='client',iat=int(time.time()),
                    exp=int(time.time())+300,nonce=params['nonce'])
        identity=jwt.encode(claims,key,algorithm='RS256',headers={'kid':'example'})
        meta=dict(issuer=plan.ISSUER,jwks_uri=plan.ISSUER+'/keys',revocation_endpoint=plan.ISSUER+'/logout')
        tokens=dict(access_token='mock-access',refresh_token='mock-refresh',expires_in=30,
                    scope=plan.SCOPE,token_type='Bearer',id_token=identity)
        with patch('plan.request',side_effect=[tokens,meta,dict(keys=[public])]):
            self.assertTrue(plan.complete(dict(code='test',state=params['state'],client_id='client')))
        self.assertNotIn('mock-access',json.dumps(call('home')))
        self.assertNotIn('mock-refresh',json.dumps(call('home')))
        with patch('plan.request',side_effect=[dict(tokens,refresh_token='rotated'),
                   dict(models=[dict(slug='test',visibility='list')]),'ok']) as remote:
            self.assertEqual(plan.respond('client','Review',[]),'ok')
            self.assertFalse(remote.call_args.args[1]['store'])
            self.assertTrue(remote.call_args.args[1]['stream'])
        with patch('plan.request',side_effect=[meta,{}]) as remote:
            self.assertTrue(plan.disconnect())
            self.assertEqual(remote.call_args.args[1]['token'],'rotated')
        self.assertFalse(plan.current())
        self.assertNotIn('rotated',str(plan.read()))
