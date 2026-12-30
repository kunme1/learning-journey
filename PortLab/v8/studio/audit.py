"""离线核对工作台导出的父子档案。默认读取本目录 examples，可指定其他档案目录。"""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re
from uuid import UUID

if __package__:
    from . import game, inference
else:
    import game
    import inference


EXAMPLES = Path(__file__).resolve().parent / "examples"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return sha256(encoded(value)).hexdigest()


def read_documents(path):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "档案含有重复字段")
        return obj

    path = Path(path)
    require(path.is_dir(), "请输入包含场次及其父档案的目录")
    files = sorted(path.glob("*.json"))
    require(files, "指定目录中没有 JSON 场次")
    return [json.loads(f.read_text(encoding="utf-8"), object_pairs_hook=unique) for f in files]


def note(text, limit):
    require(type(text) is str and 1 <= len(text) <= limit and text == text.strip()
            and all(ch.isprintable() or ch == "　" for ch in text), "名称或操作说明不合规")


def time_value(value):
    dt = datetime.fromisoformat(value)
    require(dt.tzinfo is not None, "时间缺少时区")
    return dt


def verify_lineage(sessions):
    """同时检查谱系、两份实际前缀和分支点的变更边界。"""
    for key, r in sessions.items():
        parent = r["parent"]
        n, k = r["cut"], r["inherited"]
        require(type(n) is int and type(k) is int and 0 <= n <= len(r["events"])
                and n < len(game.plan(r["config"])) and 0 <= k <= len(r["changes"]), "分支边界越界")
        if parent is None:
            require(r["root"] == key and not n and not k and r["stamp"] == "", "根场次存在无效继承记录")
            continue
        require(parent in sessions, f"{key} 缺少父场次，请把父子档案放在同一目录")
        p = sessions[parent]
        require(parent != key and p["root"] == r["root"] and n <= len(p["events"]) and k <= len(p["changes"]),
                "父子关系或继承长度不符")
        for src in (p, r):
            changes = src["changes"]
            require(all(c["at"] <= n for c in changes[:k]) and all(c["at"] >= n for c in changes[k:]),
                    "公共前缀遗漏干预或继承未来干预")
            shared = dict(config=src["config"], events=src["events"][:n], changes=changes[:k])
            require(r["stamp"] == digest(shared), "父子档案的共同前缀不符")
    visited = set()
    for key in sessions:
        chain = set()
        while key is not None and key not in visited:
            require(key not in chain, "父子分支出现循环")
            chain.add(key)
            key = sessions[key]["parent"]
        visited.update(chain)


def change(config, steps, i, record):
    """按发生顺序应用干预，阶段中途只能换推理设置。"""
    note(record["reason"], 100)
    time_value(record["time"])
    patch = record["patch"]
    require(type(patch) is dict and set(patch) <= {"rate", "fund", "news", "agents"}, "非法干预字段")
    require(i < len(steps) and steps[i]["stage"] != "settle", "已结束或进入结算时不可干预")
    step = steps[i]
    boundary = not i or any(steps[i - 1][k] != step[k] for k in ("round", "stage"))
    out = deepcopy(config)
    for field in set(patch) - {"agents"}:
        require(boundary and (field != "fund" or step["stage"] != "order"), "本阶段不可调整此公共条件")
        out[field] = patch[field]
    by_id = {a["id"]: a for a in out["agents"]}
    agents = patch.get("agents", {})
    require(type(agents) is dict, "干预角色列表无效")
    for key, values in agents.items():
        require(key in by_id and type(values) is dict, "干预引用了未知角色")
        allowed = {"model", "temperature", "top_p"}
        if boundary:
            allowed.add("goal")
            if key.startswith("B"):
                allowed.update(("demand", "cash", "value"))
            if key.startswith("S") and step["stage"] in ("voice", "quote"):
                allowed.update(("capacity", "cost"))
        require(set(values) <= allowed, "干预字段不属于该角色或已错过允许的阶段")
        by_id[key].update(values)
    game.validate(out)
    require(config != out, "没有改变任何条件的干预")
    return out


