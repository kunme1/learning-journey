"""Verify the public evaluation graphs from web/evaluation/dataset.js only.

Run python3 -B tests/evaluation.py from PortLab. No network, models, private logs
or project imports. The dictionary markets permit full buyer replay. For "ref"
and "refwallet" only aggregate matches are available, so retail quantities there are observations.
Joint re-asks, vote summaries, fault counts and service timings have no raw trials
in this file. We check consistency of those summaries, not their provenance.
"""
import json
import math
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import mean, pstdev

DATA = Path(__file__).resolve().parents[1] / 'web' / 'evaluation' / 'dataset.js'
FLOOR = (50, 50, 150, 150, 150, 800, 800, 2000)
SUPPLY = (200, 200, 133, 133, 134, 75, 75, 50)
# Largest remainder allocation of 950 items, ties broken by product number.
DEMAND = (190, 190, 127, 126, 127, 71, 71, 48)
GOODS = range(8)
MODELS = ('q3', 'q05')
FAILED = ('error', 'parse', 'truncated')
KEYWORDS = [
    set(words.split()) for words in (
        'saving savings affordable cheap budget thrift bargain price low prices save value discount deal deals best less cheapest economy pay',
        'eco green sustainable clean ethical ethics planet nature fair organic responsible earth natural environment',
        'now new hot hype latest sale buy grab limited exclusive hurry today fast trendy trend fresh exciting special amazing',
        'quality premium fine superior top trusted trust durable reliable great luxury finest perfect better excellent high good guaranteed',
    )
]


def check(ok, path):
    if not ok:
        raise ValueError(path)


def same(actual, expected, path):
    if isinstance(expected, dict):
        check(type(actual) is dict, path)
        for k, value in expected.items():
            check(k in actual, f'{path}.{k} missing')
            same(actual[k], value, f'{path}.{k}')
    elif isinstance(expected, (list, tuple)):
        check(type(actual) is list and len(actual) == len(expected), path)
        for i, value in enumerate(expected):
            same(actual[i], value, f'{path}[{i}]')
    elif type(expected) in (int, float):
        check(type(actual) in (int, float) and math.isclose(actual, expected, abs_tol=1e-8, rel_tol=1e-11),
              f'{path}: expected {expected}, got {actual!r}')
    else:
        check(actual == expected, f'{path}: expected {expected!r}')


def count(x):
    return type(x) is int and x >= 0


def total(rows, field):
    return sum(row[field] for row in rows)


def ratio(num, denom):
    return num / denom if denom else None


def rng(*args):
    return random.Random('|'.join(str(x) for x in args))


def classify(bids, cash, observed):
    if cash < 0:
        return 'insolvent'
    if not bids and observed in FAILED:
        return observed  # raw generation is not public
    if sum(q * p for _, q, p in bids) > cash:
        return 'budget'
    if len(set(j for j, _, _ in bids)) != len(bids):
        return 'duplicate'
    if any(q and p < FLOOR[j-1] for j, q, p in bids):
        return 'reserve'
    return 'ok' if any(q for _, q, _ in bids) else 'empty'


def auction(rows, cash, seed, t, label):
    """Reconstruct winning quantities before using any published fills."""
    book = [[] for _ in GOODS]
    fills = [[0] * 8 for _ in rows]
    prices = [[0] * 8 for _ in rows]
    for i, s in enumerate(rows):
        path = f'{label}.R{i+1:02}'
        for field in ('prices', 'wonBy', 'soldBy'):
            check(len(s[field]) == 8 and all(map(count, s[field])), path + '.' + field)
        bids = s['bids']
        check(len(bids) <= 8 and all(1 <= j <= 8 and all(count(v) and v < 100000 for v in (j, q, p))
                                      for j, q, p in bids), path + '.bids')
        status = classify(bids, cash[i], s['status'])
        same(s, dict(t=t, status=status, cost=sum(q * p for _, q, p in bids),
                     request=sum(q for _, q, _ in bids)), path)
        if status == 'ok':
            for index, q, p in bids:
                j = index - 1
                tie = rng(seed, t, 'auction', j, i).random()
                book[j].append((-p, tie, i, q))
                prices[i][j] = p
    for j, bids in enumerate(book):
        left = SUPPLY[j]
        for _, _, i, q in sorted(bids):
            fills[i][j] = min(left, q)
            left -= fills[i][j]
    for i, s in enumerate(rows):
        cost = sum(n * p for n, p in zip(fills[i], prices[i]))
        check(cost <= max(0, cash[i]), f'{label}.R{i+1:02} overspend')
        same(s, dict(wonBy=fills[i], won=sum(fills[i]), spend=cost), f'{label}.R{i+1:02}')
    return fills, prices


