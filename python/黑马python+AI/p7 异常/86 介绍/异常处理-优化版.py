# 原文件：异常处理.py
# 配套笔记：86 介绍-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# # 异常处理
# try: 
#     print("====================")
#     print(my_name)
#     print("====================")
# except NameError as e: # 捕获的是 NameError 类型的异常
#     print("程序运行出错, 请联系管理员 ~ 异常信息:", e)


# 异常处理
# 原当前IndexError没有对应处理，补对应except；finally仍执行；此演示不再把IndexError传播至顶层。
try: 
    print("====================")
    # print(my_name)
    # print(1 / 0)
    print("ABC"[10])
    # print("ABC".hello)
    print("====================")
except NameError as e: # 捕获的是 NameError 类型的异常
    print("名字不存在, 请检查变量或函数名字, 异常信息:", e)
except ZeroDivisionError as e:
    print("0不能做除数,异常信息:", e)
except IndexError as e:
    print("索引错误,异常信息:", e)
# except Exception as e: # 捕获Exception及其子类，不含KeyboardInterrupt等
#     print("程序运行出错了, 请联系管理员, 错误信息: ", e)
finally:# 无论程序是否正常运行, finally代码块中的代码都会运行
    print("资源释放 ~")
