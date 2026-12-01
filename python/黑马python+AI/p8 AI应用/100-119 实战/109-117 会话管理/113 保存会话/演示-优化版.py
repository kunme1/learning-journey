# 原文件：演示.py
# 配套笔记：113 保存会话-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 当前原始写法无值得额外改写之处；保留教学过程，不强行改造。
from datetime import datetime
print(datetime.now())
# %Y-%m-%d %H:%M:%S: %Y - 年 %m - 月 %d - 日 %H:%M:%S - 时:分:秒
dt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print(dt)
