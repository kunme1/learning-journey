# 25 if-elif-else案例 · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[25 if-elif-else案例.md](<25 if-elif-else案例.md>)；[25 if-elif-else案例.py](<25 if-elif-else案例.py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

正负零分支与流程：先num>0，成立输出正数；否则判断num<0，成立输出负数；否则输出0。前一条件成立后不再判断后续条件。截图代码：
```python
num = int(input("请输入数字："))
if num > 0:
    print(f"{num} 是 正数")
elif num < 0:
    print(f"{num} 是 负数")
else:
    print(f"{num} 是 0")
```

### 补充与纠正：多分支与先后顺序

if/elif/else 自上而下检查，只执行第一个成立的分支。登录案例的多个分支互斥；三个账户都可以成功，但同一轮只产生一次结果。空字符串仍是字符串，不需要强制数值转换。

前瞻优化用字典保存账号与密码，并用 accounts.get(user_name) == password 查验，减少重复条件。它新增字典和 get 知识；输入密码始终是 str，缺失键得到 None 不会误判成功。

# # 案例
![原图 image-4.png](<image-4.png>)

**图片文字版（来源：image-4.png）：**

当前原笔记已改为image-4.png。图中可辨识的注释是“if...elif...else 案例：根据用户输入的数字，判断数字是正数、负数，还是0”；下一行只可见num = in...的开头，图片较小且下部裁切，不能复原完整代码。旧image-1.png仍是空文件，但已不再被原笔记引用，不把它冒充已识别；本稿保留其[原文件链接](<image-1.png>)以便追溯。源文件中的完整正负零练习与登录案例分别解释。

**补充（参考课程资料，P25）：**用户名与密码要成对用and匹配，每组之间是候选分支；教材与P25逐字稿中的root密码是547527、第三组用户名是张三，当前源脚本为root/123123、zhangsan/123456，保留自己的练习数据，不替换成教材数据。elif/else与所属if同层对齐；所谓“if/else不能做三分支”是针对一层二选一结构，嵌套if/else也能实现三种结果。

## 对应练习：代码、执行过程与改写


前瞻优化用字典保存账号与密码，并用 accounts.get(user_name) == password 查验，减少重复条件。它新增字典和 get 知识；输入密码始终是 str，缺失键得到 None 不会误判成功。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [25 if-elif-else案例.py](<25 if-elif-else案例.py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。前瞻优化用字典保存账号与密码，并用 accounts.get(user_name) == password 查验，减少重复条件。它新增字典和 get 知识；输入密码始终是 str，缺失键得到 None 不会误判成功。


**原始代码：**


```python
# # if...elif...else 案例：根据用户输入的数字，判断数字是正数、负数，还是0

# num = int(input("请输入数字："))

# if num > 0:
#     print(f"{num} 是一个正数")
# elif num < 0:
#     print(f"{num} 是一个负数")
# else:
#     print(f"{num} 是0")

# 案例1
# user_name = input("请输入用户名： ")
# password = input("请输入密码: ")

# account1 = "admin" 
# password1 = "666888"
# account2 = "root"
# password2 = "123123"
# account3 = "zhangsan"
# password3 = "123456"

# if (
#     (user_name == account1 and password == password1)
#     or
#     (user_name == account2 and password == password2)
#     or
#     (user_name == account3 and password == password3)
# ):
#     print("登陆成功")
# else:
#     print("登陆失败")

# 法2
user_name = input("请输入用户名： ")
password = input("请输入密码: ")

if user_name == "admin" and password == "666888":
    print("登陆成功")
elif user_name == "root" and password == "123123":
    print("登陆成功")
elif user_name == "zhangsan" and password == "123456":
    print("登陆成功")
else:
    print("登陆失败")
```


**建议改写与行为差异：**



原文件第38行附近：原三个重复分支改为字典映射与get；新增字典知识。**行为：**所有字符串账号密码的成功失败结果保持，仍只询问一次。


原写法：
```python
if user_name == "admin" and password == "666888":
    print("登陆成功")
elif user_name == "root" and password == "123123":
    print("登陆成功")
elif user_name == "zhangsan" and password == "123456":
    print("登陆成功")
else:
    print("登陆失败")
```

建议写法：
```python
accounts = {"admin": "666888", "root": "123123", "zhangsan": "123456"}
if accounts.get(user_name) == password:
    print("登陆成功")
else:
    print("登陆失败")
```


[打开配套Python优化版](<25 if-elif-else案例-优化版.py>)。新增的工具、条件或异常处理仅作为补充／前瞻，不代表用户已学或运行。


**完整优化实现：**


```python
# 原文件：25 if-elif-else案例.py
# 配套笔记：25 if-elif-else案例-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# # if...elif...else 案例：根据用户输入的数字，判断数字是正数、负数，还是0

# num = int(input("请输入数字："))

# if num > 0:
#     print(f"{num} 是一个正数")
# elif num < 0:
#     print(f"{num} 是一个负数")
# else:
#     print(f"{num} 是0")

# 案例1
# user_name = input("请输入用户名： ")
# password = input("请输入密码: ")

# account1 = "admin" 
# password1 = "666888"
# account2 = "root"
# password2 = "123123"
# account3 = "zhangsan"
# password3 = "123456"

# if (
#     (user_name == account1 and password == password1)
#     or
#     (user_name == account2 and password == password2)
#     or
#     (user_name == account3 and password == password3)
# ):
#     print("登陆成功")
# else:
#     print("登陆失败")

# 法2
user_name = input("请输入用户名： ")
password = input("请输入密码: ")

# 原三个重复分支改为字典映射与get；新增字典知识；所有字符串账号密码的成功失败结果保持，仍只询问一次。
accounts = {"admin": "666888", "root": "123123", "zhangsan": "123456"}
if accounts.get(user_name) == password:
    print("登陆成功")
else:
    print("登陆失败")
```


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。

# # 小结
![原图 image-2.png](<image-2.png>)

**图片文字版（来源：image-2.png）：**

小结：多分支；elif可以多个，else可有可无且必须最后；按顺序判断，前面成立后不再检查后续。

# # 练习
![原图 image-3.png](<image-3.png>)

**图片文字版（来源：image-3.png）：**

练习①成绩：>=85优秀，60—85及格，否则不及格；原图在85边界存在文字重叠，应依先判断>=85把及格区间明确为60<=score<85。练习②购物折扣：金额>=500为8折；300<=金额<500为9折；100<=金额<300为95折；金额<100不打折。原笔记写“太简单不做了”，不能标成用户已完成。

太简单不做了

太简单不做了

### 同课补充配图：image-1.png

![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

**旧空图说明：**image-1.png为0字节，无法识别；本课原笔记已改引有效的image-4.png（案例位置已转写），沿用既有来源替代结论。旧文件保留，不虚构它的文字。

## 参考与补漏

- [模块06_流程控制语句：条件判断与分支嵌套_精读全书.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块06_流程控制语句：条件判断与分支嵌套_精读全书.md>)：核心语法-流程控制语句-if进阶(if...elif...else)-案例（本课P25对应内容）
- [笔记04_流程控制条件判断循环与嵌套控制_笔记.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记04_流程控制条件判断循环与嵌套控制_笔记.md>)：`if...elif...else` 多分支结构（本课P25对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“多分支与先后顺序”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。

## 保留的复习提示

## 小练习与参考答案

为什么 elif 两个分支都能成立时，只执行第一个？答案：这是一条按顺序选择首个成立分支的判断链。
