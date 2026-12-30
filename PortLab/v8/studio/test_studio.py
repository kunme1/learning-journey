"""工作台状态机的离线回归测试。所有记录写入临时目录，测试替身不会进入演示或研究样本。"""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import game
from scenarios import actor, scenario
import studio


def example():
    # 每轮两次表态、两次报价、两次建议、一次裁决、两次下单、一次结算。
    cfg = scenario('测试场次','再生材料','',[
        actor(f'{kind}{i}',f'参与者{kind}{i}',f'私有目标{kind}{i}',capacity=160,
              cash=140,demand=100,model='q05' if i else 'q3')
        for kind in 'GSMB' for i in range(2)
    ], rate=10, fund=20, rounds=2, seed=66)
    game.validate(cfg)
    return cfg


def response(who, fields):
    result = {}
    for spec in fields:
        key = spec['key']
        if spec['type']=='choice':
            result[key] = spec['options'][-1 if key in ('对象','建议') else 0]
        elif spec['type']=='text':
            result[key] = '测试消息'+who
        elif key=='供量':
            result[key] = spec['max']
        else:
            result[key] = 100 if key in ('报价','向S0') else 0
    return result


class FakePool:
    """阻塞点在进入 ask 之后、返回动作之前。"""
    def __init__(self):
        self.entered = Event()
        self.release = Event()
        self.release.set()
        self.calls = []
        self.error = None
        self.override = None
        self.closed = False

    def block(self):
        self.entered.clear()
        self.release.clear()

    def ask(self, role, task, seed):
        self.calls.append((deepcopy(role),deepcopy(task),seed))
        self.entered.set()
        if not self.release.wait(8):
            raise RuntimeError('测试调用未能释放')
        if self.error:
            raise RuntimeError(self.error)
        action = response(role['id'],task['fields']) if self.override is None else self.override
        return dict(raw=json.dumps(action,ensure_ascii=False),seed=seed,model=role['model'],
                    messages=deepcopy(task['messages']),source='测试替身')

    def close(self):
        self.release.set()
        self.closed = True


class StudioTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix='studio-check-')
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.pool = FakePool()
        self.app = studio.Studio(self.folder,self.pool)
        self.addCleanup(self.app.close)
        self.addCleanup(self.pool.release.set)
        self.key = self.app.command('create',dict(config=example()))

    def state(self,key=None):
        return deepcopy(self.app.state(key or self.key))

    def run_cmd(self,op,key=None,**kwargs):
        k = key or self.key
        data = dict(id=k, version=self.state(k)['session']['version'])
        data.update(kwargs)
        return self.app.command(op,data)

    def join(self):
        self.app.worker.join(timeout=5)
        self.assertFalse(self.app.worker.is_alive())
        self.assertIsNone(self.app.state()['busy'])

    def advance(self,mode='step',key=None,breaks=()):
        self.run_cmd('start',key,mode=mode,breaks=list(breaks))
        self.join()
        d = self.state(key)
        self.assertFalse(d['session']['error'])
        self.assertIn(d['session']['phase'],('paused','finished'))
        return d

    def unchanged(self,op,key=None,**kw):
        before = self.state(key)
        with self.assertRaises(ValueError):
            self.run_cmd(op,key,**kw)
        self.assertEqual(self.state(key),before)

    def disk(self,key=None):
        return studio.decode(json.loads((self.folder/((key or self.key)+'.json')).read_text(encoding='utf8')))

    def test_step_stage_round_and_finish(self):
        self.assertEqual(self.state()['session']['version'],1)
        one = self.advance()
        self.assertEqual(len(one['session']['events']),1)
        self.assertEqual(one['next']['actor'],'G1')
        two = self.advance('stage')
        self.assertEqual(two['next']['stage'],'quote')
        self.assertEqual(len(two['session']['events']),2)
        first = self.advance('round')
        self.assertEqual(first['next']['round'],2)
        ledger = first['session']['events'][9]['ledger']
        self.assertEqual((ledger['quantity'],ledger['gap'],ledger['subsidy'],ledger['tax']),(160,40,17.6,16))
        self.assertEqual(ledger['aid'],'B1')
        end = self.advance('auto')
        self.assertIsNone(end['next'])
        self.assertIsNone(end['task'])
        self.assertEqual(end['allowed'],[])
        self.assertEqual(end['session']['phase'],'finished')
        events = end['session']['events']
        self.assertEqual(len(events),20)
        self.assertEqual(len(self.pool.calls),18)
        self.assertEqual([x[2] for x in self.pool.calls],[66000+i for i in range(20) if i%10!=9])
        for e in events:
            self.assertEqual(e['source'],'engine' if e['stage']=='settle' else 'model')
        self.assertEqual(self.disk(),end['session'])
        self.unchanged('start',mode='auto')
        self.unchanged('fork',cut=20,name='越界')

    def test_breaks_pause_before_new_stage(self):
        s = self.advance('auto',breaks=['quote','policy'])
        self.assertEqual((len(s['session']['events']),s['next']['actor']),(2,'S0'))
        s = self.advance('round',breaks=['quote','policy'])
        self.assertEqual((len(s['session']['events']),s['next']['stage']),(6,'policy'))
        s = self.advance('auto',breaks=['settle'])
        self.assertEqual((len(s['session']['events']),s['next']['stage']),(9,'settle'))
        self.assertFalse(s['allowed'])
        self.unchanged('manual',action={},reason='伪造账本')
        self.unchanged('change',patch={'rate':0},reason='事后改税')
        self.assertEqual(self.advance('step')['next']['round'],2)
        self.unchanged('start',mode='auto',breaks=['错误'])
        self.unchanged('start',mode='unknown')

    def test_manual_version_and_sealed_observation(self):
        original = self.state()['session']['version']
        action = {'立场':'协调','声明':'首名政府的密封发言'}
        for invalid in ({'报价':120,'供量':40},dict(action,立场='拨款'),dict(action,对象='B1')):
            self.unchanged('manual',action=invalid,reason='非法')
        self.unchanged('manual',action=action,reason='    ')
        self.unchanged('manual',action=action,reason='说明',version=True)
        self.run_cmd('manual',action=action,reason='  人工修订  ')
        s = self.state()
        event = s['session']['events'][0]
        self.assertEqual((event['source'],event['reason']),('human','人工修订'))
        self.assertNotIn('call',event)
        self.assertEqual(len(self.pool.calls),0)
        self.assertNotIn(action['声明'],s['task']['messages'][1]['content'])
        self.assertNotIn('私有目标G0',s['task']['messages'][1]['content'])
        for op,kwargs in [('manual',dict(action=action,reason='过期')),
                          ('start',dict(mode='step')),('fork',dict(cut=1,name='过期')),
                          ('change',dict(patch={'rate':1},reason='过期'))]:
            self.unchanged(op,version=original,**kwargs)
        s = self.advance('step')
        self.assertIn(action['声明'],s['task']['messages'][1]['content'])
        self.assertEqual(self.pool.calls[0][2],66001)

    def test_intervention_scope_and_model_routing(self):
        for p in ({'seed':50},{'rate':10},{'rate':101},{'agents':{'B0':{'cost':100}}},
                  {'agents':{'S8':{'capacity':15}}},{'agents':{'M0':{'model':'云端'}}},
                  {'agents':{'B0':{'temperature':-1}}}):
            self.unchanged('change',patch=p,reason='条件越权')
        self.advance('step')
        self.unchanged('change',patch={'news':'该阶段已有发言'},reason='阶段中途')
        self.run_cmd('change',patch={'agents':{'G1':{'model':'q3','temperature':0.2,'top_p':0.7}}},
                     reason='在下一次推理前换模型')
        self.advance('stage')
        role = self.pool.calls[-1][0]
        self.assertEqual((role['id'],role['model'],role['temperature'],role['top_p']),('G1','q3',0.2,0.7))
        self.run_cmd('change',patch={'agents':{'S0':{'capacity':80}},'news':'限运','rate':15},reason='报价前')
        self.assertIn('限运',self.state()['task']['messages'][1]['content'])
        self.advance('stage')
        self.unchanged('change',patch={'agents':{'S0':{'capacity':20}}},reason='报价已封存')
        s = self.advance('stage')
        self.assertEqual(s['session']['events'][-1]['action']['建议'],'B1')
        self.run_cmd('change',patch={'fund':0},reason='建议发布后取消预算')
        self.assertEqual(self.state()['task']['fields'][0]['options'],['不拨付'])
        self.advance('step')
        self.unchanged('change',patch={'fund':30},reason='禁止改变裁决')
        self.run_cmd('change',patch={'agents':{'B0':{'cash':10}}},reason='下单前流动性冲击')
        self.advance()
        self.unchanged('change',patch={'agents':{'B0':{'cash':90}}},reason='买单已封存')
        first = self.advance('round')['session']['events'][-1]['ledger']
        self.assertEqual(first['subsidy'],0)
        self.assertLessEqual(first['buyers'][0]['paid'],10)
        self.assertEqual(first['sellers'][0]['offered'],80)
        self.run_cmd('change',patch={'fund':20,'rate':0},reason='恢复资金')
        after = self.advance('auto')['session']['events']
        self.assertEqual(after[9]['ledger'],first)
        self.assertEqual(after[-1]['ledger']['tax'],0)

    def test_branch_keeps_cut_and_ancestors(self):
        self.advance('stage')
        self.run_cmd('change',patch={'news':'报价前消息'},reason='切点已知')
        self.advance('stage')
        self.run_cmd('change',patch={'news':'报价后消息'},reason='未来消息')
        parent = self.advance('auto')['session']
        for bad in (True,-1,21,'1'):
            self.unchanged('fork',cut=bad,name='非法切点')
        child = self.run_cmd('fork',cut=2,name='供给分支',patch={'rate':0},reason='切点改税')
        s = self.state(child)
        self.assertTrue(s['verified'])
        self.assertEqual(s['current']['news'],'报价前消息')
        self.assertEqual(s['current']['rate'],0)
        self.assertEqual(s['session']['inherited'],1)
        self.assertEqual(s['session']['events'],parent['events'][:2])
        self.assertEqual(s['session']['stamp'],studio.digest(studio.prefix(parent,2)))
        self.assertNotIn('报价后消息',s['task']['messages'][1]['content'])
        done = self.advance('auto',child)['session']
        proof = studio.common(done,parent)
        self.assertEqual((proof['count'],proof['changes']),(2,1))
        self.assertEqual(self.disk(),parent)
        self.assertEqual(done['events'][9]['ledger']['tax'],0)
        grand = self.run_cmd('fork',child,cut=4,name='延伸分支')
        self.assertEqual(self.state(grand)['session']['root'],self.key)
        self.assertEqual(self.state(grand)['session']['parent'],child)
        self.assertTrue(self.state(grand)['verified'])
        other = self.app.command('create',dict(config=example()))
        with self.assertRaises(ValueError):
            studio.common(parent,self.state(other)['session'])
        altered = deepcopy(done)
        altered['events'][0]['action']['声明']='已替换'
        self.assertFalse(studio.validate_parent(altered,parent))
        reopened = studio.Studio(self.folder,FakePool())
        self.addCleanup(reopened.close)
        self.assertTrue(reopened.state(child)['verified'])
        self.assertTrue(reopened.state(grand)['verified'])
        self.assertEqual(reopened.state(child)['session'],done)

    def test_concurrent_commands_and_atomic_pause(self):
        other = self.app.command('create',dict(config=example()))
        self.pool.block()
        self.run_cmd('start',mode='auto')
        self.assertTrue(self.pool.entered.wait(2))
        self.assertEqual(self.state()['busy'],self.key)
        self.assertEqual(self.disk()['events'],[])
        self.unchanged('start',other,mode='auto')
        self.unchanged('manual',action={'立场':'协调','声明':'覆盖在途'},reason='跳过')
        self.unchanged('change',patch={'rate':0},reason='跳过')
        self.unchanged('fork',cut=0,name='跳过')
        self.run_cmd('pause')
        self.assertEqual(self.state()['session']['phase'],'pausing')
        self.unchanged('start',mode='auto')
        self.pool.release.set()
        self.join()
        self.assertEqual(len(self.disk()['events']),1)
        self.assertEqual(self.disk()['phase'],'paused')
        self.assertEqual(len(self.pool.calls),1)
        self.assertEqual(self.advance('step',other)['session']['phase'],'paused')

    def test_recover_interrupted_snapshot(self):
        s = self.advance('step')
        self.pool.block()
        self.run_cmd('start',mode='auto')
        self.assertTrue(self.pool.entered.wait(2))
        for phase in ('running','pausing'):
            if phase=='pausing':
                self.run_cmd('pause')
            dest = self.folder/phase
            dest.mkdir()
            name = self.key+'.json'
            (dest/name).write_bytes((self.folder/name).read_bytes())
            restored = studio.Studio(dest,FakePool())
            self.addCleanup(restored.close)
            old = restored.state(self.key)['session']
            self.assertEqual(old['phase'],'paused')
            self.assertTrue(old['error'])
            self.assertEqual(old['events'],s['session']['events'])
            self.assertIsNone(restored.running)
            restored.command('start',dict(id=self.key,version=old['version'],mode='step'))
            restored.worker.join(5)
            self.assertFalse(restored.worker.is_alive())
            self.assertEqual(restored.pool.calls[0][2],66001)
            resumed = restored.state(self.key)['session']
            self.assertEqual(len(resumed['events']),2)
            self.assertFalse(resumed['error'])
        self.pool.release.set()
        self.join()

    def test_malformed_or_missing_model_response_stops_without_fallback(self):
        self.pool.error = '模型不可用'
        self.run_cmd('start',mode='auto')
        self.join()
        d = self.disk()
        self.assertEqual((d['phase'],d['events'],d['error']),('error',[],'模型不可用'))
        self.pool.error = None
        self.pool.override = {'立场':'协调','声明':'非法附加权限','对象':'B0'}
        self.run_cmd('start',mode='auto')
        self.join()
        self.assertEqual((self.disk()['phase'],self.disk()['events']),('error',[]))
        self.pool.override = None
        self.assertEqual(len(self.advance('step')['session']['events']),1)
        self.assertEqual([x[2] for x in self.pool.calls],[66000]*3)

    def test_failed_save_keeps_last_committed_step(self):
        before = self.disk()
        with patch.object(Path,'replace',side_effect=OSError('模拟磁盘不可写')):
            with self.assertRaises(OSError):
                self.run_cmd('change',patch={'rate':0},reason='未落盘')
        self.assertEqual(self.disk(),before)
        self.assertEqual(self.state()['session'],before)
        self.assertFalse(list(self.folder.glob('*.tmp-*')))

    def test_checksum_and_missing_parent(self):
        self.advance('stage')
        child = self.run_cmd('fork',name='子分支',cut=1)
        f = self.folder/(self.key+'.json')
        blob = json.loads(f.read_bytes())
        blob['session']['events'][0]['summary']='损坏'
        f.write_bytes(studio.encoded(blob))
        saved = f.read_bytes()
        restored = studio.Studio(self.folder,FakePool())
        self.addCleanup(restored.close)
        self.assertEqual(f.read_bytes(),saved)
        self.assertGreaterEqual(len(restored.warnings),2)
        self.assertFalse(restored.state(child)['verified'])
        with self.assertRaises(ValueError):
            restored.state(self.key)

    def test_shutdown_allows_atomic_stop(self):
        self.pool.block()
        self.run_cmd('start',mode='auto')
        self.assertTrue(self.pool.entered.wait(2))
        thread = Thread(target=self.app.close)
        thread.start()
        with self.app.changed:
            self.assertTrue(self.app.changed.wait_for(lambda:self.app.stopping,timeout=2))
        self.pool.release.set()
        thread.join(timeout=5)
        self.assertFalse(thread.is_alive())
        self.assertTrue(self.pool.closed)
        self.assertIsNone(self.app.running)
        self.assertNotEqual(self.disk()['phase'],'running')
        self.assertLessEqual(len(self.disk()['events']),1)
        with self.assertRaises(ValueError):
            self.app.command('create',dict(config=example()))


if __name__=='__main__':
    unittest.main()