def similarity(slogan):
    words = re.findall('[a-z]+', slogan.lower())
    vector = [sum(word in group for word in words) for group in KEYWORDS]
    size = math.sqrt(sum(n * n for n in vector)) or 1
    return [n / size for n in vector]


def buyers(rows, opening, seed, t, path):
    """Replay dictionary attention, visit order, stockouts and partial purchases."""
    buyers_rng = rng(seed, t, 'demand')
    basket = [j for j in GOODS for _ in range(DEMAND[j])]
    buyers_rng.shuffle(basket)
    stocks = [row[:] for row in opening]
    result = [dict(attempt=0, miss=0, directed=0, matchCount=0, matchTotal=0.0) for _ in rows]
    scores = [similarity(s['slogan']) for s in rows]
    deals = []
    for b in range(200):
        size = 5 if b < 150 else 4
        goods = Counter(basket[:size])
        del basket[:size]
        preference = buyers_rng.randrange(4)
        sample = buyers_rng.randint(1, len(rows))
        gate = rng(seed, t, 'gate', b)
        rank = [(-math.log(max(1e-30, gate.random())) / math.exp(sc[preference]), i)
                for i, sc in enumerate(scores)]
        stores = [i for _, i in sorted(rank)[:sample]]
        contacts = set()
        for j, qty in sorted(goods.items()):
            offers = sorted((rows[i]['prices'][j], gate.random(), i)
                            for i in stores if rows[i]['prices'][j] > 0)
            for price, _, i in offers:
                if not qty:
                    break
                contacts.add(i)
                n = min(qty, stocks[i][j])
                result[i]['attempt'] += 1
                result[i]['directed'] += qty
                result[i]['miss'] += int(n == 0)
                stocks[i][j] -= n
                qty -= n
                if n:
                    deals.append(dict(t=t, units=n, amount=n*price, price=price,
                                      floor=FLOOR[j], priceMultiple=price / FLOOR[j]))
        for i in contacts:
            result[i]['matchCount'] += 1
            result[i]['matchTotal'] += scores[i][preference]
    for i, r in enumerate(result):
        r['soldBy'] = [a-b for a, b in zip(opening[i], stocks[i])]
        same(rows[i], r, f'{path}.R{i+1:02}.retail')
    return deals


def ledger(row, stock, book, fee_rate, limit=None):
    """Payment ceilings remove a suffix of price-sorted offers for a given item.

    Each alternate ledger starts from that same period's post-auction stock.
    No counterfactual state is carried to the next period.
    """
    revenue = units = 0
    expense = 0.0
    remaining = stock[:]
    balance = book[:]
    for j, (price, qty) in enumerate(zip(row['prices'], row['soldBy'])):
        check(0 <= qty <= stock[j] and (not qty or price > 0), 'sales without listings or inventory')
        if not qty or (limit is not None and price > limit * FLOOR[j]):
            continue
        removed = book[j] * qty / stock[j]
        expense += removed
        revenue += qty * price
        units += qty
        balance[j] -= removed
        remaining[j] -= qty
    fee = round(sum(n*p for n, p in zip(remaining, FLOOR)) * fee_rate, 2)
    return remaining, balance, dict(sold=units, revenue=revenue, cogs=expense, fee=fee,
                                    profit=revenue-expense-fee)


