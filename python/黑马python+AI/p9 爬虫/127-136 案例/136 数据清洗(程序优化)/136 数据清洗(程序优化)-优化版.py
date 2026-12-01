# 原文件：136 数据清洗(程序优化).py
# 配套笔记：136 数据清洗(程序优化)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 新增显式输出位置与URL/表单处理工具；原模型数据和地址常量保持。
import requests
from pathlib import Path
from urllib.parse import urljoin, parse_qsl
from lxml import html
import csv
import re

# 常量
# 原共享绝对输出改为脚本旁独立CSV；不覆盖原采集结果，生成文件位置变化。
MOVIE_LIST_FILE = Path(__file__).with_name("movie_list-优化版.csv")
TMDB_BASE_URL = "https://www.themoviedb.org"
TMDB_TOP_URL_1 = "https://www.themoviedb.org/movie/top-rated"# 高分电影榜单的url(第1页)
TMDB_TOP_URL_2 = "https://www.themoviedb.org/discover/movie/items"# 高分电影榜单的url(第2页)

# 获取电影年份
def get_movie_year( movie_years):
    movie_year = movie_years[0].strip() if movie_years else ''
    return movie_year.replace("(", "").replace(")", "")

# 获取电影上映时间
# 原None.group改为先判断匹配；缺失或不含日期时返回空串；只检查格式，不验证日历合法性。
def get_movie_date(movie_dates):
    text = " ".join(movie_dates).strip()
    match = re.search(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text)
    return match.group(0) if match else ""

# 获取电影时长(统一转化为分钟)
# 原两次search改为完整格式匹配；保留兼容函数名；2h35m仍155；支持空格、仅小时或分钟；未知不再冒充0。
def parse_duration_minutes(text):
    """如2h35m/2h/45m；空白或不支持格式返回None，区别0分钟。"""
    match = re.fullmatch(r"\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*m)?\s*", text)
    if match is None or all(part is None for part in match.groups()):
        return None
    hours, minutes = (int(part) if part is not None else 0 for part in match.groups())
    return hours * 60 + minutes

def get_movie_cost_time(movie_cost_times):
    # 保留旧函数名供调用方兼容；内部用明确单位的新函数。
    return parse_duration_minutes(" ".join(movie_cost_times))
# 获取电影详情
# 原固定span序号和第一个空白文本改为class语义与完整文本；导演按角色；解析缺字段留空，HTTP错误或无电影名明确失败；选择器只用离线样本验证，不保证站点未来结构。
def _class_token(name):
    return "contains(concat(' ', normalize-space(@class), ' '), ' " + name + " ')"

def _texts(document, xpath):
    return [text.strip() for text in document.xpath(xpath) if isinstance(text, str) and text.strip()]

def parse_movie_document(movie_document):
    """仅解析已取得的HTML树；不联网、不写文件。缺失字段留空。"""
    header = "//*[@id='original_header']"
    names = _texts(movie_document, header + "//h2/a/text()")
    years = _texts(movie_document, header + "//h2/span/text()")
    def field_text(class_name):
        nodes = movie_document.xpath(header + "//*[" + _class_token(class_name) + "]")
        return " ".join(node.xpath("normalize-space(string(.))") for node in nodes).strip()
    tags = _texts(movie_document, header + "//*[" + _class_token("genres") + "]//a/text()")
    scores = _texts(movie_document, "//*[@id='consensus_pill']//*[@data-percent]/@data-percent")
    languages = movie_document.xpath("//*[@id='media_v4']//p[strong[contains(., '原始语言') or contains(., 'Original Language')]]")
    language = " ".join(node.xpath("./text()")[-1].strip() for node in languages if node.xpath("./text()"))
    crew = movie_document.xpath("//*[@id='featured_crew']/li")
    def crew_names(roles):
        result = []
        for member in crew:
            role = member.xpath("normalize-space(string(p[last()]))")
            if any(label in role for label in roles):
                result.extend(_texts(member, "./p[1]/a/text()"))
        return ",".join(dict.fromkeys(result))
    description_nodes = movie_document.xpath(header + "//*[" + _class_token("overview") + "]")
    description = " ".join(node.xpath("normalize-space(string(.))") for node in description_nodes).strip()
    # 纯HTML解析后调用本课三个清洗函数；年份仍为字符串；日期去地区后缀，时长变为整数分钟或None。
    date_text, runtime_text = field_text("release"), field_text("runtime")
    year_value = get_movie_year(years)
    date_text = get_movie_date([date_text])
    runtime_text = get_movie_cost_time([runtime_text])
    return {
        "电影名": names[0] if names else "",
        "年份": year_value,
        "上映时间": date_text,
        "类型": ",".join(tags),
        "时长": runtime_text,
        "评分": scores[0] if scores else "",
        "语言": language,
        "导演": crew_names(("Director", "导演")),
        "作者": crew_names(("Writer", "Screenplay", "Story", "作者", "编剧")),
        "slogan": field_text("tagline"),
        "简介": description,
    }

