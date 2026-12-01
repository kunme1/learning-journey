# 原文件：23 if基础语法案例.py
# 配套笔记：23 if基础语法案例-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 案例1
# 原int转换改为文本比较，账号密码是标识文本；非数字输入不再ValueError；多余前导零不再与正确值等同。
correct_account = "18888888888"
correct_password = "666888"
account = input("请输入您的账号： ")
password = input("请输入您的密码： ")

if account == correct_account and password == correct_password:
    print("登陆成功")
    print("进入B站首页")
else:
    print("登录失败")
    print("账号或密码错误")
