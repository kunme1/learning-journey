# 75 State自定义Reducer · 学习笔记

2026 年 12 月 15 日整理（北京时间），依据12 月 15 日 Reducer 问答。

[原课节笔记](75%20State%E8%87%AA%E5%AE%9A%E4%B9%89Reducer.md) · [原脚本（0 字节）](75%20State%E8%87%AA%E5%AE%9A%E4%B9%89Reducer.py)。原脚本内无代码可评审。

## State 按字段合并

串行图中，字段未指定 Reducer 时，后续节点返回的新值会覆盖该字段。节点没返回的字段沿用已有值。课程《02.基本概念-State-默认Reducer》第 2 格保存的顺序是 `init value → node_1 value → node_2 value`。在同一轮并行执行的多个节点向同一默认字段写入时，需要配置合适的合并规则或调整图结构，否则可触发 `InvalidUpdateError`。

## 自定义 Reducer

`Annotated[list[str], add]` 的第一项是基础类型，第二项是函数对象，作为元数据提供给 LangGraph。它会用 `add(old, new)` 合并这个字段。普通的 Python 值依然是列表。要从类型标注读出元数据，可以使用 `get_type_hints(State, include_extras=True)`。

**可读性改进**　用标准库 `operator.add` 表达列表拼接。Notebook 的自定义函数 `add_reducer(old, new)` 本身就是 `return old + new`，换成 `add` 后在本课的列表输入上等价。以下保留顺序和最终状态，删除调试打印，并用 `state["count"] + 1` 计算计数。原课节硬编码 1、2，换成其他初值时，两版计数不同。

```python
from operator import add
from typing import Annotated, TypedDict

from langgraph.constants import END, START
from langgraph.graph import StateGraph


class ReducerState(TypedDict):
    count: int
    nodes: Annotated[list[str], add]


def node_1(state: ReducerState):
    return {"count": state["count"] + 1, "nodes": ["node_1"]}


def node_2(state: ReducerState):
    return {"count": state["count"] + 1, "nodes": ["node_2"]}


builder = StateGraph(ReducerState)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_2", END)
graph = builder.compile()
print(graph.invoke({"count": 0, "nodes": []}))
```

| 阶段 | count | nodes |
|---|---:|---|
| 初始 | 0 | `[]` |
| 第一个节点后 | 1 | `["node_1"]` |
| 第二个节点后 | 2 | `["node_1", "node_2"]` |

《03.基本概念-State-自定义Reducer》第 1 格保存了相同的状态轨迹。`count` 由节点先算新值，随后覆盖。`nodes` 由节点返回增量，框架负责拼接。如果返回 `state["nodes"] + ["node_2"]`，再由 Reducer 合并，旧元素会重复。原文“直接修改”容易产生误解，节点实际返回更新字典。原文导出星号也需清理。为兼容 Python 3.11，可把嵌套单引号的 f 字符串外层改成双引号。

列表拼接会新建列表。小例子只有两个元素，保留直观写法。可把初始 `count` 改成 5、`nodes` 改成 `["start"]`，应得到 `7` 和三个按顺序保留的名称。本轮复测了两组输入。

## 参考与补漏

对照 [黑马飞书《LangGraph 基本概念和入门》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)、[课程 Notebook《自定义 Reducer 第 1 格》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC5%E7%AB%A0-LangGraph/03.%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5-State-%E8%87%AA%E5%AE%9A%E4%B9%89Reducer.ipynb) 与 [黑马同课笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/chapter3/T02-State%E8%87%AA%E5%AE%9A%E4%B9%89.md) 的状态更新、Annotated 与 Reducer。[Python 课程 模块12](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/textbooks/%E6%A8%A1%E5%9D%9712_%E7%B1%BB%E5%9E%8B%E6%B3%A8%E8%A7%A3%EF%BC%9A%E5%8F%98%E9%87%8F%E7%B1%BB%E5%9E%8B%E6%8E%A8%E6%96%AD%E4%B8%8E%E5%87%BD%E6%95%B0%E7%AD%BE%E5%90%8D%E6%A0%87%E6%B3%A8_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)、[Python 课程 笔记06](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/notes/%E7%AC%94%E8%AE%B006_%E5%87%BD%E6%95%B0%E4%BD%93%E7%B3%BB%E4%B8%8E%E7%B1%BB%E5%9E%8B%E6%B3%A8%E8%A7%A3%E4%BD%9C%E7%94%A8%E5%9F%9F%E4%BC%A0%E5%8F%82%E6%9C%BA%E5%88%B6%E4%B8%8E%20lambda_%E7%AC%94%E8%AE%B0.md) 用于核对相应 Python 基础语法。已下载的 Video2Book LangChain 教材浏览了相关目录，图和路由细节使用同课讲义与 Notebook。默认行为另见 [课程 Notebook《默认 Reducer》第 2 格](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC5%E7%AB%A0-LangGraph/02.%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5-State-%E9%BB%98%E8%AE%A4Reducer.ipynb)。
