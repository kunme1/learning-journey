# 原文件：69 案例1(递归).py
# 配套笔记：69 案例1(递归)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# ------------------------------------ 案例 ------------------------------------

# 案例1：计算n的阶乘
# 递归调用(先层层递进, 再逐层回归): 指的是在函数中自己调用自己的情况 ---> 一定得有终结点
# 原n==1终止扩展为0与1并校验输入；正整数结果保持，0返回1，负数不再失控递归。
def jc(n):
    """非负整数阶乘；保留递归供理解调用栈。"""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n必须是整数")
    if n < 0:
        raise ValueError("n不能为负")
    if n <= 1:
        return 1
    return n * jc(n - 1)

# 增加完整迭代对照供大n使用，不替代递归教学入口；默认仍输出3628800；迭代不使用O(n)调用栈，大整数空间另计。
def factorial_iterative(n):
    """前瞻：相同阶乘用循环消除递归栈；保留jc用于递归课程。"""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n必须是整数")
    if n < 0:
        raise ValueError("n不能为负")
    result = 1
    for factor in range(2, n + 1):
        result *= factor
    return result

result = jc(10)
print(result)
