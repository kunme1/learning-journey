# 47 PyPDFLoader

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 489-546 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 489—546 行。

#### PyPDFLoader
![alt text](image.png)
PyPDFLoader顾名思义，是加载PDF文件的加载器，依赖于pypdf，在LangChain的Community社区对其提供了支持。

**注意**：langchain\-community不再被langchain官方维护，也不再推荐使用，这里只做演示，不做推荐。



先安装对应依赖：

```Python
uv add langchain-community pypdf
```

PyPDF 支持两种模式：

- `single`：整个文档作为一个Document，但是可以自定义文档页与页之间的分隔符

- `page`：每页作为一个Document

它可以把PDF加载为多种格式：json、Markdown、html、文本等。



示例：

```Python
from langchain_community.document_loaders import PyPDFLoader

*# 初始化并配置文档加载器*
loader = PyPDFLoader(
    file_path='resources/贵州茅台研报.pdf',
    mode="page" *# single: 整个文件作为1页文档. page：按PDF分页*
)

*# 加载PDF文件，得到list[Document]*
docs = loader.load()
print(f'文档数量:{len(docs)}')

*# 遍历，得到每一个Document，都包含page_content和metadata两个属性*
for i, doc in enumerate(docs):
    print(f"==============Doc_{i}=================")
    print("metadata = ", doc.metadata)
    print("page_content = ", doc.page_content)
```

把文档保存到本地看看：

```Python
*# 写到本地看看*
with open("./resources/r1.md", "w", encoding="utf-8") as f:
    f.write(docs[0].page_content)
```

会发现整篇文档格式混乱，毫无格式可言。显然，pypdf对于复杂的pdf处理起来并不拿手。

## 相关资料

- [构建知识库（旧）](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/%E6%9E%84%E5%BB%BA%E7%9F%A5%E8%AF%86%E5%BA%93%EF%BC%88%E6%97%A7%EF%BC%89.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
