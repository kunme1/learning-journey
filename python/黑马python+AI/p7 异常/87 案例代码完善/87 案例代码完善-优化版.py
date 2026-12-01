# 原文件：87 案例代码完善.py
# 配套笔记：87 案例代码完善-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 异常的传递
def fun1():
    print("fun1 ... running ...")
    fun2()


def fun2():
    print("fun2 ... running ...")
    fun3()


def fun3():
    print("fun3 ... running ...")
    print(my_color)


if __name__ == "__main__":
    # 当前演示未定义名称，捕获预期NameError；原演示输出保持；其他意外异常不被同一分支吞掉。
    try: 
        fun1()
    except NameError as e:
        print("程序出错了, 请联系管理员 ~ 错误信息: ", e)
