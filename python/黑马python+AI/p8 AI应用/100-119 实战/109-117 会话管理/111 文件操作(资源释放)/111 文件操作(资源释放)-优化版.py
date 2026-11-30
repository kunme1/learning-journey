"""来源：111 文件操作(资源释放).py
配套笔记：111 文件操作(资源释放)-优化版.md
整理日期：2026-11-28；原始练习保留。
"""

from pathlib import Path

# 原脚本写入P110目录。改为当前课节自己的文件，避免演示覆盖相邻课节。
poem_path = Path(__file__).resolve().parent / "静夜思.txt"
poem_file = None
try:
    # 原with内还手动close；文件对象会在退出with时自动关闭。
    with open(poem_path, "w", encoding="utf-8") as poem_file:
        poem_file.write("静夜思(李白)\n\n")
        poem_file.write("床前明月光\n")
        # 原 i = 1 / 0；i无后续用途，保留除零表达式以演示异常清理。
        1 / 0
        # 原后续四次write、打印及close执行不到。这里不假装补写完整诗文。
finally:
    # 原打印放with内部，既不是关闭后的状态，且此异常路径执行不到。
    if poem_file is not None:
        print(f"文件已关闭: {poem_file.closed}")
# ZeroDivisionError仍向外传播；with关闭文件不等于捕获异常或回滚前面写入。