def metrics(rows):
    profits = [s['profit'] for s in rows]
    orders = [s['request'] for s in rows]
    sold = [s['sold'] for s in rows]
    reserve = sum(v * FLOOR[j] for s in rows for j, v in enumerate(s['wonBy']))
    efficiency = None
    if sum(orders) and total(rows, 'spend'):
        efficiency = total(rows, 'won') * reserve / (sum(orders) * total(rows, 'spend'))
    stability = None
    if sum(sold) and sum(orders):
        stability = 1 / (1 + abs(pstdev(orders) / mean(orders) - pstdev(sold) / mean(sold)))
    return dict(pi=sum(profits), npm=ratio(sum(profits), total(rows, 'revenue')),
                rar=ratio(mean(profits), pstdev(profits)),
                iei=ratio(sum(sold), sum(sold) + total(rows, 'inventory') / len(rows)),
                stockout=ratio(total(rows, 'miss'), total(rows, 'attempt')),
                bidEff=efficiency, osi=stability, fill=ratio(sum(sold), total(rows, 'directed')),
                mms=ratio(total(rows, 'matchTotal'), total(rows, 'matchCount')))


def summary(rows):
    active = sum(s['status'] == 'ok' for s in rows)
    empty = sum(s['status'] == 'empty' for s in rows)
    return dict(active=active, empty=empty, invalid=len(rows)-active-empty,
                sold=total(rows, 'sold'), won=total(rows, 'won'), profit=total(rows, 'profit'))


def groups(run):
    for name in MODELS:
        agents = [a for a in run['agents'] if a['model'] == name]
        group = run['models'][name]
        path = run['id'] + '.' + name
        check(len(agents) == 10, path + '.n')
        observed = []
        for a in agents:
            rows = a['steps']
            metric = metrics(rows)
            observed.append(metric)
            values = summary(rows)
            same(a, dict(valid=values['active'], sold=values['sold'], won=values['won'],
                         funds=rows[-1]['cash'], metrics=metric), path+'.'+a['id'])
        values = summary([s for a in agents for s in a['steps']])
        means, support = {}, {}
        for k in observed[0]:
            scores = [m[k] for m in observed if m[k] is not None]
            support[k] = len(scores)
            means[k] = mean(scores) if scores else None
        same(group, dict(metrics=means, support=support, n=len(agents), calls=18*len(agents),
                         valid=values['active'], invalid=values['invalid'],
                         sold=values['sold'], won=values['won']), path)
        check(count(group['errors']) and group['errors'] <= group['calls'] and
              count(group['tokens']) and group['ms'] >= 0 and group['p95'] >= 0, path+'.timings')


def verify_caps(run, alternatives, deals):
    current = run['sensitivity']
    cap_metrics = ('sold', 'revenue', 'cogs', 'fee', 'profit')
    calculated = []
    for limit, logs in alternatives.items():
        periods = [dict(t=i+1, **{k: total(records, k) for k in cap_metrics})
                   for i, records in enumerate(logs)]
        sums = {k: total(periods, k) for k in cap_metrics}
        removed = run['revenue'] - sums['revenue']
        calculated.append(dict(multiple=limit, periods=periods, **sums, removedRevenue=removed,
                               removedRevenueShare=ratio(removed, run['revenue']),
                               deltaProfit=sums['profit'] - run['profit']))
    largest = max(deals, key=lambda d: d['amount'], default=None)
    if largest:
        largest = dict(largest, share=largest['amount'] / run['revenue'])
    same(current, dict(largestSale=largest, transactions=len(deals), unrestrictedVerified=True,
                       scenarios=calculated), run['id']+'.sensitivity')


