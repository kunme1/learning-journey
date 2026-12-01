# 原文件：119 知识扩展.py
# 配套笔记：119 知识扩展-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 读文件

# 纠正路径概念；注释修正不改变原有I/O模式。
"""
路径写法：

    相对路径：从当前工作目录cwd开始查找；脚本位置需通过__file__明确
        . ：当前目录 ---> ./resources/望庐山瀑布.txt   ./ 可以省略
        ..：上一级目录 ---> ../第2章/file/寻隐者不遇.txt ---> ../../第2章/file/寻隐者不遇.txt

    绝对路径：从文件系统根目录开始查找，文件位置的完整路径（注意：反斜杠在字符串中表示的是转义字符，\n \t）
        方式一：D:\\Python-Project\\py_project01\\第3章\\resources\\望庐山瀑布.txt
        方式二：D:/Python-Project/py_project01/第3章/resources/望庐山瀑布.txt
"""

# 读文件
# 原固定绝对读路径改为脚本旁原文；仅仅读取原文，追加内容另存。
from pathlib import Path
source_path = Path(__file__).with_name("望庐山瀑布.txt")
output_path = Path(__file__).with_name("追加-优化示例.txt")
with source_path.open("r", encoding="utf-8") as f:
    content = f.read()
    print(content)


# 写文件
# a: append，追加内容；w: write，覆盖内容；----> 文件不存在，则创建文件；
# 原追加原始诗文改为独立演示输出；保留a模式重复运行会再次追加的语义，不修改原文。
with output_path.open("a", encoding="utf-8") as f:
    f.write("1111\n\n")
    f.write("2222\n")
    f.write("111。\n")
    f.write("举头望明月，\n")
    f.write("低头思故乡。\n")
