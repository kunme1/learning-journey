# 原文件：导入模块.py
# 配套笔记：学习笔记-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 导入模块 ---> 调用方式: 模块名.功能名 / 别名.功能名
# import random
# import random as rd

# for i in range(100):
#     print(rd.randint(1, 100))

# 导入模块中的功能from ... import ... ---> 调用方式: 功能名 / 别名 ---> *:通配符
# 原rd缩写改为直接导入randint；随机数仍在1到100之间，不保证固定输出。
from random import randint
# from random import randint
# from random *
print(randint(1, 100))
