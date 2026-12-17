# 35 自定义Middleware

本次整理 2026-12-11（北京时间）。相关学习记录日期 2026-12-10。

来源　[原笔记](35%20%E8%87%AA%E5%AE%9A%E4%B9%89Middleware.md) · [原练习](35%20%E8%87%AA%E5%AE%9A%E4%B9%89Middleware.py)。

同目录原练习为空。代码和结果依据原笔记及下列 Notebook 的保存证据。
> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Middleware; lines: 666-916 -->

> 来源：[第2节. Middleware](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Middleware/%E7%AC%AC2%E8%8A%82.%20Middleware.md)，导出文件第 666—916 行。

## 自定义中间件

除了使用预置中间件，我们还可以利用LangChain提供的hook创建完全自定义的中间件。


![第 35 节配图 image.png](image.png)

**图中文字（image.png）**

Node-style 有 before_agent、before_model、after_model、after_agent，wrap-style 有 wrap_model_call 与 wrap_tool_call。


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


![第 35 节配图 image-2.png](image-2.png)

**图中文字（image-2.png）**

统计次数先定义继承 AgentState 的 CustomState，并声明 model_call_count: int。下方代码块给出转写。


```Python

*# 1.定义自定义state，记录模型调用次数*
class CustomState(AgentState):
    *"""扩展Agent状态，添加自定义字段"""*
*    *model_call_count: int  *# 模型调用次数*


```


![第 35 节配图 image-1.png](image-1.png)

**图中文字（image-1.png）**

@after_model(state_schema=CustomState) 修饰 increment_counter，从 state.get("model_call_count", 0) 读取旧值，返回加 1 的更新字典。下方代码块给出转写。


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








**补充（参考课程资料）**　Notebook 第 28–30 格保存 after_model 计数输出。VS Code 对导入的 AgentMiddleware 按 F12 到 langchain/agents/middleware/types.py，再 Ctrl+Shift+O 查当前文件符号，也可展开大纲。课上 PyCharm 用 Ctrl+F12 打开 File Structure。after_model(state_schema=...) 是带参装饰器入口，AgentMiddleware.after_model(self, state, runtime) 是类式钩子，aafter_model 是异步版本。

### wrap\-style装饰器

![第 35 节配图 image-3.png](image-3.png)

**图中文字（image-3.png）**

wrap_model_call 示例将 handler(request) 放入 range(3) 循环，成功即返回，第三次失败重新抛出。截图尾部 return None 不可达。

~~~python
for attempt in range(3):
    try:
        return handler(request)
    except Exception:
        if attempt == 2:
            raise
~~~


- Wrap\-style hooks：环绕model或tool调用的中间件，包括：

    - wrap\_model\_call

    - wrap\_tool\_call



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




**补充（参考课程资料）**　图与源笔记的循环总共最多调用 3 次，分别是首次尝试与最多两次重试。成功立即返回，第三次失败时裸 `raise` 把正在处理的异常原样交回调用方，所以循环后的 `return None` 没有正常执行路径，并且与 `ModelResponse` 返回类型冲突。计数日志中第一条写的是第一次实际重试，最后一个失败交给调用方。`after_model` 计数的是模型节点完成次数，环绕钩子内的底层请求次数应另算。

本次重新核对的 [2.2_Middleware.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.2_Middleware.ipynb) 第 32 格把模型名改成了用于演示报错的 `deepseek-X`。第 33 格保存了三次失败日志及末次 `BadRequestError`，与前版记录的 Notebook 快照已不同。无效模型名属于配置错误，实际请求时应核对名称；暂时性超时和可恢复限流可考虑有间隔的重试。

完整示例见 [Python 优化版](35%20%E8%87%AA%E5%AE%9A%E4%B9%89Middleware-%E4%BC%98%E5%8C%96%E7%89%88.py)。

```python
"""来自 2.2_Middleware.ipynb 第 32 格。配套：35 自定义Middleware-优化版.md。

同目录原 .py 是空占位。把 retry_model 加入 create_agent 的 middleware 即可使用。
"""
from collections.abc import Callable

from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call


MAX_ATTEMPTS = 3


@wrap_model_call
def retry_model(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    """最多调用三次，同步重试练习。"""
    # 原第 32 格在 except 内判断末次并裸 raise，循环后仍写 return None。
    # 前两次捕获后继续，最后一次直接调用，让异常原样向上传递。
    # retry_number 从 1 开始表示即将进行的第几次重试。只记录实际会执行的重试。
    for retry_number in range(1, MAX_ATTEMPTS):
        try:
            return handler(request)
        except Exception as error:
            print(f"第 {retry_number} 次重试，失败类型为 {type(error).__name__}")

    return handler(request)
```

**验证**　用替身 handler 分别覆盖首轮成功、第三次成功与连续三次失败，最后一次异常对象保持一致。日志只含类型，避免把服务响应与输入一并打印。课件仍保留原图和原例供对照。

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

## 离线复习

在假模型上注册计数钩子，两次调用复用同一 thread_id 检查 model_call_count 依次为 1、2，再换一条线程应从 1 开始。课程例的 class 继承写法与装饰器写法可分别注册验证。

## 参考与补漏

本次核对主题为节点钩子、类式中间件、wrap 调用与重试。Video2Book 是独立整理来源，分集和本地课节编号可能不同。

- 模块 04　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B004_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9704_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5%E3%80%81Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86%E6%9E%B6%E6%9E%84_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- [2.2_Middleware.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.2_Middleware.ipynb)
- [自定义中间件](https://docs.langchain.com/oss/python/langchain/middleware/custom)
