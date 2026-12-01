from pathlib import Path

import pandas as pd
import matplotlib

# 使用 Tk 图形后端，避免当前环境中 Qt 平台插件缺失的问题。
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt


# 文件路径以脚本所在目录为准，从其他目录运行也能找到 CSV。
CSV_PATH = Path(__file__).with_name('movies.csv')
OUTPUT_PATH = Path(__file__).with_name('TMDB-TOP300.png')


def load_data(csv_path):
    """读取电影数据，并根据上映时间补齐缺失的年份。"""
    data = pd.read_csv(
        csv_path,
        usecols=['电影名', '年份', '上映时间', '类型', '时长', '评分', '语言'],
        dtype={'年份': 'Int64'},
    )
    # 先转成整数，避免把字符串直接填入 Int64 列而报错。
    release_year = pd.to_numeric(
        data['上映时间'].str[:4], errors='coerce'
    ).astype('Int64')
    data['年份'] = data['年份'].fillna(release_year)
    return data


def plot_year_count(data, ax):
    """需求一：绘制每年上映电影数量的折线图。"""
    year_count = data.groupby('年份').size()
    min_year = int(year_count.index.min())
    max_year = int(year_count.index.max())
    years = list(range(min_year, max_year + 1))
    # 没有电影上映的年份补 0，保证年份连续。
    counts = year_count.reindex(years, fill_value=0)

    ax.plot(years, counts, color='g')
    ax.set_title('每年电影数量变化折线图', fontsize=20)
    ax.set_xlabel('年份', fontsize=15)
    ax.set_ylabel('电影数量', fontsize=15)
    ax.set_xticks(years[::10])
    ax.set_yticks(range(0, int(counts.max()) + 4, 3))
    ax.grid(linestyle='--', alpha=0.5)


def plot_language_count(data, ax):
    """需求二：绘制不同语言电影数量的柱状图。"""
    language_count = data.groupby('语言').size().sort_values(ascending=False)

    ax.bar(language_count.index, language_count, color='g', width=0.7)
    ax.set_title('不同语言电影数量柱状图', fontsize=20)
    ax.set_xlabel('语言', fontsize=15)
    ax.set_ylabel('电影数量', fontsize=15)
    ax.tick_params(axis='x', labelrotation=90)
    ax.grid(axis='y', linestyle='--', alpha=0.5)


def plot_type_count(data, ax):
    """需求三：拆分一部电影的多个类型，绘制类型数量柱状图。"""
    type_count = {}
    for movie_types in data['类型'].dropna().str.split(','):
        for movie_type in movie_types:
            movie_type = movie_type.strip()
            if movie_type:
                type_count[movie_type] = type_count.get(movie_type, 0) + 1

    ax.bar(list(type_count.keys()), list(type_count.values()), color='g', width=0.7)
    ax.set_title('不同类型电影数量柱状图', fontsize=20)
    ax.set_xlabel('类型', fontsize=15)
    ax.set_ylabel('电影数量', fontsize=15)
    ax.tick_params(axis='x', labelrotation=90)
    ax.grid(axis='y', linestyle='--', alpha=0.5)


def plot_rating_count(data, ax):
    """需求四：绘制评分占比饼图，占比小于 2% 的评分合并为其他。"""
    rating_count = data.groupby('评分').size()
    total = rating_count.sum()
    large_scores = rating_count[rating_count >= total * 0.02].copy()
    small_scores = rating_count[rating_count < total * 0.02]
    if not small_scores.empty:
        large_scores.loc['其他'] = small_scores.sum()

    ax.pie(
        large_scores.tolist(),
        labels=[str(score) for score in large_scores.index],
        autopct='%1.1f%%',
        startangle=0,
    )
    ax.set_title('不同评分电影数量占比饼状图', fontsize=20)
    ax.legend(loc='lower center', ncols=4, bbox_to_anchor=(0.5, -0.15))


def main():
    """读取数据，调用四个绘图函数，保存并显示图表。"""
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    data = load_data(CSV_PATH)

    fig, axes = plt.subplots(nrows=2, ncols=2, figsize=(20, 12), dpi=100)
    fig.suptitle('TMDB-TOP300 电影榜单数据统计', fontsize=23)

    plot_year_count(data, axes[0, 0])
    plot_language_count(data, axes[0, 1])
    plot_type_count(data, axes[1, 0])
    plot_rating_count(data, axes[1, 1])

    fig.tight_layout(rect=(0, 0, 1, 0.94), h_pad=3, w_pad=2)
    fig.savefig(str(OUTPUT_PATH), bbox_inches='tight')
    print(f'图表已保存到：{OUTPUT_PATH}')
    plt.show()


if __name__ == '__main__':
    main()
