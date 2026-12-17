"""来自课程配套 math_mcp_server.py 和 2.3_MCP.ipynb 第 19 格。

配套：40 自定义MCP-优化版.md。同目录原 .py 是空占位。
由客户端使用所选 Python 解释器作为 stdio 子进程启动。
"""
from math import sqrt

from fastmcp import FastMCP


mcp = FastMCP("Math")


@mcp.tool()
def add(a: float, b: float) -> float:
    """返回两个数的和。"""
    return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """返回两个数的乘积。"""
    return a * b


@mcp.tool()
def square_root(x: float) -> float:
    """返回非负实数的平方根。"""
    # 课程脚本使用 x ** 0.5，负数可产生复数，与 float 返回约定不符。
    # sqrt 对负数抛出 ValueError，经 MCP 转为工具错误。
    return sqrt(x)


if __name__ == "__main__":
    mcp.run(transport="stdio")
