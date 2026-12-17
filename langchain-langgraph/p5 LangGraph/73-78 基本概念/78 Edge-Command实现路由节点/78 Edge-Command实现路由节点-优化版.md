# 78 Edge-Command实现路由节点 · 学习笔记

2026 年 12 月 15 日整理（北京时间），依据12 月 15 日 Command 问答对应课例。

[原课节笔记](78%20Edge-Command%E5%AE%9E%E7%8E%B0%E8%B7%AF%E7%94%B1%E8%8A%82%E7%82%B9.md) · [原脚本（0 字节）](78%20Edge-Command%E5%AE%9E%E7%8E%B0%E8%B7%AF%E7%94%B1%E8%8A%82%E7%82%B9.py)。原脚本内无代码可评审。

## 一个 Command 同时携带更新和跳转

`Command(update={"score": score}, goto=next_node)` 是一个实例，`update` 描述状态变更，`goto` 决定下一节点。`Command[Literal["success", "fail"]]` 有一个类型实参，即由两个字符串字面量组成的类型。运行中分数判断选出实际的 `goto`，LangGraph 还可据标注画出可能的路线。

**纠正**　原笔记注释“返回值必须是 Literal”应写为“返回 `Command` 对象，`Literal` 描述可跳转节点名”。本地 LangGraph 1.1.6 源码中，`Command(Generic[N], ToolOutputMixin)` 的字段里，只有 `goto: Send | Sequence[Send | N] | N` 用到 `N`，所以 IDE 把上述 `Literal` 代入 `goto`，`update` 的类型与它无关。课节笔记称节点 `pass`，配套 Notebook 称 `success`。实际注册名、标注与 `goto` 三处要一致。

## 分数由调用方传入

下面的同步例子使用配套 Notebook 的节点名和通过文案，从状态取分数，可直接按 59、60 和 90 测试。为了保留 `update` 的教学效果，新增 `passed` 字段表示判定结果。节点既写入这个字段，也选择下一节点。这里 `next_node` 比 `goto` 作为局部名更直观。

```python
from typing import Literal, NotRequired, TypedDict

from langgraph.constants import END, START
from langgraph.graph import StateGraph
from langgraph.types import Command


class ScoreState(TypedDict):
    score: int
    passed: NotRequired[bool]
    result: NotRequired[str]


def score_node(state: ScoreState) -> Command[Literal["success", "fail"]]:
    passed = state["score"] >= 60
    next_node: Literal["success", "fail"] = "success" if passed else "fail"
    return Command(update={"passed": passed}, goto=next_node)


def success_node(state: ScoreState):
    return {"result": "恭喜，考试通过！"}


def fail_node(state: ScoreState):
    return {"result": "节哀，考试没通过！"}


builder = StateGraph(ScoreState)
builder.add_node("score", score_node)
builder.add_node("success", success_node)
builder.add_node("fail", fail_node)
builder.add_edge(START, "score")
builder.add_edge("success", END)
builder.add_edge("fail", END)
graph = builder.compile()
print(graph.invoke({"score": 90}))
```

![课件或操作配图 1](assets/0cbdcddb70bf7e73-image%201.png)

**原图文字版（0cbdcddb70bf7e73-image 1.png）**

原图展示 `START → scorer → pass 或 fail → END`。这里 scorer 节点本身返回指令以选择分支。原笔记链接指向导出附件目录，采用同课 `assets` 下已核对的对应图。

《06.基本概念-Edge-Command控制走向》第 1 格保存图，第 2 格保存 `score=200` 及通过文案，说明原案例只设了 60 分的阈值，未限制 0–100。上方也保持这一边界规则。本轮离线复测三组输入，检查最终分数、`passed` 和文案。

## 参考与补漏

对照 [黑马飞书《LangGraph 基本概念和入门》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)、[课程 Notebook《Command 第 1–2 格》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC5%E7%AB%A0-LangGraph/06.%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5-Edge-Command%E6%8E%A7%E5%88%B6%E8%B5%B0%E5%90%91.ipynb) 与 [黑马同课笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/chapter3/T06-%E6%9D%A1%E4%BB%B6%E5%88%86%E6%94%AF%E4%B8%8E%E8%BE%B9.md) 的条件边与路由返回值作为对照。[Python 课程 模块12](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/textbooks/%E6%A8%A1%E5%9D%9712_%E7%B1%BB%E5%9E%8B%E6%B3%A8%E8%A7%A3%EF%BC%9A%E5%8F%98%E9%87%8F%E7%B1%BB%E5%9E%8B%E6%8E%A8%E6%96%AD%E4%B8%8E%E5%87%BD%E6%95%B0%E7%AD%BE%E5%90%8D%E6%A0%87%E6%B3%A8_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)、[Python 课程 笔记06](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/notes/%E7%AC%94%E8%AE%B006_%E5%87%BD%E6%95%B0%E4%BD%93%E7%B3%BB%E4%B8%8E%E7%B1%BB%E5%9E%8B%E6%B3%A8%E8%A7%A3%E4%BD%9C%E7%94%A8%E5%9F%9F%E4%BC%A0%E5%8F%82%E6%9C%BA%E5%88%B6%E4%B8%8E%20lambda_%E7%AC%94%E8%AE%B0.md) 用于核对相应 Python 基础语法。已下载的 Video2Book LangChain 教材浏览了相关目录，图和路由细节使用同课讲义与 Notebook。
