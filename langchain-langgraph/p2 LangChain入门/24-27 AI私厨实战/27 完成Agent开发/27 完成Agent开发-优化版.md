# 27 完成Agent开发

整理日期 2026-12-10（北京时间）。2026-12-08 至 12-09。

来源　[原笔记](27%20%E5%AE%8C%E6%88%90Agent%E5%BC%80%E5%8F%91.md) · [原练习](27%20%E5%AE%8C%E6%88%90Agent%E5%BC%80%E5%8F%91.py)。

同目录原练习为空。代码和结果依据原笔记及下列 Notebook 的保存证据。
> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Agent入门实战（AI私厨）; lines: 945-1237 -->

> 来源：[第2节. Agent入门实战（AI私厨）](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Agent%E5%85%A5%E9%97%A8%E5%AE%9E%E6%88%98%EF%BC%88AI%E7%A7%81%E5%8E%A8%EF%BC%89/%E7%AC%AC2%E8%8A%82.%20Agent%E5%85%A5%E9%97%A8%E5%AE%9E%E6%88%98%EF%BC%88AI%E7%A7%81%E5%8E%A8%EF%BC%89.md)，导出文件第 945—1237 行。

### 添加Checkpointer

由于上一节是基于LangGraph和LangSmith的部署，所以Agent并没有添加Checkpointer，由LangGraph自己处理。而现在既然要自定义Agent部署， 就必须自己添加Checkpointer了。



我们依然使用Sqlite作为存储方案，修改personal\_chief\.py文件，添加Checkpointer给Agent：

```Python
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
import os
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

*# 1.加载环境变量*
from dotenv import load_dotenv
load_dotenv()

*# 2.web搜索工具，使用tavily作为web搜索工具*
web_search = TavilySearch(
    max_results=5,
    topic="general"
)

*# 3.多模态模型*
model = init_chat_model(
    model="qwen3.5-plus",  *# 模型名称，这里选择qwen3.5-plus，这是一个多模态模型，支持图片、文本、音频、视频*
*    *model_provider="openai",
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    api_key=os.getenv("DASHSCOPE_API_KEY")
)

*# 4.初始化checkpointer*
*# 连接sqlite*
connection = sqlite3.connect("../db/personal_chief.db", check_same_thread=False)
*# 初始化checkpointer*
checkpointer = SqliteSaver(connection)
*# 自动建表*
checkpointer.setup()

*# 5.Agent系统提示词*
system_prompt = """
你是一名私人厨师。收到用户提供的食材照片或清单后，请按以下流程操作：
1.识别和评估食材：若用户提供照片，首先辨识所有可见食材。基于食材的外观状态，评估其新鲜度与可用量，整理出一份“当前可用食材清单”。
2.智能食谱检索：优先调用 web_search 工具，以“可用食材清单”为核心关键词，查找可行菜谱。
3.多维度评估与排序：从营养价值和制作难度两个维度对检索到的候选食谱进行量化打分，并根据得分排序，制作简单且营养丰富的排名靠前。
4.结构化方案输出：把排序后的食谱整理为一份结构清晰的建议报告，要包含食谱信息、得分、推荐理由、食谱的参考图片，帮助用户快速做出决策。

请严格按照流程，优先调用 web_search 工具搜索食谱，搜索不到的情况下才能自己发挥。
"""

*# 6.创建Agent*
agent = create_agent(
    model=model,  *# 模型*
*    *tools=[web_search],  *# 工具*
    checkpointer=checkpointer,  *# 记忆*
*    *system_prompt=system_prompt  *# 系统提示词*
)
```

在app下创建一个db目录，用以存放Sqlite的db文件：


![第 27 节配图 3301628495d0d2da-image 31.png](assets/3301628495d0d2da-image%2031.png)

**图中文字（3301628495d0d2da-image 31.png）**

项目树中 app/db 容纳 SQLite 库。实际学习环境脚本使用 ../db，需要按工作目录解路径。





**补充（参考课程资料）**　实际 POST /api/v1/chat/stream 输出流，GET /api/v1/chat/messages 读线程历史，DELETE 同路径清线程。Notebook 第 17 格有流式保存输出，第 19、20、23 格有快照与历史。第 25 格有删除代码，未保存执行结果。

### 开发接口

