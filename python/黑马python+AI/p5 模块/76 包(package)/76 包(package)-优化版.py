# 原文件：76 包(package).py
# 配套笔记：76 包(package)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 1. 导入模块
# 形式1
# import utils.my_fun

# utils.my_fun.log_separator1()
# utils.my_fun.log_separator2()

# from utils import my_fun

# my_fun.log_separator1()

# 注意：如果要通过 from utils import * 导入包下的所有模块，需要在 __init__.py 文件中添加 __all__=[]

# from utils import *
# my_fun.log_separator1()
# my_fun.log_separator3()

# print(my_var.PI)
# print(my_var.NAME)

# 2. 导入模块中的功能
# from 绝对路径:从项目的根目录下找,相对路径: 在.py的同文件夹下
# 原直接运行编号目录脚本找不到相邻utils；明确加入课程模块根目录；直接运行可找到原utils；这是教学脚本的路径修复，包项目宜使用-m入口。
from pathlib import Path
import sys
module_root = str(Path(__file__).resolve().parents[1])
if module_root not in sys.path:
    sys.path.insert(0, module_root)
from utils.my_fun import log_separator1, log_separator3

log_separator1()
log_separator3()
