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
