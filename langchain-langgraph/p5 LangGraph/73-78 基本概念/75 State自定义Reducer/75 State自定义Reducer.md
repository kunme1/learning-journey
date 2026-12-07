# 75 State自定义Reducer

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节. 基本概念和入门; lines: 132-278 -->

> 来源：[第1节. 基本概念和入门](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)，导出文件第 132—278 行。

### State（状态）

State是图的共享内存数据，贯穿整个执行过程。

- State定义Graph中的数据字段（输入的字段、运行的结果）

- 每个Node都可以获取State数据、更新的State数据（返回要更新的字段值即可）

    

而Node返回数据后State的更新处理方式取决于**`Reducers`**，而且State中的每个字段都有自己的`Reducer`。



reducer:本质就是一个函数，这个函数接收原本的数据，和新数据，返回整合后的结果

比如：

```Python
def default_reducer(old, new):
    return new
```



#### 默认Reducer

需要注意的是：如果字段没有指定Reducer，那**默认的Reducer行为就是覆盖**。



也就是说：如果多个Node都更新了State中的同一个字段，默认情况下后执行的Node将覆盖前面Node的更新结果。例如：

```Python
*from typing import TypedDict
from langgraph.constants import START, END
from langgraph.graph import StateGraph

# =================1. 定义State数据结构，默认Reducer=================
class DefaultReducerState(TypedDict):
    val: str

# =================2. Node: 定义处理逻辑=================
# node1 覆盖State中的val值为node_1
def node_1(state: DefaultReducerState):
    print(f"node_1 is receiving val: {state['val']}")
    return {"val": "node_1"}
# node2 覆盖State中的val值为node_2
def node_2(state: DefaultReducerState):
    print(f"node_2 is receiving val: {state['val']}")
    return {"val": "node_2"}

# ===================3. 创建Graph===================
graph_builder = StateGraph(DefaultReducerState)         # 3.1.注册State，初始化图Builder
graph_builder.add_node("node_1", node_1)                # 3.2.注册Node
graph_builder.add_node("node_2", node_2)
                                                        # 3.3.注册Edge，定义Node执行顺序
graph_builder.add_edge(START, "node_1")               # START -> greet
graph_builder.add_edge("node_1", "node_2")    # greet -> uppercase
graph_builder.add_edge("node_2", END)                # uppercase -> END

graph = graph_builder.compile()                         # 3.4.编译成可执行图

# =================4.调用Graph，传入默认State值=================
result = graph.invoke({"val": "default"})
**print(result)*
```

上案例中每个Node都在修改State的`val`字段，但最终`val`只记录了最后一次的值。这就是默认的Reducer行为。

结果：

```Python
node_1 is receiving val: default
node_2 is receiving val: node_1
{'val': 'node_2'}
```



#### 自定义Reducer

通过前面的例子我们就能看到默认的Reducer效果了。



如果我们不希望覆盖，则需要自定义Reducer，需要用到Annotated来定义：

- `Annotated[type, reducer]`



```Python
from operator import add
from typing import Annotated, TypedDict

from langgraph.constants import START, END
from langgraph.graph import StateGraph


*# =================1. 定义State数据结构和Reducer=================*
class CustomReducerState(TypedDict):
    count: int                       *# 这个字段没有定义Reducer，也就是默认会覆盖旧值*
*    *nodes: Annotated[list[str], add] *# 这里使用add作为Reducer，也就是会拼接结果*

*# =================2. Node: 定义处理逻辑=================*
def node_1(state: CustomReducerState):
    print(f'node_1 is receiving count: {state['count']}')
    return {'count': 1, 'nodes': ['node_1']} *# 直接修改nodes值，不用自己拼接*

def node_2(state: CustomReducerState):
    print(f'node_2 is receiving count: {state['count']}')
    return {'count': 2, 'nodes': ['node_2']} *# 直接修改nodes值，不用自己拼接*

*# ===================3. 创建Graph===================*
graph_builder = StateGraph(CustomReducerState)      *# 3.1.注册State，初始化图Builder*
graph_builder.add_node('node_1', node_1)            *# 3.2.注册Node*
graph_builder.add_node('node_2', node_2)
                                                    *# 3.3.注册Edge，定义Node执行顺序*
graph_builder.add_edge(START, 'node_1')                 *# START -> greet*
graph_builder.add_edge('node_1', 'node_2')              *# greet -> uppercase*
graph_builder.add_edge('node_2', END)                   *# uppercase -> END*

graph = graph_builder.compile()                     *# 3.4.编译成可执行图*

*# =================4.调用Graph，传入默认State值=================*
result = graph.invoke({'count': 0, 'nodes':[]})
print(result)
```

结果：

```Python
node_1 is receiving count: 0
node_2 is receiving count: 1
{'count': 2, 'nodes': ['node_1', 'node_2']}
```

可以看到，尽管Node中每次都是直接修改State的nodes字段，但最终由于使用了add这个Reducer，它会把nodes的初始值与新值拼接，类似于：

```Python
nodes = []
nodes = nodes + ['node1'] + ['node2']
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
