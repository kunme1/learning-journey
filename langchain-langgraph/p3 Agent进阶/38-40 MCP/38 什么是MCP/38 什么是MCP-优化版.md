# 38 什么是MCP

整理日期 2026-12-11（北京时间）。历史资料补齐，原学习日期未确认。

来源　[原笔记](38%20%E4%BB%80%E4%B9%88%E6%98%AFMCP.md) · [原练习](38%20%E4%BB%80%E4%B9%88%E6%98%AFMCP.py)。

原目录的 `.py` 为 0 字节占位。

## 什么是 MCP

MCP（Model Context Protocol）为 AI 应用接入工具与上下文定义了统一协议。以本章案例为例，应用作为 Host 管理连接，MCP Client 处理协议消息，Server 对外提供能力。LangChain 适配层再把发现的工具装配到 Agent。

![MCP Host、协议和 Server](image.png)

**图中文字（`image.png`）**　左侧 Host 包含多个 Client，Client 可发现和调用工具。中间协议层列出 Tools、Resources、Prompts 和上下文，右侧 Server 提供文件系统、数据库或外部 API。规范中服务端 `tools`、`resources`、`prompts` 是不同能力，图中的“上下文”概括了可供 AI 使用的信息。[MCP 规范](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)

![MCP 功能示意](assets/a766d14909f97398-image%201.png)

**图中文字（`a766d14909f97398-image 1.png`）**　大模型助手、编码助手、自动化 Agent 通过标准连接使用工具、资源与提示模板，可接入文件、数据库、API、代码库、知识库或网页。图中列出的可控性与隔离依赖实际宿主、权限和部署方式。

## MCP 核心概念

| 角色 | 本章中的任务 |
| --- | --- |
| Host | 决定应用可用的服务与工具，并管理连接 |
| Client | 在特定连接上初始化、发现工具和发送调用 |
| Server | 声明并实现工具、资源和提示等能力 |

![Host 管理多条专用连接](assets/43ea35c689fbc129-mcp-concepts.png)

**图中文字（`43ea35c689fbc129-mcp-concepts.png`）**　Host 内 Client 1、2 分别连接本机文件服务和数据库服务。Client 3、4 各自建立专用连接，指向同一远程 Server C。协议发送的是独立会话中的请求与响应。

![stdio 与 Streamable HTTP](image-1.png)

**图表文字（`image-1.png`）**

| 传输 | 通道 | 课中对应的使用场景 |
| --- | --- | --- |
| `stdio` | 宿主启动子进程，通过标准输入和标准输出传输 | 本机 Time 工具或自定义 Math 工具 |
| Streamable HTTP | 客户端请求独立运行的 HTTP 服务，可按协议流式传输 | 与远程或共享服务集成 |

stdout 应留给 `stdio` 协议消息，服务器诊断通常发到 stderr。原 `.py` 无内容，本节随连接课补齐概念。实际验证可先观察本机 Math 的 `list_tools` 结果，再看远程配置的协议字段。

## 参考与补漏

对应 [2.3_MCP.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.3_MCP.ipynb) 第 2、4、9、16–17、25 格，[同课 T14 工具集成进阶](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/chapter3/T14-%E5%B7%A5%E5%85%B7%E9%9B%86%E6%88%90%E8%BF%9B%E9%98%B6.md) 的工具集成小节用于补充连接适配层，[Video2Book LangChain 模块 03 教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9703_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md) 的工具绑定与执行循环用于对照发现后如何注册给 Agent。已核对 [MCP Transport 规范](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) 与 [课程所用 MCP 适配器](https://github.com/langchain-ai/langchain-mcp-adapters)。
