"""来自 36 动态修改模型请求参数.md 及 2.2_Middleware.ipynb 第 39–40 格。

配套：36 动态修改模型请求参数-优化版.md。同目录原 .py 是空占位。
"""
from collections.abc import Callable
from dataclasses import dataclass

from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call


@dataclass
class UserContext:
    thinking: bool = False


@wrap_model_call
def dynamic_model_settings(
    request: ModelRequest[UserContext],
    handler: Callable[[ModelRequest[UserContext]], ModelResponse],
) -> ModelResponse:
    """按本轮 context 设置兼容 DeepSeek 接口的 thinking 字段。"""
    # 原笔记直接读 request.runtime.context.thinking。调用方省略 context
    # 时会取不到对象。教学版明确按默认关闭处理。
    context = request.runtime.context
    thinking_enabled = context.thinking if context is not None else False
    thinking_type = "enabled" if thinking_enabled else "disabled"

    # 原 Notebook 先取字典并空调用 update()，随后整体替换设置。
    # 字典解包创建新字典，保留请求已有模型设置和 extra_body 中的其他字段。
    existing_extra_body = request.model_settings.get("extra_body") or {}
    settings = {
        **request.model_settings,
        "extra_body": {
            **existing_extra_body,
            "thinking": {"type": thinking_type},
        },
    }
    return handler(request.override(model_settings=settings))
