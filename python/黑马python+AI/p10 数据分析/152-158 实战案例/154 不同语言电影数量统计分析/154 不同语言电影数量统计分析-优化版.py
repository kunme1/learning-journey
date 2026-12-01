"""来源：154 不同语言电影数量统计分析.ipynb；配套：154 不同语言电影数量统计分析-优化版.md。
整理日期：2026-12-02。保留原文件，旁注说明各项改写及行为差异。
"""
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

from matplotlib.axes import Axes

# 展示中文
plt.rcParams['font.sans-serif'] = ['SimHei']

# 创建子图
fig, axes = plt.subplots(ncols = 2, nrows = 2, figsize = (20, 12), dpi = 100)
fig.suptitle('TMDB-TOP300 电影榜单数据统计', fontsize = 23, x = 0.5, y =0.95)# 添加画布标题 - x = 0.5 : x轴位置, y =0.95: y轴位置
plt.subplots_adjust(hspace=0.3, wspace=0.2)   # hsapce值越大，上下间距越大，默认约 0.2, wspace: 宽间距

# 获取子图
axes1: Axes = axes[0, 0]
axes2: Axes = axes[0, 1]
axes3: Axes = axes[1, 0]
axes4: Axes = axes[1, 1]

# 加载数据
# int64: 整型数字(不支持空值);
# Int64: 整型数字(支持空值);
# float64: 浮点型数字(支持空值);
data = pd.read_csv(Path(__file__).with_name('movies.csv'), usecols = ['电影名','年份','上映时间','类型','时长','评分','语言'], dtype = {'年份': 'Int64'})


# 1. 需求一：统计TOP300的电影中，每一年上映的电影数量的变化。（折线图）

# 1.1 缺失值, 异常值处理
# data.isnull().sum()# Flase ---> 0; True ---> 1
# 原1.1直接用字符串补Int64；先数值化使类型明确，无效日期变缺失而非猜年份。
release_year = pd.to_numeric(data['上映时间'].str[:4], errors='coerce').astype('Int64')
data['年份'] = data['年份'].fillna(release_year)

# 1.2 分组统计
year_count= data.groupby('年份')['年份'].count()# 返回Series ,年份作为Index
# series是 pandas 定义的一种数据类型，表示“带索引的一维数据”。 它和 list、`dict` 一样可以存放数据，但由 pandas 提供。

# 1.3 组装数据
# x轴数据
# 原1.3节直接min/max；空分组没有有效年份，改为空坐标而不强制转整数。
if year_count.empty:
    x = []
else:
    x = list(range(int(year_count.index.min()), int(year_count.index.max()) + 1))


# y轴数据
y = year_count.reindex(x, fill_value=0).tolist() # 原逐项get；按完整年份索引一次对齐。
y

# 1.4 绘制折线图
axes1.plot(x, y, color = 'g')
axes1.set_title('每年电影数量变化折线图', fontsize = 20)
axes1.set_xlabel('年份', fontsize = 15)
axes1.set_ylabel('电影数量', fontsize = 15)

axes1.set_xticks(x[::10])

y_ticks = [i for i in range(0,31,3) ]
axes1.set_yticks(y_ticks)

axes1.grid(linestyle = '--', alpha = 0.5)


# 2. 需求二：统计对比不同语言的电影数量。（柱状图）
# 2.1 获取不同语言对应的电影数量
language_count = data.groupby('语言')['语言'].count().sort_values(ascending = False)


# 2.2 绘制柱状图
axes2.bar(language_count.index, language_count, color = 'g', width = 0.7)# 柱状图
axes2.set_title('不同语言电影数量柱状图', fontsize = 20)# 添加子图标题
axes2.set_xlabel('语言', fontsize = 15)# 添加x轴标签
axes2.set_ylabel('电影数量', fontsize = 15)# 添加y轴标签
axes2.grid(linestyle = '--', alpha = 0.5)# 添加网格
axes2.tick_params(axis = 'x', labelrotation = 90)# 旋转x轴标签

# Notebook可隐式显示；独立脚本用show展示，未加入保存文件动作。
plt.show()
