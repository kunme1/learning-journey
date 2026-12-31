"""Recompute the published vote and trade tables. Python standard library only.

Run python3 -B tests/evidence.py from PortLab. The only input is the shipped
dataset.js. The 36 vote grids and the recorded three-branch settlements are
treated as inputs. This checks internal calculations, not authenticity of
model responses, source records, or identification of a historical effect.
"""
import json
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from math import floor
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parents[1] / "web" / "evidence" / "dataset.js"
CHOICES = ("none", "B1", "B2")
RESULTS = CHOICES + ("R",)
STRATEGIES = ("fixed", "balanced", "rule", "noAid", "B1", "B2")
STATS = ("D", "review", "low", "high", "gainLow", "gainHigh", "costLow", "costHigh")
ORIGINS = range(3)
EPS = F(1, 10**8)  # published historical values retain ten decimal places


def require(ok, message):
    if not ok:
        raise ValueError(message)


def compare(given, expected, path):
    """Test every recomputed field. Reject booleans in place of counts."""
    if isinstance(expected, dict):
        for k, value in expected.items():
            compare(given[k], value, f"{path}.{k}")
    elif isinstance(expected, list):
        require(type(given) is list and len(given) == len(expected), path)
        for i, value in enumerate(expected):
            compare(given[i], value, f"{path}[{i}]")
    elif isinstance(expected, F):
        require(type(given) in (int, F) and abs(given - expected) <= EPS,
                f"{path} should be {float(expected):.12g}")
    else:
        require(type(given) is type(expected) and given == expected, f"{path} should be {expected}")


def winner(ballot):
    scores = [ballot.count(choice) for choice in CHOICES]
    best = max(scores)
    return CHOICES[scores.index(best)] if scores.count(best) == 1 else "R"


def stats(results, branches):
    count = [results.count(choice) for choice in RESULTS]
    n = len(results)
    require(n > 0 and n == sum(count), "unknown vote")
    gap = [F(branches[k]["gap"]) for k in CHOICES]
    cost = [F(branches[k]["cost"]) for k in CHOICES]
    require(min(gap) >= 0 and min(cost) >= 0 and cost[0] == 0, "invalid policy outcome")
    # One draw for each pair of matching assignments. Count ordered pairs
    # with unequal outcomes, including a review vs a decision.
    d = F(sum(c * (n - c) for c in count), n*n)
    review = F(count[-1], n)
    loss = [x - min(gap) for x in gap]
    low = sum(loss[i] * count[i] for i in ORIGINS) / n
    high = low + review * max(loss)
    cost_low = sum(cost[i] * count[i] for i in ORIGINS) / n
    return dict(count=count, n=n, D=d, review=review, low=low, high=high,
                gainLow=loss[0]-high, gainHigh=loss[0]-low,
                costLow=cost_low, costHigh=cost_low + review*max(cost),
                decidedLoss=low/(1-review) if review < 1 else None)


