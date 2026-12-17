# 74 Node

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节. 基本概念和入门; lines: 23-131 -->

> 来源：[第1节. 基本概念和入门](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)，导出文件第 23—131 行。

### 节点（Node）

节点（Node）是图（Graph）的执行单元，用来加工处理数据，多数情况下节点就是一个Python函数。
![alt text](image.png)

格式如下：

```Python
def my_node(state: State) -> dict:
    # 从state读取数据
    # 执行计算逻辑（可以调用LLM、工具、数据库等）
    # 返回state的更新部分（dict）
    return {"age": new_value}
```



- **输入**：State对象

- **输出**：也是State对象，但是可以用字典，只包含要更新到state的字段（部分更新）

- **可以做什么**：调用LLM、执行工具、读数据库、文件操作，最终把结果更新到State中\.\.\.

    

需要注意的是，LangGraph有两个默认的Node是无需定义的，可以直接使用：

- **START**：开始节点，也是入口

- **END**：结束节点，也是出口

    

例如，我们要做一个简单的Graph：

![alt text](image-1.png)

start\(用户输入name\) \-\-\> 节点1（生成问候语）\-\-\> 节点2（把问候语转大写）\-\-\> end

```Python
*from typing import TypedDict

from langgraph.constants import START, END
from langgraph.graph import StateGraph
*# from IPython.display import Image, display
*
# ===================1. State: 定义共享数据结构=================
class SimpleState(TypedDict):
    name: str       # 记录用户name
    greeting: str   # 记录生成的问候语

# ===================2. Node: 定义处理逻辑===================
# node 1: 生成问候语的节点
def greet_node(state: SimpleState):
    print(f"greet_node is receiving name: {state['name']}")
    return {"greeting": f"Hello, {state['name']}!"}

# node 2: 转大写
def uppercase_node(state: SimpleState):
    print(f"uppercase_node is receiving greeting: {state['greeting']}")
    return {"greeting": state["greeting"].upper()}

# ===================3. 创建Graph===================
graph_builder = StateGraph(SimpleState)             # 3.1.注册State，初始化图Builder
                                                    # 3.2.注册节点
graph_builder.add_node("greet", greet_node)             # greet节点
graph_builder.add_node("uppercase", uppercase_node)     # uppercase节点
                                                    # 3.3.注册Edge，定义Node执行顺序
graph_builder.add_edge(START, "greet")                  # START -> greet
graph_builder.add_edge("greet", "uppercase")            # greet -> uppercase
graph_builder.add_edge("uppercase", END)                # uppercase -> END

graph = graph_builder.compile()                     # 3.4.编译成可执行图
**# display(Image(graph.get_graph(xray=True).draw_mermaid_png()))*
*
# ===================4.调用graph======================
# 调用graph，传入初始的state，返回的是处理后的 state
result = graph.invoke({"name": "World"})
**print(result)*
```

生成的图结构：





总结，创建Graph的一般流程是这样的：

- 定义State，定义数据结构

- 定义Node，定义数据处理逻辑

- 创建Graph，分为几部分：

    - 注册State，初始化GraphBuilder

    - 注册Node

    - 注册Edge，定义Node执行顺序

    - 编译，得到Graph

- 执行Graph

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
