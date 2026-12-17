# 51 Markdown结构感知切分 · 练习与复盘

2026 年 12 月 15 日更新，初版 12 月 13 日（北京时间） · 相关问答记录于 12 月 12 日、13 日 · [原课节笔记](51%20Markdown%E7%BB%93%E6%9E%84%E6%84%9F%E7%9F%A5%E5%88%87%E5%88%86.md) · [原脚本（空）](51%20Markdown%E7%BB%93%E6%9E%84%E6%84%9F%E7%9F%A5%E5%88%87%E5%88%86.py)

## 从标题恢复一段正文的上下文

![结构感知切分课件](image.png)

**原图文字版（同目录 image.png，原笔记现已引用）**　结构感知切分利用文档元数据识别逻辑区块。图中列出 MarkdownHeaderTextSplitter、RecursiveJsonSplitter、HTMLHeaderTextSplitter，分别对应 Markdown 标题、JSON 结构和 HTML 标题。左栏代码与右栏方法签名如下。右栏仅展示接口，Document 来自 langchain_core.documents，不要用这个空方法覆盖库实现。

```python
# 创建 Markdown 结构感知切分器
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[  # 文档结构识别的标题，可自定义
        ("#", "H1"),
        ("##", "H2"),
        ("###", "H3"),
    ],
    strip_headers=True,  # 正文是否去除文本中的标题
)
```

```python
def split_text(self, text: str) -> list[Document]:
    """Split markdown file.

    Args:
        text: Markdown file.
    Returns:
        List of Document objects.
    """
```

**12 月 13 日问答**　每个二元组左边是要识别的标题标记，右边是写入 metadata 的键名，实际标题文本才是值。例如 `## 安装` 对应 `{"H2": "安装"}`。原笔记与配套 Notebook 第 1 格设置 False，保留正文中的标题。截图为 True，标题仍可进入元数据。

## 空标题和层级变化

在上图构造语句前加入 `from langchain_text_splitters import MarkdownHeaderTextSplitter`。用下面的片段替代读取文件的步骤，逐次替换 tail。

```python
tail = "## F\n句子"
chunks = markdown_splitter.split_text("# A\n## B\n### C\n" + tail)
for chunk in chunks:
    print(chunk.metadata, chunk.page_content)
```

| 追加内容 | True 时实测结果 |
|---|---|
| 空字符串 | 仅有标题，无正文，返回空列表 |
| #### D | 四级标题未配置，被当作正文，继承 A、B、C |
| 三级标题 E 后接正文 | 同级替换，元数据为 A、B、E |
| 二级标题 F 后接正文 | H2 替换为 F，移除 H3，只保留 A、F |

False 时只含三级标题的文本也能生成块。配套 Notebook 的原例从“评估.md”读取字符串，输出含“第一章 教育概述”等元数据。上述小样本另行离线实测。

## 分块前后的正文从哪里看

**补充（12 月 13 日问答）**　切分结果 `documents[0]` 是 `Document`，正文在 `page_content`，标题在 `metadata`。入库后也可以查看课例的内存实现 `vector_store.store`，例如以实验中的 `doc_1` 查找。配套《06.VectorStore》第 4 格保存了 21 个切块，第 5 格用 `enumerate(documents, start=1)` 分配 `doc_1` 等 ID，第 10 格入库，第 11 格示范删除 `doc_1` 与 `doc_2`。删后可改看仍存在的键，如 `doc_3`。第 13 格保存了 `doc_3` 的搜索输出。

```python
print(documents[0].page_content)
print(documents[0].metadata)

stored = vector_store.store.get("doc_1")
if stored is not None:
    print(stored["text"])
    print(stored["metadata"])
```

`text`、`metadata`、`vector` 是本课程使用的 `InMemoryVectorStore` 记录结构。`.store` 适合学习时检查该实现。要看保存的检索结果，可用返回 `Document` 的查询方法。VS Code 中可打印正文后在输出菜单选 `Open Cell Output in Text Editor`，再从编辑器标签选 `Move into New Window`。界面路径来自 12 月 13 日记录，本批用课程输出核对数据结构，未复操作 UI。

