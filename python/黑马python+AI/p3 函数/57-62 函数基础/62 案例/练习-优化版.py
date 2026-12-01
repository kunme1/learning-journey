# 原文件：练习.py
# 配套笔记：62 案例-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 练习1
"""
1. 定义一个函数，根据传入的分数，计算对应的分数等级并返回。
    分数 >= 90：A
    分数 >= 75：B
    分数 >= 60：C
    分数 < 60：D
"""
def score_grade(score:float):
    """
    1. 定义一个函数，根据传入的分数，计算对应的分数等级并返回。
    分数 >= 90：A
    分数 >= 75：B
    分数 >= 60：C
    分数 < 60：D

    :param score: 传入的分数
    :return: 对应的分数等级
    """
    if score >= 90:
        return "A"
    elif score >= 75:
        return "B"
    elif score >= 60:
        return "C"
    else:
        return "D"

print(score_grade(90))
print(score_grade(80))
print(score_grade(65))
print(score_grade(45))

print("--------------------------------------")

"""
2. 定义一个函数，用于判断一个字符串是否是回文串，返回bool值。
    把字符串反转，如果和原字符串相同，就是回文串。
    如："level"、"radar"、"黄山落叶松叶落山黄"
"""
# def Palindrome(str: str):
#     str_list = list(str)
#     re_str_list = str_list
#     str_list.reverse()
#     if re_str_list == str_list:
#         return "是回文串"
#     else: 
#         return "不是回文串"

"""
字符串反转使用字符串切片
"""
# 回文函数去掉临时变量及分支，直接返回比较结果；形参text避免遮蔽str；返回类型由描述文字改为bool，符合题目；调用名称同步。
def is_palindrome(text: str) -> bool:
    """原Palindrome(str)返回描述文字；题目要求返回bool。切片生成逆序副本。"""
    return text == text[::-1]

print(is_palindrome("level"))
print(is_palindrome("radar"))
print(is_palindrome("黄山落叶松叶落山黄"))

print("----------------------------------------")


# 3. 定义一个函数，完成时间转换功能，将传入的秒数转换为小时、分钟、秒。

# 修复小时、分钟、秒单位；新增divmod及输入校验；60秒以下与纯分钟格式保持，小时以上纠正；负数明确拒绝。
def time_trans(seconds: int) -> str:
    """原小时扣减用了*60，秒余数用了%3600；统一单位后用divmod分解。"""
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("秒数必须是整数")
    if seconds < 0:
        raise ValueError("秒数不能为负")
    hours, remainder = divmod(seconds, 3600)
    minutes, remaining_seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}时 {minutes}分 {remaining_seconds}秒"
    if minutes:
        return f"{minutes}分{remaining_seconds}秒"
    return f"{remaining_seconds}秒"

print(time_trans(50))
print(time_trans(80))
print(time_trans(4536345))
print(time_trans(34243))

"""
4. 定义一个函数，根据传入的三角形三个边的边长，
    判定三角形的类型（等边、等腰、普通，或者不能构成三角形）。
"""

# 原名 Triangle_judge → classify_triangle：函数命名使用小写下划线，表达分类结果；同步调用点，保留数据。
def classify_triangle(a, b, c):
    # 原只判断一条三角不等式，补齐正数与三条边界；原漏判的边长排列改为不能构成三角形。
    if min(a, b, c) <= 0 or not (a + b > c and a + c > b and b + c > a):
        return "不能构成三角形"

    if a == b == c:
        return "等边三角形"
    elif a == b or a == c or b == c:# 只能用or,不能用|
        return "等腰三角形"
    else: 
        return "普通三角形"

print(classify_triangle(1,1,2))
print(classify_triangle(0.2,0.3,1))
print(classify_triangle(2,2,3))
print(classify_triangle(2,2,2))
