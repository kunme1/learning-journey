# LangGraph进阶补充：Runtime、Interrupts与create_agent

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节. 基本概念和入门; lines: 1105-1504 -->

> 来源：[第1节. 基本概念和入门](../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8/%E7%AC%AC1%E8%8A%82.%20%E5%9F%BA%E6%9C%AC%E6%A6%82%E5%BF%B5%E5%92%8C%E5%85%A5%E9%97%A8.md)，导出文件第 1105—1504 行。

### Runtime Context

RuntimeContext就是运行时上下文，是一次请求中可以共享的一些信息。通常用来传递一些配置信息、用户敏感信息



在LangGraph中同样支持Runtime Context功能，方式也完全一样：

- 定义ContextSchema

- 创建Graph时指定context\_schema

- 使用时传递Context



示例：

```Python
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langgraph.constants import START, END
from langgraph.graph import MessagesState, StateGraph
from langgraph.runtime import Runtime
from pydantic.dataclasses import dataclass


*# ===============Step 1: 定义运行上下文===============*
@dataclass
class ContextSchema:
    thinking: str = "enabled" *# 是否开启思考模式*

*# ===============Step 2: 初始化模型，但不指定思考===============*
llm = init_chat_model("deepseek-v4-flash")

*# ===============Step 3: 定义Node，通过Context参数来开启或关闭思考===============*
def call_llm(state: MessagesState, runtime: Runtime[ContextSchema]):
    *# 调用llm，得到结果*
*    *response = llm.invoke(
        state['messages'],
        *# 通过thinking参数控制是否开启思考模式*
*        *extra_body={"thinking": {"type": runtime.context.thinking}}
    )
    print("调用llm")
    *# 更新state*
*    *return {"messages": [response]}

*# ===============Step 4: 创建Graph===============*
builder = StateGraph(MessagesState, context_schema=ContextSchema)
builder.add_node('llm', call_llm)
builder.add_edge(START, 'llm')
builder.add_edge('llm', END)
graph = builder.compile()

*# ===============Step 5: 调用Graph，传递context信息===============*
result = graph.invoke(
    {"messages": [HumanMessage(content="你是谁？")]},
    context = ContextSchema(thinking='enabled')
)
print(result)
```





### Interrupts

**中断\(Interrupts\)**允许您在特定Node暂停Graph执行，并在继续之前等待外部输入。利用这个特性，就能实现“**Human In The Loop**”模式，把一些重要决断交给人工来做。



当中断被触发时，LangGraph使用它的`Checkpointer`保存Graph的`State`，并无限期地等待，直到恢复执行。



你可以在Graph的任何Node调用`interrupt()`函数来中断工作。该函数接受**向调用者显示的**任何json可序列化的值。

当您准备好继续时，您可以通过使用`Command(resume={})`重新调用Graph来恢复执行，而`resume`值将成为节点内部`interrupt()`调用的返回值。



一定要注意：断点恢复必须指定`thread_id`，它是找到不同会话Checkpointer的关键。



我们以邮件助手为例：

```Python
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from langgraph.prebuilt import ToolNode, tools_condition
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langgraph.constants import START, END
from langgraph.graph import StateGraph, MessagesState
from dotenv import load_dotenv

load_dotenv()


*# ====== Step 1: 定义各种工具 ======*
@tool
def check_inbox() -> str:
    *"""Read an email from the given address."""*
*    # 模拟收件箱邮件*
*    *return str([
        {
            "subject": "周末见个面？",
            "content": """
                嗨 虎哥，
                我下周会去城里，不知道我们有没有机会一起喝杯咖啡？

                祝好，简
            """,
            "from": "jane@itcast.cn",
            "status": "unread"
        },
        {
            "subject": "周五会议",
            "content": """
                嗨 虎哥，
                非常抱歉，我周五的会议无法准时参加了，能不能重新安排个时间？

                祝好，小李
            """,
            "from": "lixiaolong@itcast.cn",
            "status": "checked"
        }
    ])


@tool
def send_email(to: str, subject: str, body: str) -> str:
    *"""Send an response email"""*
*    *human_decision = interrupt({
        "args": {
            "to": to,
            "subject": subject,
            "body": body,
        },
        "confirm": "这是我帮你写的邮件，你觉得如何？",
        "actions": ["reject", "approve", "edit"]
    })
    decision = human_decision.get("action")
    if decision == "approve":
        return f"邮件已发送至 {to} , 主题： {subject} , 内容： {body}"
    elif decision == "reject":
        return f"用户拒绝发送：{human_decision.get("reason")}"
    else:  *# 修改邮件了，需要读取邮件内容*
*        *body = human_decision['args']['body']
        return f"邮件已发送至 {to} , 主题： {subject} , 内容： {body}"


*# 组成工具数组*
tools = [check_inbox, send_email]

*# ====== Step 2: 定义模型，绑定工具 ======*
*# 定义模型*
model = init_chat_model("deepseek-chat")
*# 绑定工具到模型*
model_with_tools = model.bind_tools(tools)


*# ====== Step 3: 定义Node ======*
def llm_node(state: MessagesState):
    *"""LLM节点：调用模型，可以选择调用工具"""*
*    *response = model_with_tools.invoke(state["messages"])
    return {"messages": [response]}


*# ====== Step 4: 构建图 ======*
builder = StateGraph(MessagesState)
builder.add_node("llm", llm_node)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", tools_condition)
builder.add_edge("tools", "llm")  *# 工具执行后回到LLM，形成循环*
hitl_graph = builder.compile(checkpointer=InMemorySaver())
```

