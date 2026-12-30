"""多轮市场的权限、配给、信息可见性与干预边界。无需权重和网络。"""
from copy import deepcopy
import json
import random
import unittest

if __package__:
    from . import game
else:
    import game


def market(g=1, s=1, m=0, b=1, **kw):
    agents = []
    for kind, count in (("G", g), ("S", s), ("M", m), ("B", b)):
        for i in range(count):
            who = kind + str(i)
            agents.append(dict(id=who, kind=kind, name="角色" + who, goal="私有目标" + who,
                               model="q3", temperature=.6, top_p=.9, cash=110, demand=100,
                               cost=90, capacity=150, value=110))
    c = dict(name="跨港贸易", product="原料", background="首轮背景", news="", seed=9182,
             rounds=1, fund=15, rate=25, agents=agents)
    c.update(kw)
    return c


def role(c, who):
    return next(a for a in c["agents"] if a["id"] == who)


def submit(c, events, action, source="human"):
    step = game.plan(c)[len(events)]
    game.check(c, events, action)
    if step["stage"] == "settle":
        step["ledger"] = game.settle(c, events)
        source = "engine"
    events.append(dict(**step, source=source, action=action, summary=game.describe(c, events, action)))


def default(c, events):
    step = game.plan(c)[len(events)]
    stage = step["stage"]
    if stage == "quote":
        return {"报价": 100, "供量": role(c, step["actor"])["capacity"]}
    if stage == "order":
        return {"向" + a["id"]: 120 for a in c["agents"] if a["kind"] == "S"}
    choice = "B0" if c["fund"] else "不拨付"
    return {
        "voice": {"立场": "协调", "声明": "保持供应"},
        "press": {"建议": choice, "标题": "关注保供"},
        "policy": {"对象": choice, "依据": "缺口"},
        "settle": {},
    }[stage]


def advance(c, events, stop=None):
    for step in game.plan(c)[len(events):]:
        if (step["round"], step["stage"], step["actor"]) == stop:
            return
        submit(c, events, default(c, events))
    if stop:
        raise AssertionError("未到达指定断点")


def text(c, events):
    return game.task(c, events)["messages"][1]["content"]


