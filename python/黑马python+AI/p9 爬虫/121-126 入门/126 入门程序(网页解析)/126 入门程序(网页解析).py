import requests
from lxml import html

# 定义URL
target_url = 'https://www.tiobe.com/tiobe-index/'

# 发送请求,获取数据
response = requests.get(target_url)# 浏览器发送的所有请求都是get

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
    td_list = tr.xpath("./td/text()")
    print(td_list)
