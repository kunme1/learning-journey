# 59 AgenticRAG架构

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 1956-2106 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 1956—2106 行。

### Agentic RAG
![alt text](image.png)
Agent自主决定**何时检索、检索什么、用不用其他工具**。实现方式就是将检索器包装为Tool，Agent可以自主判合适调用工具来获取文档，甚至是多次检索，多轮迭代。





**适用**: 研究助手、复杂多步问答 —— 需要灵活组合多种能力的场景。



优缺点如下：

|✅ 好处|⚠️ 缺点|
|---|---|
|**只在需要时搜索**—LLM可以处理问候、跟进和简单查询，而不会触发不必要的搜索。|**两次LLM调用**——在执行搜索时，需要一个调用生成查询，另一个调用生成最终响应。|
|**上下文搜索查询** \-通过将检索作为“查询”的工具，LLM可以根据会话上下文的自定义查询。|**可能失控** \- LLM可能在实际需要时跳过搜索，或者在不必要时发出额外的搜索。|
|**允许多次搜索** \- LLM可以执行多个搜索来寻找答案。||

示例：

```Python
from langchain_core.tools import tool
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
*# ================Agentic RAG===================*

*# 1.加载环境变量*
from dotenv import load_dotenv
load_dotenv()

*# 2.初始化模型*
model = init_chat_model(
    "deepseek-flash",
    extra_body = {"thinking": {"type": "disabled"}}
)

*# 3.定义工具*
@tool
def retrieve_docs(query: str):
    *"""检索知识库，获取与用户提问相关的知识片段"""*

*    # 1.根据问题检索知识片段*
*    *documents = vector_store.similarity_search(query)

    *# 2.拼接知识片段*
*    *context = "\n".join([doc.page_content for doc in documents])

    return context

*# 4.定义Agent，绑定model和Tool*
agent = create_agent(
    model,
    tools=[retrieve_docs],
    system_prompt="你是一个教资考试专家，回答与教资相关问题时，必须调用工具检索文档，根据文档回答用户的问题，不能自己编造答案。答案要简短，直接引用原文。"
)
```





测试，询问知识问题：

```Python
*# 测试*
from langchain_core.messages import HumanMessage

response = agent.invoke(
    {"messages": [HumanMessage("论语中教育的目的是什么？")]} *# 查询重写*
)
for message in response['messages']:
    message.pretty_print()
```



输出：

```Plain Text
================================ Human Message =================================

论语中教育的目的是什么
================================== Ai Message ==================================
Tool Calls:
  retrieve_docs (call_00_DR796WqUSbaUH30KiWky4118)
 Call ID: call_00_DR796WqUSbaUH30KiWky4118
  Args:
    query: 论语 教育目的
================================= Tool Message =================================
Name: retrieve_docs

### （三）孔子及《论语》主要思想  
**教育作用**：庶、富、教；性相近，习相远。  
**教育对象**：“有教无类”，教育民主思想。  
**教育目的**：以完善人格为教育的首要目的，培养士和君子。  
**教学内容**：文、行、忠、义。  
**教学过程**：学、思、习、行。  
**教学原则**：因材施教、启发诱导、学思结合、谦虚笃实。  
**教师观**：其身正，不令而行；其身不正，虽令不从。

### （四）孟子主要思想  
**人性论**：人性本善，人先天具有仁、义、礼、智四个“善端”。  
**教育作用**：发扬善端，培养道德完人，得天下英才而教育之。  
**教学原则**：循序渐进，专心有恒。

### （五）荀子主要思想  
**人性论**：性恶论，化性起伪，善德是后天习得的，重视教育的作用。  
**教学原则**：学以致用，锲而不舍。
================================== Ai Message ==================================

根据文档记载，**《论语》中教育的目的是**：**以完善人格为教育的首要目的，培养士和君子。**
```





测试一下，仅问候：

```Python
*# 测试
from langchain_core.messages import HumanMessage

response = agent.invoke(
    {"messages": [HumanMessage("你好")]} # 查询重写
)
for message in response['messages']:
**    message.pretty_print()*
```

输出：

```Python
================================ Human Message =================================

你好
================================== Ai Message ==================================

你好！我是教资考试助手，可以帮你解答教师资格证考试相关的问题，包括报考条件、考试科目、备考建议等。请问有什么可以帮你的？
```



Agentic RAG可以自主思考，只在必要的时候调用RAG 。

## 相关资料

- [RAG查询优化](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/RAG%E6%9F%A5%E8%AF%A2%E4%BC%98%E5%8C%96.md)
- [RAG评估](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/RAG%E8%AF%84%E4%BC%B0.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
