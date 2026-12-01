# 原文件：72 函数的类型注解.py
# 配套笔记：72 函数的类型注解-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 当前原始写法无值得额外改写之处；保留教学过程，不强行改造。
# 函数类型注解 
def circle_area_len(r: float) -> tuple[float, float]:
    return round(3.14 * r * r, 1), round(2 * 3.14 * r, 1)


al = circle_area_len(8.5)
print(al)
