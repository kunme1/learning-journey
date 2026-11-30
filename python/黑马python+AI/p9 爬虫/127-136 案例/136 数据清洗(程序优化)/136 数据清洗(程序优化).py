import requests
from lxml import html
import csv
import re

# 常量
MOVIE_LIST_FILE = "D:/专业技能/learning-journey/python/黑马python+AI/p9 爬虫/127-136 案例/movie_list.csv"
TMDB_BASE_URL = "https://www.themoviedb.org"
TMDB_TOP_URL_1 = "https://www.themoviedb.org/movie/top-rated"# 高分电影榜单的url(第1页)
TMDB_TOP_URL_2 = "https://www.themoviedb.org/discover/movie/items"# 高分电影榜单的url(第2页)

# 获取电影年份
def get_movie_year( movie_years):
    movie_year = movie_years[0].strip() if movie_years else ''
    return movie_year.replace("(", "").replace(")", "")

# 获取电影上映时间
def get_movie_date( movie_dates):
    movie_date = movie_dates[0].strip() if movie_dates else ''
    return re.search(r"\d{4}-\d{2}-\d{2}", movie_date).group() # type: ignore

# 获取电影时长(统一转化为分钟)
def get_movie_cost_time( movie_cost_times):
    movie_cost_time = movie_cost_times[0].strip() if movie_cost_times else ''
    h_res = re.search(r"(\d+)h", movie_cost_time)
    m_res = re.search(r"(\d+)m", movie_cost_time)
    h = int(h_res.group(1)) if h_res else 0
    m = int(m_res.group(1)) if m_res else 0
    return h * 60 + m
# 获取电影详情
def get_movie_info(movie_info_url):
    # 1. 发送请求,获取电影详情数据
    movie_response = requests.get(movie_info_url, timeout=60)
    print(f"发送请求{movie_info_url}成功")

    # 2. 解析数据,获取电影详情数据
    movie_document = html.fromstring(movie_response.text)

    # 获取电影名称 names说明是一个列表,到时候直接获取第一个元素
    movie_names = movie_document.xpath("//*[@id='original_header']/div[2]/section/div[1]/h2/a/text()") # 电影名称
    movie_years = movie_document.xpath("//*[@id='original_header']/div[2]/section/div[1]/h2/span/text()")# 年份
    movie_dates = movie_document.xpath("//*[@id='original_header']/div[2]/section/div[1]/div/span[@class='release']/text()")# 上映时间
    # print(movie_dates[0].strip())
    movie_tags = movie_document.xpath("//*[@id='original_header']/div[2]/section/div[1]/div/span[@class='genres']/a/text()")# 类型
    movie_cost_times = movie_document.xpath("//*[@id='original_header']/div[2]/section/div[1]/div/span[@class='runtime']/text()")# 时长
    movie_scores = movie_document.xpath("//*[@id='consensus_pill']/div/div[1]/div/div/@data-percent")# 评分
    # print(movie_scores)
    movie_languages = movie_document.xpath("//*[@id='media_v4']/div/div/div[2]/div/section/div[1]/div/section[1]/p[3]/text()")# 语言
    # print(movie_languages)
    movie_directors = movie_document.xpath("//*[@id='featured_crew']/li[1]/p[1]/a/text()")# 导演
    # print(movie_directors)
    movie_authors = movie_document.xpath("//*[@id='featured_crew']/li[2]/p[1]/a/text()")# 作者
    # print(movie_authors)
    movie_slogans = movie_document.xpath("//*[@id='original_header']/div[2]/section/div[3]/h3[@class='tagline']/text()")# slogan
    # print(movie_slogans)
    movie_descriptions = movie_document.xpath("//*[@id='original_header']/div[2]/section/div[3]/div[1]/p/text()")# 简介
    # print(movie_descriptions)

    # 3. 返回电影详情数据 - 字典
    movie_info = {
        "电影名": movie_names[0].strip() if movie_names else '',
        "年份": get_movie_year(movie_years),
        "上映时间":get_movie_date(movie_dates),
        "类型": ",".join(movie_tags) if movie_tags else '',
        "时长": get_movie_cost_time(movie_cost_times),
        "评分": movie_scores[0].strip() if movie_scores else '',
        "语言": movie_languages[0].strip() if movie_languages else '',
        "导演": ",".join(movie_directors) if movie_directors else '',
        "作者": ",".join(movie_authors) if movie_authors else '',
        "slogan": movie_slogans[0].strip() if movie_slogans else '',
        "简介": movie_descriptions[0].strip() if movie_descriptions else ''
    }
    return movie_info


# 保存电影数据,保存为csv文件
def save_all_movies(all_movies):
    with open(MOVIE_LIST_FILE,"w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["电影名", "年份", "上映时间", "类型", "时长", "评分", "语言", "导演", "作者", "slogan", "简介"])
        writer.writeheader()# 写入表头
        writer.writerows(all_movies)# 写入数据


# 主函数,定义核心逻辑
def main():
    all_movies = []

    # 循环获取电影列表(第一页到第五页)
    for page_num in range(1, 6):
        # 1. 发送请求,获取高分电影榜单数据
        if page_num == 1:
            response = requests.get(TMDB_TOP_URL_1,params={"language": "zh-CN"}, timeout=60)
        else:
            response = requests.post(TMDB_TOP_URL_2,f"air_date.gte=&air_date.lte=&certification=&certification_country=US&debug=&first_air_date.gte=&first_air_date.lte=&include_adult=false&include_softcore=false&latest_ceremony.gte=&latest_ceremony.lte=&page={page_num}&primary_release_date.gte=&primary_release_date.lte=&region=&release_date.gte=&release_date.lte=2027-05-30&show_me=everything&sort_by=vote_average.desc&vote_average.gte=0&vote_average.lte=10&vote_count.gte=300&vote_count.lte=&watch_region=US&with_genres=&with_keywords=&with_networks=&with_origin_country=&with_original_language=&with_watch_monetization_types=&with_watch_providers=&with_release_type=&with_runtime.gte=0&with_runtime.lte=400&view=&discover_preset=top-rated",
                                    params={"language": "zh-CN"}, timeout=60)
        # 2. 解析数据,获取电影列表
        document = html.fromstring(response.text)
        movielist = document.xpath("//*[@class='media-list-results contents']/div[@class = 'w-full overflow-hidden rounded-xl border border-line bg-surface-card shadow-sm transition-colors hover:border-line-strong']")

        # 3. 遍历电影列表,获取电影详情
        for movie in movielist:
            # 获取电影id
            movie_id = movie.xpath(".//h2/text()")
            # print(movie_id)
            movie_urls = movie.xpath(".//a[h2]/@href")
            # print(movie_urls)
            if movie_urls:
                movie_info_url = TMDB_BASE_URL + movie_urls[0]
                # print(movie_info_url)

                # 发送请求,获取电影详情数据

                movie_info = get_movie_info(movie_info_url)
                all_movies.append(movie_info)

        
    # 4. 保存数据,保存为csv文件
    print("保存数据中...")
    save_all_movies(all_movies)

if __name__ == '__main__':
    main()