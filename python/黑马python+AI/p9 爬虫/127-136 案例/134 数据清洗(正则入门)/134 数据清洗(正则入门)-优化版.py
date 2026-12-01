# 原文件：134 数据清洗(正则入门).py
# 配套笔记：134 数据清洗(正则入门)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
import re

s1 = "18809090000是我的手机号，你记住了吗？我的另一个手机号是18800008888，两个QQ号分别是155998992 和 18809091293821 你记住了吗?"
s2 = "我的手机号是18809090000，你记住了吗？我的另一个手机号是18800008888，两个QQ号分别是155998992 和 18809091293821 你记住了吗?"


# match - 从字符串的开头开始匹配(匹配第一个匹配项) ---> 匹配成功返回Match对象，匹配失败返回None
# result = re.match(r"1[3-9]\d{9}", s1)
# assert result is not None
# print(result.group())# 获取到匹配项
# print(result.span())# 获取匹配项的索引位置
# print(result.start())# 获取匹配项的开始索引位置
# print(result.end())# 获取匹配项的结束索引位置


# None没有group匹配项

# result = re.match(r"1[3-9]\d{9}", s2)
# assert result is not None
# print(result.group())

# search - 从任意位置开始，搜索第一个匹配项 ---> 匹配成功返回Match对象，匹配失败返回None
# result = re.search(r"1[3-9]\d{9}", s1)
# assert result is not None
# print(result.group())# 获取到匹配项
# print(result.span())# 获取匹配项的索引位置
# print(result.start())# 获取匹配项的开始索引位置
# print(result.end())# 获取匹配项的结束索引位置


# result = re.search(r"1[3-9]\d{9}", s2)
# assert result is not None
# print(result.group())# 获取到匹配项
# print(result.span())# 获取匹配项的索引位置
# print(result.start())# 获取匹配项的开始索引位置
# print(result.end())# 获取匹配项的结束索引位置


# findall - 从任意位置开始，搜索所有匹配项 ---> 匹配成功返回列表，匹配失败返回空列表
# 原不限制边界会截取长QQ号前缀；findall总返回列表无需非None断言；只收集独立11位格式；assert不作为输入校验。
result = re.findall(r"(?<![0-9])1[3-9][0-9]{9}(?![0-9])", s2)
print(result)
