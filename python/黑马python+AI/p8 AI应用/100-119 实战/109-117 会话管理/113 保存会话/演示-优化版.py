"""来源：演示.py
配套笔记：演示-优化版.md
整理日期：2026-11-28；原始练习保留。
"""

from datetime import datetime

# 原两次 datetime.now() 可能跨秒。先取一次，再展示对象与它的格式化结果。
now = datetime.now()
print(now)
# 原名 dt 实际保存字符串；formatted_time 更清楚。显示可用冒号，文件名另处理。
formatted_time = now.strftime("%Y-%m-%d %H:%M:%S")
print(formatted_time)
