# 55 认识VectorStore

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 1454-1556 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 1454—1556 行。

### 向量库（Vector Stores）

向量库用于存储和检索向量化后的文档。LangChain支持多种向量库：

|向量库|特点|适用场景|
|---|---|---|
|`InMemoryVectorStore`|内存存储，零配置|测试学习|
|`Chroma`|轻量级，支持持久化|中小规模|
|`FAISS`|高性能，支持GPU|大规模检索|
|`Milvus`|高性能，支持GPU|大规模检索|



更多支持的向量库参考LangChain官方文档：https://docs\.langchain\.com/oss/python/integrations/vectorstores



LangChain提供了统一的`VectorStore`接口，使你可以用统一的方式调用任意向量库：

- `add_documents`: 添加文档到向量库（不用自己做文本向量化，只要提供好向量模型即可）

- `delete`: 根据id删除某个文档

- `similarity_search`: 基于相似度检索与用户问题有关的文档



也就是说，LangChain的`VectorStore`把向量数据库与EmbeddingModel合并在一起了：

- 存储文档时，VectorStore会自动把文档转向量，写入向量数据库

- 检索文档时，VectorStore会自动把用户问题转向量，再去向量数据库搜索



接下来，我们以`InMemoryVectorStore`为例讲解VectorStore的用法。



#### 准备文档

我们先准备好要存入向量库的文档：

```Python
from langchain_text_splitters import MarkdownHeaderTextSplitter

*# =============1.准备文档================*
with open('./resources/评估.md', 'r', encoding='utf-8') as f:
    doc = f.read()

*# =============2.切分文档================*
*# 切分依据，这里是按照三级标题*
headers_to_split_on = [
    ("#", "h1"),
    ("##", "h2"),
    ("###", "h3"),
]

*# 创建切分器*
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on,
    strip_headers=False *# 在正文中是否去除标题，False，不去除*
)

*# 切分文档, 返回的是 list[Document]*
docs = markdown_splitter.split_text(doc)

for i, doc in enumerate(docs, start=1):
    doc.id = f'doc_{i}'
```



#### 初始化VectorStore

`InMemoryVectorStore`是LangChain提供的用于测试的轻量级向量库，基于内存实现，使用非常简单。

只需要两步：

- 1\.初始化向量模型

- 2\.初始化`InMemoryVectorStore`，传入向量模型



示例：

```Python
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings

*# 1.初始化向量模型*
ollama_embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",  *# 性价比高的模型*
*    *dimensions=1024  *# 可选：减少维度以节省存储*
)

*# 2.初始化向量数据库*
vector_store = InMemoryVectorStore(embedding=ollama_embeddings)
```

## 相关资料

- [构建知识库（旧）](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/%E6%9E%84%E5%BB%BA%E7%9F%A5%E8%AF%86%E5%BA%93%EF%BC%88%E6%97%A7%EF%BC%89.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
