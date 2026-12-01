# 原文件：31 for循环-案例-range.py
# 配套笔记：31 for循环-案例-range-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 案例1

# 1-2求和，1-100无法使用
i = 1
total = 0

for i in (1, 2):
    total += i
    # 原for内部i+=1并不改变下一次迭代，移除无效更新；原稿未在循环后使用该值，三个求和输出保持。
print(total)

# 求1-100所有奇数的和

total2 = 0
for j in range(1, 101, 2):
    total2 += j
print(total2)

# 100-500 间 3 的倍数之和

total2 = 0
# 原遍历所有数再筛选改为直接生成3的倍数；包含范围内相同项，和相同；for变量不再被无效自增。
for k in range(102, 501, 3):
    total2 += k
print(total2)
