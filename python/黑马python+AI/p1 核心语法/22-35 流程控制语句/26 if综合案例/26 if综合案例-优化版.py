# 原文件：26 if综合案例.py
# 配套笔记：26 if综合案例-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# # 案例1
# # 1. 接收输入的三角形三个边的边长
# a = int(input("请输入第一个边的边长："))
# b = int(input("请输入第二个边的边长："))
# c = int(input("请输入第三个边的边长："))

# # 2. 判断三角形的类型 - pass 是一个空语句，起到一个语法占位的作用

# if a + b > c and a + c > b and b + c > a:  # 条件成立，构成三角形
#     if a == b and b == c:
#         print(f"{a} {b} {c} 这三个边长构成等边三角形 ~")
#     elif a == b or b == c or a == c:
#         print(f"{a} {b} {c} 这三个边长构成等腰三角形 ~")
#     else:
#         print(f"{a} {b} {c} 这三个边长构成普通三角形 ~")
# else:
#     print(f"{a} {b} {c} 这三个边长不能构成三角形 !!!")

# 案例2
# 原名 dianliang → consumption_kwh：用英文名称和kWh单位描述用电量；同步调用点，保留数据。
consumption_kwh = int(input("请输入电量："))

# 先排除负数，再进入阶梯计费；负数从负电费改为提示；非负数公式保持。
if consumption_kwh < 0:
    print("输入的电量不合理")
elif consumption_kwh < 2880:
    print(f"电费是 {consumption_kwh * 0.4883}")
elif 2880 <= consumption_kwh <= 4800:
    print(f"电费是 {2880 * 0.4883 + (consumption_kwh - 2880) * 0.5383}")
elif 4800 < consumption_kwh:
    print(f"电费是 {2880 * 0.4883 + (4800 - 2880) * 0.5383 +(consumption_kwh - 4800) * 0.7883}")
else:
    print("输入的电量不合理")
