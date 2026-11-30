import requests
from lxml import html
import csv


target_url = "https://www.themoviedb.org/movie/top-rated"

name_list = []
html_text = requests.get(target_url)
doc = html.fromstring(html_text.text)
div_list = doc.xpath("//*[@id='4bc88d49017a3c122d005189']/div")
for div in div_list:
    name_list.append(div.xpath("./div/a/text()"))

print(name_list)
