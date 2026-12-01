"""来源：158 AI代码重构.py；配套：158 AI代码重构-优化版.md。
整理日期：2026-12-02。保留原文件，旁注说明各项改写及行为差异。
"""
from pathlib import Path
import pandas as pd
import matplotlib

# 保留原环境适配：原脚本显式TkAgg用于避开Qt问题，本次不擅自撤销。
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt

CSV_PATH = Path(__file__).with_name('movies.csv')
# 优化版使用独立输出名，避免复习运行覆盖原图。
OUTPUT_PATH = Path(__file__).with_name('TMDB-TOP300-优化版.png')

def load_data(csv_path):
    """沿用原列选择及Int64年份回填；无效上映日期保留缺失。"""
    data = pd.read_csv(csv_path, usecols=['电影名', '年份', '上映时间', '类型', '时长', '评分', '语言'], dtype={'年份': 'Int64'})
    release_year = pd.to_numeric(data['上映时间'].str[:4], errors='coerce').astype('Int64')
    data['年份'] = data['年份'].fillna(release_year)
    return data

def count_years(data):
    # 原plot_year_count直接min/max；提取纯统计，空数据返回空Series，避免int(NaN)报错。
    counts = data.groupby('年份').size()
    if counts.empty:
        return counts
    years = range(int(counts.index.min()), int(counts.index.max()) + 1)
    return counts.reindex(years, fill_value=0)

def count_movie_types(data):
    # 原plot_type_count中的dropna/strip/空串过滤有效，保留；不要当作尚未修复的问题。
    counts = {}
    for movie_types in data['类型'].dropna().str.split(','):
        for movie_type in movie_types:
            movie_type = movie_type.strip()
            if movie_type:
                counts[movie_type] = counts.get(movie_type, 0) + 1
    # 原按首次出现顺序；现在按计数降序，改变柱顺序，计数不变。
    return pd.Series(counts, dtype='int64').sort_values(ascending=False)

def merge_rating_counts(rating_count, threshold=0.02):
    # 原plot_rating_count分别>=、<生成条件；同一mask加取反保持边界互补。
    total = rating_count.sum()
    mask = rating_count.ge(total * threshold)
    merged = rating_count.loc[mask].copy()
    other_count = rating_count.loc[~mask].sum()
    if other_count > 0:
        merged.loc['其他'] = other_count
    return merged

def plot_year_count(data, ax):
    counts = count_years(data)
    if counts.empty:
        ax.text(0.5, 0.5, '无有效年份', ha='center', va='center')
    else:
        years = counts.index.tolist()
        ax.plot(years, counts.tolist(), color='g')
        ax.set_xticks(years[::10])
        ax.set_yticks(range(0, int(counts.max()) + 4, 3))
    ax.set_title('每年电影数量变化折线图', fontsize=16)
    ax.set_xlabel('年份')
    ax.set_ylabel('电影数量')
    ax.grid(linestyle='--', alpha=0.5)

def plot_count_bar(counts, ax, title, xlabel):
    # 原语言与类型绘制重复；用参数复用样式，不额外分组或改动统计值。
    ax.bar(counts.index.tolist(), counts.tolist(), color='g', width=0.7)
    ax.set_title(title, fontsize=16)
    ax.set_xlabel(xlabel)
    ax.set_ylabel('电影数量')
    ax.tick_params(axis='x', labelrotation=90)
    ax.grid(axis='y', linestyle='--', alpha=0.5)

def plot_language_count(data, ax):
    counts = data.groupby('语言').size().sort_values(ascending=False)
    plot_count_bar(counts, ax, '不同语言电影数量柱状图', '语言')

def plot_type_count(data, ax):
    plot_count_bar(count_movie_types(data), ax, '不同类型电影数量柱状图', '类型')

def plot_rating_count(data, ax):
    merged = merge_rating_counts(data.groupby('评分').size())
    # 原pie没有空值保护；空评分改显示说明，正常数据仍按有效评分数为分母。
    if merged.empty:
        ax.text(0.5, 0.5, '无有效评分', ha='center', va='center')
    else:
        ax.pie(merged.tolist(), labels=[str(score) for score in merged.index],
               autopct='%1.1f%%', startangle=0)
        ax.legend(loc='lower center', ncols=4, bbox_to_anchor=(0.5, -0.15))
    ax.set_title('不同评分电影数量占比饼状图', fontsize=16)

def main(show=True, output_path=OUTPUT_PATH):
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    data = load_data(CSV_PATH)
    fig, axes = plt.subplots(2, 2, figsize=(20, 12), dpi=100)
    try:
        fig.suptitle('TMDB-TOP300 电影榜单数据统计', fontsize=23)
        plot_year_count(data, axes[0, 0])
        plot_language_count(data, axes[0, 1])
        plot_type_count(data, axes[1, 0])
        plot_rating_count(data, axes[1, 1])
        fig.tight_layout(rect=(0, 0, 1, 0.94), h_pad=3, w_pad=2)
        fig.savefig(str(output_path), bbox_inches='tight')
        print(f'图表已保存到：{output_path}')
        if show:
            plt.show()
    finally:
        # 原main无显式close；finally在异常或窗口关闭后释放同一Figure。
        plt.close(fig)

if __name__ == '__main__':
    main()
