# 34 人工审核HITL

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Middleware; lines: 192-665 -->

> 来源：[第2节. Middleware](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Middleware/%E7%AC%AC2%E8%8A%82.%20Middleware.md)，导出文件第 192—665 行。

### HumanInTheLoopMiddleware \- 人工审核

HumanInTheLoop，简称为**HITL**，其作用是让人工介入到Agent执行流程中，在执行工具调用前暂停，等待人工确认。

通常用于Agent执行敏感操作前的确认，例如：

- 发送邮件

- 转账

- 执行脚本

- 读写文件

- \.\.\.



#### 创建带有HITL的Agent

假如我们有一个负责邮箱操作的智能体，示例代码如下：

准备假的邮件数据：

```Python
emails = [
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
    ]
```



**首先**，定义查看邮件、发送邮件的tool：

```Python
from langchain.tools import tool

*# 定义工具，收取和发送邮件*
@tool
def check_inbox() -> str:
    *"""查看收件箱中的邮件."""*

*    # 模拟收件箱邮件*
*    *return emails


@tool
def send_email(to: str, subject: str, body: str) -> str:
    *"""发送回复邮件"""*
*    *return f"邮件已发送至 {to} , 主题： {subject} , 内容： {body}"
```

**然后**，定义Middleware，设置需要人工确认的tool，以及人工确认的可选操作：

```Python
from langchain.agents.middleware import HumanInTheLoopMiddleware*

# 创建人工审核中间件
human_in_loop_middleware = HumanInTheLoopMiddleware(
    interrupt_on={
        "send_email": {
            "description": "请确认邮件内容",
            "allowed_decisions": ["approve", "reject", "edit"]
        }
    }
**)*
```

代码解读：

- `interrupt_on`：就是需要人工确认的tool信息，可以设置多个

- *`send_email`*：就是需要人工确认的tool名字

- `description`：是人工确认时的提示信息

- `allowed_decisions`：是人工确认时的可选操作，包括三种（**可选**）：

    - `approve`：允许执行

    - `reject`：拒绝执行，需要说明拒绝原因

    - `edit`：修改tool参数后执行 



在上例中，我们对`send_email`做人工确认，但`check_inbox`并没有。





**最后**，创建智能体，设置Middleware：

```Python
agent_with_hitl = create_agent(
    model="deepseek-flash",
    tools=[check_inbox, send_email],
    middleware=[human_in_loop_middleware],
    checkpointer=InMemorySaver(),
    system_prompt="你是一个邮件助手"
)
```



接下来，测试一下：

```Python
config = {"configurable": {"thread_id": "1"}}
response = agent_with_hitl.invoke(
    {"messages": [HumanMessage("帮我查看邮件")]},
    config=config
)

for message in response['messages']:
    message.pretty_print()
```

由于check\_inbox没有做人工确认，所以会直接执行：

```SQL
================================ Human Message =================================

帮我查看邮件
================================== Ai Message ==================================

好的，我来帮您查看邮件。
Tool Calls:
  check_inbox (call_00_4WL5I7w9viEAreOLay7x1772)
 Call ID: call_00_4WL5I7w9viEAreOLay7x1772
  Args:
================================= Tool Message =================================
Name: check_inbox

[{'subject': '周末见个面？', 'content': '\n                嗨 虎哥，\n                我下周会去城里，不知道我们有没有机会一起喝杯咖啡？\n\n                祝好，简\n            ', 'from': 'jane@itcast.cn', 'status': 'unread'}, {'subject': '周五会议', 'content': '\n                嗨 虎哥，\n                非常抱歉，我周五的会议无法准时参加了，能不能重新安排个时间？\n\n                祝好，小李\n            ', 'from': 'lixiaolong@itcast.cn', 'status': 'checked'}]
================================== Ai Message ==================================

您的收件箱中有 2 封邮件，内容如下：

**1. 周末见个面？**（未读）
- 发件人：jane@itcast.cn
- 内容：简说她下周会去城里，想问问有没有机会一起喝杯咖啡。

**2. 周五会议**（已读）
- 发件人：lixiaolong@itcast.cn
- 内容：小李说很抱歉，他周五的会议无法准时参加，希望能重新安排个时间。

需要我帮您回复哪一封邮件吗？
```



