# 原文件：15 字符串拼接.py
# 配套笔记：15 字符串拼接-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 字符串拼接
s1 = "人生苦短" "我用python"
print(s1)

s2 = "人生苦短" + "我用python"
print(s2)

msg1 = "人生苦短"
msg2 = "我用python"
print("龟叔说：" + msg1 + "," +  msg2)

# 案例 ---> str(int数字) --->转为字符串
name = "kunme1"
age = 21 # 需要转为字符串
# 原名 pro → major：专业英文含义更明确，不改用户名等数据；同步调用点，保留数据。
major = "人工智能"
hobby = "python"
print("大家好，我是" + name + "，今年" + str(age) + "岁，专业是" + major + "，爱好是" + hobby)
