"""V8 版本边界、观测、清算及线程恢复。仅合成临时记录。"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch

import game
import counter
import inference
import scenarios
import server
import studio
from test_game import advance, market, role, submit, text
from test_studio import FakePool, example


def trade(version, *, frozen=0, order=(100,100), cash=100, rate=0, fund=0, open_supply=150):
    c=market(s=2,rate=rate,fund=fund)
    if version:
        c['protocol']=version
    role(c,'B0')['cash']=cash
    events=[]
    advance(c,events,(1,'quote','S0'))
    for qty in [frozen,open_supply]:
        submit(c,events,{'报价':100,'供量':qty})
    submit(c,events,{'对象':'B0' if fund else '不拨付','依据':'资金'})
    prompt=text(c,events)
    submit(c,events,{'向S0':order[0],'向S1':order[1]})
    return game.settle(c,events),prompt


class VersionChecks(unittest.TestCase):
    def test_stopped_supplier_never_uses_budget_in_new_protocol(self):
        prior,msg=trade(None)
        current,now=trade('v8')
        self.assertNotIn('停供',msg)
        self.assertIn('不占预算',now)
        self.assertEqual((prior['quantity'],prior['gap']),(50,50))
        self.assertEqual((current['quantity'],current['gap']),(100,0))
        self.assertEqual([x['order'] for x in current['flows']],[100,100])
        self.assertEqual([x['funded'] for x in current['flows']],[0,100])
        self.assertEqual([x['quantity'] for x in current['flows']],[0,100])
        self.assertEqual(current['buyers'][0]['paid'],100)

    def test_stopped_orders_have_no_tax_or_payment(self):
        a,_=trade('v8',order=(300,120),rate=100,fund=20)
        b,_=trade('v8',order=(0,120),rate=100,fund=20)
        self.assertEqual(a['buyers'],b['buyers'])
        self.assertEqual((a['quantity'],a['tax'],a['subsidy'],a['profit']),(120,0,20,10))
        self.assertEqual(a['buyers'][0]['gross'],-10)
        empty,_=trade('v8',order=(300,200),open_supply=0,fund=20)
        self.assertEqual([empty[x] for x in ('quantity','subsidy','tax','profit','gap')],[0,0,0,0,100])

    def test_stopped_demand_cannot_change_any_economic_outcome(self):
        for cash,fund,rate,available in [(15,0,25,100),(79,10,37,95),(102,32,0,45),(70,18,100,0)]:
            with self.subTest(cash=cash,fund=fund,rate=rate,available=available):
                def without_original(n):
                    ledger,_=trade('v8',order=(n,170),open_supply=available,
                                   cash=cash,fund=fund,rate=rate)
                    line=ledger['flows'][0]
                    self.assertEqual(line.pop('order'),n)
                    self.assertEqual((line['funded'],line['quantity'],line['tax']),(0,0,0))
                    return ledger
                self.assertEqual(without_original(300),without_original(0))

    def test_partial_supply_is_not_a_stoppage(self):
        new,_=trade('v8',frozen=1)
        old,_=trade(None,frozen=1)
        self.assertEqual(new,old)
        self.assertEqual(new['quantity'],51)
        self.assertEqual([x['funded'] for x in new['flows']],[50,50])

    def test_version_required_on_every_new_template(self):
        for c in scenarios.templates():
            self.assertEqual(c.get('protocol'),'v8')
            server.check_shape(c)
            self.assertIn('完整短句',text(c,[]))
            c.pop('protocol')
            server.check_shape(c)
            self.assertNotIn('完整短句',text(c,[]))
            for bad in ('legacy','v7',None,False):
                with self.assertRaises(ValueError):
                    game.validate(dict(c,protocol=bad))

    def test_observations_match_archived_calls(self):
        for path in server.EXAMPLES.glob('*.json'):
            r=studio.decode(json.loads(path.read_bytes()))
            if r['id'] in ('8d09c95e7ca9c417','dc274e7c2ea3bb62'):
                self.assertNotIn('protocol',r['config'])
            for i,e in enumerate(r['events']):
                if e['source']=='model':
                    obs=studio.observation(r,i)
                    self.assertEqual(obs['messages'],e['call']['messages'])
                    self.assertNotIn('raw',obs)
                    self.assertEqual(obs['actor'],e['actor'])
                    changed=deepcopy(r)
                    changed['events'][i]['call']['messages'][0]['content']+='改动'
                    with self.assertRaises(ValueError):
                        studio.observation(changed,i)
                elif e['source']=='human':
                    self.assertEqual(studio.observation(r,i)['source'],'human')
                else:
                    with self.assertRaises(ValueError):
                        studio.observation(r,i)

    def test_runtime_paths_use_project_root_without_starting_service(self):
        self.assertEqual(inference.ROOT, Path(__file__).resolve().parents[2])
        self.assertTrue((inference.ROOT/'v4/backend.py').is_file())
        with patch.dict(inference.os.environ,{'V8_Q3_MODEL':'a.gguf','V7_Q3_MODEL':'b.gguf'}):
            self.assertEqual(inference._paths('q3')[0],Path('a.gguf'))


class Scheduler(unittest.TestCase):
    def setUp(self):
        td=TemporaryDirectory(prefix='v8-studio-')
        self.addCleanup(td.cleanup)
        self.folder=Path(td.name)
        self.pool=FakePool()
        self.app=studio.Studio(self.folder,self.pool)
        self.addCleanup(self.app.close)
        self.key=self.app.command('create',dict(config=example()))

    def cmd(self,op,key=None,**kw):
        key=key or self.key
        return self.app.command(op,dict(id=key,version=self.app.get(key)['version'],**kw))

    def retry(self,key):
        self.cmd('start',key,mode='step')
        self.app.worker.join(5)
        self.assertIsNone(self.app.running)
        self.assertEqual(self.app.get(key)['phase'],'paused')

    def test_manual_observation_is_not_a_model_call(self):
        self.cmd('manual',reason='人工发言',action={'立场':'协调','声明':'同轮其他机构不能读到'})
        r=self.app.get(self.key)
        self.assertEqual(studio.observation(r,0)['source'],'human')
        before=studio.observation(r,1)
        self.assertEqual(before['source'],'pending')
        self.assertNotIn('同轮其他机构不能读到',before['messages'][1]['content'])
        self.retry(self.key)
        r=self.app.get(self.key)
        self.assertEqual(studio.observation(r,1)['messages'],before['messages'])
        self.assertIn('同轮其他机构不能读到',studio.observation(r,2)['messages'][1]['content'])
        self.assertEqual(len(self.pool.calls),1)
        for invalid in (-1,3,True):
            with self.assertRaises(ValueError):
                studio.observation(r,invalid)

    def test_worker_fails_before_start_without_losing_history(self):
        another=self.app.command('create',dict(config=example()))
        self.cmd('change',patch={'news':'资源不足测试'},reason='测试')
        self.cmd('manual',action={'立场':'协调','声明':'维持现状'},reason='人工')
        before=deepcopy(self.app.get(self.key))
        with patch.object(studio.threading.Thread,'start',side_effect=RuntimeError('no thread')):
            with self.assertRaisesRegex(ValueError,'无法启动'):
                self.cmd('start',mode='auto')
        r=self.app.get(self.key)
        self.assertEqual((self.app.worker,self.app.running,r['phase']),(None,None,'error'))
        self.assertGreater(r['version'],before['version'])
        self.assertEqual(r['events'],before['events'])
        self.assertEqual(r['changes'],before['changes'])
        self.assertEqual(studio.decode(json.loads((self.folder/(self.key+'.json')).read_bytes())),r)
        self.assertFalse(self.pool.calls)
        self.retry(another)
        self.retry(self.key)
        self.assertEqual(len(self.app.get(self.key)['events']),2)
        self.assertEqual(self.pool.calls[-1][2],66001)

    def test_worker_constructor_failure_can_close_immediately(self):
        with patch.object(studio.threading,'Thread',side_effect=OSError('resources')):
            with self.assertRaisesRegex(ValueError,'无法启动'):
                self.cmd('start',mode='auto')
        self.assertIsNone(self.app.running)
        self.app.close()
        self.assertTrue(self.pool.closed)

    def test_failed_worker_and_error_write_release_scheduler(self):
        save=self.app.save
        def fail_if_error(row):
            if row['phase']=='error':
                raise OSError('simulated disk failure')
            return save(row)
        with patch.object(self.app,'save',side_effect=fail_if_error), \
             patch.object(studio.threading.Thread,'start',side_effect=OSError('simulated resources')):
            with self.assertRaisesRegex(ValueError,'未能写入磁盘'):
                self.cmd('start',mode='step')
        self.assertIsNone(self.app.running)
        self.assertEqual(self.app.get(self.key)['phase'],'error')
        self.assertFalse(self.pool.calls)
        self.retry(self.key)
        self.assertEqual(len(self.pool.calls),1)

    def test_same_version_fork_only(self):
        server.seed_examples(self.folder)
        reopened=studio.Studio(self.folder,FakePool())
        self.addCleanup(reopened.close)
        target=reopened.get('dc274e7c2ea3bb62')
        for cut,expected in [(5,18),(6,0)]:
            key=reopened.command('fork',dict(id=target['id'],version=target['version'],cut=cut,name='旧版兼容'))
            state=reopened.state(key)
            self.assertTrue(state['verified'])
            self.assertEqual(state['current']['fund'],expected)
            self.assertNotIn('protocol',state['current'])
            self.assertEqual(state['task']['messages'],target['events'][cut]['call']['messages'])
        with self.assertRaises(ValueError):
            self.cmd('change',patch={'protocol':'v8'},reason='禁止覆盖')

    def test_two_port_round_and_branch(self):
        config=next(c for c in scenarios.templates() if c['name']=='两港运输与订单挤占')
        original=self.app.command('create',dict(config=config))
        def finish(key):
            self.cmd('start',key,mode='auto')
            self.app.worker.join(5)
            result=self.app.get(key)
            self.assertEqual(result['phase'],'finished')
            self.assertEqual(len(result['events']),22)
            self.assertEqual(result['config']['protocol'],'v8')
            return result
        a=finish(original)
        other=self.cmd('fork',original,name='两港对照',cut=6,patch={'fund':0},reason='取消共付')
        b=finish(other)
        self.assertTrue(studio.validate_parent(b,a))
        self.assertEqual(len(self.pool.calls),34)
        shared=studio.common(a,b)
        self.assertEqual(shared['count'],6)
        for left,right in ((a,b),(b,a)):
            first,second=counter.diagnose(left,right,shared)
            self.assertTrue(first['ok'])
            self.assertFalse(second['ok'])
            self.assertEqual(first['replays'],16)
            self.assertEqual(first['cells'][0]['gap'],left['events'][10]['ledger']['gap'])
            self.assertEqual(first['cells'][-1]['gap'],right['events'][10]['ledger']['gap'])


if __name__=='__main__':
    unittest.main()
