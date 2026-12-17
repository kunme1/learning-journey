# 49 文档切分策略和基础API

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 842-941 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 842—941 行。

### 文本切分（Text Splitters）

LLM的上下文窗口有限，不能将加载的整个文档扔进去，需要将文档切分成合适大小的块（chunk）。

![alt text](image.png)

但是到底该切多大呢？这可不能随意，因为我们要考虑两点：

- **检索精准度**：能精准找到与问题最相关的chunk（知识片段）

- **语义完整度**：检索到的chunk必须能覆盖回答用户问题的所有信息



而这两点是矛盾的，RAG是根据**整个chunk的语义生成一个向量**，

- chunk越大，噪音越多，语义越不精准，检索精度就低；但同时语义完整度就越高

- chunk越小，噪音越少，语义越精准，检索精度就高；但同时语义完整度就越低



总结：

- **太大**: 包含过多无关信息，检索精度下降

- **太小**: 丢失上下文，语义不完整



那么，该如何切分出合适大小的chunk呢？



常见的文档切分策略如下：

|策略名称|核心原理|✅ 优点|❌ 缺点|适用场景|
|---|---|---|---|---|
|**语义切分**<br>|用嵌入模型计算相邻句子相似度，在低于阈值时切分，识别主题转折点。|最大限度保持语义连贯性，分块质量高。|计算成本高，依赖嵌入模型精度。|对语义完整性要求极高的场景，如学术论文、法律文件。|
|**固定长度切分**<br>|按预设字符数或Token数切分<br>|实现简单，速度快，可预测。|易在句子中间截断，严重破坏语义完整性。或者出现超大块。|日志、代码等结构不敏感文本；或作为性能基线。|
|**递归切分**<br>|按优先级分隔符（如段落`\n\n` \> 句子`。`）逐级递归分割，直至满足大小要求。|尊重文档结构，语义完整性好，能动态调整。|对无标准分隔符的文本效果下降。|**通用首选**，适用于报告、文章等大多数规范文档。|
|**滑动窗口切分**|固定窗口，通过高重叠率（如20%）滑动生成连续分块，保留上下文。|上下文连接紧密，避免信息断裂。|冗余度高，存储和计算开销大。|可以与其它策略结合|
|**结构感知切分**<br>|利用文档元数据（如Markdown/HTML标题）识别逻辑区块进行切分。|天然符合文档组织逻辑，结构清晰准确。|需要格式良好的文档，灵活性受限。|Markdown、网页等有清晰原生结构的文档。|



LangChain对常见的切分策略都有支持，接下来我们就来学习这些切分策略。



#### TextSplitter接口

首先，我们需要安装`langchain-text-splitters`依赖：

```Python
uv add langchain-text-splitters
```



LangChain中提供了各种不同的切分策略，并且提供了统一的接口：`TextSplitter`，其部分源码如下：

```Python
class TextSplitter(BaseDocumentTransformer, ABC):

    @abstractmethod
    def split_text(self, text: str) -> list[str]:
        *""" Split text.*
        *Args:*
        *    text: The text to split.*
        
        *Returns:*
        *    A list of text chunks.*
        *"""*
    
    def split_documents(self, documents: Iterable[Document]) -> list[Document]:
        *"""Split documents.*
    *    Args:*
    *        documents: The documents to split.*
    
    *    Returns:*
    *        A list of split documents.*
    *    """*
        # ... 略
```

其中最常用的两个函数：

- `split_text`：接收普通文本，返回的是切分好的文本列表

- `split_documents`：接收的是`Document`列表，返回的是切分后的`Document`列表



因此，LangChain中大部分的切分器都实现了`TextSplitter`接口，提供了这两个方法，虽然**切分规则不同，但用法是大同小异**。

## 相关资料

- [构建知识库（旧）](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/%E6%9E%84%E5%BB%BA%E7%9F%A5%E8%AF%86%E5%BA%93%EF%BC%88%E6%97%A7%EF%BC%89.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
