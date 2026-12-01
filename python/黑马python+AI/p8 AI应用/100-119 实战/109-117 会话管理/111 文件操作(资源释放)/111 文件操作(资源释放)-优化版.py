# 原文件：111 文件操作(资源释放).py
# 配套笔记：111 文件操作(资源释放)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 写文件


# # ======================= 释放资源方式一: =======================
# # 1.打开文件
# f= open("D:/专业技能/learning-journey/python/黑马python+AI/p8 AI应用/100-119 实战/109-117 会话管理/110 文件操作入门/静夜思.txt", "w",  encoding="utf-8" )

# # 2.写入文件内容
# try: 
#     f.write("静夜思(李白)\n\n")
#     f.write("床前明月光\n")
#     i = 1 / 0
#     f.write("疑似地上霜\n")
#     f.write("举头望明月\n")
#     f.write("低头思故乡\n")
# finally:
#     print("文件已关闭")
#     # 3.关闭文件
#     f.close()


# 原with内手动close与不可达输出改为外层捕获后观察closed；仍展示部分写入与除零；现在捕获预期异常后打印真实关闭状态。
from pathlib import Path
output_path = Path(__file__).with_name("资源释放-优化示例.txt")
try:
    with output_path.open("w", encoding="utf-8") as file:
        file.write("静夜思(李白)\n\n")
        file.write("床前明月光\n")
        _ = 1 / 0  # 保留故意触发点，观察资源关闭，不伪造后续诗句已写入。
except ZeroDivisionError:
    print("发生除零异常；with已关闭文件，前面写入的内容不会自动撤销")
print("文件已关闭：", file.closed)
