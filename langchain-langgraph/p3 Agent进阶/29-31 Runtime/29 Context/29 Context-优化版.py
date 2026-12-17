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
