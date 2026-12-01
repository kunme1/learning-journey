# 原文件：59 函数参数与返回值.py
# 配套笔记：59 函数参数与返回值-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 函数的参数与返回值

# 函数1：计算圆的面积 -- 半径
def circle_area(r):
    area = 3.14 * r ** 2
    return area

area = circle_area(10)
print(area)


# 函数2：计算长方形的面积 -- 长、宽
# 原名 len, l, w → circumference, length, width：避免遮蔽内置len并明确长、宽、周长；同步调用点，保留数据。
def rectangle_area(length, width):
    area = length * width
    return area

print(rectangle_area(length=20, width=10))

# 函数3：计算圆的面积、周长 -- 半径 ---> 如果返回值有多个，多个返回值之间逗号分隔 ---> 多个返回值会封装到元组之中
def circle_area_len(r):
    return round(3.14 * r * r, 1), round(2 * 3.14 * r, 1)


al = circle_area_len(10)
print(al)
print(type(al))


area, circumference = circle_area_len(10)  # 解包
print(area)
print(circumference)
