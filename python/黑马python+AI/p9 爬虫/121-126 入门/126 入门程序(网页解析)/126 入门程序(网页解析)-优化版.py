# 原文件：126 入门程序(网页解析).py
# 配套笔记：126 入门程序(网页解析)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
import requests
from lxml import html

# 定义URL
target_url = 'https://www.tiobe.com/tiobe-index/'

# 发送请求,获取数据
# 原请求缺超时和状态检查；失败状态不继续解析。
response = requests.get(target_url, timeout=(10, 20))# 浏览器发送的所有请求都是get
response.raise_for_status()

# 输出数据到控制台
# print(response.text)# response是对象, response.text是属性 
# 响应的是前端页面的代码
doc = html.fromstring(response.text)


# 解析数据
# 解析表头

# th_list = doc.xpath("//table[@id = 'top20']/thead/tr/th/text()")
# th_list = doc.xpath("/html/body/section/div/article/table[1]/thead/tr/th/text()")# 页面f12下元素的路径full xpath
# th_list = doc.xpath("/html/body/section/div/article/table[1]/thead/tr/th/text()")# 页面f12下元素的路径xpath
th_list = doc.xpath("//*[@id='top20']/thead/tr/th/text()")
print(th_list)

# 解析表格中的数据
tr_list = doc.xpath("//table[@id = 'top20']/tbody/tr")
for tr in tr_list:
    # 获取每行数据
    # 逐单元格取文本，保留空图片列；不再因缺少直接文本而丢列。
    td_list = [cell.xpath("normalize-space(string(.))") for cell in tr.xpath("./td")]
    print(td_list)
