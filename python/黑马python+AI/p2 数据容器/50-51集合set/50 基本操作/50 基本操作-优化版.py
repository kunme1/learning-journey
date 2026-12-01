# 原文件：50 基本操作.py
# 配套笔记：50 基本操作-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 集合 set
# 定义
s1 = {5, 3, 2, 0, 9, 12, 43, 64, 22, 5, 0}

print(s1)
print(type(s1))

# 空集合不能直接定义
s2 = {}

print(s2)
print(type(s2))

# 定义空集合
s2 = set()

print(s2)
print(type(s2))

# 常见方法

# add(): 添加元素到集合
s1 = {100, 200, 300, 400, 5000, 600, 700, 800}
print(s1)

s1.add(1200)
print(s1)

# remove(): 移除集合中的指定元素(不存在将报错)
s1.remove(200)
print(s1)

# 纠正pop注释；执行行为保持；无序不等于随机。
# pop(): 任意删除集合中的一个元素并返回；不是随机抽样
e = s1.pop()
print(e)
print(s1)

# clear(): 清空集合
s1.clear()
print(s1)

s2 = {"A", "B", "C", "D", "E", "X", "Y"}
s3 = {"C", "E", "Y", "Z"}

# difference(): 求两个集合的差集(存在于第一个集合, 但不存在于第二个集合)
print(s2.difference(s3))
print(s3.difference(s2))

# union(): 求两个集合的并集
print(s2.union(s3))
print(s3.union(s2))

# intersection(): 求两个集合的交集
print(s2.intersection(s3))
print(s3.intersection(s2))
