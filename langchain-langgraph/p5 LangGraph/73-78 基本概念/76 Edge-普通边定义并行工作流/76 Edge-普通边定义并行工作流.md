# 76 Edge-普通边定义并行工作流

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节. 基本概念和入门; lines: 279-386 -->

> 来源：[第1节. 基本概念和入门](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)，导出文件第 279—386 行。

### Edge（边）

Edge定义节点的执行顺序。LangGraph提供两种Edge：

|边类型|方法|说明|
|---|---|---|
|普通边（Normal Edge）|`add_edge(node_a, node_b)`|固定流向：A执行完一定到B|
|条件边（Conditional Edge）|`add_conditional_edges(node_a, router, mapping)`|router的返回值决定下一节点|

示意图：

![alt text](image.png)

#### Normal Edge

普通边连接的两个节点流向是固定的，前一个节点执行完一定会执行后一个节点。不同之处在于节点之间是串行还是并行：

- **串行**: 整个工作流只有一条路径，路径中的节点按照顺序依次执行

- **并行**: 整个工作流由多条路径，不同路径可以**并行**执行，提高效率
![alt text](image-1.png)


上节我们演示的就是串行方式，本节课我们再来看看并行方式，结构如图：

```Python
┌──>  b ───┐
a ────┤          ├────> d
      └──>  c ───┘
```

代码：

```Python
from operator import add
from typing import Annotated, TypedDict
from langgraph.constants import START, END
from langgraph.graph import StateGraph

*# =================1. 定义State数据结构和Reducer=================*
class ParallelState(TypedDict):
    nodes: Annotated[list[str], add]

*# =================2. Node: 定义处理逻辑=================*
def node_a(state: ParallelState):
    print(f"node_a is running, nodes: {state['nodes']}")
    return {"nodes": ["a"]}


def node_b(state: ParallelState):
    print(f"node_b is running, nodes: {state['nodes']}")
    return {"nodes": ["b"]}

def node_c(state: ParallelState):
    print(f"node_c is running, nodes: {state['nodes']}")
    return {"nodes": ["c"]}

def node_d(state: ParallelState):
    print(f"node_d is running, nodes: {state['nodes']}")
    return {"nodes": ["d"]}

*# ===================3. 创建Graph===================*
builder = StateGraph(ParallelState)
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)
builder.add_node("d", node_d)
builder.add_edge(START, "a")         *# start -> a*
builder.add_edge("a", "b")           *# a -> b*
builder.add_edge("a", "c")           *# a -> c*
builder.add_edge("b", "d")           *# b -> d*
builder.add_edge("c", "d")           *# c -> d*
builder.add_edge("d", END)           *# d -> end*
parallel_graph = builder.compile()

*# =================4.调用Graph，传入默认State值=================*
result = parallel_graph.invoke({})
print(result)
```

最终生成的Graph如图：

![image\.png](../图片和附件/image%203.png)

运行结果：

```SQL
node_a is running, nodes: []
node_b is running, nodes: ['a']
node_c is running, nodes: ['a']
node_d is running, nodes: ['a', 'b', 'c']
{'nodes': ['a', 'b', 'c', 'd']}
```
![alt text](image-2.png)
## 顺序和节点的名称有关!!!
并行执行,所有节点完成后汇总,按字典序
修改相同字段必须重新定义Reducer,否则会报错
![alt text](image-3.png)
能发现，b和c确实是并行运行，因为`node_b`和`node_c`接收到了相同的State数据。



**注意：**

- 并行的两个节点会拿到相同的输入State，各自处理，再汇总结果

- 如果并行节点同时修改了State的同一个字段，那么这个字段就必须有自定义的Reducer来处理，否则就会出现冲突，会报错！

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
