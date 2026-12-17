# 39 连接MCPServer

整理日期 2026-12-11（北京时间）。学习问答日期 2026-12-10。

来源　[原笔记](39%20%E8%BF%9E%E6%8E%A5MCPServer.md) · [原练习](39%20%E8%BF%9E%E6%8E%A5MCPServer.py) · [Python 优化版](39%20%E8%BF%9E%E6%8E%A5MCPServer-%E4%BC%98%E5%8C%96%E7%89%88.py)。

原目录的 `.py` 为 0 字节占位。

## 连接外部 MCP 服务

课程流程是从服务配置建立 `MultiServerMCPClient`，等待工具清单，然后将工具传给 `create_agent`。第 39 节使用 `langchain-mcp-adapters 0.3.2` 的接口。LangChain 当前文档还列出另一套 `langchain.mcp.MCPAdapter` 接口，读文档时先确认正在用的包。 [LangChain 的 MCP 接入说明](https://docs.langchain.com/oss/python/langchain/mcp)

### Time MCP 服务

![Time 服务配置页面](assets/b76f9a5333f4cd3b-image%202.png)

**图中文字（`b76f9a5333f4cd3b-image 2.png`）**　Time 提供获取当前时间和时区转换，图中配置用 `uvx mcp-server-time --local-timezone=America/New_York`。课程 Notebook 第 5 格改用 `Asia/Shanghai`。`get_current_time` 与 `convert_time` 出现在第 6 格保存的工具清单，模型问答输出在第 8 格。

```text
command: uvx
args: mcp-server-time, --local-timezone=America/New_York
```

`stdio` 的 `command` 是要启动的程序，`args` 是分开传入的参数。`await client.get_tools()` 会等待服务发现结果，当前协程结束等待后才执行下一行。同步 `def` 调用后立即执行函数体，异步 `async def` 调用得到协程对象，调度或 `await` 后运行。`await` 本身不添加超时。

### Kiwi MCP 服务

![Kiwi 服务配置页面](assets/5c9c40f7adaf1219-image.png)

**图中文字（`5c9c40f7adaf1219-image.png`）**　页面描述单程、往返、弹性日期、多人和舱位。右侧配置以 `kiwi-com-flight-search` 命名，提供远程 URL `https://mcp.kiwi.com`。课程资料中的航班时间和报价属于保存的示例输出。

**纠正**　原笔记第 257 行用了 `"http"`，本次 snapshot 的 Notebook 第 10 格已经改为 `"streamable_http"`。版本 0.3.2 的运行分支接受历史别名，类型声明接受 `streamable_http`。同一解释器上的历史 mypy 对照显示，仅把 Kiwi 改为 `streamable_http` 后配置通过。原笔记第 389 行是另一外部服务的历史示例。本次练习沿用 Kiwi 和 Time，远端配置保留在来源笔记中。

完整示例见 [Python 优化版](39%20%E8%BF%9E%E6%8E%A5MCPServer-%E4%BC%98%E5%8C%96%E7%89%88.py)。

```python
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
```

第 11 格保存 Kiwi 工具名称、描述和 schema，第 13 格保存航班问答示例。12 月 10 日的静态对比和本次替身验证覆盖 transport 与 await，未重新连接第三方服务。

### Notebook 导入或连接失败

1. 在 Notebook 中查 `sys.executable`，用输出中的完整路径对比当初安装依赖的项目。曾在 `资料/jupyter` 运行 `uv add`，但内核在 `资料/.venv`，父子环境的导入结果不同。
2. 如已经给正确环境装好 `pywin32`，新进程通过而旧内核仍报 `pywintypes` 缺失，检查是不是旧进程未加载新增 `.pth`。共享记录中已用 `-S` 模拟复现，重启内核后重新运行导入格是该记录的验证路径。
3. 脚本运行按钮用终端打印的 Python 完整路径验证，Notebook 用自己的内核选择器。`(base)` 只描述当前终端提示符。共享记录有移除子项目映射后用户确认恢复的反馈。

## 参考与补漏

对照 [2.3_MCP.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.3_MCP.ipynb) 第 3–16 格、[同课 T14 工具集成进阶](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/chapter3/T14-%E5%B7%A5%E5%85%B7%E9%9B%86%E6%88%90%E8%BF%9B%E9%98%B6.md) 对工具接口与失败处理的说明，[Video2Book LangChain 模块 03 教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9703_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md) 与 [Video2Book LangChain 模块 03 复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B003_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%AC%94%E8%AE%B0.md) 的工具绑定和描述边界，以及 [版本 0.3.2 适配器](https://github.com/langchain-ai/langchain-mcp-adapters/tree/v0.3.2)。补齐配置类型、`await`、工作区与内核差异、旧进程未加载安装路径的判断方法。