class MarketChecks(unittest.TestCase):
    def test_scene_schema_and_role_limits(self):
        c = market()
        self.assertIsNone(game.validate(c))
        for key, value in (("name", " "), ("product", "甲" * 25), ("background", "a" * 601),
                           ("news", "a" * 161), ("seed", False), ("seed", 0), ("rounds", 7),
                           ("rate", 10.0), ("fund", -1), ("agents", [])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                game.validate({**c, key: value})
        for k, v in (("kind", []), ("model", "external"), ("id", "G1"), ("id", "M0"),
                     ("cash", 0), ("cost", 151), ("capacity", 0), ("demand", 301),
                     ("value", 29), ("temperature", float("nan")), ("top_p", .01),
                     ("name", "甲" * 23), ("goal", "甲" * 181)):
            d = deepcopy(c)
            d["agents"][0][k] = v
            with self.subTest(key=k), self.assertRaises(ValueError):
                game.validate(d)
        for args in (dict(g=0), dict(g=5), dict(s=6), dict(m=5), dict(b=7), dict(b=0), dict(s=0)):
            with self.assertRaises(ValueError):
                game.validate(market(**args))
        with self.assertRaises(ValueError):
            game.validate({**c, "agents": c["agents"] + [c["agents"][0]]})

    def test_round_layout_and_maximum_roster(self):
        self.assertEqual([x["stage"] for x in game.plan(market())],
                         ["voice", "quote", "policy", "order", "settle"])
        c = market(4, 5, 4, 6, rounds=6)
        steps = game.plan(c)
        c["agents"].reverse()
        self.assertEqual(game.plan(c), steps)
        self.assertEqual(len(steps), 126)
        self.assertEqual([x["actor"] for x in steps if x["stage"] == "policy"], ["G0"] * 6)
        events = []
        for step in steps:
            t = game.task(c, events)
            if step["stage"] == "settle":
                self.assertEqual((step["actor"], t), ("", dict(messages=[], fields=[])))
            else:
                self.assertEqual([m["role"] for m in t["messages"]], ["system", "user"])
                self.assertEqual(set(default(c, events)), {k["key"] for k in t["fields"]})
            submit(c, events, default(c, events))
        self.assertEqual(len(events[-1]["ledger"]["flows"]), 30)
        with self.assertRaises(ValueError):
            game.task(c, events)
        json.dumps(events, allow_nan=False)

    def test_exclusive_authority(self):
        c = market(g=2, m=1)
        e = []
        decision = {"对象": "B0", "依据": "资金"}
        for stop in [(1, "voice", "G1"), (1, "press", "M0")]:
            advance(c, e, stop)
            with self.assertRaises(ValueError):
                game.check(c, e, decision)
        advance(c, e, (1, "policy", "G0"))
        for a in [{"对象": "B1", "依据": "资金"}, {**decision, "税率": 0}]:
            with self.assertRaises(ValueError):
                game.check(c, e, a)
        submit(c, e, {"对象": "不拨付", "依据": "财政"})
        with self.assertRaises(ValueError):
            game.check(c, e, {"向S0": 100, "对象": "B0"})
        advance(c, e)
        self.assertEqual(e[-1]["ledger"]["subsidy"], 0)

    def test_bad_text_bad_quantity_and_false_prefix(self):
        c = market()
        e = []
        for value in ["", " 空", "a\nb", 'a"b', "a\\b", " " * 5, "a" * 33, None]:
            with self.assertRaises(ValueError):
                game.check(c, e, {"立场": "观望", "声明": value})
        submit(c, e, default(c, e))
        for a in [{"报价": 19, "供量": 10}, {"报价": 251, "供量": 10},
                  {"报价": 100, "供量": 151}, {"报价": 90, "供量": True}]:
            with self.assertRaises(ValueError):
                game.check(c, e, a)
        advance(c, e, (1, "order", "B0"))
        for q in [-1, 301, 10.0, float("nan"), False]:
            with self.assertRaises(ValueError):
                game.check(c, e, {"向S0": q})
        with self.assertRaises(ValueError):
            game.settle(c, e)
        submit(c, e, {"向S0": 30})
        with self.assertRaises(ValueError):
            game.check(c, e, {"quantity": 30})
        for change in [dict(actor="G1"), dict(round=2), dict(action=default(c, e)), dict(source="engine")]:
            corrupted = deepcopy(e)
            corrupted[2].update(change)
            with self.assertRaises(ValueError):
                game.settle(c, corrupted)

    def test_sealed_peers_and_hidden_metadata(self):
        c = market(2, 2, 2, 2)
        e = []
        changes = {"voice": {"立场": "警示", "声明": "尚未发布"},
                   "quote": {"报价": 217, "供量": 49},
                   "press": {"标题": "尚未公开", "建议": "B1"},
                   "order": {"向S0": 273, "向S1": 5}}
        for stage, kind in zip(changes, "GSMB"):
            advance(c, e, (1, stage, kind + "1"))
            altered = deepcopy(e)
            altered[-1]["action"] = changes[stage]
            for item in altered:
                item.update(summary="观众专用", call={"secret": "禁止进入提示"})
            self.assertEqual(game.task(c, altered), game.task(c, e))
        self.assertNotIn("私有目标B0", text(c, e))

    def test_government_and_media_see_only_declared_buyer_information(self):
        c = market(2, 2, 1, 2, rounds=2)
        role(c, "B1").update(cash=812, demand=283, value=201)
        e = []
        for stop in [(1, "voice", "G0"), (1, "press", "M0"), (1, "policy", "G0")]:
            advance(c, e, stop)
            actual = text(c, e)
            self.assertIn("B1 283", actual)
            d = deepcopy(c)
            role(d, "B1").update(cash=910, value=191, goal="另一种偏好")
            role(d, "S0").update(cost=133, capacity=955)
            self.assertEqual(text(d, e), actual)
        for stop in [(1, "order", "B0"), (2, "voice", "G1"), (2, "quote", "S0"),
                     (2, "press", "M0"), (2, "policy", "G0"), (2, "order", "B0")]:
            advance(c, e, stop)
            if stop[1] in ("voice", "press", "policy"):
                self.assertIn("上轮各家缺口", text(c, e))
                old = next(x for x in e if x["stage"] == "settle")["ledger"]
                self.assertIn(f'B1 {old["buyers"][1]["gap"]:.2f}', text(c, e))
                self.assertNotIn("上轮仅你可见", text(c, e))
            else:
                self.assertNotIn("公开采购目标", text(c, e))
                self.assertNotIn("上轮各家缺口", text(c, e))
            if stop[0] == 2:
                alt = deepcopy(e)
                ledger = next(x for x in alt if x["stage"] == "settle")["ledger"]
                ledger["buyers"][1].update(profit=-993.13, paid=812)
                ledger["sellers"][1].update(profit=918.72)
                self.assertEqual(text(c, e), text(c, alt))
        self.assertIn("上轮仅你可见", text(c, e))
        self.assertIn("上轮本方各来源申报与实收", text(c, e))

    def test_threshold_cash_and_tax(self):
        c = market()
        e = []
        advance(c, e)
        r = e[-1]["ledger"]
        b = r["buyers"][0]
        self.assertEqual((r["quantity"], r["tax"], r["subsidy"], r["gap"]), (100, 25, 15, 0))
        self.assertEqual((b["paid"], b["bill"], b["gross"], b["profit"]), (110, 125, -15, 0))
        self.assertEqual(r["sellers"][0]["profit"], 10)
        self.assertAlmostEqual(b["scale"], 5 / 6)
        self.assertEqual(r["flows"][0]["funded"], 100)
        c.update(rate=0, fund=100)
        role(c, "B0")["cash"] = 40
        e = []
        advance(c, e)
        r = e[-1]["ledger"]
        self.assertEqual((r["quantity"], r["subsidy"], r["buyers"][0]["paid"]), (50, 10, 40))

    def test_ration_and_actual_transfer(self):
        c = market(b=2, rate=0, fund=100)
        role(c, "S0")["capacity"] = 60
        role(c, "B0")["cash"] = 96
        role(c, "B1")["cash"] = 60
        e = []
        advance(c, e)
        r = e[-1]["ledger"]
        self.assertEqual([f["funded"] for f in r["flows"]], [120, 60])
        self.assertEqual([f["quantity"] for f in r["flows"]], [40, 20])
        self.assertEqual([b["paid"] for b in r["buyers"]], [32, 20])
        self.assertEqual((r["subsidy"], r["gap"], r["quantity"]), (8, 140, 60))
        self.assertAlmostEqual(r["sellers"][0]["ration"], 1 / 3)

    def test_overbuy_has_full_cost_and_does_not_cover_others(self):
        c = market(b=2, rate=0, fund=0)
        role(c, "B0").update(cash=200, demand=50)
        e = []
        advance(c, e, (1, "order", "B1"))
        submit(c, e, {"向S0": 0})
        advance(c, e)
        r = e[-1]["ledger"]
        self.assertEqual((r["quantity"], r["gap"], r["profit"]), (120, 100, -65))

    def test_zero_supply_does_not_reallocate_bank_balance(self):
        c = market(s=2, fund=0, rate=0)
        e = []
        advance(c, e, (1, "quote", "S0"))
        submit(c, e, {"报价": 100, "供量": 0})
        advance(c, e)
        r = e[-1]["ledger"]
        self.assertEqual((r["quantity"], r["subsidy"], r["gap"]), (55, 0, 45))
        self.assertEqual([f["funded"] for f in r["flows"]], [55, 55])

    def test_after_press_budget_cut(self):
        c = market(m=1)
        e = []
        advance(c, e, (1, "policy", "G0"))
        old = deepcopy(e)
        c["fund"] = 0
        self.assertIn("建议B0", text(c, e))
        self.assertEqual(game.task(c, e)["fields"][0]["options"], ["不拨付"])
        with self.assertRaises(ValueError):
            game.check(c, e, {"对象": "B0", "依据": "资金"})
        advance(c, e)
        self.assertEqual(old, e[:len(old)])
        self.assertEqual(e[-1]["ledger"]["subsidy"], 0)

    def test_intervention_preserves_old_prices_and_private_feedback(self):
        c = market(rounds=2)
        e = []
        advance(c, e, (2, "voice", "G0"))
        old = deepcopy(e)
        d = dict(deepcopy(c), rate=0, fund=0, news="第二轮港口限运")
        role(d, "S0").update(capacity=40, cost=130)
        role(d, "B0").update(demand=200, cash=80)
        self.assertIn("第二轮港口限运", text(d, e))
        self.assertIn("公开采购目标 B0 200", text(d, e))
        self.assertIn("上轮各家缺口 B0 0.00", text(d, e))
        advance(d, e, (2, "quote", "S0"))
        self.assertIn("利润 10.00", text(d, e))
        self.assertEqual(game.task(d, e)["fields"][1]["max"], 40)
        advance(d, e)
        self.assertEqual(old, e[:len(old)])
        new = e[-1]["ledger"]
        self.assertEqual((new["quantity"], new["tax"], new["gap"], new["subsidy"]), (40, 0, 160, 0))
        self.assertEqual(new["sellers"][0]["profit"], -12)

    def test_randomized_conservation(self):
        rng = random.Random(19337)
        for _ in range(60):
            c = market(s=rng.randint(1, 5), b=rng.randint(1, 6), rate=rng.randint(0, 100),
                       fund=rng.randint(0, 100))
            for a in c["agents"]:
                a.update(cash=rng.randint(1, 1000), demand=rng.randint(1, 300), capacity=rng.randint(1, 1000))
            e = []
            for step in game.plan(c):
                action = default(c, e)
                if step["stage"] in ("order", "quote", "policy"):
                    for f in game.task(c, e)["fields"]:
                        action[f["key"]] = (rng.choice(f["options"]) if f["type"] == "choice"
                                             else rng.randint(f["min"], f["max"]))
                submit(c, e, action, "model")
            r = e[-1]["ledger"]
            self.assertAlmostEqual(sum(x["paid"] for x in r["buyers"]) + r["subsidy"],
                                   r["revenue"] + r["tax"])
            self.assertLessEqual(r["subsidy"], c["fund"])
            self.assertAlmostEqual(r["quantity"], sum(f["quantity"] for f in r["flows"]))
            self.assertAlmostEqual(r["profit"], sum(x["profit"] for x in r["buyers"]))
            self.assertAlmostEqual(r["gap"], sum(x["gap"] for x in r["buyers"]))
            self.assertAlmostEqual(r["tax"], r["sellers"][0]["revenue"] * c["rate"] / 100)
            for b in r["buyers"]:
                self.assertLessEqual(b["paid"], role(c, b["id"])["cash"])
                expected = min(b["bill"] / 5, c["fund"]) if b["id"] == r["aid"] else 0
                self.assertAlmostEqual(b["subsidy"], expected)
            for s in r["sellers"]:
                self.assertLessEqual(s["quantity"], s["offered"])
            for f in r["flows"]:
                self.assertLessEqual(f["quantity"], f["funded"])
                self.assertLessEqual(f["funded"], f["order"])


if __name__ == "__main__":
    unittest.main()
