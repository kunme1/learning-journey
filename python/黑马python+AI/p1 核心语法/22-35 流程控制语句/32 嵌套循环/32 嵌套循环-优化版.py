# 原文件：32 嵌套循环.py
# 配套笔记：32 嵌套循环-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 案例
m = int(input("请输入长度："))
n = int(input("请输入宽度："))

# print自带换行，不符合预期
# for j in range(0, n):
#     for i in range(0,m):
#         print("* ")
#     print("\n")

# 原内层逐个print改为一行字符串重复；新增字符串乘整数；非负尺寸的图案及行末空格保持，减少print调用；输出量仍为O(mn)。
for _ in range(n):
    print("* " * m)
