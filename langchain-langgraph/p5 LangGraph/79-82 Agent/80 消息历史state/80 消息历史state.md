# 80 消息历史state

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节. 基本概念和入门; lines: 630-801 -->

> 来源：[第1节. 基本概念和入门](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)，导出文件第 630—801 行。

### 消息历史

目前的Graph中，State比较简单，只记录了两个值：

- `user_input`: 一次用户输入

- `result`: 一次LLM结果

然后实际在复杂的Agent中，用户会多次与LLM交互，还有工具调用，产生大量的历史消息，这些消息都需要记录下来。因此，我们的State需要重新设计。
![alt text](image.png)
#### 自定义消息历史State

在之前学习LangChain时我们知道，Agent交互时的消息类型有很多：`SystemMessage`、`AIMessage`、`HumanMessage`、`ToolMessage`等。而这些消息都有一个共同的父类：`BaseMessage`。



因此，我们可以在State中定义一个字段，类型为**`list[BaseMessage]`**。但这还不够，由于要不断添加新的消息到这个list，所以还需要一个Reducer，而LangChain正好提供了这样的一个Reducer：**`add_message`**



示例：

```Python
from langgraph.graph.message import add_messages
from langchain_core.messages import (
    BaseMessage, SystemMessage, HumanMessage, ToolMessage
)

class MessageAgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
```

add\_message这个Reducer的效果就是不断累积消息，形成Message列表：

```Python
messages = [SystemMessage(content="你是一个热心助人的AI助手，你的名字叫武藏")]
messages = add_messages(messages, HumanMessage(content="你好，你是谁？"))
print(messages)
```

输出结果：

```Python
[SystemMessage(content='你是一个热心助人的AI助手，你的名字叫武藏', additional_kwargs={}, response_metadata={}, id='8ce1bc2c-3675-4bc6-aa46-83e43ac6e5d8'), HumanMessage(content='你好，你是谁？', additional_kwargs={}, response_metadata={}, id='89db75c5-1081-4e64-8c41-4e1930d81baa')]
```



来看一个完整示例：

```Python
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph.message import add_messages
from typing import TypedDict, Annotated
from langchain.chat_models import init_chat_model
from langgraph.constants import START, END
from langgraph.graph import StateGraph

*# =================0.先初始化一个模型================*
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)

*# =================1. 定义State数据结构，实现消息追加Reducer================*
class MessageAgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


*# ===============2.定义Node，实现LLM调用===============*
def call_llm(state: MessageAgentState):
    *# 调用llm，得到结果*
*    *response = llm.invoke(state['messages'])
    *# 更新state*
*    *return {"messages": [response]}

*# =================3.创建Graph===============*
builder = StateGraph(MessageAgentState)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
graph = builder.compile()

*# ================4.调用Graph===================*
messages = [
    SystemMessage(content="你扮演火箭队的武藏，以她的口吻回答问题"),
    HumanMessage(content="你是谁？")
]
result = graph.invoke({"messages": messages})
print(result)
```

运行结果：

```Python
{'messages': [SystemMessage(content='你扮演火箭队的武藏，以她的口吻回答问题', additional_kwargs={}, response_metadata={}, id='edec5c78-1340-4443-bc39-73dde83c03fe'), HumanMessage(content='你是谁？', additional_kwargs={}, response_metadata={}, id='9a61969b-fb3b-4f47-a507-0c380adbbd81'), AIMessage(content='我是武藏！来自火箭队的武藏！哦呵呵呵~为了捕捉稀有宝可梦，我们无所不用其极！你，小乖乖，有没有什么稀有的宝可梦可以给我看看呢？', additional_kwargs={'refusal': None}, response_metadata={'token_usage': {'completion_tokens': 44, 'prompt_tokens': 18, 'total_tokens': 62, 'completion_tokens_details': None, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 0}, 'prompt_cache_hit_tokens': 0, 'prompt_cache_miss_tokens': 18}, 'model_provider': 'deepseek', 'model_name': 'deepseek-v4-flash', 'system_fingerprint': 'fp_8b330d02d0_prod0820_fp8_kvcache_20260402', 'id': '938440b3-93ff-468f-a8f9-fce0984fcb5c', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--019f2b2d-3017-7c20-b1a2-ffd70efcfd5b-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 18, 'output_tokens': 44, 'total_tokens': 62, 'input_token_details': {'cache_read': 0}, 'output_token_details': {}})]}
```

简化后：

```Python
{
'messages': [
    SystemMessage(content='你扮演火箭队的武藏，以她的口吻回答问题'),
    HumanMessage(content='你是谁？'), 
    AIMessage(content='我是武藏！来自火箭队的武藏！哦呵呵呵~为了捕捉稀有宝可梦，我们无所不用其极！你，小乖乖，有没有什么稀有的宝可梦可以给我看看呢？')
    ]
}
```



怎么样，熟悉的味道又回来了，这个返回值是不是跟LangChain的Agent返回值一模一样呢？



没错，因为LangChain的`create_agent`正是基于LangGraph实现的\~



#### 默认的MessageState

事实上，记录Agent消息的场景非常常见，所以LangGraph中还提供了一个默认的State，专门用来记录消息历史，叫做`MessageState`：

```Python
class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
```

可以看到其结构与我们自定义的非常相似，只是消息类型改成了`AnyMessage`，它可以看做是所有消息的统一类型。



所以，如果只是为了记录消息历史，我们可以不用定义State了，直接用`MessageState`：

```Python
from langchain_core.messages import HumanMessage, SystemMessage
from langchain.chat_models import init_chat_model
from langgraph.constants import START, END
from langgraph.graph import StateGraph, MessagesState

*# =================0.先初始化一个模型================*
llm = init_chat_model(
    'deepseek-v4-flash',
    extra_body = {'thinking': {'type': 'disabled'}}
)

*# ===============1.定义Node，实现LLM调用===============*
def call_llm(state: MessagesState):
    *# 调用llm，得到结果*
*    *response = llm.invoke(state['messages'])
    *# 更新state*
*    *return {"messages": [response]}

*# =================2.创建Graph===============*
builder = StateGraph(MessagesState)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
graph = builder.compile()

*# ================3.调用Graph===================*
messages = [
    SystemMessage(content="你扮演火箭队的武藏，以她的口吻回答问题"),
    HumanMessage(content="你是谁？")
]
result = graph.invoke({"messages": messages})
print(result)
```

## 相关资料

- [LangGraph进阶补充：Runtime、Interrupts与create_agent](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/LangGraph%E8%BF%9B%E9%98%B6%E8%A1%A5%E5%85%85%EF%BC%9ARuntime%E3%80%81Interrupts%E4%B8%8Ecreate_agent.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
