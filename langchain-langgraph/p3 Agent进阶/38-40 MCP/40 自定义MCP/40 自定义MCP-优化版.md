# 40 自定义MCP

整理日期 2026-12-11（北京时间）。学习问答日期 2026-12-10。

来源　[原笔记](40%20%E8%87%AA%E5%AE%9A%E4%B9%89MCP.md) · [原练习](40%20%E8%87%AA%E5%AE%9A%E4%B9%89MCP.py) · [Python 优化版](40%20%E8%87%AA%E5%AE%9A%E4%B9%89MCP-%E4%BC%98%E5%8C%96%E7%89%88.py)。

原目录的 `.py` 为 0 字节占位。

## 自定义 MCP 服务

用 `FastMCP("Math")` 创建服务，`@mcp.tool()` 把函数暴露为工具。客户端通过 `stdio` 拉取 schema 并调用。此课的 Math 工具分别求加法、乘法和平方根。

### 创建简单的 MCP 服务器

原笔记第 47–75 行与 [课程配套 Math 服务原脚本](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/math_mcp_server.py) 一致。原代码 `return x ** 0.5` 接受负数并可能返回复数，和 `-> float` 的实数约定冲突。建议使用标准库 `math.sqrt` 表达意图，并让负数产生明确的工具错误。参数 `a`、`b`、`x` 在单行数学练习里含义清晰，可保留。入口保护使导入定义时只注册工具，脚本作为子进程执行时才启动服务器。

完整示例见 [Python 优化版](40%20%E8%87%AA%E5%AE%9A%E4%B9%89MCP-%E4%BC%98%E5%8C%96%E7%89%88.py)。

```python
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
```

### 连接自定义 MCP 服务

Notebook 第 19 格保存 `RuntimeError: Already running asyncio in this thread`。这一格把同步 `mcp.run()` 放在已运行事件循环的 Notebook 进程里。第 21 格将脚本作为单独的进程启动，保存了三个工具名。

原写法使用 `command="python"` 和相对脚本路径，受到 `PATH` 与当前工作目录影响。在 Notebook 中可直接把 `sys.executable` 交给客户端，再填服务脚本的绝对路径。按 12 月 10 日反馈，父工作区与子目录独立项目映射曾使两个位置用到不同的解释器。

```python
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient

# 将路径替换为你的服务脚本路径
server_path = Path(r"D:\你的项目\40 自定义MCP-优化版.py")
client = MultiServerMCPClient({
    "math": {"transport": "stdio", "command": sys.executable,
             "args": [str(server_path)]},
})
tools = await client.get_tools()  # 在 Notebook 单元格中执行
print([tool.name for tool in tools])
```

### 总结与验证

Notebook 第 23 格保留平方根题的 Agent 输出。12 月 10 日原服务实测 `add(2, 3)` 返回 `5.0`。本批在课程环境用真实本地 `stdio` 子进程验证优化版列出三个工具，`add(2, 3)` 返回 5，`square_root(9)` 返回 3，负数返回域错误。未调用外部模型。日志放到 stderr，以免挤进协议 stdout。

## 参考与补漏

对照 [2.3_MCP.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.3_MCP.ipynb) 第 17–23 格、[课程配套 Math 服务原脚本](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/math_mcp_server.py) 和 [MCP stdio 传输规范](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports#stdio)。补齐 Notebook 内运行的事件循环冲突、子进程路径和实数定义域。
