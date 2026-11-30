import requests

# 定义URL
target_url = 'https://www.tiobe.com/tiobe-index/'

# 发送请求,获取数据
response = requests.get(target_url)# 浏览器发送的所有请求都是get

# 输出数据到控制台
print(response.text)# response是对象, response.text是属性 
# 响应的是前端页面的代码
