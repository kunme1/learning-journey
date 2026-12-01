"""来源：149 图表信息详解.ipynb；配套：149 图表信息详解-优化版.md。
整理日期：2026-12-02。保留原文件，旁注说明各项改写及行为差异。
"""
import matplotlib.pyplot as plt
import random

# 展示中文
plt.rcParams['font.sans-serif'] = ['SimHei']# 设置中文字体为黑体

# 目标：绘制折线图
# 原逐项列举或原样复制range的推导式；list(range(...))明确生成连续小时。
x = list(range(1, 25))  # x轴数据
# y = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
y_bj = [random.randint(10, 15) for _ in x]
y_xa = [random.randint(13, 18) for _ in x]

plt.figure(figsize=(10, 5))# 设置画布大小, 宽, 高, 单位为英寸

plt.plot(x, y_bj, label = '北京')  # 折线图 -> 如果没有画布,会自动创建一个画布
plt.plot(x, y_xa, label = '西安')

# 设置折线图的详细信息
plt.title('气温变化折线图', fontsize=15)  # 设置标题, 字体大小
plt.xlabel('时间')  # 设置x轴标签
plt.ylabel('温度')  # 设置y轴标签
# plt.xticks(x[1::2])  # 设置x轴刻度, 每隔两个显示一个刻度
plt.xticks(x)# 设置x轴刻度
y_ticks = list(range(5, 21)) # 原原样复制推导式；同一刻度序列。
plt.yticks(y_ticks)# 设置y轴刻度
plt.grid(linestyle='--',alpha = 0.3)  # 显示网格 alpha: 网格透明度; -; --; -.;: 网格线样式
plt.legend(loc = 'best')  # 显示图例

plt.show()  # 显示图表
