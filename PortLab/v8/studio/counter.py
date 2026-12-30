"""分支账本对照。只对有同一轮裁决前缀的两场重算。顺序平均始终以整组订单为一组。"""
from math import comb, fsum, isclose
if __package__:
    from . import game,studio
else:
    import game,studio

def partition(factors, values):
    """values[fund][buyer_mask] 是单个待分摊指标。按从 A 到 B 增量计算。"""
    n=len(factors)
    if not n or len(values)!=2 or any(len(x)!=1<<n for x in values):
        raise ValueError("需提供两套资金条件下全部订单组合")
    a,b=values
    p,q,r,s=a[0],b[0],a[-1],b[-1]
    # A→B 先改资金与先改订单，再分别均分两个大组的相互作用。
    early=[q-p,s-q]
    late=[s-r,r-p]
    avg=[(i+j)/2 for i,j in zip(early,late)]
    detail=[]
    for i,actor in enumerate(factors):
        bit=1<<i
        partial=[]
        for vals in (a,b):
            partial.append(fsum((vals[m|bit]-vals[m])/(n*comb(n-1,m.bit_count()))
                                for m in range(1<<n) if not m&bit))
        detail.append(dict(actor=actor,underA=partial[0],underB=partial[1],avg=fsum(partial)/2))
    if not isclose(fsum(d['avg'] for d in detail),avg[1],abs_tol=1e-8) or not isclose(fsum(avg),s-p,abs_tol=1e-8):
        raise ValueError("分解项未能还原总变化")
    return dict(early=early,late=late,average=avg,total=s-p,interaction=s-r-q+p,byBuyer=detail)

def _round(a,b,shared,j):
    common=shared['count']
    def missing(t):
        return dict(ok=False,round=j,reason=t)
    def position(stage):
        return next(k for k,e in enumerate(a['events']) if e['round']==j and e['stage']==stage)
    ix=position('settle')
    start=position('policy')
    if common<start:
        return missing('裁决前已出现不同记录。早前报价、消息或上一轮结算可能共同影响选择，只展示实际结果。')
    if any(c['at']<start and c['at']<=ix for r in (a,b) for c in r['changes'][shared['changes']:]):
        return missing('两边在共同裁决点之前已有不同干预，请从媒体提交完毕的位置分出新场次。')
    if any(set(c['patch'])-{'fund'} for r in (a,b) for c in r['changes'][shared['changes']:] if c['at']<=ix):
        return missing('该轮同时改变了资金以外的条件。为避免混淆，研究对照仅接受共付预算或行动变化。')
    aa,bb=[studio.current(r,ix) for r in (a,b)]
    if {**aa,'fund':bb['fund']}!=bb:
        return missing('两边市场参数不匹配。')
    refs=[a['events'][:ix],b['events'][:ix]]
    slots=[k for k in range(start+1,ix) if refs[0][k]['stage']=='order']
    actors=[refs[0][k]['actor'] for k in slots]
    vals=[]
    for w,c in enumerate((aa,bb)):
        row=[]
        for m in range(1<<len(slots)):
            events=refs[w].copy()
            for bit,k in enumerate(slots):
                events[k]=refs[(m>>bit)&1][k]
            row.append(game.settle(c,events))
        vals.append(row)
    if any(vals[i][-i]!=r['events'][ix]['ledger'] for i,r in enumerate((a,b))):
        return missing('端点重新结算与原账本不符。请先复核档案。')
    def read(x):
        return {k:x[k] for k in ('gap','profit','quantity','subsidy','aid')}
    d={}
    for key,sign in [('gap',-1),('profit',1),('subsidy',1),('quantity',1)]:
        d[key]=partition(actors,[[sign*t[key] for t in row] for row in vals])
    return dict(ok=True,round=j,actors=actors,budgets=[aa['fund'],bb['fund']],
                cells=[read(row[k]) for row in vals for k in (0,-1)],
                metrics=d,replays=len(vals)*len(vals[0]),
                manual=any(e['source']=='human' for x in refs for e in x[start:]),
                changed=[who for who,k in zip(actors,slots) if refs[0][k]['action']!=refs[1][k]['action']])

def diagnose(a,b,shared):
    n=min(sum(e['stage']=='settle' for e in r['events']) for r in (a,b))
    return [_round(a,b,shared,j) for j in range(1,n+1)]
