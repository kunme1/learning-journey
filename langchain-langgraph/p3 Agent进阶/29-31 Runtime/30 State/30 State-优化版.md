# 30 State

整理日期 2026-12-10（北京时间）。历史资料补齐，原学习日期未确认。

来源　[原笔记](30%20State.md) · [原练习](30%20State.py)。

同目录原练习为空。代码和结果依据原笔记及下列 Notebook 的保存证据。
> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节. Runtime; lines: 196-484 -->

> 来源：[第1节. Runtime](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20Runtime/%E7%AC%AC1%E8%8A%82.%20Runtime.md)，导出文件第 196—484 行。

## State（短期记忆）

![第 30 节配图 image.png](image.png)

**图中文字（image.png）**

AgentState 中的 messages 保存同一会话的消息，两轮示例为四条。

State我们之前有学习过，它是Agent的短期记忆，存储当前会话的**历史消息**、**任务状态**等信息。



我们之前学习短期记忆时使用的是默认的AgentState，其中只包含会话的**历史消息（messages）**，本节开始我们学习如何自定义AgentState，记录除了历史消息以外的其他信息。


![第 30 节配图 image-1.png](image-1.png)

**图中文字（image-1.png）**

同一 thread_id 的 StateSnapshot 随图执行保存，图示从 A–B 到 A–D、A–F。


### 自定义State

要自定义AgentState，其实就是定义一个类，然后继承AgentState，在其中添加想要记录的属性信息即可。


![第 30 节配图 image-2.png](image-2.png)

**图中文字（image-2.png）**

CustomState 继承 messages，再加 count、task_info、time。


![第 30 节配图 image-3.png](image-3.png)

**图中文字（image-3.png）**

案例需求是记录调用次数，通过工具演示写状态。

例如，我们要实现统计用户的模型调用次数、调用时间的功能，可以这样定义state：

```Python
from langchain.agents import AgentState

```


![第 30 节配图 image-4.png](image-4.png)

**图中文字（image-4.png）**

class CustomState(AgentState) 声明 count: int。TypedDict 描述结构，运行时按字典访问。

```Python
*# 定义自定义State结构*
class CustomState(AgentState):
    *"""Agent的任务状态"""*
*    *model_call_count: int  *# 模型调用次数*
```



由于在`AgentState`中已经具备`messages`属性，也就是历史消息列表，因此我们的`CustomState`继承了`AgentState`以后，不仅可以记录会话的历史消息，也能记录Agent运行的任务状态信息了。



那么，我们该如何操作state中的自定义属性呢？



LangChain中通常有两个地方可以操作state：

- `Tool`

- `Middleware`

由于Middleware还没有学习，我们先来看在Tool中访问state



### 在工具中访问state

在定义tool的时候，LangChain内置了一个`runtime`参数，通过`runtime`我们可以获取Agent的内部信息，包括：

- `state`: dict结构  

- `store`

- `context`



```Python
@tool
def my_tool(runtime: ToolRuntime):
    pass
```



**注意**：

- runtime是了LangChain中tool的限定参数，自定义参数不能叫这个名字。

- `AgentState`继承自TypedDict，本质是一个`dict`，所以不能用`对象名.属性名`访问，必须用字典方式访问。



在runtime中state本质是一个`dict`，我们可以这样访问state中的属性：

```Python
model_call_count = runtime.state.get("model_call_count", 0)
```

而修改state则是通过返回一个update格式的Command指令，像这样：

```Python
@tool
def my_tool(runtime: ToolRuntime):
    return Command(
        update={
            "model_call_count": 1,
            "messages": [
                ToolMessage(
                    content="Success!", 
                    tool_call_id=runtime.tool_call_id
                )
            ]
        }
    )
```

其中的update值是一个字典，字典结构就是自定义State的结构，其中包含要更新的字段值：

- `model_call_count`：调用计数

- `messages`：消息列表。这里必须返回一条ToolMessage，作为工具调用的结果。





![第 30 节配图 image-5.png](image-5.png)

**图中文字（image-5.png）**

工具读取 runtime.state.get("count", 0)，返回 Command 更新 count 并加入关联 tool_call_id 的 ToolMessage。



例如，我们定义这样的一个tool：

```Python
from langchain.tools import tool, ToolRuntime
from langgraph.types import Command
from langchain.messages import ToolMessage


@tool
def update_model_call_count(runtime: ToolRuntime):
    *"""A tool that count model call """*

*    # 获取state中的数据*
*    *count = runtime.state.get("model_call_count", 0)
    print("model_call_count:", count)

    *# 更新State中的数据*
*    update*= {
        "model_call_count": count + 1, # 更新count值
        "messages": [ # 工具执行结束必须返回一条ToolMessage
            ToolMessage(
                content="Successfully updated agent state",
                tool_call_id=runtime.tool_call_id
            )
        ]
    }

    return Command(update=*update*)
```



### 设置state schema

定义了AgentState还不够，我们还需要在创建Agent时设定state schema，告诉Agent要使用自定义的state：

