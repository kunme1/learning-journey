# 77 Edge-条件边 · 学习笔记

2026 年 12 月 15 日整理（北京时间），依据12 月 15 日语法问答对应课例。

[原课节笔记](77%20Edge-%E6%9D%A1%E4%BB%B6%E8%BE%B9.md) · [原脚本（0 字节）](77%20Edge-%E6%9D%A1%E4%BB%B6%E8%BE%B9.py)。原脚本内无代码可评审。

## 条件边在节点更新状态后选路

![课件或操作配图 2](image.png)

**原图文字版（image.png）**

普通边连接固定目标。条件边用路由的返回值决定从 a 去 b 或 c，图中 c 后还有 d。课件给出的接口示意如下。

```python
builder.add_edge(START, "a")
builder.add_conditional_edges("a", router, mapping)

def router(state: ScoreState) -> Literal["b", "c"]:
    pass
```

示意只展示签名，应用时需要实现路由并先定义函数。

`add_conditional_edges(source, router, path_map)` 连接源节点、路由函数和可选映射。路由函数返回节点名时可直接写 `Literal["pass", "fail"]`，若返回业务标签，则用映射转成已注册的节点名。

## 成绩判定与输入边界

**错误修复**　原笔记文字写“大于 60”，实际代码是 `score >= 60`，所以 60 分走通过分支。`"pass"` 注册为通过节点，`"fail"` 注册为失败节点。原文两处行尾注释写反。`graph.invoke({"score" = 90})` 在 Python 解析阶段触发 `SyntaxError`。字典写 `{"score": 90}`，关键字参数形式写 `dict(score=90)`。

配套《05.基本概念-Edge-条件边》第 1 格保存了图，第 2 格留下 `ValueError: invalid literal for int() with base 10: ''`。这是 `int(input(...))` 收到空字符串触发的运行时错误。原课节里仅改传入的字典，节点仍会执行 `input()` 并覆盖分数。

**前瞻优化**　输入从交互移到调用处，让状态直接提供分数，便于验证分界值。`START` 自身可作为条件边源，因此这一版去掉了专门读取键盘的节点。状态缺少 `score` 时，会在路由中出现 `KeyError`。如果要保留键盘输入，可先在图外转换并验证用户输入，再调用图。

```python
from typing import Literal, NotRequired, TypedDict

from langgraph.constants import END, START
from langgraph.graph import StateGraph


class ScoreState(TypedDict):
    score: int
    result: NotRequired[str]


def router(state: ScoreState) -> Literal["pass", "fail"]:
    return "pass" if state["score"] >= 60 else "fail"


def pass_node(state: ScoreState):
    return {"result": "通过！"}


def fail_node(state: ScoreState):
    return {"result": "不通过"}


builder = StateGraph(ScoreState)
builder.add_node("pass", pass_node)
builder.add_node("fail", fail_node)
builder.add_conditional_edges(START, router)
builder.add_edge("pass", END)
builder.add_edge("fail", END)
graph = builder.compile()
print(graph.invoke({"score": 90}))
```

![课件或操作配图 1](assets/0cbdcddb70bf7e73-image%202.png)

**原图文字版（0cbdcddb70bf7e73-image 2.png）**

生成图为 `START → scorer → pass 或 fail → END`，两条分支都可以结束。原笔记链接指向导出附件目录，采用同课 `assets` 下已核对的对应图。

原图保留了 `scorer`。上方改写由 START 直接条件分派，本轮离线实测 59、60、90。

## 参考与补漏

对照 [黑马飞书《LangGraph 基本概念和入门》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)、[课程 Notebook《条件边第 1–2 格》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC5%E7%AB%A0-LangGraph/05.%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5-Edge-%E6%9D%A1%E4%BB%B6%E8%BE%B9.ipynb) 与 [黑马同课笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/chapter3/T06-%E6%9D%A1%E4%BB%B6%E5%88%86%E6%94%AF%E4%B8%8E%E8%BE%B9.md) 的条件边映射和路由返回类型。[Python 课程 模块09](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/textbooks/%E6%A8%A1%E5%9D%9709_%E6%95%B0%E6%8D%AE%E5%AE%B9%E5%99%A8%EF%BC%9A%E5%85%83%E7%BB%84%E3%80%81%E9%9B%86%E5%90%88%E3%80%81%E5%AD%97%E5%85%B8%E4%B8%8E%E5%AE%B9%E5%99%A8%E9%80%89%E5%9E%8B%E5%AF%B9%E6%AF%94_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)、[Python 课程 笔记05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/notes/%E7%AC%94%E8%AE%B005_%E6%95%B0%E6%8D%AE%E5%AE%B9%E5%99%A8%E4%BD%93%E7%B3%BB%E5%88%97%E8%A1%A8%E5%AD%97%E7%AC%A6%E4%B8%B2%E5%85%83%E7%BB%84%E9%9B%86%E5%90%88%E4%B8%8E%E5%AD%97%E5%85%B8_%E7%AC%94%E8%AE%B0.md) 用于核对相应 Python 基础语法。已下载的 Video2Book LangChain 教材浏览了相关目录，图和路由细节使用同课讲义与 Notebook。