**补充（参考课程资料）**　课节原文新增了配图引用，也保留“先按标题分块，过长时递归字符二次切分”的建议。二次切分可将第一阶段的 `list[Document]` 传给 `RecursiveCharacterTextSplitter.split_documents`，检查每个子块仍保留原标题元数据。图中 `strip_headers=True`，课节代码用 `False`。正文与元数据分开决定是否保留标题，可在输出中分别核对。

补充对照 [课程 Notebook《06.VectorStore》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/06.VectorStore.ipynb)、[Video2Book 模块 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)的结构化切分小节与[Video2Book 复习笔记 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md)。

## 为什么 chunk 能调用 model_dump_json

**补充（参考课程资料）**　Document 将正文和便于溯源的 metadata 分开保存。本次检查继承链为 `Document → BaseMedia → Serializable → BaseModel`。库内部创建实例，调用方不需要额外导入基类。查看 `type(chunk).model_fields` 可见字段声明，`chunk.model_dump()` 返回当前字段字典，`chunk.model_dump_json(indent=2)` 返回 JSON 字符串。列表和普通字典没有后一个方法，序列化普通兼容数据可用 `json.dumps`。

```python
from pydantic import BaseModel, Field

class ChunkInfo(BaseModel):
    index: int = Field(ge=0)
    title: str | None = None

print(ChunkInfo(index="2").model_dump_json())
```

实测默认模式下得到 `{"index":2,"title":null}`。负数和 None 作为 index 都被拒绝。Pydantic v2 在运行时做校验与转换。允许 None 和允许省略是两个条件，此处 title 有默认值。12 月 12 日的测试还核对了严格模式拒绝整数字符串、`model_validate` 读取对象及 `model_validate_json` 读取 JSON。Python 类型注解本身不会自动执行这些校验。

**复习与取舍**　保留 `chunks` 表示列表、`chunk` 表示其中一个对象。调试只看一个块时先检查列表非空，避免格式化整份文档。先用上表预测标题变化，再给长章节追加按长度二次切分，检查子块能否保留上层标题。

## 参考与补漏

对照 [Video2Book 模块 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)（P104–P110）和[复习笔记 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md)，参照[学习者指南的 RAG 部分](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/02-%E5%AD%A6%E4%B9%A0%E8%80%85%E7%AC%94%E8%AE%B0-study-notes/langchain-langgraph/2.%20LangChain_LangGraph_%E5%AE%8C%E6%95%B4%E6%8C%87%E5%8D%97.md)与 Python [模块14](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/textbooks/%E6%A8%A1%E5%9D%9714_%E9%9D%A2%E5%90%91%E5%AF%B9%E8%B1%A1%E5%9F%BA%E7%A1%80%EF%BC%9A%E7%B1%BB%E4%B8%8E%E5%AF%B9%E8%B1%A1%E3%80%81%E5%AE%9E%E4%BE%8B%E6%96%B9%E6%B3%95%E5%8F%8A%E5%B1%9E%E6%80%A7%E4%BD%93%E7%B3%BB_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)、[笔记07](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/notes/%E7%AC%94%E8%AE%B007_%E6%A8%A1%E5%9D%97%E5%8C%96%E7%BB%84%E7%BB%87%E4%B8%8E%E9%9D%A2%E5%90%91%E5%AF%B9%E8%B1%A1%E7%BC%96%E7%A8%8B_%E7%AC%94%E8%AE%B0.md)。本节重点核对了实例方法、Document 元数据与标题继承。两套课程的分集编号独立。

[课程 Notebook · 04.文档切分-结构感知切分](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/04.%E6%96%87%E6%A1%A3%E5%88%87%E5%88%86-%E7%BB%93%E6%9E%84%E6%84%9F%E7%9F%A5%E5%88%87%E5%88%86.ipynb) 的格号从 1 开始，包含 Markdown 格。配套文件只用于对照，本目录未找到对应的个人 Notebook。原 .py 为 0 字节，没有可修改的原脚本逻辑、命名或性能问题。正文示例单独标注验证范围。
