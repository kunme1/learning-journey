# 13 认识LangChain · 完善笔记

整理日期 2026-12-06 批次（北京时间）。学习记录 2026-12-04。

来源 [13 认识LangChain.md](13%20%E8%AE%A4%E8%AF%86LangChain.md)。[13 认识LangChain.py](13%20%E8%AE%A4%E8%AF%86LangChain.py) 是空课节脚本。下文以原笔记和配图顺序叙述，并补入实际练习与答疑。

## 第1节\. LangChain核心组件

## 认识**LangChain**

LangChain 由 Harrison Chase 创建于2022年10月，是用于开发**智能体工程（Agent Engineering）**的平台**。**

官网地址：

[https://www.langchain.com/](https://www.langchain.com/)

官网文档：

[https://docs.langchain.com/](https://docs.langchain.com/)





**补充（参考课程资料）**　`langchain-core` 提供消息等基础接口，`langchain` 提供较高层的 Agent API，`langchain-openai` 等集成包接入具体服务。`create_agent` 建立在 LangGraph 运行时之上。若需直接定义状态和边，才会在代码中主动创建图。12 月 4 日讨论的官网菜单已随文档更新，按主题进入可定位当前内容。 [LangChain 文档](https://docs.langchain.com/oss/python/langchain/overview) · [LangGraph 概览](https://docs.langchain.com/oss/python/langgraph/overview)

### 架构体系

**LangChain**并不仅仅是一个框架，而是一整个智能体开发平台，包含很多不同的组件。



其中，包含一系列开源的**智能体（Agent）**开发框架，而且兼容Python和TypeScript两种语言：

![12fd70e536f7381f-image 7.png](assets/12fd70e536f7381f-image%207.png)

**图文对照（12fd70e536f7381f-image 7.png）**

| 截图入口 | 用途 |
| --- | --- |
| LangChain | 使用选定的模型快速构建 Agent |
| LangGraph | 控制图流程、记忆与人工介入 |
| Deep Agents | 构建处理复杂、多步骤任务的 Agent |


- LangChain：用于快速构建智能体，可兼容任何模型提供商。

- LangGraph：从底层一步步控制智能体的构建，包括记忆（Memory）、人机协同（HITL）等

- Deep Agents：用于构建复杂的、处理多步骤的任务的智能体



另外，LangChain还包含一套帮助人工智能团队利用实时生产数据进行**持续测试和改进**的平台，叫做LangSmith：

![5b1da52c669c4112-image.png](assets/5b1da52c669c4112-image.png)

**图文对照（5b1da52c669c4112-image.png）**

| LangSmith 截图能力 | 用途 |
| --- | --- |
| Observability | 跟踪调用步骤与指标 |
| Evaluation | 测试并评分 |
| Prompt Engineering | 管理和迭代提示词 |
| Deployment | 部署 Agent 应用 |




总结：

LangChain是智能体开发平台，包含一套各种帮助开发、测试、评估智能体的框架。核心包括：

- LangChain：用于快速构建智能体，可兼容任何模型提供商。

- LangGraph：从底层一步步控制智能体的构建，包括记忆（Memory）、人机协同（HITL）等

- Deep Agents：用于构建复杂的、处理多步骤的任务的智能体

- LangSmith：用于测试、观察、评估、部署智能体



可以看到，LangChain平台的所有框架都是围绕着构建智能体（Agent）这一目标的，那么问题来了：



> **什么是智能体（Agent）呢？**
> 
>
![image.png](image.png)

**图文对照（image.png）**

| 截图 | 普通聊天 | Agent |
| --- | --- | --- |
| 交互 | 用户提问，模型回答 | 用户给目标，系统推进 |
| 执行 | 图中例子只生成文本 | 按配置调用工具 |
| 自主性 | 用户可进一步给步骤 | 运行中可选择后续步骤 |

图把 Agent 描述为感知环境、推理、决策并行动的系统。具体可执行什么取决于接入的工具。

![image-1.png](image-1.png)

**图文对照（image-1.png）**

同一个五日旅行需求，左侧根据已有知识直接给建议，右侧先规划任务、查询机票／天气／景点，再按反馈给建议。


<!-- feishu-source: 第2章. LangChain入门; lines: 1-38 -->

> 来源：[第2章. LangChain入门](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E7%AB%A0.%20LangChain%E5%85%A5%E9%97%A8/%E7%AC%AC2%E7%AB%A0.%20LangChain%E5%85%A5%E9%97%A8.md)，导出文件第 1—38 行。

## 本章导读（导出父页面）

## 第2章\. LangChain入门

本章我们会分成2个部分：

1. LangChain核心组件

    1. 认识LangChain（langchain的作用、Agent简介）

    2. Agent入门

    3. 模型（Models）

    4. 提示词（Prompts）

    5. 工具（tools）

    6. 记忆（memory）

2. Agent实战案例

    1. 综合案例（私人厨师）

    2. 多模态（multimodal）

    3. LangGraph部署

## 参考与补漏

- 包分层与组件职责。[模块01_架构底座与多模型统一接入_精读全书.md](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9701_%E6%9E%B6%E6%9E%84%E5%BA%95%E5%BA%A7%E4%B8%8E%E5%A4%9A%E6%A8%A1%E5%9E%8B%E7%BB%9F%E4%B8%80%E6%8E%A5%E5%85%A5_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- 开发生态。[笔记01_架构底座与多模型接入体系_笔记.md](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B001_%E6%9E%B6%E6%9E%84%E5%BA%95%E5%BA%A7%E4%B8%8E%E5%A4%9A%E6%A8%A1%E5%9E%8B%E6%8E%A5%E5%85%A5%E4%BD%93%E7%B3%BB_%E7%AC%94%E8%AE%B0.md)
- 同课笔记的框架定位。[13-认识LangChain.md](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/13-%E8%AE%A4%E8%AF%86LangChain.md)

Video2Book 是另一门课程的补充资料，按主题对照。已保存的输出和共享答疑是本批的历史证据。
