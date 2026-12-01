# 原文件：尝试.py
# 配套笔记：129 核心逻辑实现-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
import requests
from lxml import html
import csv


target_url = "https://www.themoviedb.org/movie/top-rated"

name_list = []
# 原名 html_text → response：requests.get返回Response，不是HTML文本；同步调用点，保留数据。
response = requests.get(target_url)
doc = html.fromstring(response.text)
div_list = doc.xpath("//*[@id='4bc88d49017a3c122d005189']/div")
for div in div_list:
    name_list.append(div.xpath("./div/a/text()"))

print(name_list)