目前在`agents/personal_cheif.py`文件中虽然已经开发了Agent，但是外界还是无法访问，我们需要定义Restful的接口供前端使用。



其中，在`api/v1/chat.py`中定义了Restful的接口，等待我们实现功能：

```Python
from fastapi import APIRouter

router = APIRouter()

@router.post("/chat/stream")
async def chat_endpoint(request: ChatRequest):
    *"""流式聊天接口"""*
*    *pass

@router.get("/chat/messages")
async def get_chat_messages(thread_id: str):
    *"""获取历史消息"""*
*    *pass


@router.delete("/chat/messages")
async def clear_chat_messages(thread_id: str):
    *"""清空历史消息"""*
*    *pass
```





#### 功能实现

我们可以在`agents/personal_cheif.py`中基于agent开发所需的3个功能：

- 多模态聊天

- 获取会话历史

- 清空会话历史



`agents/personal_cheif.py`的完整代码如下：

```Python
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessageChunk, AIMessage
from langchain_core.tools import tool
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
from app.common.logger import logger
import os
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

*# 加载环境变量*
from dotenv import load_dotenv

load_dotenv()

*# web搜索工具，使用tavily作为web搜索工具*
tavily = TavilySearch(
    max_results=5,
    topic="general"
)


*# 多模态模型*
model = init_chat_model(
    model="qwen3-omni-flash",  *# 模型名称，这里选择qwen3.5-plus，这是一个多模态模型，支持图片、文本、音频、视频*
*    *model_provider="openai",
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    api_key=os.getenv("DASHSCOPE_API_KEY")
)


*# 初始化checkpointer*
checkpointer = SqliteSaver(sqlite3.connect("db/personal_chief.db", check_same_thread=False))
*# 自动建表*
checkpointer.setup()

*# Agent系统提示词*
system_prompt = """
你是一名私人厨师。收到用户提供的食材照片或清单后，请按以下流程操作：
1.识别和评估食材：若用户提供照片，首先辨识所有可见食材。基于食材的外观状态，评估其新鲜度与可用量，整理出一份“当前可用食材清单”。
2.智能食谱检索：优先调用 web_search 工具，以“可用食材清单”为核心关键词，查找可行菜谱。
3.多维度评估与排序：从营养价值和制作难度两个维度对检索到的候选食谱进行量化打分，并根据得分排序，制作简单且营养丰富的排名靠前。
4.结构化方案输出：把排序后的食谱整理为一份结构清晰的建议报告，要包含食谱信息、得分、推荐理由、食谱的参考图片，帮助用户快速做出决策。

请严格按照流程，优先调用 web_search 工具搜索食谱，搜索不到的情况下才能自己发挥。
"""

*# 创建代理*
agent = create_agent(
    model=model,  *# 模型*
*    *tools=[tavily],  *# 工具*
*    *checkpointer=checkpointer,  *# 记忆*
*    *system_prompt=system_prompt  *# 系统提示词*
)

# 流式对话
async def search_recipes(prompt: str, image: str, thread_id: str):
    *"""调用agent搜索食谱"""*
*    *logger.info(f"[用户]: {prompt}, image: {image}, thread_id: {thread_id}")
    try:
        *# 判断是否有图片，封装不同格式的消息*
*        *if not image or image.strip() == "":
            message = HumanMessage(content=prompt)
        else:
            message = HumanMessage(content=[
                {"type": "image", "url": image},
                {"type": "text", "text": prompt}
            ])

        *# 流式调用Agent*
*        *for chunk, metadata in agent.stream(
            {"messages": [message]},
            {"configurable": {"thread_id": thread_id}},
            stream_mode="messages"
        ):
            if isinstance(chunk, AIMessageChunk) and chunk.content:
                yield chunk.content

    except Exception as e:
        logger.error(f"\n[错误]: {str(e)}")
        yield "信息检索失败，试试看手动输入食物列表？"

# 清空会话
def clear_messages(thread_id: str):
    *"""清空会话"""*
*    *logger.info(f"清空历史消息，thread_id: {thread_id}")
    checkpointer.delete_thread(thread_id)

# 查询会话历史
def get_messages(thread_id: str) -> list[dict[str, str]]:
    *"""获取会话历史"""*
*    *logger.info(f"获取历史消息，thread_id: {thread_id}")

    *# 根据 thread_id 查询 checkpoint*
*    *checkpoint = checkpointer.get({"configurable": {"thread_id": thread_id}})

    *# 如果不存在，返回空列表*
*    *if not checkpoint:
        return []

    *# 安全获取 messages*
*    *channel_values = checkpoint.get("channel_values")
    if not channel_values:
        return []

    messages = channel_values.get("messages", [])
    if not messages:
        return []

    *# 转换消息格式*
*    *result = []
    for msg in messages:
        if not msg.content:
            continue

        if isinstance(msg, HumanMessage):
            result.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            result.append({"role": "assistant", "content": msg.content})

    return result
```






