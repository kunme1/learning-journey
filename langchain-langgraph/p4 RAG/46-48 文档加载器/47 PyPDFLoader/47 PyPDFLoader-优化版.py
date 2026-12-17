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
