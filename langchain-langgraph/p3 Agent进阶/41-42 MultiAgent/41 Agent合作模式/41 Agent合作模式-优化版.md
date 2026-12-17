# 41 Agent合作模式

整理日期 2026-12-11（北京时间）。学习问答日期 2026-12-10。

来源　[原笔记](41%20Agent%E5%90%88%E4%BD%9C%E6%A8%A1%E5%BC%8F.md) · [原练习](41%20Agent%E5%90%88%E4%BD%9C%E6%A8%A1%E5%BC%8F.py)。

原目录的 `.py` 为 0 字节占位。

## 多 Agent 协作的选择

![课程模式对照](image.png)

**图表文字（`image.png`）**　图中星级是课程用于横向比较的定性参考。

| 模式 | 分布式开发 | 并行化 | 多跳 | 直接与用户交互 |
| --- | --- | --- | --- | --- |
| Subagents | 5 | 5 | 5 | 1 |
| Handoffs | — | — | 5 | 5 |
| Skills | 5 | 3 | 5 | 5 |
| Router | 3 | 5 | — | 3 |

### 使用场景

单 Agent 先用合适的工具和提示解决边界清楚的任务。分工适用于上下文或工具太多、多个团队需独立维护，或子任务相互独立且能够并发的情况。并发会增加调用协调和错误处理，是否值得需要根据实际等待和资源限制验证。

### 常见模式

![课件 Subagents 图](image-1.png)

**图中文字（`image-1.png`）**　User request → Main Agent。Main Agent 向 Subagent A/B/C 委派并收取结果，然后向用户输出 Response。

Subagents 中主 Agent 保持对话入口，子 Agent 接收其各自需要的任务输入。主 Agent 是否并发执行由实现和依赖约束决定。

![Subagents 原图](assets/bb0112dc1c059098-image.png)

**图中文字（`bb0112dc1c059098-image.png`）**　子 Agent A、B、C 分别双向连接 Main Agent，Response 从 Main Agent 发出。

![课件 Handoffs 图](image-2.png)

**图中文字（`image-2.png`）**　请求先到 Agent A。Agent A、B、C 通过状态驱动的交接切换处理阶段，各阶段可产生面向用户的 Response。

Handoffs 可以用一个 Agent 根据状态调整工具或系统指令，也可以切换实际上负责交互的 Agent。

![Handoffs 原图](assets/27898fd1bcab12a3-image%201.png)

**图中文字（`27898fd1bcab12a3-image 1.png`）**　Agent A、B、C 之间有双向路径，三者都有指向 Response 的路径。

![课件 Skills 图](image-3.png)

**图中文字（`image-3.png`）**　同一个 Agent 读取 Skill A、B、C 所需的知识或工作说明，再自行输出 Response。

在这次问答中，将 Codex 主 Agent 读取 `SKILL.md` 后继续完成任务理解为 Skills。实际分派给独立执行的子 Agent 再汇总时，才对应 Subagents 的委派。它们描述的是协作方式。客户端选择哪种底层模型可以单独变化。

![Skills 原图](assets/1e74876296853f4c-image%203.png)

**图中文字（`1e74876296853f4c-image 3.png`）**　只有一个 Agent 节点，分别指向三个 Skill 和最终响应。

![课件 Router 图](image-4.png)

**图中文字（`image-4.png`）**　请求先经 Router 分类，再发往一个或多个 Agent，之后进入 Synthesize 汇总结果。

![Router 原图](assets/0297b0068fc710d5-image%202.png)

**图中文字（`0297b0068fc710d5-image 2.png`）**　Agent A、B、C 分别把结果送入统一 Synthesize 节点，输出 Response。

## 对应代码与练习

本节原 `.py` 为空。[2.4_multi_agent.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.4_multi_agent.ipynb) 第 2 格是模式概述，第 17–25 格示范主 Agent 把三个专家包装为工具，第 27 格保存一次协调输出。可使用三个固定字符串替身练习委派，检查每个子任务只收到自身所需字段，用户看到的汇总含三条来源。

## 参考与补漏

对照 [同课 T15 多 Agent 系统设计](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/chapter3/T15-%E5%A4%9AAgent%E7%B3%BB%E7%BB%9F%E8%AE%BE%E8%AE%A1.md) 的模式与通信小节、[Video2Book LangChain 模块 05 教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md) 与 [Video2Book LangChain 模块 05 复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md) 的检索作为子智能体段，以及 [LangChain 模式比较](https://docs.langchain.com/oss/python/langchain/multi-agent)。课程 Video2Book 这段只作为分工补充。婚礼案例的实际接口与单元顺序以同课 Notebook 为准。
