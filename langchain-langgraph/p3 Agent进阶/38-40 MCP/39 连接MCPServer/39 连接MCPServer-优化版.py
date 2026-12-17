"""来自 39 连接MCPServer.md 及 2.3_MCP.ipynb 第 5、10 格。

配套：39 连接MCPServer-优化版.md。同目录原 .py 是空占位。
在 Notebook 中执行本文件定义后，手动 await get_external_tools()。
"""
from langchain_mcp_adapters.client import MultiServerMCPClient


async def get_external_tools():
    # 原笔记 Kiwi 的 "http" 属于适配器运行时别名。第 10 格的
    # "streamable_http" 同时匹配该版本的 Transport 字面量注解。
    client = MultiServerMCPClient(
        {
            "kiwi": {
                "transport": "streamable_http",
                "url": "https://mcp.kiwi.com",
            },
            "time": {
                "transport": "stdio",
                "command": "uvx",
                "args": ["mcp-server-time", "--local-timezone=Asia/Shanghai"],
            },
        }
    )
    # await 等待服务发现完成。导入本脚本只定义函数。
    return await client.get_tools()
