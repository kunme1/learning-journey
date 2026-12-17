# 32 什么是Middleware

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Middleware; lines: 1-58 -->

> 来源：[第2节. Middleware](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Middleware/%E7%AC%AC2%E8%8A%82.%20Middleware.md)，导出文件第 1—58 行。

## 第2节\. Middleware

![alt text](image.png)

**Middleware**，也就是**中间件**，是一种控制Agent内部运行过程的技术，它在智能体运行的各个过程中预留钩子（hook），方便我们嵌入自定义操作。



Agent的默认执行流程和中间件嵌入钩子的对比如图：





![image\.png](assets/7f4e5c7dce47b4c0-image.png)









**Agent核心执行循环**

![image\.png](assets/d7f6283deb7cc365-image%201.png)



**Agent核心执行循环**


![alt text](image-1.png)


基于Middleware可以实现各种高级功能，比如：

- **拦截和修改请求** \- 在模型调用前后对输入输出进行处理

- **实现PII(Personally Identifiable Information)脱敏** \- 自动检测和脱敏敏感个人信息

- **会话摘要管理** \- 当对话过长时自动压缩历史消息

- **人工审核机制** \- 在执行危险操作前等待人工确认

- **动态模型选择** \- 根据运行时条件选择不同的模型

- **自定义状态管理** \- 扩展Agent状态以跟踪额外信息





Middleware可以自己定义，也可以使用LangChain预定义好的。

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
