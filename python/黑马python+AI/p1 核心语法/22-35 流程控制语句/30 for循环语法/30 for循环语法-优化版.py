# 原文件：30 for循环语法.py
# 配套笔记：30 for循环语法-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# # 定义要遍历的字符串
# msg = "Hello-Python"

# # 遍历字符串，并处理
# for i in msg:
#     print(i)
# else:
#     print("循环结束")

# # for循环：遍历输入的字符串

# msg = input("请输入需要遍历的字符串：")

# for s in msg:  # s 表示遍历出来的元素；msg 表示需要遍历的数据
#     print(f"元素：{s}")
# else:
#     print("遍历结束！")

# 例子
# 省略range默认起点0；输出仍为0到9。
for i in range(10):
    print(i)
