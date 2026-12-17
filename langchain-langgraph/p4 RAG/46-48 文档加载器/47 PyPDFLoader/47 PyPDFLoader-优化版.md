# 47 PyPDFLoader

整理日期 2026-12-11（北京时间）。实践记录 2026-12-10，变量树问答 2026-12-11。

来源　[原笔记](47%20PyPDFLoader.md) · [原练习](47%20PyPDFLoader.py) · [Python 优化版](47%20PyPDFLoader-%E4%BC%98%E5%8C%96%E7%89%88.py)。

原目录的 `.py` 为 0 字节占位。

## PyPDFLoader

![PyPDFLoader 课件](image.png)

**图中文字（`image.png`）**　左图展示 `BaseLoader.load()` 汇集 `lazy_load()` 的结果。右图构造 `PyPDFLoader(file_path="贵州茅台研报.pdf", mode="single")`，调用 `docs = loader.load()`，然后打印 `len(docs)`。图中 `single` 表示整份 PDF 合为一个 `Document`，`page` 表示按物理页产生多个 `Document`。

```python
# 左图提取流程的关键行
return list(self.lazy_load())

# 右图加载器指定整篇模式
loader = PyPDFLoader(file_path="贵州茅台研报.pdf", mode="single")
docs = loader.load()
print(f"文档数量:{len(docs)}")
```

PyPDFLoader 是 `langchain_community` 中基于 `pypdf` 的加载器。`load()` 返回 `list[Document]`。`page_content` 是提取到的正文字符串，`metadata` 保存来源、页码或 PDF 自带字段，键名取决于模式与版本。把正文写到 `.md` 只会改变保存文件名和格式容器，提取器仍可能丢失版式、表格和阅读顺序。[PyPDFLoader API](https://reference.langchain.com/python/langchain-community/document_loaders/pdf/PyPDFLoader)

## 按页加载并检查变量

```python
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("resources/贵州茅台研报.pdf", mode="page")
docs = loader.load()
print(len(docs))
print(docs[0].metadata)
print(docs[0].page_content[:120])
```

原课件 Notebook 使用 `single`，第 1 格保存的是 `文档数量:1`。原笔记示例使用 `page`。12 月 10 日的内核排查记录里，实际用同一课程 PDF 按页得到 6 项，本批离线复核 `page` 为 6 项、`single` 为 1 项，按页模式首项含 `page` 键。截图中的 `docs` 列表、`Document` 的 `metadata` 与 `page_content` 是看变量树时要找的三层对象。

在 VS Code 打开 `notebook.variablesView`，运行这一格，按 `Ctrl+Shift+D` 在侧栏展开 **Notebook Variables → docs → 0**。内核提供子节点时，可逐层看属性。显示截断时可在下一格单独打印属性。截图来自 PyCharm，本批核过 VS Code 入口与设置，未在用户界面实测。[VS Code Notebook Variables 入口](https://github.com/microsoft/vscode-jupyter/issues/16460#issuecomment-2678750500)

### 终端复习写法

原笔记第 37–61 行依赖当前目录，循环打印整段文字并另演示写文件。本课优化版从命令行接收路径，只输出总数、首项元数据键与前 120 个字符。`docs` 和 `doc` 在多文档/单文档循环中语义清楚，可以保留。只消费前几项的场景可研究 `lazy_load()` 以减少结果列表占用，提取性能受实际 PDF 版式和解析器影响，本批未测。

完整示例见 [Python 优化版](47%20PyPDFLoader-%E4%BC%98%E5%8C%96%E7%89%88.py)。

```python
"""来自 47 PyPDFLoader.md 和 01.文档加载器-Pypdf.ipynb 第 1 格。

配套：47 PyPDFLoader-优化版.md。同目录原 .py 是空占位。
"""
from argparse import ArgumentParser
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader


def main() -> None:
    parser = ArgumentParser(description="检查 PDF 加载后的文档数量与首项内容")
    parser.add_argument("pdf_path", type=Path)
    parser.add_argument("--mode", choices=("page", "single"), default="page")
    args = parser.parse_args()

    # 原例依赖 Notebook 工作目录中的固定相对路径，还会打印整份 PDF。
    # 改为调用时传路径，输出数量、首项元数据字段名和前 120 个字符。
    # load() 仍返回列表，供在 Notebook 中继续查看 docs 时使用。
    docs = PyPDFLoader(str(args.pdf_path), mode=args.mode).load()
    print(f"文档数量：{len(docs)}")
    if docs:
        print("首项元数据字段：", ", ".join(sorted(docs[0].metadata)))
        print(docs[0].page_content[:120])


if __name__ == "__main__":
    main()
```

## 参考与补漏

核对 [01.文档加载器-Pypdf.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/01.%E6%96%87%E6%A1%A3%E5%8A%A0%E8%BD%BD%E5%99%A8-Pypdf.ipynb) 第 1 格、[Video2Book LangChain 模块 05 教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md) 的 PDF 加载器与数据处理段、[Video2Book LangChain 模块 05 复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md) 的 PyPDFLoader 条目。补齐了按页/整篇模式、元数据、版式限制与 Notebook 变量树。原笔记的写文件示例仅做静态阅读。
