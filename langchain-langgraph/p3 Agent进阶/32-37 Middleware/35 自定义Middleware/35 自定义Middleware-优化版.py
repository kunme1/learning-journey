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
