"""Exercise HTTP handlers against in-memory request bodies, without opening a socket."""
from io import BytesIO
import json,sys,tempfile,unittest
import hashlib,base64
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
from email.message import Message
sys.path.insert(0,str(Path(__file__).resolve().parent))
import server

class HTTP(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        dest=Path(tmp.name);server.seed_examples(dest)
        self.app=server.Studio(dest,SimpleNamespace(close=lambda:None))
        self.addCleanup(self.app.close)
    def request(self,path,obj=None,host='127.0.0.1:8742',origin=None,header='v8'):
        h=object.__new__(server.Handler)
        h.server=SimpleNamespace(studio=self.app,host='127.0.0.1:8742',url='http://127.0.0.1:8742',
                                 example_ids=set(self.app.sessions))
        h.path=path;h.requestline=path;h.command='GET' if obj is None else 'POST'
        h.request_version='HTTP/1.1';h.headers=Message()
        h.headers['Host']=host
        if origin:h.headers['Origin']=origin
        raw=server.encoded(obj)
        h.headers['Content-Length']=str(len(raw))
        h.headers['Content-Type']='application/json'
        h.headers['X-Studio']=header
        h.connection=SimpleNamespace(settimeout=lambda *_:None)
        h.rfile=BytesIO(raw);h.wfile=BytesIO()
        h.handle_api(obj is not None)
        head,body=h.wfile.getvalue().split(b'\r\n\r\n',1)
        self.headers=head
        return int(head.split()[1]),body
    def test_serves_fixed_assets_only(self):
        for filename in server.MEDIA:self.assertEqual(self.request('/'+filename)[0],200)
        for path in ('/local/', '/server.py','/../v4/backend.py','/.env','/web/app.js'):
            self.assertEqual(self.request(path)[0],404)
    def test_origin(self):
        for params in (dict(host='other.local'),dict(origin='https://other.invalid'),dict(header='')):
            self.assertEqual(self.request('/api/create',{},**params)[0],403)
    def test_create_and_export(self):
        c=server.templates()[0]
        self.assertEqual(self.request('/api/validate',{'config':{**c,'extra':0}})[0],400)
        code,data=self.request('/api/create',{'config':c})
        self.assertEqual(code,200)
        key=json.loads(data)['id']
        self.assertEqual(json.loads(self.request('/api/state?id='+key)[1])['next']['actor'],'G0')
        self.assertEqual(json.loads(self.request('/api/export?id='+key)[1])['session']['config'],c)
        self.assertEqual(self.request('/api/compare?id='+key+'&other='+key)[0],400)
    def test_examples(self):
        sessions=json.loads(self.request('/api/state')[1])['sessions']
        self.assertEqual({s['id'] for s in sessions},{p.stem for p in server.EXAMPLES.glob('*.json')})
        for row in sessions:
            key=row['id']
            self.assertTrue(row['example'])
            if row['parent']:
                a,b=row['parent'],key
                data=json.loads(self.request('/api/compare?id='+a+'&other='+b)[1])
                self.assertEqual(data['common']['count'],row['cut'])
                self.assertEqual(len(data['diagnosis']),row['rounds'])
                self.assertEqual(row['protocol'],data['a']['config'].get('protocol','v7'))
            self.assertEqual(self.request('/api/export?id='+key)[1],(server.EXAMPLES/(key+'.json')).read_bytes())
    def test_observation_at_revision(self):
        record=self.app.get('8d09c95e7ca9c417')
        url='/api/observation?id='+record['id']+'&version={}&index={}'
        version=record['version']
        status,body=self.request(url.format(version,8))
        self.assertEqual(status,200)
        result=json.loads(body)
        self.assertEqual(result['messages'],record['events'][8]['call']['messages'])
        self.assertEqual(result['actor'],'B1')
        self.assertNotIn('raw',result)
        for rev,index in [(version-1,8),(version,9),(version,20)]:
            self.assertEqual(self.request(url.format(rev,index))[0],400)
    def test_research_script_approval(self):
        body="\nconsole.log('对照页')\n"
        sha=base64.b64encode(hashlib.sha256(body.encode()).digest())
        html=f'<style>svg{{width:20px}}</style><svg/><script>{body}</script>'.replace('\n','\r\n').encode()
        with tempfile.TemporaryDirectory() as tmp,patch.object(server,'RESEARCH',Path(tmp)):
            self.assertEqual(self.request('/research')[0],404)
            (Path(tmp)/'index.html').write_bytes(html)
            for path in server.PAGES:
                self.assertEqual(self.request(path),(200,html))
                self.assertIn(b"script-src 'self' 'sha256-"+sha+b"'",self.headers)
            self.assertEqual(self.request('/')[0],200)
            self.assertNotIn(sha,self.headers)
            self.assertNotIn(b"script-src 'self' 'unsafe-inline'",self.headers)
    def test_review_lineage(self):
        for r in self.app.sessions.values():
            path='/api/review?id='+r['id']+'&version='
            self.assertEqual(self.request(path+'0')[0],400)
            code,data=self.request(path+str(r['version']))
            self.assertEqual(code,200)
            self.assertNotIn(b'"messages"',data)
            self.assertNotIn(b'"raw"',data)
            result=json.loads(data)
            self.assertEqual(result['records'][0]['completed'],len(r['events']))
            self.assertEqual(result['records'][0]['id'],r['id'])
            self.assertEqual(len(result['records']),2 if r['parent'] else 1)
        key=json.loads(self.request('/api/create',{'config':server.templates()[0]})[1])['id']
        self.assertEqual(self.request('/api/review?id='+key+'&version='+str(self.app.get(key)['version']))[0],200)
    def test_review_resealed_mismatch(self):
        # Both in-memory and archived data have perfectly valid individual
        # quantities. Even a fresh document checksum should not conceal the pair.
        r=next(r for r in self.app.sessions.values() if not r['parent'])
        event=next(e for e in r['events'] if e['stage']=='order')
        raw=json.loads(event['call']['raw'])
        raw['向S0']=(raw['向S0']+1)%301
        event['call']['raw']=json.dumps(raw,separators=(',',':'),ensure_ascii=False)
        path='/api/review?id='+r['id']+'&version='+str(r['version'])
        self.assertEqual(self.request(path)[0],400)
        (self.app.root/(r['id']+'.json')).write_bytes(server.encoded(server.document(r)))
        code,data=self.request(path)
        self.assertEqual(code,400)
        self.assertIn('模型原文与执行动作不一致',json.loads(data)['error'])
    def test_evaluation_page(self):
        for asset in server.EVAL_TYPES:
            code,data=self.request('/evaluation/'+asset)
            self.assertEqual(code,200,asset)
            if asset=='index.html':
                self.assertNotIn(b'../studio/',data)
                self.assertIn(b'/research',data)
        for url in server.REPORTS:
            self.assertEqual(self.request(url)[0],200,url)
        self.assertIn(b'/#room/',self.request('/evaluation/system.js')[1])
        for other in ['server.py','../index.html','../studio/mark.svg','data.csv']:
            self.assertEqual(self.request('/evaluation/'+other)[0],404)


if __name__=='__main__':unittest.main()
