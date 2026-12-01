# 原文件：122 入门程序.py
# 配套笔记：122 入门程序-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
import requests

# 定义URL
target_url = 'https://www.tiobe.com/tiobe-index/'

# 发送请求,获取数据
# 原无超时与状态检查，补连接/读取等待上限和HTTP错误检查；HTTP错误不再作为成功HTML继续；不是整体20秒总时限。
response = requests.get(target_url, timeout=(10, 20))
response.raise_for_status()

# 输出数据到控制台
print(response.text)# response是对象, response.text是属性 
# 响应的是前端页面的代码