def get_movie_info(movie_info_url):
    print(f"正在请求详情：{movie_info_url}", flush=True)
    response = requests.get(movie_info_url, params={"language": "zh-CN"}, timeout=(10, 20))
    response.raise_for_status()
    info = parse_movie_document(html.fromstring(response.text))
    if not info["电影名"]:
        raise ValueError(f"未解析到电影名，请检查响应结构：{movie_info_url}")
    print(f"详情解析完成：{info['电影名']}", flush=True)
    return info


# 保存电影数据,保存为csv文件
# 原空数据也会截断输出，新增非空校验；失败或空列表不产生看似成功的空CSV。
def save_all_movies(all_movies):
    if not all_movies:
        raise ValueError("没有电影数据，保留已有输出不覆盖")
    with open(MOVIE_LIST_FILE,"w", encoding="utf-8-sig", newline="") as f:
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
            # 原列表请求添加状态检查和显式连接/读取超时；网络或HTTP错误不继续保存空结果。
            response = requests.get(TMDB_TOP_URL_1,params={"language": "zh-CN"}, timeout=(10, 20))
            response.raise_for_status()
        else:
            # 原裸字符串请求体改为data字典，保留空表单值；请求Content-Type按表单生成；依然是原课程历史端点。
            response = requests.post(TMDB_TOP_URL_2, data=dict(parse_qsl(f"air_date.gte=&air_date.lte=&certification=&certification_country=US&debug=&first_air_date.gte=&first_air_date.lte=&include_adult=false&include_softcore=false&latest_ceremony.gte=&latest_ceremony.lte=&page={page_num}&primary_release_date.gte=&primary_release_date.lte=&region=&release_date.gte=&release_date.lte=2027-05-30&show_me=everything&sort_by=vote_average.desc&vote_average.gte=0&vote_average.lte=10&vote_count.gte=300&vote_count.lte=&watch_region=US&with_genres=&with_keywords=&with_networks=&with_origin_country=&with_original_language=&with_watch_monetization_types=&with_watch_providers=&with_release_type=&with_runtime.gte=0&with_runtime.lte=400&view=&discover_preset=top-rated", keep_blank_values=True)),
                                     params={"language": "zh-CN"}, timeout=(10, 20))
            response.raise_for_status()
        # 2. 解析数据,获取电影列表
        document = html.fromstring(response.text)
        # 原精确匹配整串样式class改为token与语义节点；新增空列表失败提示，避免误把空输出当成功；不盲删div层级。
        movielist = document.xpath("//*[" + _class_token("media-list-results") + "]/*[.//a[h2][@href]]")
        if not movielist:
            raise ValueError("未找到电影卡片；检查响应状态、语言及实际HTML容器")

        # 3. 遍历电影列表,获取电影详情
        for movie in movielist:
            # 获取电影id
            # 原名 movie_id → movie_names：实际保存的是电影名列表，不是ID；同步调用点，保留数据。
            movie_names = movie.xpath(".//h2/text()")
            # print(movie_id)
            movie_urls = movie.xpath(".//a[h2]/@href")
            # print(movie_urls)
            if movie_urls:
                movie_info_url = urljoin(TMDB_BASE_URL, movie_urls[0])
                # print(movie_info_url)

                # 发送请求,获取电影详情数据

                movie_info = get_movie_info(movie_info_url)
                all_movies.append(movie_info)

        
    # 4. 保存数据,保存为csv文件
    print("保存数据中...")
    save_all_movies(all_movies)

if __name__ == '__main__':
    main()
