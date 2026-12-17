# 74 Node · 学习笔记

2026 年 12 月 15 日整理（北京时间），依据12 月 14 日节点问答。

[原课节笔记](74%20Node.md) · [原脚本（0 字节）](74%20Node.py)。原脚本内无代码可评审。

## 节点读 State，返回字段更新

![课件或操作配图 2](image.png)

**原图文字版（image.png）**

节点处理状态，边连接 START、Node 与 END，状态随执行推进。图中给出的接口与返回更新字段的示意如下。

```python
def my_node(state: State) -> dict:
    # 从 state 读取数据并执行计算
    return {"age": new_value}
```

`State` 和 `new_value` 由案例提供，这段用于说明签名和返回结构。

`from typing import TypedDict` 把模块内的名字 `TypedDict` 绑定到当前作用域。它声明状态字典的键和值类型，执行时读写的仍是普通字典。本例 `START`、`END` 是入口与结束标记，`StateGraph` 收集节点与边，`compile()` 生成可执行对象。

## 问候语处理图

![课件或操作配图 1](image-1.png)

**原图文字版（image-1.png）**

问候示例的路径为 `START → greet → uppercase → END`。一个节点生成问候语，另一个节点把问候语转成大写。

**错误修复与可读性改进**　原 Markdown 代码混入星号格式标记，复制执行前需移除。下面把只读入参 `name` 声明为必要键，把运行时生成的 `greeting` 声明为 `NotRequired[str]`。这更符合 `invoke({"name": "World"})` 的实际输入。保留节点名称和状态输出，精简了调试打印，图形展示为单独可选操作。

```python
from typing import NotRequired, TypedDict

from langgraph.constants import END, START
from langgraph.graph import StateGraph


class GreetingState(TypedDict):
    name: str
    greeting: NotRequired[str]


def greet_node(state: GreetingState) -> dict[str, str]:
    return {"greeting": f"Hello, {state['name']}!"}


def uppercase_node(state: GreetingState) -> dict[str, str]:
    return {"greeting": state["greeting"].upper()}


builder = StateGraph(GreetingState)
builder.add_node("greet", greet_node)
builder.add_node("uppercase", uppercase_node)
builder.add_edge(START, "greet")
builder.add_edge("greet", "uppercase")
builder.add_edge("uppercase", END)
graph = builder.compile()
print(graph.invoke({"name": "World"}))
```

执行到大写节点前，上一节点已补齐 `greeting`。`NotRequired` 仅表示这个键允许缺省，若绕过问候节点直接读 `state["greeting"]`，键缺失仍会抛出 `KeyError`。`SimpleState` 可保留作教学名，`GreetingState` 更贴合这张图。

配套 Notebook《01.基本概念-Node》第 4 格有已保存的图，第 5 格以 `jack` 输入得到 `{'name': 'jack', 'greeting': 'HELLO, JACK!'}`。在 Notebook 里，`Image` 包装 PNG 字节，`display` 把图像交给前端。本轮离线复测正文的 `World` 和 `jack`，不调用图像渲染服务。

## 参考与补漏

对照 [黑马飞书《LangGraph 基本概念和入门》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)、[课程 Notebook《Node 第 1–5 格》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC5%E7%AB%A0-LangGraph/01.%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5-Node.ipynb) 与 [黑马同课笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/chapter3/T05-LangGraph%E5%9F%BA%E7%A1%80%E5%85%A5%E9%97%A8.md) 的节点、入口、编译与执行。[Python 课程 模块13](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/textbooks/%E6%A8%A1%E5%9D%9713_%E6%A8%A1%E5%9D%97%E4%B8%8E%E5%8C%85%EF%BC%9A%E8%B7%A8%E6%96%87%E4%BB%B6%E4%BB%A3%E7%A0%81%E7%BB%84%E7%BB%87%E4%B8%8E%E5%AF%BC%E5%85%A5%E6%9C%BA%E5%88%B6_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)、[Python 课程 笔记07](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/notes/%E7%AC%94%E8%AE%B007_%E6%A8%A1%E5%9D%97%E5%8C%96%E7%BB%84%E7%BB%87%E4%B8%8E%E9%9D%A2%E5%90%91%E5%AF%B9%E8%B1%A1%E7%BC%96%E7%A8%8B_%E7%AC%94%E8%AE%B0.md) 用于核对相应 Python 基础语法。已下载的 Video2Book LangChain 教材浏览了相关目录，图和路由细节使用同课讲义与 Notebook。