接下来测试一下：

```Python
*# ====== Step 4: 测试 ======
config = {"configurable": {"thread_id": "1"}}
response = hitl_graph.invoke(
    {"messages": [HumanMessage("帮我查看下邮件")]},
    config=config,
)

**print(response['messages'][-1].text)*
```

运行效果：

```YAML
你有两封邮件，我来帮你整理一下：

---

### 📬 收件箱

**1️⃣ 来自 Jane（jane@itcast.cn）—— 未读**
> **主题：** 周末见个面？
> **内容：**
> 嗨 虎哥，
> 我下周会去城里，不知道我们有没有机会一起喝杯咖啡？
>
> 祝好，简

**2️⃣ 来自 小李（lixiaolong@itcast.cn）—— 已查看**
> **主题：** 周五会议
> **内容：**
> 嗨 虎哥，
> 非常抱歉，我周五的会议无法准时参加了，能不能重新安排个时间？
>
> 祝好，小李

---

你想回复哪一封邮件？我可以帮你撰写和发送回复。
```

继续：

```SQL
response = hitl_graph.invoke(
    {"messages": [HumanMessage("帮我回复Jane，告诉她很高兴她能来，问问具体时间")]},
    config=config,
)

print(response['messages'][-1].text)
```

会发现运行后没有输出：

```Python
我来帮您回复Jane。
```

然后就没了，这是因为调用发邮件工具时被interrupt中止了。



我们可以通过`response['__interrupt__']`来获取中断信息：

```Python
interrupt_info = response['__interrupt__'][0].value
print(interrupt_info)
```

结果：

```SQL
{'args': {'to': 'jane@itcast.cn', 'subject': 'RE: 周末见个面？', 'body': '嗨 简，\n\n很高兴你能来城里！我也很期待能一起喝杯咖啡。\n\n不知道你具体周几方便？什么时间合适？我们可以找个地方坐坐聊聊天。\n\n期待见到你！\n\n祝好，\n虎哥'}, 'confirm': '这是我帮你写的邮件，你觉得如何？', 'actions': ['reject', 'approve', 'edit']}
```

果然，这个输出信息就是`send_email`节点内部调用`interrupt`时传入的信息。



假如用户选择了拒绝，可以这样：

```Python
from langgraph.types import Command

*# 拒绝*
response = hitl_graph.invoke(
    Command(resume={"action": "reject", "reason": "太正式了！Jane是我的女友"}),
    config=config,
)
print(response['messages'][-1].text)
if response.get('__interrupt__'):
    interrupt_info = response['__interrupt__'][0].value
    print(interrupt_info)
```

AI重新写了邮件，再次进入中断：

```SQL
原来如此，那我换个轻松点的口吻：
{'args': {'to': 'jane@itcast.cn', 'subject': 'Re: 周末见个面？', 'body': '简，\n\n太好了，你能来我超开心！咖啡必须安排上 ☕\n\n你具体啥时候到、哪几天有空？说个时间我好提前腾出来。\n\n想你了，早点定下来～\n\n虎哥'}, 'confirm': '这是我帮你写的邮件，你觉得如何？', 'actions': ['reject', 'approve', 'edit']}
```