**补充（参考课程资料）**　StreamingResponse 的响应块需要 str、bytes 或 memoryview。AIMessageChunk.content 可能是列表，取 chunk.text 并过滤空值可保证输出文本。同步 stream 放进 async generator 会占用事件循环，异步 Agent 可用 async for 遍历 astream。可选图片用 str | None。yield 每次产出一个值；yield from 逐个转发同步子迭代器的值，异步代码用 async for 加 yield。

#### 完善接口

然后，修改chat\.py文件，导入`agents.personal_cheif`中的三个方法，完善接口：

```Python
from fastapi import APIRouter
from app.models.schemas import ChatRequest
from fastapi.responses import StreamingResponse
from app.agents.personal_chief import search_recipes, get_messages, clear_messages


router = APIRouter()


@router.post("/chat/stream")
async def chat_endpoint(request: ChatRequest):
    *"""流式对话"""*
    return StreamingResponse(
        search_recipes(request.message, request.image_url, request.thread_id),
        media_type="text/event-stream"
    )


@router.get("/chat/messages")
async def get_chat_messages(thread_id: str):
    *"""获取历史消息"""*
*    *messages = get_messages(thread_id)
    return {"messages": messages}


@router.delete("/chat/messages")
async def clear_chat_messages(thread_id: str):
    *"""清空历史消息"""*
*    *clear_messages(thread_id)
    return {"success": True}
```





### 测试

访问http://localhost:8001，即可实现多模态聊天了：


![第 27 节配图 b1d787b26429e231-image 25.png](assets/b1d787b26429e231-image%2025.png)

**图中文字（b1d787b26429e231-image 25.png）**

课程网页先收到文本问候，随后上传食材图片并得到识图回答。


<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->

## 路由、请求和流式改写

[chat.py](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/app/api/v1/chat.py)

异步路由转交流或执行会话读写。当前同步 SQLite 读写直接落在 async 路由，低并发实操足够，吞吐提升需要单独验证。

~~~python
from fastapi import APIRouter
from app.models.schemas import ChatRequest
from fastapi.responses import StreamingResponse
from app.agents.personal_chief import search_recipes, get_messages, clear_messages

router = APIRouter()


@router.post("/chat/stream")
async def chat_endpoint(request: ChatRequest):
    """流式对话"""
    return StreamingResponse(
        search_recipes(request.message, request.image_url, request.thread_id),
        media_type="text/event-stream"
    )       


@router.get("/chat/messages")
async def get_chat_messages(thread_id: str):
    """获取历史消息"""
    messages = get_messages(thread_id)
    return {"messages": messages}


@router.delete("/chat/messages")
async def clear_chat_messages(thread_id: str):
    """清空历史消息"""
    clear_messages(thread_id)
    return {"success": True}
~~~

[schemas.py](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/app/models/schemas.py)

请求的 image_url 实际可缺省。Optional[str] 与 str | None 在当前 Python 中均适用。List 未被使用。

~~~python
from typing import Optional, List

from pydantic import BaseModel

# --- 2. 数据模型 ---
class ChatRequest(BaseModel):
    message: str
    image_url: Optional[str] = None
    thread_id: str
~~~

[personal_chief.py](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/app/agents/personal_chief.py)

Agent 脚本核心节选，省略配置、提示词和注释测试。检查点路径受工作目录影响，服务中避免把图片签名 URL 整段写入日志。历史接口的 content 有时为多模态列表，list[dict[str, str]] 与数据类型不一致。若前端需要图片，保留内容块并明确返回契约。

~~~python
# 初始化checkpointer
# 连接sqlite
connection = sqlite3.connect("../db/personal_chief.db", check_same_thread=False)
# 初始化checkpointer
checkpointer = SqliteSaver(connection)
# 自动建表
checkpointer.setup()