![第 30 节配图 image-6.png](image-6.png)

**图中文字（image-6.png）**

create_agent 传 state_schema=CustomState、InMemorySaver，以及注册计数工具和提示词。

```Python
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    "deepseek-flash",
    tools=[update_model_call_count],
    state_schema=CustomState,  *# 告诉Agent使用自定义的state*
*    *checkpointer=InMemorySaver(),
    system_prompt="你是AI助手，你需要调用工具记录模型调用次数"
)
```




**补充（参考课程资料）**　这个例子只能数到模型选择并执行计数工具的次数。要在每次模型节点后自动计数，参见第 35 节 after_model。Notebook 第 16、18、19 格定义并注册状态和工具，第 20–23 格保存计数与 StateSnapshot。图上 count 对应 Notebook 的 model_call_count，字段需前后一致。

### 测试

完整代码如下：

```Python
from langchain.tools import tool, ToolRuntime
from langgraph.types import Command
from langchain.messages import ToolMessage
from langchain.agents import AgentState
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

*# 定义自定义State结构
**class CustomState(AgentState):**
    """Agent的任务状态"""
**    model_call_count: int  # 模型调用次数*
    
@tool
def update_model_call_count(runtime: ToolRuntime):
    *"""A tool that count model call """*

*    # 获取state中的数据*
*    *count = runtime.state.get("model_call_count", 0)
    print("model_call_count:", count)

    *# 更新State数据*
*    *update = {
        "model_call_count": count + 1,
        "messages": [
            ToolMessage(
                content="Successfully updated agent state",
                tool_call_id=runtime.tool_call_id
            )
        ]
    }

    return Command(update=update)
    
agent = create_agent(
    "deepseek-flash",
    tools=[update_model_call_count],
    state_schema=CustomState,  *# 告诉Agent使用自定义的state*
*    *checkpointer=InMemorySaver(),
    system_prompt="你是AI助手，你需要调用工具记录模型调用次数"
)


config = {"configurable": {"thread_id": "1"}}
response = agent.invoke(
    {"messages": [HumanMessage(content="Hi,我是虎哥")]},
    config
)

for message in response['messages']:
    message.pretty_print()
    
    
response = agent.invoke(
    {"messages": [HumanMessage(content="还记得我是谁吗")]},
    config
)

for message in response['messages']:
    message.pretty_print()
```

运行结果如下：

```Python
model_call_count: 1
================================ Human Message =================================

Hi, my name is 虎哥
================================== Ai Message ==================================
Tool Calls:
  update_model_call_count (call_00_zhYzzZBDgo9jQZks6wU42129)
 Call ID: call_00_zhYzzZBDgo9jQZks6wU42129
  Args:
================================= Tool Message =================================
Name: update_model_call_count

Successfully updated agent state
================================== Ai Message ==================================

你好，虎哥！很高兴认识你 😊

有什么我可以帮你的吗？无论是日常问题、技术难题，还是想聊聊天，我都很乐意陪你。
================================ Human Message =================================

还记得我是谁吗
================================== Ai Message ==================================
Tool Calls:
  update_model_call_count (call_00_6ZFIBHCkvrkKThNLP8CH1699)
 Call ID: call_00_6ZFIBHCkvrkKThNLP8CH1699
  Args:
================================= Tool Message =================================
Name: update_model_call_count

Successfully updated agent state
================================== Ai Message ==================================

当然记得！你是虎哥呀 😄

刚才你告诉我你的名字叫虎哥，我就记下啦。有什么需要帮忙的，尽管跟我说！
```



通过下面的代码可以查看state信息：

```Python
agent.get_state(config)
```

结果如下：

