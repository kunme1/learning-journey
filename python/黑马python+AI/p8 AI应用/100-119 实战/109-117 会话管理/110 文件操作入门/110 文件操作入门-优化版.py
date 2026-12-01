# 原文件：110 文件操作入门.py
# 配套笔记：110 文件操作入门-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# # 读文件
# # 1.打开文件
# f= open("D:/专业技能/learning-journey/python/黑马python+AI/p8 AI应用/100-119 实战/109-117 会话管理/110 文件操作入门/望庐山瀑布.txt", "r",  encoding="utf-8" )

# # 2.读取文件内容
# # content = f.read()# 读取所有内容
# # print(content)

# content_list = f.readlines()
# for line in content_list:
#     print(line.strip())

# # 3.关闭文件
# f.close()




# 写文件
# 1.打开文件
# 原绝对路径改为脚本旁独立示例文件；文本内容保持，不覆盖原练习的静夜思.txt。
from pathlib import Path
output_path = Path(__file__).with_name("静夜思-优化示例.txt")
f = output_path.open("w", encoding="utf-8")

# 原多次write及手动close改为with负责关闭、一次写入整段；写入文本保持；遇异常也关闭句柄，不提供内容回滚。
with f:
    f.write("静夜思(李白)\n\n床前明月光\n疑似地上霜\n举头望明月\n低头思故乡\n")
