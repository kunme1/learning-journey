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