def verify_call(agent, task, seed, call, seen, inherited):
    """只使用推理模块的请求格式与解析器，不构造模型服务。"""
    messages, params = inference._request(agent, task, seed)
    require(call["actor"] == agent["id"] and call["model_id"] == agent["model"]
            and call["model"] == inference.MODELS[agent["model"]][0], "角色与推理模型不符")
    require(call["messages"] == messages, "记录提示与该角色当时能看到的信息不符")
    require(encoded(call["params"]) == encoded(params) and type(call["seed"]) is int and call["seed"] == seed,
            "采样、输出约束或随机种子不符")
    require(call["finish"] == "stop" and call["error"] is None and type(call["raw"]) is str, "推理未正常完成")
    require(type(call["ms"]) in (int, float) and isfinite(call["ms"]) and call["ms"] >= 0
            and time_value(call["start"]) <= time_value(call["end"]), "调用时间记录无效")
    t = call["tokens"]
    require(all(type(t[k]) is int and t[k] > 0 for k in ("input_tokens", "output_tokens", "total_tokens"))
            and t["input_tokens"] + t["output_tokens"] == t["total_tokens"], "词元记录不守恒")
    for k in ("trace", "run"):
        uid = UUID(call[k])
        require(uid.int != 0, "调用编号为空")
        # 已对两份前缀逐字节核对。每个继承事件只在最初执行它的场次计数。
        if not inherited:
            require(uid not in seen, "新增调用编号重复")
            seen.add(uid)
    return inference.decode(call["raw"], task["fields"])


def verify_session(r, seen):
    config = r["config"]
    steps = game.plan(config)
    phase = r["phase"]
    events = r["events"]
    require(phase in ("paused", "running", "pausing", "error", "finished"), "未知场次状态")
    require(len(events) <= len(steps) and (len(events) == len(steps)) == (phase == "finished"),
            "完成标记与实际步骤数不符")
    require(type(r["version"]) is int and r["version"] >= 1, "场次版本无效")
    note(r["name"], 60)
    time_value(r["created"])
    time_value(r["updated"])
    edits = r["changes"]
    require(all(type(x["at"]) is int and 0 <= x["at"] <= len(events) for x in edits)
            and all(a["at"] <= b["at"] for a, b in zip(edits, edits[1:])), "干预记录次序无效")
    j = 0
    history = []
    counts = Counter()
    for i in range(len(events) + 1):
        try:
            while j < len(edits) and edits[j]["at"] == i:
                config = change(config, steps, i, edits[j])
                j += 1
            if i == len(events):
                break
            event = events[i]
            expected = steps[i]
            require(encoded({k: event[k] for k in expected}) == encoded(expected), "轮次、发言权或阶段不符")
            time_value(event["time"])
            source = event["source"]
            inherited = i < r["cut"]
            if expected["stage"] == "settle":
                require(source == "engine" and "call" not in event and "reason" not in event, "结算须由引擎完成")
                require(encoded(game.settle(config, history)) == encoded(event["ledger"]), "结算或资金流向不符")
                action = {}
            else:
                require("ledger" not in event and source in ("human", "model"), "行动主体或结算权限不符")
                task = game.task(config, history)
                if source == "model":
                    require("reason" not in event, "模型步骤带有人为接管说明")
                    actor = next(a for a in config["agents"] if a["id"] == expected["actor"])
                    call = event["call"]
                    action = verify_call(actor, task, config["seed"] * 1000 + i, call, seen, inherited)
                    if not inherited:
                        counts["tokens"] += call["tokens"]["total_tokens"]
                        counts["ms"] += call["ms"]
                else:
                    require("call" not in event, "手动步骤不应附带模型调用")
                    note(event["reason"], 100)
                    action = event["action"]
            require(encoded(action) == encoded(event["action"]), "模型原文与执行动作不一致")
            game.check(config, history, action)
            require(game.describe(config, history, action) == event["summary"], "动作摘要不符")
            counts[("shared_" if inherited else "") + source] += 1
            history.append(event)
        except (KeyError, TypeError, ValueError, RuntimeError, IndexError) as exc:
            raise ValueError(f'{r["id"]} 的第 {i + 1} 步核对失败，{exc}') from exc
    return dict(id=r["id"], name=r["name"], phase=phase, completed=len(events), total=len(steps),
                cut=r["cut"], edits=len(edits), counts=counts)


