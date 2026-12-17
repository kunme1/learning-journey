# 29 Context

本次整理 2026-12-11（北京时间）。相关学习记录日期 2026-12-10。

来源　[原笔记](29%20Context.md) · [原练习](29%20Context.py)。
> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节. Runtime; lines: 1-195 -->

> 来源：[第1节. Runtime](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20Runtime/%E7%AC%AC1%E8%8A%82.%20Runtime.md)，导出文件第 1—195 行。

## 第1节\. Runtime

![第 29 节配图 image.png](image.png)

**图中文字（image.png）**

| 概念 | 作用 | 读写 | 生命周期 |
| --- | --- | --- | --- |
| Context | 身份、配置、依赖 | 按只读使用 | 单次调用 |
| State | 保存执行中的动态数据 | 可更新 | 同一会话，可按 thread_id 保存 |
| Store | 保存跨会话复用的数据 | 可读写 | 跨会话，持久性由存储后端决定 |

LangChain 的 `create_agent` 底层运行在 LangGraph Runtime 之上。Runtime 可以理解为 Agent 每次执行时拿到的“运行环境”，其中与数据管理最相关的三个部分是：

- `Context`：本次调用需要的静态身份和依赖。

- `State`：执行过程中不断变化的短期状态。

- `Store`：跨会话保存的长期数据。





学完本节，应该能够：



1. 根据“是否变化”和“存活多久”区分 Context、State、Store。

2. 理解 Runtime Context 与大模型上下文窗口不是同一个概念。

3. 使用 `context_schema` 声明 Context 的数据结构。

4. 在调用 Agent 时通过 `context=` 注入运行信息。

5. 在工具内部通过 `ToolRuntime` 读取 Context。

6. 判断哪些数据适合放入 Context，哪些不适合。





## 认识Runtime

Runtime是LangChain的Agent运行时对外暴露的对象，其中包含的核心数据有：

|概念|作用|读写|典型生命周期|典型内容|访问方式|
|---|---|---|---|---|---|
|Context|注入本次运行所需的身份、配置和依赖|只读|单次调用|user\_id、tenant\_id、权限、数据库连接|`runtime.context`|
|State|保存 Agent 执行中产生的动态数据|可读写|同一会话：同一thread\_id的多次调用|消息、步骤结果、计数器、业务流程状态|`runtime.state`|
|Store|保存跨会话需要复用的数据|可读写|跨会话；|用户偏好、长期记忆、历史资料|`runtime.store`|

判断数据放在哪里，可以连续问两个问题：

1. 这份数据在执行过程中会不会变化？不变化，优先考虑 Context。

2. 如果会变化，下一次会话还要不要使用？只在当前会话使用放 State，跨会话复用放 Store。



