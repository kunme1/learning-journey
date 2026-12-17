# 46 基础API介绍

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 382-488 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 382—488 行。

## 构建知识库

知识库构建的完整流程如图：

![alt text](image.png)

主要包含4个步骤：

- 文档加载

- 文档切分

- 向量化

- 存入向量库



我们接下来就逐一学习每个步骤对应的工具。



### 文档加载（Document Loaders）
![alt text](image-1.png)
企业真实业务场景中，需要加载的文档类型多种多样，例如：

- PDF

- Word

- Text

- CSV

- Html

- \.\.\.



这些不同来源的数据格式、文档结构存在很大的差异，更离谱的是PDF文档中还有很多的扫描件。而RAG系统更擅长的是处理普通文本，因此不管是哪种文档来源，都需要经过处理变成普通文本才能存入向量库。



但是，如此多不同种类的文档，我们该如何处理呢？



LangChain提供了丰富的**文档加载器**（**Document Loaders**），支持从各种来源加载文档，例如：

- **Webpages**: 将网页内容加载为Document，例如WebBaseLoader

- **PDFs**: 将PDF文件加载为Document，例如PyPDF、OpenDataLoader PDF

- **CommonFiles**: 各种常见文件类型加载为Document，例如TextLoader、CSVLoader

- **Social platforms**: 从社交媒体加载文档，例如Twitter、Reddit

- **Messaging services**: 从消息平台加载文档，例如Telegram、WhatsApp、Discord

- **Productivity tools**: 从常用的生产力工具中加载文档，例如Figma、Github、Slack

更多文档加载器参考LangChain官网：https://docs\.langchain\.com/oss/python/integrations/document\_loaders\#all\-document\-loaders





#### BaseLoader和Document

LangChain提供的所有加载器都继承了`BaseLoader`，因此都具有通用的文档加载方法：

- `load()` : 一次性加载所有文档



`BaseLoader`的部分源码如下：

```Python
class BaseLoader(ABC):  *# noqa: B024*
*    """Interface for document loader. """*

*    *def load(self) -> list[Document]:
        *"""Load data into `Document` objects.*

*        Returns:*
*            The documents.*
*        """*
*        *return list(self.lazy_load())
     
     # ... 略
```



可以看到，`load()`方法加载数据后返回的list，其中是 `Document` 对象，是LangChain中用来表示文档片段的对象。包含两个核心字段：

- `page_content`: 文档内容

- `metadata`: 元数据（如来源、页码等）



下面，我们以PDF文档加载为例，看看LangChain的Document Loader如何使用。

## 相关资料

- [构建知识库（旧）](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/%E6%9E%84%E5%BB%BA%E7%9F%A5%E8%AF%86%E5%BA%93%EF%BC%88%E6%97%A7%EF%BC%89.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
