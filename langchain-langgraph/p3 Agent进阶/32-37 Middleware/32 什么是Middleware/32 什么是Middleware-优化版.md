# 32 什么是Middleware

整理日期 2026-12-10（北京时间）。12 月 10 日相关概念复习，原学习日期未确认。

来源　[原笔记](32%20%E4%BB%80%E4%B9%88%E6%98%AFMiddleware.md) · [原练习](32%20%E4%BB%80%E4%B9%88%E6%98%AFMiddleware.py)。

同目录原练习为空。代码和结果依据原笔记及下列 Notebook 的保存证据。
> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Middleware; lines: 1-58 -->

> 来源：[第2节. Middleware](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Middleware/%E7%AC%AC2%E8%8A%82.%20Middleware.md)，导出文件第 1—58 行。

## 第2节\. Middleware


![第 32 节配图 image.png](image.png)

**图中文字（image.png）**

请求进入模型，按需调用工具，再产出结果；插入中间件后可在 Agent 或模型前后执行钩子。


**Middleware**，也就是**中间件**，是一种控制Agent内部运行过程的技术，它在智能体运行的各个过程中预留钩子（hook），方便我们嵌入自定义操作。



Agent的默认执行流程和中间件嵌入钩子的对比如图：






![第 32 节配图 7f4e5c7dce47b4c0-image.png](assets/7f4e5c7dce47b4c0-image.png)

**图中文字（7f4e5c7dce47b4c0-image.png）**

模型决定 action，工具运行产生 observation 并回到模型，可以再次调用或输出。










**Agent核心执行循环**


![第 32 节配图 d7f6283deb7cc365-image 1.png](assets/d7f6283deb7cc365-image%201.png)

**图中文字（d7f6283deb7cc365-image 1.png）**

before_agent → before_model → wrap_model_call → after_model；如需工具，wrap_tool_call 回模型，否则 after_agent 给出结果。




**Agent核心执行循环**



![第 32 节配图 image-1.png](image-1.png)

**图中文字（image-1.png）**

作用场景包括请求修改、PII 脱敏、摘要、人工审核、模型选择和自定义状态。



基于Middleware可以实现各种高级功能，比如：

- **拦截和修改请求** \- 在模型调用前后对输入输出进行处理

- **实现PII(Personally Identifiable Information)脱敏** \- 自动检测和脱敏敏感个人信息

- **会话摘要管理** \- 当对话过长时自动压缩历史消息

- **人工审核机制** \- 在执行危险操作前等待人工确认

- **动态模型选择** \- 根据运行时条件选择不同的模型

- **自定义状态管理** \- 扩展Agent状态以跟踪额外信息





Middleware可以自己定义，也可以使用LangChain预定义好的。

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->

**补充（参考课程资料）**　一次 Agent 可跑多次模型/工具循环。节点钩子更新图状态，wrap 钩子包裹一次调用。12 月 8 日的替身验证确认：把 TavilySearch 放入 middleware 会触发 wrap_tool_call 属性错误。工具实例放在 tools，中间件放在 middleware。

## 参考与补漏

本次核对主题为中间件执行节点与包裹调用。Video2Book 是独立整理来源，分集和本地课节编号可能不同。

- 模块 04　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B004_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9704_%E4%B8%AD%E9%97%B4%E4%BB%B6%E7%9F%A9%E9%98%B5%E3%80%81Hook%E9%92%A9%E5%AD%90%E6%8B%A6%E6%88%AA%E4%B8%8E%E6%8C%81%E4%B9%85%E5%8C%96%E8%AE%B0%E5%BF%86%E6%9E%B6%E6%9E%84_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- [2.2_Middleware.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.2_Middleware.ipynb)
