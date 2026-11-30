"""来源：110 文件操作入门.py
配套笔记：110 文件操作入门-优化版.md
整理日期：2026-11-28；原始练习保留。
"""

from pathlib import Path

# 原写入路径写死D盘完整目录；按脚本位置定位，终端工作目录变化也能找到。
poem_path = Path(__file__).resolve().parent / "静夜思.txt"
# 原六次 write，改为相邻字符串自动拼接，逐字保留本次原练习数据。
# with 离开缩进块时自动关闭；w仍会覆盖已有文件，与原模式一致。
with open(poem_path, "w", encoding="utf-8") as poem_file:
    poem_file.write(
        "静夜思(李白)\n\n"
        "床前明月光\n"
        "疑似地上霜\n"
        "举头望明月\n"
        "低头思故乡\n"
    )
