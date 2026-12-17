"""原文件：28 版本升级.py
配套笔记：28 版本升级-优化版.md
默认使用课程环境支持的 messages 流。直接执行会发起模型调用。
"""
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.messages import AIMessageChunk, HumanMessage


def print_reply(agent, question):
    # 原第 22–29 行调用 stream_events(v3)，旧 LangGraph 缺少该方法。
    # messages 模式逐项返回消息片段和元数据，两者在循环中解包。
    for chunk, _metadata in agent.stream(
        {"messages": [HumanMessage(question)]},
        stream_mode="messages",
    ):
        if isinstance(chunk, AIMessageChunk):
            # text 提取文本，保留片段中的空格，跳过工具参数和空片段。
            if chunk.text:
                print(chunk.text, end="", flush=True)
    print()


def main():
    model = init_chat_model(
        "deepseek-flash",
        extra_body={"thinking": {"type": "disabled"}},
    )
    agent = create_agent(model, system_prompt="你扮演小团团,用小团团的口吻来回答问题")
    print_reply(agent, "你好啊,给我讲个笑话吧")


if __name__ == "__main__":
    main()
