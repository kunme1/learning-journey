# 原文件：main.py
# 配套笔记：学习笔记-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# # 导入模块,会执行模块中非函数体的代码
# import my_fun as mf

# # 使用模块中的功能
# mf.log_separator1()

# print(mf.PI)
# print(mf.NAME)

# 导入自定义模块中的功能
# from my_fun import log_separator1,log_separator3,PI,NAME
# 原通配符与未用random改为显式依赖；实际调用与输出保持，减少名字来源歧义。
from my_fun import PI, log_separator1, log_separator3

# 使用模块中的功能
print(PI)

log_separator1()
# log_separator2()
log_separator3()
# log_separator4()
