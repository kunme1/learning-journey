# 51 Markdown结构感知切分

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 1108-1190 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 1108—1190 行。

#### 结构感知切分
![alt text](image.png)
所谓**结构感知切分**，就是利用文档元数据识别文档本身的逻辑区块进行切分。



例如：**markdown**中的多级标题、**JSON**结构中的字段、**Html**中的标签等等。



LangChain都提供了对应不同文档类型的结构感知切分器，例如：

- MarkdownHeaderTextSplitter

- RecursiveJsonSplitter

- HTMLHeaderTextSplitter

- RecursiveCharacterTextSplitter\.from\_language\(\)

- \.\.\.

此处，我们以markdown为例来演示。



示例代码：

```Python
from langchain_text_splitters import MarkdownHeaderTextSplitter

*# 准备一段较长的文本*
with open('./resources/评估.md', 'r', encoding='utf-8') as f:
    doc = f.read()

*# 切分依据，这里是按照三级标题*
headers_to_split_on = [
    ("#", "Header 1"),
    ("##", "Header 2"),
    ("###", "Header 3"),
]

*# 创建切分器*
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on,
    strip_headers=False *# 文本中是否携带标题*
)

*# 切分文档，接收str，返回值是list[Document]*
chunks = markdown_splitter.split_text(doc)

for chunk in chunks:
    print(chunk.model_dump_json(indent=2))
```



**注意**：

- 由于`MarkdownHeaderTextSplitter`并未实现`TextSpliter`接口，它与前面的切分器不一样。只有一个`split_text`方法。

- `split_text`方法只接收字符串，返回值一定是`list[Document]`。





#### 总结

没有绝对正确的文档切分方式，一定要根据具体文档来具体判断。



如果你采用了MinerU这样的文本加载器，由于其输出的格式通常是Markdown，有严谨的文档结构，那我的建议切分方式是：

- 优先采用Markdown的**文档结构切分**，不仅语义完整度高，而且还能记住自己所处的章节

- 当基于文档结构切分的块太大时，可以对超过目标size的块采用**递归字符切分**，但要保留header到每一个分块

也就是说，可以**把多种切分器混合使用**。

## 相关资料

- [构建知识库（旧）](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/%E6%9E%84%E5%BB%BA%E7%9F%A5%E8%AF%86%E5%BA%93%EF%BC%88%E6%97%A7%EF%BC%89.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