def verify(documents):
    sessions = {}
    for doc in documents:
        require(type(doc) is dict and type(doc.get("format")) is int and doc["format"] == 1, "档案格式无效")
        r = doc["session"]
        require(doc["sha256"] == digest(r), "场次文件摘要不符")
        key = r["id"]
        require(re.fullmatch(r"[0-9a-f]{16}", key) and key not in sessions, "场次编号无效或重复")
        require(type(r["events"]) is list and type(r["changes"]) is list, "场次事件格式无效")
        sessions[key] = r
    require(sessions, "没有可以核对的场次")
    verify_lineage(sessions)
    seen = set()
    records = [verify_session(r, seen) for r in sessions.values()]
    totals = Counter()
    for rec in records:
        totals.update(rec["counts"])
    require(len(seen) == 2 * totals["model"], "新增运行和追踪编号数量不符")
    return dict(records=records, totals=totals)


def audit(path=EXAMPLES):
    return verify(read_documents(path))


def negative_tests(original):
    """仅改内存副本。除摘要测试外均重算外层摘要，防止只靠文件哈希过关。"""
    passed = []

    def reject(name, mutate, reseal=True):
        docs = deepcopy(original)
        mutate([d["session"] for d in docs])
        if reseal:
            for doc in docs:
                doc["sha256"] = digest(doc["session"])
        try:
            verify(docs)
        except (ValueError, RuntimeError):
            passed.append(name)
        else:
            raise AssertionError(name + " 未能发现异常")

    def events(rows, source):
        return [e for r in rows for e in r["events"][r["cut"]:] if e["source"] == source]

    def last_call(rows):
        return events(rows, "model")[-1]["call"]

    rows = [d["session"] for d in original]
    reject("文件摘要", lambda rs: rs[0].update(name="已改名"), False)
    if any(r["parent"] for r in rows):
        reject("分支前缀", lambda rs: next(r for r in rs if r["parent"]).update(stamp="0" * 64))
    model_events = events(rows, "model")
    if model_events:
        reject("提示", lambda rs: last_call(rs)["messages"][1].update(content="更改观测"))
        reject("推理种子", lambda rs: last_call(rs).update(seed=-1))
        reject("采样参数", lambda rs: last_call(rs)["params"].update(top_p=0))
        reject("原始返回", lambda rs: last_call(rs).update(raw="{}"))
        reject("模型角色", lambda rs: last_call(rs).update(actor="不存在"))
        reject("接管权限", lambda rs: events(rs, "model")[-1].update(source="human"))
    if len(model_events) >= 2:
        reject("重复调用", lambda rs: last_call(rs).update(run=events(rs, "model")[0]["call"]["run"]))
    if events(rows, "engine"):
        reject("资金账本", lambda rs: events(rs, "engine")[-1]["ledger"].update(subsidy=-1))
    if any(r["changes"] for r in rows):
        reject("干预权限", lambda rs: next(r for r in rs if r["changes"])["changes"][-1]["patch"].update(seed=9))
    return passed


def main():
    ap = ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group()
    group.add_argument("directory", nargs="?", type=Path, help="工作台档案目录")
    group.add_argument("--path", type=Path, help="工作台档案目录")
    ap.add_argument("--self-test", action="store_true", help="对指定目录的档案执行内存篡改测试")
    args = ap.parse_args()
    path = args.path or args.directory or EXAMPLES
    try:
        documents = read_documents(path)
        report = verify(documents)
        for r in report["records"]:
            c = r["counts"]
            print(f'{r["name"]}　已核对 {r["completed"]}/{r["total"]} 步，继承 {r["cut"]} 步，'
                  f'新增调用 {c["model"]} 次，人工 {c["human"]} 步，结算 {c["engine"]} 次，'
                  f'含干预记录 {r["edits"]} 条。')
        t = report["totals"]
        print(f'核对通过。共 {len(documents)} 场，模型调用去重后 {t["model"]} 次，'
              f'另有 {t["shared_model"]} 次继承引用，合计 {t["tokens"]} 词元，'
              f'记录的推理耗时合计 {t["ms"]/1000:.2f} 秒。')
        if args.self_test or path.resolve() == EXAMPLES.resolve():
            checks = negative_tests(documents)
            print(f'内存负测 {len(checks)} 项均被识别，涉及' + "、".join(checks) + "。")
        print("核验范围为档案内部一致性，未重新调用模型。")
    except (OSError, KeyError, TypeError, ValueError, RuntimeError, IndexError, AttributeError, OverflowError) as exc:
        ap.exit(1, f"核对失败，{exc}\n")


if __name__ == "__main__":
    main()
