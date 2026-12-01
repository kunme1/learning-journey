"""来源：148 入门.ipynb；配套：148 入门-优化版.md。
整理日期：2026-12-02。保留原文件，旁注说明各项改写及行为差异。
"""
import matplotlib.pyplot as plt
import random

# 目标：绘制折线图
# 原逐项列举或原样复制range的推导式；list(range(...))明确生成连续小时。
x = list(range(1, 25))
# y = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
y = [random.randint(10, 15) for _ in x]

plt.plot(x, y)  # 折线图
plt.show()  # 显示图表