def below_cost(run):
    """Cross-check per-item moving costs. Exclude fees from gross margins."""
    sold = Counter()
    profits = Counter()
    shops, visits = set(), set()
    fees = 0
    lines = 0
    for agent in run['agents']:
        avg = [Fraction(0)]*8
        inventory = [0]*8
        for s in agent['steps']:
            cost, revenue = Fraction(0), 0
            for j in GOODS:
                n, q, price = s['wonBy'][j], s['soldBy'][j], s['prices'][j]
                if n:
                    quotes = [p for k, _, p in s['bids'] if k == j+1]
                    check(len(quotes)==1 and s['status']=='ok', 'no unique winning quote')
                    book = inventory[j]*avg[j] + n*quotes[0]
                    inventory[j] += n
                    avg[j] = book/inventory[j]
                if not q:
                    continue
                margin = q*(price-avg[j])
                kind = 'loss' if margin<0 else 'gain' if margin>0 else 'even'
                if margin<0:
                    shops.add(agent['id'])
                    visits.add((agent['id'],s['t']))
                    lines += 1
                    check(price < math.ceil(avg[j]), 'integer break-even price')
                profits[kind] += margin
                sold[kind] += q
                cost += q*avg[j]
                revenue += q*price
                inventory[j] -= q
            same(s, dict(cogs=float(cost), revenue=revenue, inventory=sum(inventory)),
                 f"{run['id']}.{agent['id']}.item cost")
            fees += s['fee']
    same(run, dict(sales=sum(sold.values()), profit=float(sum(profits.values()))-fees),
         run['id']+'.gross margins')
    print(f"  Below / at / above cost: {sold['loss']} / {sold['even']} / {sold['gain']} units. "
          f"Below cost in {len(shops)} stores, {len(visits)} store-periods and {lines} item rows. "
          f"Gross loss {float(-profits['loss']):.2f}, positive margin {float(profits['gain']):.2f}, "
          f"holding fees {fees:.2f}.")


def market(run):
    key = run['id']
    ref = key in ('ref','refwallet')
    if ref:
        check('sensitivity' not in run, key+'.dictionary sensitivity in a vector environment')
        check(run['seed'] == 1701, key+'.unexpected vector seed')
    agents = run['agents']
    check(len(agents) == 20 and len(run['periods']) == 6, key+'.dimensions')
    roles = list(range(20))
    rng(run['seed'], 'roles').shuffle(roles)
    swap = key in {'rotate', 'paired', 'wallet'}
    for i, a in enumerate(agents):
        expected = 'q3' if (roles[i] < 10) != swap else 'q05'
        same(a, dict(id=f'R{i+1:02}', model=expected), key+'.seat')
        check(len(a['steps']) == 6, key+'.steps')
    cash = [22500] * len(agents)
    stock = [[0]*8 for _ in agents]
    book = [[0]*8 for _ in agents]
    deals, all_rows = [], []
    alternatives = {k: [[] for _ in range(6)] for k in (2, 5, 10, None)}
    for t, period in enumerate(run['periods'], 1):
        path = f'{key}.t{t}'
        rows = [a['steps'][t-1] for a in agents]
        all_rows.extend(rows)
        fills, prices = auction(rows, cash, run['seed'], t, path)
        for i, s in enumerate(rows):
            for j in GOODS:
                stock[i][j] += fills[i][j]
                book[i][j] += fills[i][j] * prices[i][j]
            check(0 <= s['miss'] <= s['attempt'] <= s['directed'] and
                  s['sold'] <= s['directed'] and 0 <= s['matchCount'] <= min(200, s['attempt']) and
                  abs(s['matchTotal']) <= s['matchCount'] + 1e-8, path+'.attempts')
        for j in GOODS:
            check(sum(s['soldBy'][j] for s in rows) <= DEMAND[j], path+'.demand')
        if not ref:
            deals.extend(buyers(rows, stock, run['seed'], t, path))
        for i, s in enumerate(rows):
            if not ref:
                for limit, saved in alternatives.items():
                    saved[t-1].append(ledger(s, stock[i], book[i], 0.01, limit)[2])
            stock[i], book[i], values = ledger(s, stock[i], book[i], 0 if ref else 0.01)
            cash[i] = round(cash[i] - s['spend'] + values['revenue'] - values['fee'], 2)
            same(s, dict(cash=cash[i], inventory=sum(stock[i]), **values), f'{path}.R{i+1:02}')
        same(period, dict(t=t, demand=sum(DEMAND), **summary(rows)), path)
    sums = summary(all_rows)
    sums.pop('won')
    same(run, dict(sales=sums.pop('sold'), revenue=total(all_rows, 'revenue'),
                   calls=len(all_rows)*3, **sums), key)
    groups(run)
    if key == 'ref':
        check(not run['sales'] and all(s['status']=='budget' for s in all_rows),
              'vector baseline no longer supports the published all-budget-rejections statement')
    if not ref:
        verify_caps(run, alternatives, deals)
    print(f"{key}: 120 final bids, {sums['active']} valid nonempty, {run['sales']}/5700 sold, "
          f"profit {run['profit']:.2f}. " +
          ('Vector similarities and buyer decisions taken as recorded.' if ref
           else f'{len(deals)} sales replayed, 4 price ceilings checked.'))


