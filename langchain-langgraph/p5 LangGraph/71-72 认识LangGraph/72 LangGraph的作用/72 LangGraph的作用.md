# 72 LangGraph的作用

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第5章. LangGraph; lines: 75-208 -->

> 来源：[第5章. LangGraph](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC5%E7%AB%A0.%20LangGraph/%E7%AC%AC5%E7%AB%A0.%20LangGraph.md)，导出文件第 75—208 行。

## LangGraph的作用

LangGraph的作用就是在保持Agent的自主控制程度不变的同时，提高Agent的稳定程度：

![alt text](image.png)

那么，LangGraph是如何做到的呢？



### 认识LangGraph

简单来说，LangGraph允许你自己定义Agent的**工作流**（WorkFlow）中的每一个**节点**（Node）：

- 需要稳定性的节点，就用传统编程控制

- 需要LLM自主控制的，就交给LLM



并且，整个工作流不再是一条直线运行的**链（Chain）**，而是一个像真正工作流那样有分支、有循环的**图（Graph）。**



在LangGraph中，工作流由3个基本的要素组成：

- **节点（Node）**：即工作流中的关键工作代码，可以是工具调用、知识检索、LLM调用

- **边（Edge）**：也可以理解为线，就是把各个节点连接起来的路径，是控制工作流走向的关键

- **状态（State）**：整个工作流中流转的数据

![alt text](image-1.png)

为了提高应用的运行的稳定程度，LangGraph为节点运行提供了Checkpointer功能，应用运行到每个**节点（Node）**都会形成**检查点（Checkpoint）**，我们可以方便的跳转到任意checkpoint，这样一来应用就具备了三大功能：

- **故障恢复**：即便是程序异常中止，也可以随时恢复到失败节点继续执行。

- **人机交互**：在程序运行中可以暂停工作流，在关键节点允许人工介入，得到人工确认后恢复执行，进一步提高程序的可靠性。

- **持久记忆**：由于Checkpointer可以持久化存储，能方便的拿到历史信息，因此应用还具备了记忆功能。



如果是**模型（Model）**是一匹能力卓越但跳脱的野马，那LangGraph就为你提供了一套控马的**鞍具（Harness）**，让模型在发挥自身智能的同时，还能被有效地控制。



正如LangChain官网所说，Agent = Model \+ Harness，有了LangGraph这套鞍具（Harness），才能让模型跑的又快又稳。



### LangGraph与LangChain

看完上面的介绍，你是不是觉得这些功能似曾相识啊？



没错，在我们之前学习的LangChain开发中就有这些能力：

- Memory

- HITL

- \.\.\.



这是因为，自从LangChain的1\.0版本以后，底层的Chain模式已经逐渐废弃，而是彻底的投入了Graph的怀抱。

LangChain 1\.x之后的版本中，Agent的底层实现已经全部替换为基于LangGraph了！



不过，两者的定位完全不同：

- **LangChain**：便捷开发AI应用的框架，提供了开发AI应用的各种统一API

    - 统一的LLM调用

    - 统一的Embedding Model调用

    - 统一的Vector Store调用

    - \.\.\.

- **LangGraph**: 工作流编排框架，提供了完善的工作流编排工具

    - 基于Node和Edge的工作流编排

    - 基于State的工作流数据传输

    - 基于Checkpointer的数据持久化



总结一下：

- **LangGraph**关注的是工作流的编排，你的工作流甚至可以完全与LLM无关，与Agent无关。如果你利用LangGraph开发Agent，可以自由的控制Agent工作流中的每一个细节

    - 优点：自由度更高。

    - 缺点：比较繁琐

    - 场景：需要完全控制Agent工作流程和细节，或者复杂Agent工作流的情况

- **LangChain**则是提供的统一API，底层基于LangGraph实现Agent，简化了Agent的开发。

    - 优点：简化Agent开发

    - 确定：灵活度不如LangGraph

    - 场景：简单的LLM调用，或者快捷的Agent开发





掌握了LangGraph，你就掌握了开发复杂度高、可靠性高的Agent的能力，迈入了高级AI应用开发工程师的门槛。



接下来，我们就正式开始学习LangGraph，我们会分为以下几个部分：

1. LangGraph的基本概念和快速入门

2. LangGraph中常见的WorkFlow形式

3. 培养LangGraph思维模式

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
