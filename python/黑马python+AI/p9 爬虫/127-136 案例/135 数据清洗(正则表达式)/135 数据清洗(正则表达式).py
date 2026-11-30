import re

s1 = "18809090000是我的手机号，188开头的，以00结尾的；我的另一个手机号是15500008888，两个QQ号分别是1259989092和13809091293821，邮箱为python666@163.com，请给我发邮件。"

# 正则表达式
# print(re.findall(r"188.*", s1))# * 匹配任意字符，0次或者多次
# print(re.findall(r"188.?", s1))# ? 匹配任意字符，0次或者1次
# print(re.findall(r"188.+", s1))# + 匹配任意字符，1次或者多次

# print(re.findall(r"188\d{8}", s1))# {8} 匹配任意字符，8次
# print(re.findall(r"155\d{6,10}", s1))# {6,10} 匹配任意字符，6-10次
# print(re.findall(r"155\d{6,}", s1))# {6,} 匹配任意字符，6次或者多次

# print(re.findall(r"1[38]\d{8}", s1))# [38] 匹配3或者8
# print(re.findall(r"1[^38]\d{8}", s1))# [^38] 匹配除3或者8之外的字符
# print(re.findall(r"1[3-9]\d{8}", s1))# [3-9] 匹配3-9之间的字符
# print(re.findall(r"^1[3-9]\d{9}", s1))# ^ 匹配字符串的开头
# print(re.findall(r"^1[3-9]\d{9}$", s1))# $ 匹配字符串的结尾

# print(re.findall(r"\w+@\w+\.\w+", s1))# \w 匹配任意字符(字母、数字、下划线, 其他语言字符)
# print(re.findall(r"\w+@\w+\.\w+", s1, re.ASCII))# \w 匹配任意字符(字母、数字、下划线), 忽略其他语言字符

# 注意
s2 = "现在的时间是2026-02-06 10:05:25，今天的天气还可以，气温是28度 "
print(re.findall(r"\d{4}-\d{2}-\d{2}", s2))
print(re.findall(r"(\d{4})-(\d{2})-(\d{2})", s2))