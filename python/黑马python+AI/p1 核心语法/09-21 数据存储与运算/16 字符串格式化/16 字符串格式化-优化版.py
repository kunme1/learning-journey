# 原文件：16 字符串格式化.py
# 配套笔记：16 字符串格式化-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# %s
# 案例 ---> str(int数字) --->转为字符串
name = "kunme1"
age = 21 # 需要转为字符串
# 原名 pro → major：专业英文含义更明确，不改用户名等数据；同步调用点，保留数据。
major = "人工智能"
hobby = "python"
print("大家好，我是" + name + "，今年" + str(age) + "岁，专业是" + major + "，爱好是" + hobby)
print("大家好，我是%s，今年%s岁，专业是%s，爱好是%s" % (name, age, major, hobby))


#f"内容{变量/表达式}"
print(f"大家好，我是{name}，今年{age}岁，专业是{major}，爱好是{hobby}")