def changed_pairs(grid):
    # Within each group of six, count all 15 pairs minus equal pairs.
    return sum(15 - sum(n*(n-1)//2 for n in Counter(row).values()) for row in grid)


def check_grid(row, order):
    grid = row["grid"]
    require(len(grid) == 6 and all(len(v) == 6 and set(v) <= set(CHOICES)
                                   for v in grid), "expected a 6 x 6 choice matrix")
    columns = list(zip(*grid))
    fixed = [winner(col) for col in columns]
    matching = [winner([grid[i][j] for i, j in enumerate(assignment)])
                for assignment in permutations(range(6))]
    require(len(matching) == 720, "assignment count")
    actions = [a for v in grid for a in v]
    positions = [order[j].index(a) for v in grid for j, a in enumerate(v)]
    computed = dict(fixedVotes=fixed, orderChanges=changed_pairs(grid),
                    seedChanges=changed_pairs(columns), positions=[positions.count(i) for i in ORIGINS],
                    allActions=[actions.count(k) for k in CHOICES],
                    unanimousRows=sum(len(set(v)) == 1 for v in grid))
    for k, results in (("fixed", fixed), ("balanced", matching), ("rule", [row["benchmark"]]),
                       ("noAid", ["none"]), ("B1", ["B1"]), ("B2", ["B2"])):
        computed[k] = stats(results, row["outcomes"])
    compare(row, computed, row["id"])
    return computed


def aggregate(rows):
    result = {key: sum(row[key] for row in rows)
              for key in ("orderChanges", "seedChanges", "unanimousRows")}
    for key in ("positions", "allActions"):
        result[key] = [sum(row[key][i] for row in rows) for i in ORIGINS]
    for name in STRATEGIES:
        values = [row[name] for row in rows]
        z = {field: mean(v[field] for v in values) for field in STATS}
        z["count"] = [sum(v["count"][i] for v in values) for i in range(4)]
        z["total"] = sum(z["count"])
        z["decidedLoss"] = z["low"] / (1 - z["review"]) if z["review"] < 1 else None
        result[name] = z
    left, right = result["fixed"], result["balanced"]
    result["primary"] = right["D"] < left["D"] and right["review"] <= left["review"]
    result["smallerLoss"] = right["high"] < left["low"] - F(1, 10**12)
    deltas = [r["balanced"]["D"] - r["fixed"]["D"] for r in rows]
    result["perMarketD"] = [sum(d < 0 for d in deltas), deltas.count(0), sum(d > 0 for d in deltas)]
    return result


def identifiers(seeds):
    return [str(seed) + "-" + "".join(p) for seed in seeds for p in permutations("012")]


def votes(data):
    order = data["orders"]
    compare(order, [list(p) for p in permutations(CHOICES)], "candidate order")
    require(set(data["models"]) == {"q3", "q05"}, "two expected government models")
    blocks = ("2063", "2399", "2803")
    ids = identifiers(blocks)
    common = {}
    for key, model in data["models"].items():
        require(len(model["rows"]) == 18 and model["n"] == 648, key)
        rows = {}
        for row in model["rows"]:
            k = row["id"]
            require(k in ids and k not in rows, "duplicate or missing row " + k)
            i = 927000 + 6*ids.index(k)
            compare(row["seeds"], list(range(i, i+6)), "paired seed")
            inputs = (row["benchmark"], row["outcomes"])
            require(inputs == common.setdefault(k, inputs), "changed branch inputs " + k)
            rows[k] = check_grid(row, order)
        means = aggregate(list(rows.values()))
        compare(model["summary"], means, key + ".summary")
        for name in blocks:
            part = [row for k, row in rows.items() if k.startswith(name)]
            compare(model["blocks"][name], aggregate(part), key + ".block." + name)
        print(f"{model['label']}  18 matrices, 648 choices, "
              f"disagreement {float(means['fixed']['D']):.6f} -> {float(means['balanced']['D']):.6f}")
    print("Votes verified: 36 matrices, 216 fixed panels, 25,920 balanced panels.")


def rule_bids(shares, price, supply):
    """Round half up. A closed supplier receives no new rule order."""
    return [min(120, floor(shares[k] / price[k] + F(1, 2))) if supply[k] else 0
            for k in ORIGINS]


def values(orders, cash, price, supply, fee):
    """Fill each order at buyer scale, then convert to market scale."""
    require(len(orders) == 3, "expected three buyers")
    units = [F(0)] * 3
    for cap, order in zip(cash, orders):
        require(len(order) == 3 and all(type(n) is int and 0 <= n <= 120 for n in order),
                "illegal order")
        bill = sum(order[i]*price[i]*fee[i] for i in ORIGINS)
        scale = F(cap, bill) if bill > cap else F(1)
        for i in ORIGINS:
            units[i] += order[i] * scale
    return [price[i] * min(F(supply[i]), units[i] / 3) for i in ORIGINS]


def lower_bound(target, cash, price, supply, fee):
    """Enumerate 64 source-side subsets for each of two transport cuts.

    Edges carry tax-inclusive spend. Untaxed imports yield at least as much
    customs value per unit of spend as the taxed origin. Saturate those edges
    first and use only the extra gross capacity for the taxed origin.
    """
    caps = [min(target[i], price[i] * supply[i]) * fee[i] for i in ORIGINS]

    def cut(taxed):
        best = None
        for sides in product((0, 1), repeat=6):
            # 1 marks the source side. Count every directed crossing.
            cost = sum(F(cash[j], 3) for j in ORIGINS if not sides[j])
            for i in ORIGINS:
                if sides[3+i]:
                    if taxed or i != 0:
                        cost += caps[i]
                else:
                    cost += 40 * price[i] * fee[i] * sum(sides[:3])
            if best is None or cost < best:
                best = cost
        return best

    first = cut(False)
    total = cut(True)
    return sum(target) - first - (total-first)/fee[0]


def history(data):
    cash, prior, fee = data["buyer_cash"], data["prior"], data["burden"]
    compare(cash, [135, 110, 90], "cash")
    compare(prior, [51, 34, 15], "prior")
    compare(fee, [F(5, 4), 1, 1], "fees")
    target = list(map(F, data["target"]))
    require(len(target) == 3 and min(target) >= 0, "historical values")
    rows = data["rows"]
    compare(sorted(r["id"] for r in rows), identifiers((1021, 1297, 1579)), "historical cases")
    shifted = [0, F(100*prior[1], 49), F(100*prior[2], 49)]
    total_error = {"model": [], "switch": []}
    floors = 0
    for row in rows:
        case = row["id"]
        require(case == f"{row['seed']}-{row['order']}", "mismatched historical identifier")
        supply = row["supply"]
        require(len(supply) == 3 and all(type(x) is int and x >= 0 for x in supply), "supply " + case)
        price = [F(p, 100) for p in row["prices"]]
        require(len(price) == 3 and min(price) > 0, "price " + case)
        carry = rule_bids(prior, price, supply)
        switch = rule_bids(shifted, price, supply)
        lower = lower_bound(target, cash, price, supply, fee)
        floors += lower > EPS
        expected = dict(carry_order=carry, switch_order=switch, lower=lower,
                        loss_by_supply=[max(F(0), target[k]-supply[k]*price[k]) for k in ORIGINS])
        plans = {"model": row["orders"], "carry": [carry]*3,
                 "switch": [switch]*3, "upper": row["witness"]}
        for name, bids in plans.items():
            imports = values(bids, cash, price, supply, fee)
            expected[name] = sum(abs(x - y) for x, y in zip(imports, target))
            if name == "model":
                expected["current_values"] = imports
            if name in total_error:
                total_error[name].append(abs(sum(imports) - sum(target)))
        best = min(expected[k] for k in ("model", "carry", "switch"))
        require(-EPS <= lower <= expected["upper"] + EPS <= best + 2*EPS, "invalid bounds " + case)
        compare(row, expected, case)
    for name, displayed in (("model", "19.441"), ("switch", "20.415")):
        require(f"{float(mean(total_error[name])):.3f}" == displayed, "summary total " + name)
    print(f"Trade verified: 18 cases, 72 settlements, 18 continuous cut bounds. "
          f"Positive lower bounds: {floors}/18.")


def main():
    raw = DATA.read_text(encoding="utf8").strip()
    prefix = "const LAB="
    require(raw.startswith(prefix), "missing dataset assignment")
    # Parse data only. No evaluation, imports or execution of site JavaScript.
    data = json.loads(raw[len(prefix):], parse_float=F)
    votes(data["orders"])
    history(data["history"])
    print("OK. Calculations use published inputs only. No model call or external request.")


if __name__ == "__main__":
    main()

