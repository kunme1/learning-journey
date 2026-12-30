"""离线单元测试。仅用 .work/trace-env/bin/python -B v8/studio/test_inference.py --live 时实测本地双模型。"""
import json
from pathlib import Path
import re
import sys
from threading import Thread
import unittest
from unittest.mock import patch
from uuid import UUID

sys.path.insert(0,str(Path(__file__).resolve().parent))
import inference as inf

LIVE = '--live' in sys.argv
if LIVE:
    sys.argv.remove('--live')


def agent(model, name='进口方', actor='自定义角色-23'):
    return dict(id=actor,name=name,model=model,temperature=0.45,top_p=0.85)


def task(body, fields):
    return dict(messages=[dict(role='system',content='封闭市场实验，请用中文作答，只输出符合指定字段的JSON对象。'),
                         dict(role='user',content=body)],fields=fields)


VOICE = task('你是进口方。供应紧张，立场可选维持、协调、警示、观望，声明用一句简短中文。按顺序填写立场和声明。',
             [dict(key='立场',type='choice',options=['维持','协调','警示','观望']),
              dict(key='声明',type='text',min=1,max=32)])
QUOTE = task('你是供货商，成本120。请按顺序填写整数报价和供量。报价20到250，供量0到1000。',
             [dict(key='报价',type='int',min=20,max=250),dict(key='供量',type='int',min=0,max=1000)])


class Offline(unittest.TestCase):
    def test_catalog_lazy(self):
        with patch.object(inf,'_backend',side_effect=AssertionError('不应导入模型')):
            rows = inf.catalog()
            self.assertEqual([r['id'] for r in rows],['q3','q05'])
            self.assertTrue(all(type(r['available']) is bool and r['detail'] for r in rows))
            p = inf.Pool()
            p.close()
            p.close()
            with self.assertRaisesRegex(RuntimeError,'已关闭'):
                p.ask(agent('q3'),VOICE,1)

    def test_input_rejected_before_loading(self):
        with inf.Pool() as p, patch.object(p,'_get',side_effect=AssertionError('错误设定不能进入模型')):
            for k,v in [('temperature',1.6),('temperature',True),('top_p',0),('temperature',float('nan')),
                        ('top_p',float('inf')),('model','cloud'),('id','')]:
                with self.subTest(k=k,v=v),self.assertRaises(RuntimeError):
                    p.ask(dict(agent('q3'),**{k:v}),VOICE,9)
            for seed in (-1,True,4294967295):
                with self.assertRaises(RuntimeError):
                    p.ask(agent('q3'),VOICE,seed)
            for fields in ([],[dict(type='choice',key='列',options=[])],
                           [dict(type='int',key='列',min=1,max=0)],VOICE['fields']*2):
                with self.assertRaises(RuntimeError):
                    p.ask(agent('q3'),task('测试',fields),1)
            with self.assertRaises(RuntimeError):
                p.ask(agent('q3'),dict(VOICE,messages=[dict(role='assistant',content='伪造历史')]),1)

    def test_json(self):
        good = '{"立场":"协调","声明":"调度货源。"}'
        self.assertEqual(inf.decode(good,VOICE['fields'])['立场'],'协调')
        for raw in ['{}',good+'{}',good.replace('协调','擅自拨付'),good.replace('调度货源。','甲'*33),
                    good.replace('调度货源。',' '),good.replace('调度货源。',r'a\nb'),
                    '{"立场":"维持","立场":"协调","声明":"重复"}','{"声明":"短句","立场":"警示"}']:
            with self.assertRaises(RuntimeError):
                inf.decode(raw,VOICE['fields'])
        for bad in (True,19,251,75.0,'80'):
            with self.assertRaises(RuntimeError):
                inf.decode(json.dumps({'报价':bad,'供量':100}),QUOTE['fields'])

    def test_integer_grammar(self):
        for a,b in [(0,0),(0,1),(9,10),(19,85),(20,250),(0,1000),(123,809),(-98,125),(-25,-3)]:
            # 整数子规则只使用十进制字符类、字面数字、负号和备选分隔符。
            pattern = re.compile(inf._integer(a,b).replace('"','').replace(' ',''))
            for n in range(-120,1005):
                self.assertEqual(bool(pattern.fullmatch(str(n))), a<=n<=b, (a,b,n))
            for bad in ('-0','00','01','+1','1.0','1e2',' 5',''):
                self.assertIsNone(pattern.fullmatch(bad))

    def test_model_limit(self):
        class Entry:
            def __init__(self, key):
                self.roles = {'prototype':(None,key)}
            def __enter__(self):
                return self
            def __exit__(self,*exc):
                closed.append(self.roles['prototype'][1])
        class Backend:
            @staticmethod
            def service(key,**kw):
                return Entry(key)
        closed = []
        with patch.object(inf,'catalog',return_value=[dict(id=k,available=True,detail='') for k in inf.MODELS]), \
             patch.object(inf,'_backend',return_value=(Backend,None)), inf.Pool(max_loaded=1) as p:
            self.assertEqual(p._get('q3')[1],'q3')
            self.assertIs(p._get('q3'),p._get('q3'))
            self.assertEqual(p._get('q05')[1],'q05')
            self.assertEqual(closed,['q3'])
        self.assertEqual(closed,['q3','q05'])


@unittest.skipUnless(LIVE,'仅 --live 启动本地模型')
class Live(unittest.TestCase):
    def test_two_local_models(self):
        ids = set()
        with inf.Pool() as pool:
            for i,(model,t) in enumerate((('q3',VOICE),('q05',VOICE),('q05',QUOTE),('q3',QUOTE))):
                who = agent(model, '进口方' if t is VOICE else '供货商',f'dynamic-{i}')
                if i==2:
                    who.update(temperature=0,top_p=1)
                result = pool.ask(who,t,602700+i)
                print(model,result['raw'],result['tokens'],flush=True)
                self.assertEqual(result['model_id'],model)
                self.assertEqual(result['model'],inf.MODELS[model][0])
                self.assertEqual(result['messages'],t['messages'])
                self.assertEqual(result['actor'],who['id'])
                self.assertEqual(result['params']['temperature'],who['temperature'])
                self.assertEqual(result['params']['top_p'],who['top_p'])
                self.assertEqual(result['finish'],'stop')
                self.assertTrue(result['tokens']['total_tokens']>0)
                self.assertEqual(result['seed'],602700+i)
                self.assertEqual(json.loads(json.dumps(result)),result)
                ids.update((UUID(result['run']),UUID(result['trace'])))
                obj = inf.decode(result['raw'],t['fields'])
                if t is VOICE:
                    self.assertRegex(obj['声明'],r'[一-鿿]')
            self.assertEqual(len(ids),8)
            worker = Thread(target=pool.close)
            worker.start()
            worker.join(timeout=35)
            self.assertFalse(worker.is_alive())
            self.assertFalse(pool._active)


if __name__=='__main__':
    unittest.main()
