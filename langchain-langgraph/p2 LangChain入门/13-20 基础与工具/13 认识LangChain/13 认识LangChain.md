# 13 认识LangChain

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节. LangChain核心组件; lines: 1-66 -->

> 来源：[第1节. LangChain核心组件](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82.%20LangChain%E6%A0%B8%E5%BF%83%E7%BB%84%E4%BB%B6/%E7%AC%AC1%E8%8A%82.%20LangChain%E6%A0%B8%E5%BF%83%E7%BB%84%E4%BB%B6.md)，导出文件第 1—66 行。

## 第1节\. LangChain核心组件

## 认识**LangChain**

LangChain 由 Harrison Chase 创建于2022年10月，是用于开发**智能体工程（Agent Engineering）**的平台**。**

官网地址：

[https://www.langchain.com/](https://www.langchain.com/)

官网文档：

[https://docs.langchain.com/](https://docs.langchain.com/)





### 架构体系

**LangChain**并不仅仅是一个框架，而是一整个智能体开发平台，包含很多不同的组件。



其中，包含一系列开源的**智能体（Agent）**开发框架，而且兼容Python和TypeScript两种语言：

![image\.png](assets/12fd70e536f7381f-image%207.png)

- LangChain：用于快速构建智能体，可兼容任何模型提供商。

- LangGraph：从底层一步步控制智能体的构建，包括记忆（Memory）、人机协同（HITL）等

- Deep Agents：用于构建复杂的、处理多步骤的任务的智能体



另外，LangChain还包含一套帮助人工智能团队利用实时生产数据进行**持续测试和改进**的平台，叫做LangSmith：

![image\.png](assets/5b1da52c669c4112-image.png)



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
![alt text](image.png)
![alt text](image-1.png)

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

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
