# 58 2Step架构

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 1810-1955 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 1810—1955 行。

### 2\-Step RAG

2\-Step架构非常简单，就是严格遵循RAG流程：

![alt text](image.png)

把RAG的流程固化为两步：

1. **Retrieve**：检索知识库，返回知识片段

2. **Generate**：增强生成，基于知识片段增强Prompt和用户问题，调用模型生成答案



简单来说：就是每次发送请求给LLM之前，都修改提示词，拼接检索到的知识片段。



在LangChain中，提供了一个`@dynamic_prompt`装饰器，用来实现动态修改提示词。

![alt text](image-1.png)

示例代码：

```Python
*from langchain.agents.middleware import dynamic_prompt, ModelRequest
from langchain.chat_models import init_chat_model
*from dotenv import load_dotenv
load_dotenv()
*
# 0.定义动态提示词中间件
@dynamic_prompt
def rag_prompt(request: ModelRequest):
    # 1.拿到用户问题，也就是消息列表中的最后一条消息
    print("================User Message================")
    user_input = request.state['messages'][-1].text
    print(user_input, "\n")

    # 2.检索知识片段, list[Document], 拼接为字符串
    docs = vector_store.similarity_search(user_input, k=2)
    context = "\n\n".join(doc.page_content for doc in docs)
    print('=============== Context ====================')
    print(context, "\n")

    # 3.拼接新系统提示词
    return f'''
    你是一个教资考试专家，你根据上下文回答用户问题，不能自己编造答案。答案要简短，直接引用原文。
    Context: {context}
    '''
# 1.初始化模型
model = init_chat_model(
    "deepseek-v4-flash",
    extra_body={'thinking': {'type': 'disabled'}}
)

# 2.定义Agent
agent = create_agent(
    model,
    middleware=[rag_prompt],
**)*
```





测试：

```Python
from langchain.messages import HumanMessage
*# 测试*
response = agent.invoke({"messages":[HumanMessage("论语中教育的目的是什么？")]})
print("==============AI Message================")
print(response["messages"][-1].text)
```

结果：

```Markdown
================User Message================
论语中教育的目的是什么？ 

=============== Context ====================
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

==============AI Message================
以完善人格为教育的首要目的，培养士和君子。
```





我们再次调用，这次只打招呼：

```Python
*# 测试*
response = agent.invoke({"messages":[HumanMessage("你好")]})
print("==============AI Message================")
print(response["messages"][-1].text)
```



运行结果：

```JavaScript
================User Message================
你好 

=============== Context ====================
### （二）教育的属性  
教育的本质属性是有目的地培养人的社会活动。  
教育的永恒性。  
教育的历史性。  
教育的相对独立性。  
教育的长期性。  
教育的生产性。  
教育的民族性。

## 第二节 教育的定义  
### （一）教育的定义  
广义的教育是指一切有目的地增进人的知识和技能，发展人的智力和体力，影响人的思想品德的社会活动，具有目的性和社会性。广义教育包括社会教育、家庭教育、学校教育。广义的教育是人类社会有史以来就有的教育活动。  
狭义的教育就是指学校教育。  
教育的要素：教育者、受教育者、教育影响（主要是教育内容）。 

==============AI Message================
你好！请问有什么教资考试相关的问题需要我帮忙解答吗？
```

可以发现，尽管是发送一个简单问候语：“你好”，RAG完整流程还是执行了，检索了大量文档回来，这完全是浪费时间和资源。

## 相关资料

- [RAG查询优化](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/RAG%E6%9F%A5%E8%AF%A2%E4%BC%98%E5%8C%96.md)
- [RAG评估](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/RAG%E8%AF%84%E4%BC%B0.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