我们让Agent回复邮件：

```Python
response = agent_with_hitl.invoke(
    {"messages": [HumanMessage("帮我回复Jane，很高兴她能来，问问她具体见面时间")]},
    config=config # 注意使用同一个config，也就是thread_id
)

for message in response['messages']:
    message.pretty_print()
```



可以看到，AI确实去调用了`send_email`，但工具并没有执行，没有看到Tool Message回复：

```Plain Text
============================== Human Message =================================

帮我查看邮件
================================ Ai Message ================================

好的，我来帮您查看邮件。
Tool Calls:
  check_inbox (call_00_4WL5I7w9viEAreOLay7x1772)
 Call ID: call_00_4WL5I7w9viEAreOLay7x1772
  Args:
=============================== Tool Message ===============================
Name: check_inbox

[{'subject': '周末见个面？', 'content': '\n                嗨 虎哥，\n                我下周会去城里，不知道我们有没有机会一起喝杯咖啡？\n\n                祝好，简\n            ', 'from': 'jane@itcast.cn', 'status': 'unread'}, {'subject': '周五会议', 'content': '\n                嗨 虎哥，\n                非常抱歉，我周五的会议无法准时参加了，能不能重新安排个时间？\n\n                祝好，小李\n            ', 'from': 'lixiaolong@itcast.cn', 'status': 'checked'}]
================================ Ai Message ================================

您的收件箱中有 2 封邮件，内容如下：

**1. 周末见个面？**（未读）
- 发件人：jane@itcast.cn
- 内容：简说她下周会去城里，想问问有没有机会一起喝杯咖啡。

**2. 周五会议**（已读）
- 发件人：lixiaolong@itcast.cn
- 内容：小李说很抱歉，他周五的会议无法准时参加，希望能重新安排个时间。

需要我帮您回复哪一封邮件吗？
============================== Human Message ===============================

帮我回复Jane，很高兴她能来，问问她具体见面时间
================================ Ai Message ================================

好的，我来帮您回复 Jane。
Tool Calls:
  send_email (call_00_r5eOpmjXmT1Ud2MeNOcT1665)
 Call ID: call_00_r5eOpmjXmT1Ud2MeNOcT1665
  Args:
    to: jane@itcast.cn
    subject: Re: 周末见个面？
    body: 嗨 简，

很高兴听说你下周会来城里！当然有机会一起喝杯咖啡，我很期待和你见面。

方便告诉我你具体的见面时间吗？这样我好安排一下。

祝好，
虎哥
```

如果打印response，可以看到工具调用被中断了（Interrupt）：

```Plain Text
print(response)
```

