# 38 什么是MCP

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第3节. MCP; lines: 1-98 -->

> 来源：[第3节. MCP](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC3%E8%8A%82.%20MCP/%E7%AC%AC3%E8%8A%82.%20MCP.md)，导出文件第 1—98 行。

## 第3节\. MCP
![alt text](image.png)
**MCP **\(**M**odel **C**ontext **P**rotocol\) 是由 Anthropic 推出的开放标准，用于便捷的将AI应用连接外部系统。



在没有MCP的时候，必须手动定义工具，用工具实现文件操作、web搜索、查询航班、查询天气等功能，从而让AI连接外部系统。



这就存在两个问题：

- 不同Agent可能有同样的tool需求，每次都重复定义，复用性差

- 全世界有各种不同的服务，不同服务接口不同，定义Tool非常麻烦



MCP就像是AI世界的USB接口协议：

- 所有外部服务提供者都可以遵循MCP协议提供Tool，分享自己的Tool服务

- AI应用基于MCP协议对接任意遵循MCP的外部服务，无需自己定义Tool



这样一来就解决了重复定义工具的复用性问题、以及对接全世界各种公共服务的问题。

![image\.png](assets/a766d14909f97398-image%201.png)





## MCP核心概念

在MCP中有三个核心概念：

|概念|说明|
|---|---|
|**MCP Server**|提供MCP服务的应用，可以是远程服务，也可以是本地服务|
|**MCP Client**|连接到MCP服务器，读取MCP信息（特别是Tool信息），供Host使用|
|**MCP Host**|协调和管理多个MCP Client的AI应用，比如LangChain的Agent|



例如，一个AI应用，也就是MCP Host，它需要三个功能：

- 文件操作

- 数据库操作

- Sentry远程服务

此时，它可以定义3个不同的MCP Client，分别对接3个MCP Server，包含一个操作本地文件的MCP、一个访问数据库的MCP、一个访问Sentry服务的MCP

![mcp\-concepts\.png](assets/43ea35c689fbc129-mcp-concepts.png)



![alt text](image-1.png)

MCP Client 与 MCP Server之间有两种通信协议：

- stdio

- streamable\_http



stdio就是标准输入输出，MCP Client运行时，分两种情况：

- 外部服务：Client会把这个MCP服务的脚本下载到本地，然后作为一个子进程运行。

- 本地服务：Client会把本地脚本直接加载，作为一个子进程运行

也就是说，stdio模式中，MCP Client 和 MCP Server之间的通信就是进程通信，没有网络延迟。



streamable\_http其实就是可以用event stream来发送数据的http模式，本质还是Server Send Event，也就是SSE。也就是说MCP client通过发送http请求与MCP server交互。因此存在一定的网络延迟。



详细的MCP说明可以参考Anthropic公司的MCP官方文档：

https://modelcontextprotocol\.io/docs/getting\-started/intro

有关通信协议可以查看：

https://modelcontextprotocol\.io/specification/2025\-11\-25/basic/transports



LangChain本身实现了对MCP的支持，本节我们就来学习如何在LangChain中使用MCP

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
