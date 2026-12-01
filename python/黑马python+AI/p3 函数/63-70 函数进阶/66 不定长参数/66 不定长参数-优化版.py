# 原文件：66 不定长参数.py
# 配套笔记：66 不定长参数-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# # -------------------- 函数 - 不定长参数(位置参数 *args --> 元组) --------------------

# # 需求：根据传入的这些数据，计算这些数据的最小值，最大值，平均值
# def calc_data(*args):
#     min_data = min(args)
#     max_data = max(args)
#     avg_data = sum(args) / len(args)
#     return min_data, max_data, round(avg_data, 1)


# # 调用函数
# print(calc_data(2, 7, 9, 10, 45))
# print(calc_data(2, 7, 9, 10, 45, 73, 37, 93, 92, 111, 222))



# -------------------- 函数 - 不定长参数(关键字参数 *kwargs --> 字典) --------------------

# 需求：根据传入的这些数据，计算这些数据的最小值，最大值，平均值
# 复用平均值并对空数据给出明确异常；正常参数输出保持，round=0有效；空输入改为清楚的ValueError。
def calc_data(*args, **kwargs):
    """求最小、最大、平均；round为精度，print为是否展示，不遮蔽同名内置函数。"""
    if not args:
        raise ValueError("至少传入一个数据")
    min_data, max_data = min(args), max(args)
    avg_data = sum(args) / len(args)
    # 原舍入时再次sum/len，改为复用平均值；is not None保留精度0。
    digits = kwargs.get("round")
    if digits is not None:
        avg_data = round(avg_data, digits)
    if kwargs.get("print"):
        print(f"计算出来的最大值:{max_data}, 最小值:{min_data}, 平均值:{avg_data}")
    return min_data, max_data, avg_data


# 调用函数
print(calc_data(2, 7, 9, 10, 45, round = 3, print = True))
print(calc_data(2, 7, 9, 10, 45, 73, 37, 93, 92, 111, 222,round = 2))