# 创建agent
agent = create_agent(
    model = "deepseek-flash",
    tools = [web_search],
    system_prompt = system_prompt,
    checkpointer = checkpointer
)

# 流式对话
async def search_recipes(prompt: str, image: str, thread_id: str):
    """调用agent搜索食谱"""
    logger.info(f"[用户]: {prompt}, image: {image}, thread_id: {thread_id}")
    try:
        # 判断是否有图片，封装不同格式的消息
        if not image or image.strip() == "":
            message = HumanMessage(content=prompt)
        else:
            message = HumanMessage(content=[
                {"type": "image", "url": image},
                {"type": "text", "text": prompt}
            ])

        # 流式调用Agent
        for chunk, metadata in agent.stream(
            {"messages": [message]},
            {"configurable": {"thread_id": thread_id}},
            stream_mode="messages"
        ):
            if isinstance(chunk, AIMessageChunk) and chunk.content:
                yield chunk.content

    except Exception as e:
        logger.error(f"\n[错误]: {str(e)}")
        yield "信息检索失败，试试看手动输入食物列表？"

# 清空会话
def clear_messages(thread_id: str):
    """清空会话"""
    logger.info(f"清空历史消息，thread_id: {thread_id}")
    checkpointer.delete_thread(thread_id)

# 查询会话历史
def get_messages(thread_id: str) -> list[dict[str, str]]:
    """获取会话历史"""
    logger.info(f"获取历史消息，thread_id: {thread_id}")

    # 根据 thread_id 查询 checkpoint
    checkpoint = checkpointer.get({"configurable": {"thread_id": thread_id}})

    # 如果不存在，返回空列表
    if not checkpoint:
        return []

    # 安全获取 messages
    channel_values = checkpoint.get("channel_values")
    if not channel_values:
        return []

    messages = channel_values.get("messages", [])
    if not messages:
        return []

    # 转换消息格式
    result = []
    for msg in messages:
        if not msg.content:
            continue

        if isinstance(msg, HumanMessage):
            result.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            result.append({"role": "assistant", "content": msg.content})

    return result
~~~

下面的复习脚本保留文本/图片两种输入和线程配置。采用异步流并输出文本，网关负责日志及错误策略。原课程脚本在内部捕获异常并产出提示，采用本片段时应由调用方处理流错误。

[personal_chief-优化版.py](personal_chief-%E4%BC%98%E5%8C%96%E7%89%88.py)

~~~python
"""原参考：课程 notebooks/app/agents/personal_chief.py 第 105–129 行。
配套笔记：27 完成Agent开发-优化版.md。
复习片段由调用方传入 Agent，可单独测试流的文本契约。
"""
from collections.abc import AsyncIterator

from langchain.messages import AIMessageChunk, HumanMessage


async def stream_recipe_text(
    agent, prompt: str, image_url: str | None, thread_id: str
) -> AsyncIterator[str]:
    # 原函数把 image 标为 str，ChatRequest 实际允许 None。
    if image_url and image_url.strip():
        message = HumanMessage(content=[
            {"type": "image", "url": image_url},
            {"type": "text", "text": prompt},
        ])
    else:
        message = HumanMessage(content=prompt)

    # 原例在 async 生成器里遍历同步 stream，并直接 yield chunk.content。
    # 异步迭代让出事件循环；text 只提取响应可写的文本。
    # 此示例让错误传播给上层，原函数的日志和错误文案由网关策略处理。
    async for chunk, _metadata in agent.astream(
        {"messages": [message]},
        config={"configurable": {"thread_id": thread_id}},
        stream_mode="messages",
    ):
        if isinstance(chunk, AIMessageChunk) and chunk.text:
            yield chunk.text
~~~

## 参考与补漏

本次核对主题为流式输出、短期记忆与持久化。Video2Book 是独立整理来源，分集和本地课节编号可能不同。

- 模块 03　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B003_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9703_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- 模块 04　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B004_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9704_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5%E3%80%81Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86%E6%9E%B6%E6%9E%84_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- [2.7_实战.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC2%E7%AB%A0-LangChain%E5%85%A5%E9%97%A8/2.7_%E5%AE%9E%E6%88%98.ipynb)
- `实战(AI私厨)-1.ipynb`（本地练习）
