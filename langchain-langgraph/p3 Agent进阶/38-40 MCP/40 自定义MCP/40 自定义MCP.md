# 40 自定义MCP

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第3节. MCP; lines: 505-716 -->

> 来源：[第3节. MCP](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC3%E8%8A%82.%20MCP/%E7%AC%AC3%E8%8A%82.%20MCP.md)，导出文件第 505—716 行。

## 自定义MCP服务

在公司内部，不同团队之间也可以把自己团队的服务开发成MCP Server，供其它团队使用。



接下来，我们就学习如何自定义MCP服务。



### 创建简单的MCP服务器

自定义MCP最简单的方式就是使用FastMCP了。

首先，需要安装依赖：

```Plain Text
uv add fastmcp
```

接着，只需要定义几个方法，然后利用FastMCP提供的装饰器即可：

- `@mcp.tool` : 作为MCP中的工具

- `@mcp.resources` : 返回MCP需要的resources，类似拓展知识库

- `@mcp.prompt `: 返回MCP预定义的Prompt，预设的提示词

**说明**：MCP server端不仅可以提供tool，还可以提供resource、prompt，但通常不太常用，一般只需要提供tool即可。



通常我们只需要定义带有tool的MCP Server就可以了。



例如，我们定义一个数学运算的MCP服务，这个需要写到单独的py文件中，比如`math_mcp_server.py`：

```Python
from fastmcp import FastMCP

*# 初始化mcp*
mcp = FastMCP("Math")


*# mcp tools*
@mcp.tool()
def add(a: float, b: float) -> float:
    *"""Add two numbers"""*
*    *return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    *"""Multiply two numbers"""*
*    *return a * b


@mcp.tool
def square_root(x: float) -> float:
    *"""Calculate the square root of a number"""*
*    *return x ** 0.5


*# 启动mcp服务，通信方式设置为stdio*
if __name__ == "__main__":
    mcp.run(transport="stdio")
```

一个自定义MCP server就准备好了。

注意，由于我们是采用stdio方式，因此这个文件写好放在那里，不需要启动，将来MCP Client会自己启动并加载为子进程。



### 连接接自定义MCP服务

由于我们自定义的MCP是本地py文件，所以启动的Command直接就是python，而不是npx或uvx

```Python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

*# 连接自定义MCP服务*
client = MultiServerMCPClient(
    {
        "math": {
            "transport": "stdio",
            "command": "python",
            "args": ["math_mcp_server.py"] # 这里是脚本所在的路径，此处是相对路径
        }
    }
)
# 获取工具
tools = await client.get_tools()

# 创建agent
agent = create_agent(
    model="deepseek-chat",
    tools=tools,
    system_prompt="You are a helpful agent. You must use tools to answer math question."
)

# 调用测试
response = await agent.ainvoke({
    "messages": [HumanMessage("467和529的平方根之和是多少?")]
})

for message in response["messages"]:
    message.pretty_print()
```

结果：

```Python
================================ Human Message =================================

467和529的平方根之和是多少?
================================== Ai Message ==================================

我们先分别计算467和529的平方根，再求和。

首先计算529的平方根：
Tool Calls:
  square_root (call_00_j3L1qg1mxSJIBS9jdxll9134)
 Call ID: call_00_j3L1qg1mxSJIBS9jdxll9134
  Args:
    x: 529
================================= Tool Message =================================
Name: square_root

[{'type': 'text', 'text': '23.0', 'id': 'lc_423ebda4-fa3a-4d89-bb01-735ca14f9802'}]
================================== Ai Message ==================================

529的平方根是23。

接下来计算467的平方根：
Tool Calls:
  square_root (call_00_UCdL2SvqlmCaUESPUWNk9123)
 Call ID: call_00_UCdL2SvqlmCaUESPUWNk9123
  Args:
    x: 467
================================= Tool Message =================================
Name: square_root

[{'type': 'text', 'text': '21.61018278497431', 'id': 'lc_0878fcd8-c507-4323-bd74-332c0089e9a7'}]
================================== Ai Message ==================================

467的平方根约为21.61018278497431。

现在将两者相加：
Tool Calls:
  add (call_00_0dqFXu63t1T0iFZPtag58521)
 Call ID: call_00_0dqFXu63t1T0iFZPtag58521
  Args:
    a: 21.61018278497431
    b: 23
================================= Tool Message =================================
Name: add

[{'type': 'text', 'text': '44.61018278497431', 'id': 'lc_aed59d32-0c84-4f18-b704-96bf1c5c640c'}]
================================== Ai Message ==================================

467和529的平方根之和约为 **44.6102**。

具体计算步骤如下：
- √529 = 23
- √467 ≈ 21.61018278497431
- 两者相加 ≈ 44.61018278497431
```





## 总结



1. **MCP是什么**

    - 开放协议，标准化LLM应用获取工具的方式

    - 客户端\-服务器架构

2. **连接方式**

    - STDIO: 本地MCP服务器

    - HTTP: 远程MCP服务器

3. **使用流程**

    - 配置MultiServerMCPClient

    - 调用get\_tools\(\)获取工具

    - 创建Agent并调用

4. **自定义MCP Server**

    - 导入FastMCP

    - 使用@mcp\.tool装饰函数，定义工具（必备）

    - 使用@mcp\.resource装饰函数，返回resources（可选）

    - 使用@mcp\.prompt装饰函数，返回Prompt（可选）

    - 使用mcp\.run\(\)启动MCP服务

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