这次我们同意：

```Python
response = hitl_graph.invoke(
    Command(resume={"action": "approve"}),
    config=config,
)
print(response['messages'][-1].text)
if response.get('__interrupt__'):
    interrupt_info = response['__interrupt__'][0].value
    print(interrupt_info)
```

结果：

```Python
已经发给 Jane 了，语气轻松亲切一些：

> 简，
>
> 太好了，你能来我超开心！咖啡必须安排上 ☕
>
> 你具体啥时候到、哪几天有空？说个时间我好提前腾出来。
>
> 想你了，早点定下来～
>
> 虎哥

如果觉得哪里还想调整（比如更简洁或者更俏皮），跟我说，我再改一版发过去。另外小李那封关于周五会议改期的邮件还没回，需要处理的话告诉我。
```







### create\_agent揭秘

至此你可能会发现：手动构建的图和 `create_agent` 行为几乎一样。这不是巧合——**`create_agent`**** 底层就是用 StateGraph 构建的**。



> **代码对比**
> 
> 



```Python
# 你写的代码：
agent = create_agent(
    model="deepseek-chat",
    tools=[get_weather, calculate],
    system_prompt="你是一个有用的助手。",
    checkpointer=InMemorySaver(),
)

# 等同于底层手写的：
agent_graph = (
    StateGraph(MessagesState)
    .add_node("llm", llm_node)
    .add_node("tools", tool_node)
    .add_edge(START, "llm")
    .add_conditional_edges("llm", should_continue, ...)
    .add_edge("tools", "llm")
    .compile(checkpointer=InMemorySaver())
)
```



> **create\_agent 做了什么？**
> 
> 

|你的参数|底层转化|
|---|---|
|`model`|绑定到llm\_node中|
|`tools`|注册到tool\_node中，同时传给 llm\.bind\_tools\(\)|
|`system_prompt`|注入到llm\_node的SystemMessage|
|`middleware`|在llm\_node前后插入before\_model/after\_model钩子|
|`checkpointer`|传给 graph\.compile\(checkpointer=\.\.\.\)|
|`state_schema`|传给 StateGraph\(YourState\)|





> **什么时候用哪种？**
> 
> 

|场景|推荐方式|
|---|---|
|标准工具调用Agent|`create_agent`|
|需要自定义Middleware|`create_agent` \+ Middleware|
|RAG、简单检索问答|`create_agent` \+ Middleware|
|多步骤流水线（检索→分析→总结）|手动StateGraph|
|条件分支（审批→执行/驳回）|手动StateGraph|
|并行执行（同时调用多个工具/模型）|手动StateGraph|
|复杂循环（多轮推理直到满足条件）|手动StateGraph|
|子流程嵌套|手动StateGraph|



**原则**：能用 `create_agent` 解决的先用它，需要自定义控制流时再用手动Graph。两者不是互斥的——你可以在Graph中嵌套 `create_agent` 作为子节点。

## 相关资料

- [79 带模型调用的工作流](../p5%20LangGraph/79-82%20Agent/79%20%E5%B8%A6%E6%A8%A1%E5%9E%8B%E8%B0%83%E7%94%A8%E7%9A%84%E5%B7%A5%E4%BD%9C%E6%B5%81/79%20%E5%B8%A6%E6%A8%A1%E5%9E%8B%E8%B0%83%E7%94%A8%E7%9A%84%E5%B7%A5%E4%BD%9C%E6%B5%81.md)
- [80 消息历史state](../p5%20LangGraph/79-82%20Agent/80%20%E6%B6%88%E6%81%AF%E5%8E%86%E5%8F%B2state/80%20%E6%B6%88%E6%81%AF%E5%8E%86%E5%8F%B2state.md)
- [81 会话记忆](../p5%20LangGraph/79-82%20Agent/81%20%E4%BC%9A%E8%AF%9D%E8%AE%B0%E5%BF%86/81%20%E4%BC%9A%E8%AF%9D%E8%AE%B0%E5%BF%86.md)
- [82 工具调用](../p5%20LangGraph/79-82%20Agent/82%20%E5%B7%A5%E5%85%B7%E8%B0%83%E7%94%A8/82%20%E5%B7%A5%E5%85%B7%E8%B0%83%E7%94%A8.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