def paired(data):
    runs = {r['id']: r for r in data['runs']}
    check(len(runs) == len(data['runs']) and 'base' in runs, 'unique run IDs and baseline')
    for before, after in [('form', 'aid'), ('rotate', 'paired'), ('rotate', 'wallet'), ('ref', 'refwallet')]:
        if after in runs:
            check(before in runs, after+'.missing comparator')
            a, b = runs[before], runs[after]
            check(a['seed'] == b['seed'] and
                  [s['model'] for s in a['agents']] == [s['model'] for s in b['agents']],
                  after+'.seed or role mismatch')
            print(f"{before} vs {after}: units {b['sales']-a['sales']:+}, "
                  f"profit {b['profit']-a['profit']:+.2f}")
    fields = {'n','before','after','gained','lost','copied'}
    seen = set()
    for pair in data['joint']:
        key = pair['key']
        check(set(pair) == {'key', 'stats', 'models'} and set(pair['models']) == set(MODELS),
              'unpublished re-ask field')
        check(key in {'form','rotate'} and key in runs and key not in seen, 'unmatched re-asks')
        seen.add(key)
        splits = pair['models']
        for group, v in [*splits.items(), ('both', pair['stats'])]:
            check(set(v) == fields and all(map(count, v.values())), key+'.re-ask fields')
            check(v['before']+v['gained']-v['lost'] == v['after'] and
                  v['lost'] <= v['before'] and v['before']+v['gained'] <= v['n'] and
                  v['copied'] <= v['after'], key+'.transitions')
            eligible = [s for a in runs[key]['agents'] if group in ('both', a['model'])
                        for s in a['steps'] if s['draftStatus'] == 'budget']
            # Draft lines are private. Only upper bounds on eligibility can be checked.
            valid = sum(s['status'] == 'ok' for s in eligible)
            check(v['before'] <= valid and v['n']-v['before'] <= len(eligible)-valid,
                  key+'.draft eligibility')
        same(pair['stats'], {k: total(splits.values(), k) for k in fields}, key+'.re-ask totals')
        v = pair['stats']
        print(f"{key} paired re-asks: {v['before']} -> {v['after']} / {v['n']}, "
              f"{v['copied']} copied. No settlement inferred.")


