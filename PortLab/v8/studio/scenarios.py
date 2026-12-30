"""Editable, explicitly hypothetical market scenarios. No result-period data."""
from copy import deepcopy

def actor(code,name,goal,**kw):
    a=dict(id=code,kind=code[0],name=name,goal=goal,model='q3',temperature=0.6,top_p=0.9,
           cash=110,demand=100,cost=78,capacity=110,value=135)
    a.update(kw)
    return a

def scenario(name,product,background,agents,rate=0,fund=20,rounds=2,seed=3251):
    return dict(protocol='v8',name=name,product=product,background=background,news='',agents=agents,
                rate=rate,fund=fund,rounds=rounds,seed=seed)

def templates():
    port=scenario('港口限运与原料保供','饲用原料',
        '东港出现装卸延迟，两条来源的运力与生产成本各不相同。公共采购与中小企业争夺同一批原料。本情境为模拟假设。',
        [actor('G0','保供办公室','降低各企业合计短缺，效果相近时节约公共资金。'),
         actor('G1','东港贸易署','尽量维持东港出口，同时避免断供。'),
         actor('S0','东港供货商','关注可持续的销售毛利，争取连续订单。',capacity=92,cost=73),
         actor('S1','西湾供货商','通过有竞争力的报价扩大市场份额，避免亏损。',capacity=125,cost=94),
         actor('M0','财经观察','核查财政负担，关注未获得支持的买方。'),
         actor('M1','民生快报','关注小厂停工风险，优先保障最紧迫的需求。'),
         actor('B0','储备采购中心','优先完成保供任务，同时在可行范围内控制采购成本。',cash=148,demand=120,value=130),
         actor('B1','小型加工厂','尽量满足生产需求，重视毛利与现金安全。',cash=76,demand=90,value=138)],rate=15,fund=18)
    soy=scenario('跨境大豆采购与税负','大豆',
        '三类来源的上期金额份额约为 51%、34%、15%。以历史贸易结构为背景，所有角色、成本、供量与共付条件均为模拟设定。',
        [actor('G0','进口方保供机构','优先降低总缺口，再控制公共支出。'),
         actor('G1','甲方贸易机构','争取维持甲方订单。'),actor('G2','乙方贸易机构','鼓励乙方扩展替代供货。'),
         actor('S0','甲方供货商','权衡销量与毛利。',cost=82,capacity=160),
         actor('S1','乙方供货商','扩大市场占有，避免亏损。',cost=94,capacity=122),
         actor('S2','其他供货商','利用有限供给，提高单笔利润。',cost=97,capacity=68),
         actor('M0','财经媒体','注重资金压力和财政支出。'),actor('M1','产业媒体','关注原料断供与开工率。'),
         actor('B0','储备商','优先保证库存目标。',cash=135,value=124),
         actor('B1','商业压榨厂','控制采购成本，关注净收益。',cash=110,value=110),
         actor('B2','小型加工厂','尽可能实现开工目标，不要超过预算。',cash=90,value=126)],rate=25,fund=15,seed=2063)
    short=scenario('两厂争购与供给收缩','再生铝',
        '单一回收站供应有限，两家制造厂申请公共采购支持。每轮现金和产能额度重新计算。',
        [actor('G0','产业协调处','协调两厂原料供应，节约资金。'),
         actor('S0','回收站','在不亏损的范围内最大化销量。',capacity=155,cost=86),
         actor('M0','工业日报','关注原料短缺和公平分配。'),
         actor('B0','设备厂','尽量完成生产计划。',demand=110,cash=128),
         actor('B1','配件厂','控制成本，稳定生产。',demand=80,cash=75)],rounds=1,fund=16,seed=4067)
    for a in short['agents']:a['model']='q05'
    base=scenario('自定义场景','通用原料','',
        [actor('G0','采购协调机构',''),actor('S0','供货商甲',''),actor('M0','行业媒体',''),actor('B0','采购商甲','')],rounds=1)
    competition=scenario('两港运输与订单挤占','再生铜',
        '设备厂与加工厂竞争同一批铜。北港到货需附加税，西港本轮运力紧张。企业只能看到公开报价和自己的现金。企业自负盈亏，额外库存无残值。市场参数为合成假设。',
        [actor('G0','区域采购委员会','尽量降低各厂缺口之和。相同缺口时节约财政资金'),
         actor('G1','北港管理局','争取北港运量，关注本地承运能力'),
         actor('S0','北港铜业','本轮利润等于单位价差乘交付量。考虑客户转购的风险',cost=86,capacity=160),
         actor('S1','西港回收社','争取利润并尽可能用尽稀缺的运输能力',cost=95,capacity=78),
         actor('M0','企业财讯','比较各厂的采购压力，评估财政成本的必要性'),
         actor('M1','就业观察','考虑原料断供对生产的影响，比较各家用料需求'),
         actor('B0','设备厂','以本轮补后毛利为首要目标，同等收益时优先拿到更多原料',cash=167,demand=100,value=205),
         actor('B1','精炼厂','优先让本轮自付后毛利最大化，允许停产以避免亏损',cash=88,demand=90,value=180),
         actor('B2','线材厂','优先保障基本开工用量，同时控制亏损',cash=126,demand=80,value=215)],
         rate=18,fund=24,rounds=2,seed=8107)
    return [port,soy,short,base,competition]