更多Runtime信息可以查看官方文档：[Runtime \- Docs by LangChain](https://docs.langchain.com/oss/python/langchain/runtime)



## Context（运行上下文）

![第 29 节配图 image-1.png](image-1.png)

**图中文字（image-1.png）**

调用方 → Runtime Context → 工具/中间件。工具从 runtime.context 按需读取，本次运行结束后可再次提供新值。

Runtime Context 是一种依赖注入机制：调用者在运行开始时把用户身份、租户信息、权限或外部服务连接传给 Agent，节点、中间件和工具在执行时再从 Runtime 读取。



它解决的是三个工程问题：

- 避免把用户 ID、数据库连接等信息硬编码进工具。

- 同一个 Agent 可以安全地服务不同用户和租户。

- 工具的业务参数只保留真正需要模型填写的内容。



Context 中的数据默认不会自动发给大模型；只有代码主动读取并把内容加入提示词或工具结果时，模型才会看到它。



例如，在系统中用户通常会先登录，然后访问agent，我们就可以把登录用户信息存入Context，在Agent内部的Middleware或Tool就能很方便的通过`runtime.context`获取用户信息。而这个用户信息并不会让模型看到，也不需要作为参数让模型传递，纯粹是Agent内部信息。



### 准备数据

下面，我们就以一个多租户的在线教育Agent系统为例，来演示Context的用法。


![第 29 节配图 image-2.png](image-2.png)

**图中文字（image-2.png）**

| 学校 ID | 学员 ID | 姓名 | 课程 |
| --- | --- | --- | --- |
| school_a | u001 | 虎哥 | LangChain 入门与实战 |
| school_a | u002 | 小明 | Java 开发入门 |
| school_b | u001 | 涛哥 | Python 入门 |
| school_b | u002 | 阿伟 | VibeCoding 实战 |

调用方传入身份，模型决定是否调用，工具按租户和学员查资料。


我们先准备一个字典，模拟一个多租户的在线教育项目数据库，其中的租户就是学校，user就是学员：

![第 29 节配图 image-3.png](image-3.png)

**图中文字（image-3.png）**

模拟数据库是学校 ID → 学员 ID → 姓名/课程的二层字典。图中 school_a/u001 的课程写作 LangChain 开发指南，与原脚本一致。

```Python
*# 字典key是租户tenant_id，字典value是租户对应的user信息，也是字典。user字典的key是user_id*
USER_DATABASE = {
    "school_a": {
        "u001": {"name": "虎哥", "course": "LangChain 开发指南"},
        "u002": {"name": "小明", "course": "Java开发入门"},
    },
    "school_b": {
        "u001": {"name": "涛哥", "course": "Python 入门"},
        "u002": {"name": "阿伟", "course": "VibeCoding 实战"},
    }
}
```



下面用“查询当前用户资料”演示 Context。模型只负责决定何时调用工具，不负责填写 `user_id` 和 `tenant_id`；工具从可信的 Runtime Context 中读取它们。



### 定义Context Schema

首先，我们需要约定Context的数据结构，这里要使用`@dataclass`来定义，省去定义`__init__`等魔法函数


![第 29 节配图 image-4.png](image-4.png)

**图中文字（image-4.png）**

@dataclass(frozen=True) 声明 UserContext，含 user_id: str 与 tenant_id: str。frozen 限制字段重新赋值。


示例代码：

```Python
from dataclasses import dataclass

*@dataclass(**frozen=True**)*
class UserContext:
    *"""Agent运行时上下文"""
    user_id: str
**    tenant_id: str*

```



说明：

定义UserContext类就是一个`context_schema` ，作用是给 Context 提供明确的数据结构。`frozen=True` 不是 LangChain 的硬性要求，但能表达“运行内不可修改”的设计意图。




**补充（参考课程资料）**　Notebook 第 5、7、9、11 格依次准备数据、Context 类型、工具和 Agent，第 13 格保存 tool call 及查询结果。工具 schema 没有这两个 ID，框架从 context 注入。模型可以看到工具放进 ToolMessage 的姓名及课程。租户身份应由实际应用的调用方确定。

### 在Tool中使用Context

在tool中，我们可以添加runtime参数，然后利用`runtime.context`来访问Context：

![第 29 节配图 image-5.png](image-5.png)

**图中文字（image-5.png）**

get_current_user_profile(runtime: ToolRuntime[UserContext]) 取 runtime.context，按两个 ID 查询 profile，再返回姓名和课程。

```Python
from langchain.tools import tool, ToolRuntime

@tool
def get_current_user_profile(runtime: ToolRuntime[UserContext]):
    *"""查询当前登录用户的资料。"""*

*    # 获取context*
*    *ctx= runtime.context

    *# 根据user_id和tenant_id获取用户信息*
*    *profile = USER_DATABASE.get(ctx.tenant_id, {}).get(ctx.user_id)
    
    return (
        f"姓名：{profile['name']}，"
        f"课程：{profile['course']}，"
    )
```



### 给Agent添加Context

在定义Agent时，需要指定我们创建好的Context：

![第 29 节配图 image-6.png](image-6.png)

**图中文字（image-6.png）**

create_agent 注册工具并用 context_schema=UserContext 声明依赖的类型。

```Python
*from langchain.agents import create_agent

# 创建Agent时指定context_schema
agent = create_agent(
    model="deepseek-flash",
    tools=[get_current_user_profile],
    context_schema=UserContext,  # 指定Context类型
    system_prompt="你是课程平台助手。需要用户资料时调用工具。"
**)*
```

调用Agent时，可以传递Context信息：

![第 29 节配图 image-7.png](image-7.png)

**图中文字（image-7.png）**

agent.invoke 通过 messages 传用户问题，通过 context=UserContext(...) 传两级 ID。

```Python
*from langchain.messages import HumanMessage

# 调用时通过Context传递用户信息
response = agent.invoke(
    {"messages": [HumanMessage("Hello, 帮我查询我正在学习的课程")]},
    context=UserContext(user_id="u001", tenant_id="school_a")
)

for message in response['messages']:
**    message.pretty_print()*
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->

![第 29 节配图 image-8.png](image-8.png)

**图中文字（image-8.png）**

用户提问 → Agent 判断 → 工具读 Context → 按租户查资料 → 返回结果给模型。

### 与第 36 节一起复习

本节的工具通过 `ToolRuntime[UserContext]` 读调用方提供的租户和用户信息。第 36 节的模型中间件接收 `ModelRequest[UserContext]`，通过 `request.runtime.context` 读取调用方提供的思考模式。两处的泛型写法描述类型，实际对象均从 `invoke(..., context=...)` 进入框架。对于带默认字段的 dataclass，显式构造实例才会填充字段默认值。若省略整份 context，访问属性前应先处理缺省值。

`ToolRuntime` 可同时提供工具所需的 `state`。第 36 节的模型环绕钩子通过 `request.state` 取状态，并通过 `request.runtime` 访问运行设施。课程环境的 `Runtime` 还声明 `execution_info`、`server_info`、`store` 和 `stream_writer` 等字段。运行设施的边界以对应版本为准。核对位置分别是 [2.1_Runtime.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.1_Runtime.ipynb) 第 7、9、11、13 格与 [2.2_Middleware.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.2_Middleware.ipynb) 第 38–40 格。前者第 13 格有课程查询输出，后者第 40 格有思考模式请求的保存结果。参阅 [36 动态修改模型请求参数](../../32-37%20Middleware/36%20%E5%8A%A8%E6%80%81%E4%BF%AE%E6%94%B9%E6%A8%A1%E5%9E%8B%E8%AF%B7%E6%B1%82%E5%8F%82%E6%95%B0/36%20%E5%8A%A8%E6%80%81%E4%BF%AE%E6%94%B9%E6%A8%A1%E5%9E%8B%E8%AF%B7%E6%B1%82%E5%8F%82%E6%95%B0-%E4%BC%98%E5%8C%96%E7%89%88.md) 的实现和离线校验。

## 原练习代码

~~~python
USER_DATABASE = {
    "school_a": {
        "u001": {"name": "虎哥", "course": "LangChain 开发指南"},
        "u002": {"name": "小明", "course": "Java开发入门"},
    },
    "school_b": {
        "u001": {"name": "涛哥", "course": "Python 入门"},
        "u002": {"name": "阿伟", "course": "VibeCoding 实战"},
    }
}

from dataclasses import dataclass


@dataclass(frozen=True)
class UserContext:
    """Agent运行时上下文"""

    user_id: str
    tenant_id: str

from langchain.tools import tool, ToolRuntime


@tool
def get_current_user_profile(runtime: ToolRuntime[UserContext]):
    """查询当前登录用户的资料。"""

    # 获取context
    ctx = runtime.context

    # 根据user_id和tenant_id获取用户信息
    profile = USER_DATABASE.get(ctx.tenant_id, {}).get(ctx.user_id)
    return (
        f"姓名: {profile['name']}, " # type: ignore
        f"课程: {profile['course']}, " # type: ignore
    )

from langchain.agents import create_agent

# 创建Agent时指定context_schema
agent = create_agent(
    model="deepseek-flash",
    tools=[get_current_user_profile],
    context_schema=UserContext,  # 指定Context类型
    system_prompt="你是课程平台助手。需要用户资料时调用工具。"
)

from langchain.messages import HumanMessage

# 调用时通过Context传递用户信息
response = agent.invoke(
    {"messages": [HumanMessage("帮我查询我正在学习的课程")]},
    context=UserContext(
        user_id="u001",
        tenant_id="school_a"
    )
)

print(f"<-------- 模型返回的结果: {response}")
~~~

原程序用两个 ID 穿过两层字典。原第 33–36 行在未知租户或用户时得到 None，继续取 name 会报 TypeError。优化版增加缺失分支并删除对应 type: ignore，命中时姓名、课程和标点保持一致。ctx 改为 context 表示运行上下文。frozen dataclass 的字段访问用点号，profile 是字典，用下标取键。

[可运行的 Python 优化版](29%20Context-%E4%BC%98%E5%8C%96%E7%89%88.py)

~~~python
"""原文件：29 Context.py
配套笔记：29 Context-优化版.md
直接执行会发起模型调用。工具查询逻辑可以独立离线验证。
"""
from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.messages import HumanMessage
from langchain.tools import ToolRuntime, tool


USER_DATABASE = {
    "school_a": {
        "u001": {"name": "虎哥", "course": "LangChain 开发指南"},
        "u002": {"name": "小明", "course": "Java开发入门"},
    },
    "school_b": {
        "u001": {"name": "涛哥", "course": "Python 入门"},
        "u002": {"name": "阿伟", "course": "VibeCoding 实战"},
    }
}

@dataclass(frozen=True)
class UserContext:
    """调用方提供的用户和租户标识。"""

    user_id: str
    tenant_id: str


@tool
def get_current_user_profile(runtime: ToolRuntime[UserContext]) -> str:
    """查询当前登录用户的资料。"""
    # 原第 30 行 ctx 即 context。完整名便于沿 runtime.context 追踪。
    context = runtime.context
    profile = USER_DATABASE.get(context.tenant_id, {}).get(context.user_id)
    # 原第 33–36 行在查询未命中时对 None 取下标。
    # 显式处理缺失；命中时保留原工具的姓名、课程与标点。
    if profile is None:
        return "未找到当前用户的资料。"
    return f"姓名: {profile['name']}, 课程: {profile['course']}, "


def main():
    agent = create_agent(
        model="deepseek-flash",
        tools=[get_current_user_profile],
        context_schema=UserContext,
        system_prompt="你是课程平台助手。需要用户资料时调用工具。",
    )
    response = agent.invoke(
        {"messages": [HumanMessage("帮我查询我正在学习的课程")]},
        context=UserContext(user_id="u001", tenant_id="school_a"),
    )
    print(f"<-------- 模型返回的结果: {response}")


if __name__ == "__main__":
    main()
~~~

## 参考与补漏

本次核对主题为状态、依赖读取与执行生命周期。Context 的具体字段以同课 Runtime Notebook 为准。Video2Book 是独立整理来源，分集和本地课节编号可能不同。

- 模块 04　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B004_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9704_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5%E3%80%81Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86%E6%9E%B6%E6%9E%84_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- [2.1_Runtime.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.1_Runtime.ipynb)
- [LangChain Runtime](https://docs.langchain.com/oss/python/langchain/runtime)
