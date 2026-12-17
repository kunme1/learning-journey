# 35 自定义Middleware

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Middleware; lines: 666-916 -->

> 来源：[第2节. Middleware](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Middleware/%E7%AC%AC2%E8%8A%82.%20Middleware.md)，导出文件第 666—916 行。

## 自定义中间件

除了使用预置中间件，我们还可以利用LangChain提供的hook创建完全自定义的中间件。

![alt text](image.png)

根据hook的种类，中间件可以分为两类：

- Node\-style hooks：在具体某个节点执行的中间件，包含：

    - before\_agent

    - before\_model

    - after\_model

    - after\_agent

- Wrap\-style hooks：环绕model或tool调用的中间件，包括：

    - wrap\_model\_call

    - wrap\_tool\_call

为了便于开发中间件，LangChain为每一种hook都提供了装饰器，我们只要定义函数并使用装饰器标记即可快速开发中间件。



### node\-style装饰器

- Node\-style hooks：在具体某个节点执行的中间件，包含：

    - before\_agent

    - before\_model

    - after\_model

    - after\_agent



例如，我们要实现模型调用计数功能，之前利用tool来统计增加了很多次tool调用，浪费token，而且也不太方便。利用中间件就优雅很多。我们可以在每次调用模型后\(**after\_model**\)记录模型调用次数。



做法是定义函数，并用`@after_model`装饰器来装饰该函数，但要注意，**函数的参数和返回值必须严格按照下面的示例**：

```Python
from langgraph.runtime import Runtime
from langchain.agents import AgentState
from langchain.agents.middleware import after_model

```

![alt text](image-2.png)

```Python

*# 1.定义自定义state，记录模型调用次数*
class CustomState(AgentState):
    *"""扩展Agent状态，添加自定义字段"""*
*    *model_call_count: int  *# 模型调用次数*


```

![alt text](image-1.png)

```Python

*# 2.定义中间件*
@after_model(state_schema=CustomState)
def increment_counter(
    state: CustomState,
    runtime: Runtime
):

    *# 读取State中的count值*
*    *current_count = state.get("model_call_count", 0)
    *# 返回dict，其中的key/value是要更新的State值*
*    *return {"model_call_count": current_count + 1}
```

测试：

```Python
*# 创建智能体，设置middleware
agent = create_agent(
    model="deepseek-chat",
    middleware=[increment_counter],
    checkpointer=InMemorySaver()
)
config = {"configurable": {"thread_id": "1"}}

# 调用智能体
response = agent.invoke(
    {"messages": [HumanMessage("Hello")],},
    config
)

**print(response)*
```

结果：

```Python
{'messages': [HumanMessage(content='Hello', additional_kwargs={}, response_metadata={}, id='f333c2ff-d50b-452c-941b-adb1c69812f6'), AIMessage(content='你好！有什么可以帮你的吗？😊', additional_kwargs={'refusal': None}, response_metadata={'token_usage': {'completion_tokens': 10, 'prompt_tokens': 5, 'total_tokens': 15, 'completion_tokens_details': None, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 0}, 'prompt_cache_hit_tokens': 0, 'prompt_cache_miss_tokens': 5}, 'model_provider': 'deepseek', 'model_name': 'deepseek-v4-flash', 'system_fingerprint': 'fp_058df29938_prod0820_fp8_kvcache_20260402', 'id': 'fc0a7204-aafb-44f2-89a0-c516096134b1', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--019dbe9e-f818-7b82-86ab-dd39577897b2-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 5, 'output_tokens': 10, 'total_tokens': 15, 'input_token_details': {'cache_read': 0}, 'output_token_details': {}})], 'model_call_count': 1}
```







### wrap\-style装饰器

- Wrap\-style hooks：环绕model或tool调用的中间件，包括：

    - wrap\_model\_call

    - wrap\_tool\_call

![alt text](image-3.png)

例如，我们来定义一个可以在调用模型时失败重试的中间件，最大重试次数为3次。那就可以使用`@wrap_model_call`，在模型调用时做出判断，如果失败则重试，重试此时超过3次则结束。



同样的，被`@wrap_model_call`装饰的函数，其参数和返回值必须严格按照下面的格式：

```Python
from langchain.agents.middleware import (
    wrap_model_call,
    ModelRequest,
    ModelResponse,
)
from typing import Any, Callable


@wrap_model_call
def retry_model(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    for attempt in range(3):
        try:
            return handler(request) # 这一步就是调用模型
        except Exception as e:
            print(f"Retry {attempt + 1}/3 after error: {e}")
            if attempt == 2:
                raise
    return None


agent = create_agent(
    model="deepseek-chat",
    middleware=[retry_model]
)
```



测试：

```Python
config = {"configurable": {"thread_id": "1"}}

*# 调用智能体，并初始化state*
response = agent.invoke(
    {"messages": [HumanMessage("Hello")]},
    config,
)

print(response)
```



### 类装饰器

对于需要同时用到多个hooks的更复杂的中间件逻辑，我们还可以使用自定义类继承AgentMiddleware的方式来创建中间件。

例如，一个用来记录日志的中间件，要在模型调用、工具调用前后记录日志：

```Python
from langchain.agents.middleware import AgentMiddleware
from langchain.agents.middleware.types import ModelCallResult, ToolCallRequest
from langgraph.types import Command


class LoggingMiddleware(AgentMiddleware):

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelCallResult:
        try:
            print(f"\n=======About to call model with {len(request.messages)} messages=======")
            return handler(request)
        except Exception as e:
            print(f"\n=======[错误]: {str(e)}=======")
            return AIMessage("调用模型失败，请重试~")

    def wrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], ToolMessage | Command],
    ) -> ToolMessage | Command:
        print(f"\n=======调用工具: {request.tool_call['name']}=======")
        print(f"\n=======参数: {request.tool_call['args']}=======")
        try:
            result = handler(request)
            print("\n=======工具调用成功！=======")
            return result
        except Exception as e:
            print(f"\n=======工具调用失败: {e}=======")
            raise


@tool
def get_weather(location: str):
    *"""查询指定城市的天气信息"""*
*    *return f"Current weather in {location} is sunny, 25℃."


agent = create_agent(
    model="deepseek-chat",
    middleware=[LoggingMiddleware()],
    tools=[get_weather],
)

for chunk, metadata in agent.stream(
    {"messages": [HumanMessage("杭州今天天气如何？")]},
    stream_mode="messages"
):
    if chunk and chunk.content:
        print(chunk.content, end="", flush=True)
```

运行结果：

```SQL

=======About to call model with 1 messages=======
好的，我来查询一下杭州今天的天气情况。
=======调用工具: get_weather=======

=======参数: {'location': '杭州'}=======

=======工具调用成功！=======
Current weather in 杭州 is sunny, 25℃.
=======About to call model with 3 messages=======
杭州今天天气晴朗，气温 **25℃**，非常适合外出活动哦！🌞 注意适当防晒～
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