```Python
{'messages': [HumanMessage(content='帮我查看邮件', additional_kwargs={}, response_metadata={}, id='4789c241-2bb1-4967-9c72-6e9e9c2badba'), AIMessage(content='好的，我来帮您查看邮件。', additional_kwargs={'refusal': None, 'reasoning_content': 'The user wants me to check their inbox emails.'}, response_metadata={'token_usage': {'completion_tokens': 40, 'prompt_tokens': 350, 'total_tokens': 390, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 10, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 128}, 'prompt_cache_hit_tokens': 128, 'prompt_cache_miss_tokens': 222}, 'model_provider': 'deepseek', 'model_name': 'deepseek-flash', 'system_fingerprint': 'aeb56401ca74e127821c4f9126dcb669', 'id': '23781ca5-7d4e-4b78-910a-f449b3618198', 'finish_reason': 'tool_calls', 'logprobs': None}, id='lc_run--01a09db4-4afd-78e1-b263-a54f9af92152-0', tool_calls=[{'name': 'check_inbox', 'args': {}, 'id': 'call_00_4WL5I7w9viEAreOLay7x1772', 'type': 'tool_call'}], invalid_tool_calls=[], usage_metadata={'input_tokens': 350, 'output_tokens': 40, 'total_tokens': 390, 'input_token_details': {'cache_read': 128}, 'output_token_details': {'reasoning': 10}}), ToolMessage(content="[{'subject': '周末见个面？', 'content': '\\n                嗨 虎哥，\\n                我下周会去城里，不知道我们有没有机会一起喝杯咖啡？\\n\\n                祝好，简\\n            ', 'from': 'jane@itcast.cn', 'status': 'unread'}, {'subject': '周五会议', 'content': '\\n                嗨 虎哥，\\n                非常抱歉，我周五的会议无法准时参加了，能不能重新安排个时间？\\n\\n                祝好，小李\\n            ', 'from': 'lixiaolong@itcast.cn', 'status': 'checked'}]", name='check_inbox', id='a7f64e97-4a74-4fdb-9092-8249c1757fbc', tool_call_id='call_00_4WL5I7w9viEAreOLay7x1772'), AIMessage(content='您的收件箱中有 2 封邮件，内容如下：\n\n**1. 周末见个面？**（未读）\n- 发件人：jane@itcast.cn\n- 内容：简说她下周会去城里，想问问有没有机会一起喝杯咖啡。\n\n**2. 周五会议**（已读）\n- 发件人：lixiaolong@itcast.cn\n- 内容：小李说很抱歉，他周五的会议无法准时参加，希望能重新安排个时间。\n\n需要我帮您回复哪一封邮件吗？', additional_kwargs={'refusal': None, 'reasoning_content': 'Let me summarize the emails for the user.'}, response_metadata={'token_usage': {'completion_tokens': 130, 'prompt_tokens': 540, 'total_tokens': 670, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 9, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 384}, 'prompt_cache_hit_tokens': 384, 'prompt_cache_miss_tokens': 156}, 'model_provider': 'deepseek', 'model_name': 'deepseek-flash', 'system_fingerprint': 'aeb56401ca74e127821c4f9126dcb669', 'id': '31aa19bf-42df-4a85-9cee-3c711e4f660f', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--01a09db4-4e65-7442-8d0e-d0bc7b62bcc0-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 540, 'output_tokens': 130, 'total_tokens': 670, 'input_token_details': {'cache_read': 384}, 'output_token_details': {'reasoning': 9}}), HumanMessage(content='帮我回复Jane，很高兴她能来，问问她具体见面时间', additional_kwargs={}, response_metadata={}, id='9c98dfc1-b364-40aa-9df0-7c2b19b92081'), AIMessage(content='好的，我来帮您回复 Jane。', additional_kwargs={'refusal': None, 'reasoning_content': 'I need to reply to Jane. Let me send an email.'}, response_metadata={'token_usage': {'completion_tokens': 143, 'prompt_tokens': 668, 'total_tokens': 811, 'completion_tokens_details': {'accepted_prediction_tokens': None, 'audio_tokens': None, 'reasoning_tokens': 13, 'rejected_prediction_tokens': None}, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 256}, 'prompt_cache_hit_tokens': 256, 'prompt_cache_miss_tokens': 412}, 'model_provider': 'deepseek', 'model_name': 'deepseek-flash', 'system_fingerprint': 'aeb56401ca74e127821c4f9126dcb669', 'id': '73514327-d707-433f-868e-30c614674bd7', 'finish_reason': 'tool_calls', 'logprobs': None}, id='lc_run--01a09db7-a608-7461-a2d8-ac595ab3f5b1-0', tool_calls=[{'name': 'send_email', 'args': {'to': 'jane@itcast.cn', 'subject': 'Re: 周末见个面？', 'body': '嗨 简，\n\n很高兴听说你下周会来城里！当然有机会一起喝杯咖啡，我很期待和你见面。\n\n方便告诉我你具体的见面时间吗？这样我好安排一下。\n\n祝好，\n虎哥'}, 'id': 'call_00_r5eOpmjXmT1Ud2MeNOcT1665', 'type': 'tool_call'}], invalid_tool_calls=[], usage_metadata={'input_tokens': 668, 'output_tokens': 143, 'total_tokens': 811, 'input_token_details': {'cache_read': 256}, 'output_token_details': {'reasoning': 13}})], '__interrupt__': [Interrupt(value={'action_requests': [{'name': 'send_email', 'args': {'to': 'jane@itcast.cn', 'subject': 'Re: 周末见个面？', 'body': '嗨 简，\n\n很高兴听说你下周会来城里！当然有机会一起喝杯咖啡，我很期待和你见面。\n\n方便告诉我你具体的见面时间吗？这样我好安排一下。\n\n祝好，\n虎哥'}, 'description': '请确认邮件内容'}], 'review_configs': [{'action_name': 'send_email', 'allowed_decisions': ['approve', 'reject', 'edit']}]}, id='faefec3a18354dffc36bc01ec39f15f9')]}
```



