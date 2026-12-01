"""来源：147 数据分组.ipynb；配套：147 数据分组-优化版.md。
整理日期：2026-12-02。保留原文件，旁注说明各项改写及行为差异。
"""
# 脚本新增print展示各项统计，输出比Notebook默认最后表达式更多；不写文件。
import pandas as pd
from pathlib import Path

df = pd.read_csv(Path(__file__).parent / 'data' / 'sales.csv', nrows = 20)
df

# 原每条聚合都重新写groupby；保留同一分组依据，复用命名对象便于维护。
by_category = df.groupby('产品类别')

# 3. 分组
# 3.1 根据 产品类别 分组，统计各个类别的 订单数量 - count
print(by_category['订单号'].count()) # 缺失值不参与统计

# 3.2 根据 产品类别 分组，统计各个类别的 销售数量 之和 - sum
print(by_category['销售数量'].sum())

# 3.3 根据 产品类别 分组，统计各个类别的 销售金额 之和
df['销售金额'] = df['销售数量'] * df['单价']
print(by_category['销售金额'].sum())

# 3.4 根据 产品类别 分组，统计各个类别的最低商品 单价 - min
print(by_category['单价'].min())

# 3.5 根据 产品类别 分组，统计各个类别的最高商品 单价 - max
print(by_category['单价'].max())

# 3.6 根据 产品类别 分组，统计各个类别的平均商品 单价 - mean
print(by_category['单价'].mean().round(2))

# 3.7 根据 产品类别 分组，统计各个类别的商品的 平均单价、最高单价、最低单价 - agg
print(by_category['单价'].agg(['mean', 'max', 'min']).round(2))
print(by_category.agg({'单价': ['mean', 'max', 'min']}).round(2))

# 3.8 根据 产品类别 分组，统计各个类别的商品的 销售数量 之和、销售金额 之和、平均 单价 - agg
print(by_category.agg({'销售数量': 'sum', '销售金额': 'sum', '单价': 'mean'}).to_dict())
