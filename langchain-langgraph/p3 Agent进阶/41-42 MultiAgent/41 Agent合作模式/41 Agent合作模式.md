# 41 Agent合作模式

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第4节. Multi Agent; lines: 1-75 -->

> 来源：[第4节. Multi Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC4%E8%8A%82.%20Multi%20Agent/%E7%AC%AC4%E8%8A%82.%20Multi%20Agent.md)，导出文件第 1—75 行。

## 第4节\. Multi Agent

![alt text](image.png)

Multi Agent，既多智能体协作系统，专门用来处理复杂的任务流程。



## 概述

大多数情况下，使用合适的Tool、合适的提示词和模型，单智能体就能完成任务。我们也推荐大家优先使用单智能体，只有在一些特殊情况下才推荐使用多智能体系统。



### 使用场景

通常在以下几种情况下我们会使用Multi Agent：

- **上下文管理\(Context Management\)**：如果同时需要调用的工具很多，或者上下文内容很多，我们可以将任务拆分，交给不同的Agent处理

- **分布式开发\(Distributed development\)**：不同的团队独立开发和维护自己的Agent，并将他们组合成一个更大的Agent

- **并行\(Parallelization\)**：将任务拆分为多个子任务，并交给专门的Agent处理，并同时执行它们以加快处理速度





### 常见模式

多智能体协作的模式有很多种，比较常见的有：
![alt text](image-1.png)
- **Subagents**：**子代理模式**，一个主Agent将多个子Agent作为Tool来协调使用。所有请求都由主Agent处理，决定何时以及如何调用每个子Agent

![image\.png](assets/bb0112dc1c059098-image.png)
![alt text](image-2.png)
- **Handoffs**：**传递模型**，随着任务的执行改变state中的任务状态，从而触发路由变更或者触发Agent的配置变更，从而切换到其它Agent或者改变Agent的工具或系统提示（类似与一个新agent）。因此每个Agent都可以与用户交互，处理用户请求并返回响应。

![image\.png](assets/27898fd1bcab12a3-image%201.png)
![alt text](image-3.png)
- **Skills**：**技能模式**，只有1个Agent，根据任务按需加载Skill或知识

![image\.png](assets/1e74876296853f4c-image%203.png)
![alt text](image-4.png)
- **Router**：**路由模式**，1个负责路由的Agent对用户请求进行分类，将请求导向给一个或多个专门的Agent。最后再由一个Agent负责总结结果。

![image\.png](assets/0297b0068fc710d5-image%202.png)

我们从四个方面来对比这几种模式：

- Distributed development：是否支持不同团队独立开发维护

- Parallelization：是否支持并行运行多个subagent

- Multi\-hop：是否支持按照特定顺序依次执行多个subagent

- Direct user interaction：是否支持subagent直接与用户对话



对比如下：

|Pattern 模式|Distributed development|Parallelization|Multi\-hop|Direct user interaction|
|---|---|---|---|---|
|[Subagents](https://docs.langchain.com/oss/python/langchain/multi-agent/subagents)|⭐⭐⭐⭐⭐|⭐⭐⭐⭐⭐|⭐⭐⭐⭐⭐|⭐|
|[Handoffs](https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs)|\-|\-|⭐⭐⭐⭐⭐|⭐⭐⭐⭐⭐|
|[Skills](https://docs.langchain.com/oss/python/langchain/multi-agent/skills)|⭐⭐⭐⭐⭐|⭐⭐⭐|⭐⭐⭐⭐⭐|⭐⭐⭐⭐⭐|
|[Router](https://docs.langchain.com/oss/python/langchain/multi-agent/router)|⭐⭐⭐|⭐⭐⭐⭐⭐|\-|⭐⭐⭐|



当然，在实际开发中不局限与这四种模式，事实上我们可以把这些模式任意的混合使用，创造出无限的可能性。

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