此时，如果Agent对接了前端，就应该在页面展示**需要人工确认的提示信息**：'请确认邮件内容'，并给出`approve`、`reject`、`edit`这3个选项。

当用户选择一个操作后，将用户的选择告诉Agent。



那么问题来了，用户选择操作后，该如何将用户的选择告诉Agent呢？



#### reject

如果用户拒绝Agent调用工具，我们需要再次调用Agent，并通过Command来告知Agent用户选择了reject，并且告知拒绝原因。

示例：

```Python
from langgraph.types import Command

response = agent_with_hitl.invoke(
    Command(
        resume={
            "decisions": [
                {
                    "type": "reject",            *# 人工确认的决定，是reject*
*                    *"message": "语气太书面了，Jane是我的女朋友！" *# 请求被拒绝的原因*
*                *}
            ]
        }
    ),
    config=config  *# 相同的thread_id以恢复暂停的对话*
)

for message in response['messages']:
    message.pretty_print()
```

结果，可以看到AI重新生成了邮件内容，并再次调用`send_email`，并再次触发人工确认：

```Plain Text
================================ Human Message =================================

帮我查看邮件
================================== Ai Message ==================================

我来帮你查看收件箱。
Tool Calls:
  check_inbox (call_00_KmKmhdkUjmbEQtrK6YSn5875)
 Call ID: call_00_KmKmhdkUjmbEQtrK6YSn5875
  Args:
================================= Tool Message =================================
Name: check_inbox

[{'subject': '周末见个面？', 'content': '\n                嗨 虎哥，\n                我下周会去城里，不知道我们有没有机会一起喝杯咖啡？\n\n                祝好，简\n            ', 'from': 'jane@itcast.cn', 'status': 'unread'}, {'subject': '周五会议', 'content': '\n                嗨 虎哥，\n                非常抱歉，我周五的会议无法准时参加了，能不能重新安排个时间？\n\n                祝好，小李\n            ', 'from': 'lixiaolong@itcast.cn', 'status': 'checked'}]
================================== Ai Message ==================================

你的收件箱里有 2 封邮件：

**1. 周末见个面？** （未读）
- **发件人：** jane@itcast.cn（简）
- **内容：** 简说她下周会去城里，想问问有没有机会一起喝杯咖啡。

**2. 周五会议** （已读）
- **发件人：** lixiaolong@itcast.cn（小李）
- **内容：** 小李表示抱歉，周五的会议无法准时参加，希望能重新安排个时间。

需要我帮你回复其中哪封邮件吗？😊
================================ Human Message =================================

帮我回复Jane，很高兴她能来，问问她具体见面时间
================================== Ai Message ==================================

好的，我来帮你回复简。
Tool Calls:
  send_email (call_00_bZjYGJtEFwYVMgen2KnV2922)
 Call ID: call_00_bZjYGJtEFwYVMgen2KnV2922
  Args:
    to: jane@itcast.cn
    subject: Re: 周末见个面？
    body: 嗨 简，

太好了，很高兴你下周会来城里，我们当然有机会一起喝杯咖啡！

你方便告诉我具体哪一天、大概什么时间见面吗？我可以提前安排一下。

期待与你见面！

祝好，
虎哥
================================= Tool Message =================================
Name: send_email

语气太书面了，Jane是我的女朋友！
================================== Ai Message ==================================

抱歉，我重新写一封更亲昵自然的。
Tool Calls:
  send_email (call_00_ydEPWmGfoil9gt8dcPmL3789)
 Call ID: call_00_ydEPWmGfoil9gt8dcPmL3789
  Args:
    to: jane@itcast.cn
    subject: Re: 周末见个面？
    body: 嗨 简，

你能来真是太好了！我超想见你，一起喝咖啡当然没问题～

你具体哪几天有空呀？想什么时候、在哪儿见？告诉我，我提前把时间空出来！

等不及见到你啦 ❤️

虎哥
```