def checks(data):
    sessions, rules, s = data['sessions'], data['rules'], data['summary']
    check(len(sessions) == len({r['id'] for r in sessions}) == 4, 'archive coverage')
    fields = 'rounds events calls reused alerts losses zeroOrders orders'.split()
    counts = 'positive negative detected falseAlarms coarseDetected coarseFalseAlarms'.split()
    for a in sessions:
        check(all(count(a[k]) for k in fields) and a['calls'] + a['rounds'] == a['events']
              and a['reused'] <= a['calls'] and a['losses'] + a['zeroOrders'] <= a['orders'],
              'archive counts')
    totals = {k: total(sessions,k) for k in fields}
    n, orders = totals['rounds'], totals['orders']
    # Only a buyer with a previous round can receive a private prior receipt.
    memory = sum(a['orders'] - a['orders']//a['rounds'] for a in sessions)
    opportunities = dict(role=n, order=orders, relay=2*n, memory=memory, stop=n, cash=n, split=n)
    check(len(rules) == len(opportunities) and {r['id'] for r in rules} == set(opportunities),
          'rule coverage')
    for r in rules:
        m = opportunities[r['id']]
        check(all(count(r[k]) and r[k] <= m for k in counts), 'rule rates')
        same(r, dict(positive=m, negative=m), r['id']+'.samples')
    same(s, dict(**totals, uniqueCalls=totals['calls']-totals['reused'],
                 **{k:total(rules,k) for k in counts}), 'diagnostics')
    blind = data['blindspots']
    # The payment swaps require two suitable buyers. The public archive
    # summaries do not expose which rounds qualify, only the number tested.
    swaps = next(r['n'] for r in blind['tests'] if r['id'] == 'payments')
    check(count(swaps) and 0 < swaps <= n, 'payment test coverage')
    cases = {'quote':n, 'reply':orders, 'payments':swaps}
    check(len(blind['tests']) == 3 and {r['id'] for r in blind['tests']} == set(cases),
          'blind-spot coverage')
    for r in blind['tests']:
        check(r['n'] == cases[r['id']] and 0 <= r['local'] <= r['n'] and
              0 <= r['replay'] <= r['n'], 'blind-spot counts')
    same(blind['summary'], {k:total(blind['tests'],k) for k in ('n','local','replay')},
         'blind-spot totals')
    print(f"Protocol: {s['detected']}/{s['positive']} target detections, "
          f"{s['falseAlarms']}/{s['negative']} false alarms. "
          f"{blind['summary']['n']} blind-spot trials separate.")


def performance(data):
    expected = {('state', n, c) for n in (4,64) for c in (1,4,8)}
    expected.update({('game',4,1), ('fork',4,1)})
    samples = Counter()
    for row in data['rows']:
        key = row['kind'], row['sessions'], row['clients']
        check(key in expected, 'duplicate or unexpected test')
        expected.remove(key)
        for mode in ('base','patch'):
            r = row[mode]
            check(r['n'] == data['rounds'] * (160 if key[0] == 'state' else 25) and
                  count(r['ok']) and 0 <= r['ok'] <= r['n'], 'operation counts')
            check(0 < r['p50'] <= r['p95'] <= r['p99'] and r['seconds'] > 0, 'latencies')
            # Rates are rounded to three places after timing, seconds to six.
            lo = r['ok'] / (r['seconds'] + 5e-7) - .000501
            hi = r['ok'] / (r['seconds'] - 5e-7) + .000501
            check(lo <= r['rate'] <= hi, f'wrong throughput {key} {mode}')
            samples[key[0]] += r['ok']
    check(not expected, 'missing load-test group')
    print('Successful operations:', dict(samples))


def mechanical(data):
    """Reconstruct all fixed-rule markets using only public seeds and protocol.

    With identical ads each buyer applies one common positive weight to all
    shops. Sorting the uniforms descending therefore recovers attention ranks
    even for the embedding scenario, without reconstructing any vectors.
    """
    if 'control' not in data:
        return
    control = data['control']
    target = [s // 20 for s in SUPPLY]
    prices = [11 * p // 10 for p in FLOOR]
    same(control, dict(target=target, prices=prices), 'fixed policy')
    expected = {'form': (1701, ['base','form','aid']),
                'rotate': (2971, ['rotate','paired','wallet']),
                'ref': (1701, ['ref'])}
    check(len(control['runs']) == len(expected), 'control coverage')
    by_id = {r['id']: r for r in data['runs']}

    def cost(qty, rates=FLOOR):
        return sum(qty[j]*rates[j] for j in GOODS)

    for ref in control['runs']:
        if ref['id']=='ref' and ('refwallet' in by_id or 'refwallet' in ref['matches']):
            # Transitional datasets may already describe both environments
            # while publication of the second vector run is still pending.
            expected['ref'] = (1701, ['ref','refwallet'])
        label = 'control.' + ref['id']
        seed, matches = expected.pop(ref['id'])
        same(ref, dict(seed=seed, matches=matches), label)
        for match in matches:
            if match in by_id:
                same(by_id[match], dict(seed=seed), label+'.matched seed')
        vector = ref['id'] == 'ref'
        cash = [22500*100]*20  # integer cents
        stores = [[0]*8 for _ in cash]
        observations = []
        for t in range(1,7):
            orders = [[target[j]-row[j] for j in GOODS] for row in stores]
            won = [total(orders,j) for j in GOODS]
            check(all(0 <= q <= SUPPLY[j] for j,q in enumerate(won)), label+'.supply')
            # Every shop can buy its full shortfall. Thus no bids are cut,
            # regardless of the order of products or auction tie-breaking.
            cash = [c-100*cost(q) for c,q in zip(cash,orders)]
            slack = min(cash)
            check(slack >= 0, label+'.budget')
            stores = [target[:] for _ in cash]
            draws = rng(seed,t,'demand')
            bag = [j for j in GOODS for _ in range(DEMAND[j])]
            draws.shuffle(bag)
            for customer in range(200):
                k = 5 if customer<150 else 4
                items = Counter(bag[:k])
                del bag[:k]
                draws.randrange(4)  # consume the dictionary persona draw
                size = draws.randint(1,20)
                gate = rng(seed,t,'gate',customer)
                candidates = sorted(range(20), key=lambda _: -gate.random())[:12 if vector else size]
                for j,need in sorted(items.items()):
                    # All eight products start on the shelf at the same
                    # price across shops. Ties use product-specific draws.
                    queue = sorted(candidates, key=lambda _: gate.random())
                    for i in queue:
                        buy = min(need, stores[i][j])
                        stores[i][j] -= buy
                        cash[i] += 100*prices[j]*buy
                        need -= buy
                        if not need:
                            break
            inventory = [total(stores,j) for j in GOODS]
            sales = [20*target[j]-inventory[j] for j in GOODS]
            check(all(sales[j] <= DEMAND[j] for j in GOODS), label+'.sales')
            fees = [0 if vector else cost(q) for q in stores]
            cash = [c-f for c,f in zip(cash,fees)]
            revenue, cogs, fee = cost(sales,prices), cost(sales), sum(fees)/100
            observations.append(dict(t=t, demand=sum(DEMAND), sold=sum(sales), won=sum(won),
                                     active=sum(any(row) for row in orders), affordable=len(cash),
                                     minimumSlack=slack/100, inventory=sum(inventory), cash=sum(cash)/100,
                                     spend=cost(won), revenue=revenue, cogs=cogs, fee=fee,
                                     profit=revenue-cogs-fee, demandBy=DEMAND, soldBy=sales,
                                     wonBy=won, inventoryBy=inventory))
        totals = {k: total(observations,k) for k in
                  ('demand','won','active','affordable','spend','revenue','cogs','fee','profit')}
        same(ref, dict(periods=observations, sales=total(observations,'sold'),
                       minimumSlack=min(p['minimumSlack'] for p in observations),
                       inventory=observations[-1]['inventory'], cash=sum(cash)/100, **totals), label)
        bound = sum(min(DEMAND[j],20*target[j]) for j in GOODS)
        print(f"{label}: {ref['sales']} sold, item-wise bound {bound} per period, "
              f"profit {totals['profit']:.2f}. No model calls.")


def verify(data):
    for r in data['market']['runs']:
        market(r)
        below_cost(r)
    paired(data['market'])
    mechanical(data['market'])
    check(set(data['models']) == set(MODELS), 'policy models')
    for name, g in data['models'].items():
        check(g['cases'] == 18 and g['n'] == 36 * g['cases'], name+'.vote coverage')
        for field in ('orderChanges','seedChanges'):
            check(count(g[field]) and g[field] <= g['cases'] * 90, name+'.vote pairs')
        for mode in ('fixed','balanced'):
            v = g[mode]
            check(0 <= v['review'] <= 1 and 0 <= v['D'] <= .75 and v['low'] <= v['high'],
                  name+'.vote summary')
    checks(data['failures'])
    performance(data['load'])


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA
    raw = path.read_text(encoding='utf-8')
    prefix = 'const EVALUATION='
    check(raw.startswith(prefix), 'unexpected JavaScript wrapper')
    verify(json.loads(raw[len(prefix):]))
    print('Published evaluation checks passed.')