```Plain Text
StateSnapshot(values={'messages': [HumanMessage(content='Hi, my name is 虎哥', additional_kwargs={}, response_metadata={}, id='d2541189-bdcb-4e73-aefa-2f4c39ffc65d'), AIMessage(content='', additional_kwargs={'refusal': None, 'reasoning_content': 'The user introduced themselves as 虎哥. I should call the tool to record the model call count. There are no dependencies. Let me call the update_model_call_count tool.'}, response_metadata={'token_usage': {'completion_tokens': 66, 'prompt_tokens': 360, 'total_tokens': 426, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 36, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 256}, 'prompt_cache_hit_tokens': 256, 'prompt_cache_miss_tokens': 104}, 'model_provider': 'deepseek', 'model_name': 'deepseek-flash', 'system_fingerprint': 'a26a7955944dc5c60445bff77fac9c8e', 'id': '91384161-e6a7-4d7d-9e6a-9ea45d673b70', 'finish_reason': 'tool_calls', 'logprobs': None}, id='lc_run--01a0862d-2dde-74f1-b471-27635778ad5c-0', tool_calls=[{'name': 'update_model_call_count', 'args': {}, 'id': 'call_00_zhYzzZBDgo9jQZks6wU42129', 'type': 'tool_call'}], invalid_tool_calls=[], usage_metadata={'input_tokens': 360, 'output_tokens': 66, 'total_tokens': 426, 'input_token_details': {'cache_read': 256}, 'output_token_details': {'reasoning': 36}}), ToolMessage(content='Successfully updated agent state', name='update_model_call_count', id='001f18ca-c680-4f04-9fa2-ab7aeb1c9a07', tool_call_id='call_00_zhYzzZBDgo9jQZks6wU42129'), AIMessage(content='你好，虎哥！很高兴认识你 😊\n\n有什么我可以帮你的吗？无论是日常问题、技术难题，还是想聊聊天，我都很乐意陪你。', additional_kwargs={'refusal': None, 'reasoning_content': ''}, response_metadata={'token_usage': {'completion_tokens': 35, 'prompt_tokens': 443, 'total_tokens': 478, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 0, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 256}, 'prompt_cache_hit_tokens': 256, 'prompt_cache_miss_tokens': 187}, 'model_provider': 'deepseek', 'model_name': 'deepseek-flash', 'system_fingerprint': 'a26a7955944dc5c60445bff77fac9c8e', 'id': 'e2b80c12-5db9-45a3-ab89-1c9ed57e322e', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--01a0862d-3149-73a2-a902-c41be6ed646f-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 443, 'output_tokens': 35, 'total_tokens': 478, 'input_token_details': {'cache_read': 256}, 'output_token_details': {'reasoning': 0}}), HumanMessage(content='还记得我是谁吗', additional_kwargs={}, response_metadata={}, id='4f01846d-0cc5-4ae5-82f0-ef8003314fcb'), AIMessage(content='', additional_kwargs={'refusal': None, 'reasoning_content': "The user is asking if I remember who they are. Let me recall - they introduced themselves as 虎哥. I should acknowledge this. Let me update the model call count since I'm being called again."}, response_metadata={'token_usage': {'completion_tokens': 72, 'prompt_tokens': 450, 'total_tokens': 522, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 42, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 256}, 'prompt_cache_hit_tokens': 256, 'prompt_cache_miss_tokens': 194}, 'model_provider': 'deepseek', 'model_name': 'deepseek-flash', 'system_fingerprint': 'a26a7955944dc5c60445bff77fac9c8e', 'id': 'e5d2e661-d548-4942-a5b3-a61ee86d2ba5', 'finish_reason': 'tool_calls', 'logprobs': None}, id='lc_run--01a0862e-2069-7413-96df-0d8e37c7b75d-0', tool_calls=[{'name': 'update_model_call_count', 'args': {}, 'id': 'call_00_6ZFIBHCkvrkKThNLP8CH1699', 'type': 'tool_call'}], invalid_tool_calls=[], usage_metadata={'input_tokens': 450, 'output_tokens': 72, 'total_tokens': 522, 'input_token_details': {'cache_read': 256}, 'output_token_details': {'reasoning': 42}}), ToolMessage(content='Successfully updated agent state', name='update_model_call_count', id='7a27a580-5c29-439c-8396-726481dc1b6f', tool_call_id='call_00_6ZFIBHCkvrkKThNLP8CH1699'), AIMessage(content='当然记得！你是虎哥呀 😄\n\n刚才你告诉我你的名字叫虎哥，我就记下啦。有什么需要帮忙的，尽管跟我说！', additional_kwargs={'refusal': None, 'reasoning_content': ''}, response_metadata={'token_usage': {'completion_tokens': 33, 'prompt_tokens': 539, 'total_tokens': 572, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 0, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 512}, 'prompt_cache_hit_tokens': 512, 'prompt_cache_miss_tokens': 27}, 'model_provider': 'deepseek', 'model_name': 'deepseek-flash', 'system_fingerprint': 'a26a7955944dc5c60445bff77fac9c8e', 'id': 'c511882a-da8f-4f12-9e95-ece6e60048b4', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--01a0862e-24e2-7f81-a8e5-2471d7eaee86-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 539, 'output_tokens': 33, 'total_tokens': 572, 'input_token_details': {'cache_read': 512}, 'output_token_details': {'reasoning': 0}})], 'model_call_count': 2}, next=(), config={'configurable': {'thread_id': '1', 'checkpoint_ns': '', 'checkpoint_id': '1f1ac4b7-e9a2-66d6-8008-0273336bb42c'}}, metadata={'source': 'loop', 'step': 8, 'parents': {}, 'ls_integration': 'langchain_create_agent'}, created_at='2026-09-09T12:39:27.175228+00:00', parent_config={'configurable': {'thread_id': '1', 'checkpoint_ns': '', 'checkpoint_id': '1f1ac4b7-e01e-6159-8007-367bb98183d5'}}, tasks=(), interrupts=())
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->

## 参考与补漏

本次核对主题为短期状态与工具执行。Video2Book 是独立整理来源，分集和本地课节编号可能不同。

- 模块 04　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B004_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9704_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5%E3%80%81Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86%E6%9E%B6%E6%9E%84_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- [2.1_Runtime.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.1_Runtime.ipynb)