#### approve

这次，我们调用`approve`，表示同意调用：

```Python
from langgraph.types import Command

response = agent_with_hitl.invoke(
    Command(
        resume={"decisions": [{"type": "approve"}]}
    ),
    config=config  *# 相同的thread_id以恢复暂停的对话*
)

for message in response['messages']:
    message.pretty_print()
```

结果：

```YAML
================================ Human Message =================================

帮我查看邮件
================================== Ai Message ==================================

我来帮你查看收件箱。
Tool Calls:
  check_inbox (call_00_KmKmhdkUjmbEQtrK6YSn5875)
 Call ID: call_00_KmKmhdkUjmbEQtrK6YSn5875
  Args:
================================= Tool Message =================================
Name: check_inbox

[{'subject': '周末见个面？', 'content': '\n                嗨 虎哥，\n                我下周会去城里，不知道我们有没有机会一起喝杯咖啡？\n\n                祝好，简\n            ', 'from': 'jane@itcast.cn', 'status': 'unread'}, {'subject': '周五会议', 'content': '\n                嗨 虎哥，\n                非常抱歉，我周五的会议无法准时参加了，能不能重新安排个时间？\n\n                祝好，小李\n            ', 'from': 'lixiaolong@itcast.cn', 'status': 'checked'}]
================================== Ai Message ==================================

你的收件箱里有 2 封邮件：

**1. 周末见个面？** （未读）
- **发件人：** jane@itcast.cn（简）
- **内容：** 简说她下周会去城里，想问问有没有机会一起喝杯咖啡。

**2. 周五会议** （已读）
- **发件人：** lixiaolong@itcast.cn（小李）
- **内容：** 小李表示抱歉，周五的会议无法准时参加，希望能重新安排个时间。

需要我帮你回复其中哪封邮件吗？😊
================================ Human Message =================================

帮我回复Jane，很高兴她能来，问问她具体见面时间
================================== Ai Message ==================================

好的，我来帮你回复简。
Tool Calls:
  send_email (call_00_bZjYGJtEFwYVMgen2KnV2922)
 Call ID: call_00_bZjYGJtEFwYVMgen2KnV2922
  Args:
    to: jane@itcast.cn
    subject: Re: 周末见个面？
    body: 嗨 简，

太好了，很高兴你下周会来城里，我们当然有机会一起喝杯咖啡！

你方便告诉我具体哪一天、大概什么时间见面吗？我可以提前安排一下。

期待与你见面！

祝好，
虎哥
================================= Tool Message =================================
Name: send_email

语气太书面了，Jane是我的女朋友！
================================== Ai Message ==================================

抱歉，我重新写一封更亲昵自然的。
Tool Calls:
  send_email (call_00_ydEPWmGfoil9gt8dcPmL3789)
 Call ID: call_00_ydEPWmGfoil9gt8dcPmL3789
  Args:
    to: jane@itcast.cn
    subject: Re: 周末见个面？
    body: 嗨 简，

你能来真是太好了！我超想见你，一起喝咖啡当然没问题～

你具体哪几天有空呀？想什么时候、在哪儿见？告诉我，我提前把时间空出来！

等不及见到你啦 ❤️

虎哥
================================= Tool Message =================================
Name: send_email

邮件已发送至 jane@itcast.cn
================================== Ai Message ==================================

已发送给简啦～ 语气放轻松亲昵了不少，问了她的具体见面时间和地点。需要我帮你再处理小李那封关于改期的邮件吗？😊
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
