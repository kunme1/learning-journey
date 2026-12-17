"""来自 37 条件跳转.md 及 2.2_Middleware.ipynb 第 42–45 格。

配套：37 条件跳转-优化版.md。同目录原 .py 是空占位。
"""
from typing import Any, NotRequired

from langchain.agents import AgentState
from langchain.agents.middleware import AgentMiddleware, hook_config
from langchain.messages import AIMessage
from langgraph.runtime import Runtime


class ModelCallState(AgentState):
    model_call_count: NotRequired[int]


class ModelCallLimitMiddleware(AgentMiddleware[ModelCallState]):
    state_schema = ModelCallState

    def __init__(self, max_limit: int = 10):
        super().__init__()
        self.max_limit = max_limit

    def after_model(
        self, state: ModelCallState, runtime: Runtime
    ) -> dict[str, Any]:
        return {"model_call_count": state.get("model_call_count", 0) + 1}

    @hook_config(can_jump_to=["end"])
    def before_model(
        self, state: ModelCallState, runtime: Runtime
    ) -> dict[str, Any] | None:
        # 原笔记和 Notebook 先加 1 再用 > 判断。直接比较已完成次数更清楚，
        # 同样允许恰好 max_limit 次。省略原逐次打印，返回消息仍提供原因。
        completed_calls = state.get("model_call_count", 0)
        if completed_calls >= self.max_limit:
            # 按 Notebook 的列表形式交给消息 reducer 追加。
            return {
                "jump_to": "end",
                "messages": [AIMessage(f"模型调用次数超过最大限制：{self.max_limit}！")],
            }
        return None
