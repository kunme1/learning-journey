# 68 匿名函数(lambda表达式) · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[68 匿名函数(lambda表达式).md](<68 匿名函数(lambda表达式).md>)；[68 匿名函数(lambda表达式).py](<68 匿名函数(lambda表达式).py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

```python
def out_line():
    print("-------------------------------")

def add(x, y):
    return x + y

# 相应lambda示例：
out_line = lambda: print("-------------------------------")
add = lambda x, y: x + y
out_line()
print(add(100, 200))
```

语法lambda 参数列表: 表达式；适用于短逻辑，常用作函数参数。

**纠正（教材／复习笔记）：**lambda体是一个表达式，不是必须物理一行；括号内可折行。无需先赋给变量才可用，(lambda x:x+1)(2)即可；lambda:print(...)也返回None，不是没有任何返回值。命名函数与lambda并不以是否能返回区分。当前add(100,200)已经调用但未print，返回300未显示；不是调用失败。

**对应原始代码片段（保留注释状态）：**

```python
# 需求1: 打印分割线
# def out_line():
#     print("------------------------------------")

out_line = lambda: print("------------------------------------")
out_line()


# 需求2：计算两个数之和

# def add(x, y):
#     return x + y

add = lambda x, y: x + y
add(100, 200)
```

![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

简单、单处作为回调时可用lambda；多步骤、多处复用或需文档时用def。图强调可读性、可维护性比简短重要。

当前按长度排序的lambda item:len(item)可等价简写key=len，item是形参不是关键字，lambda才是关键字，key是接口定义的参数名。sort对每个元素调用一次key，保存键用于比较，不把原元素替换为长度；等长保持原相对顺序。题干要求从短到长，当前reverse=True实际从长到短，优化版按题干去掉它；若是刻意练习降序，原行合法可保留。官方签名sort(*, key=None, reverse=False)，*表示仅限关键字，不是让你填写值。图中编辑器官方文档超链接不保证每个IDE都有；11月23日参数提示已保存项目设置，真实悬浮效果未确认。

**对应原始代码片段（保留注释状态）：**

```python
# 需求3：完成如下列表的排序操作，按照每一个元素的字符个数，从小到大排序；

data_list = ["C++", "C", "Python", "Jack", "PHP", "Java", "Go", "JavaScript", "Rust"]
print(data_list)


# 匿名函数典型的应用场景:作为方法调用的参数 or 高阶函数调用的参数来传递,
data_list.sort(key = lambda item : len(item), reverse=True)# sort是把列表中的每个元素作为参数，传给 key 指定的匿名函数。按照返回值的大小再排序,大小相同的按照原来的顺序
print(data_list)
```

### 补充与纠正：lambda 与排序键

lambda只能包含一个表达式，返回该表达式的值。sort(key=...)在排序时为每项计算比较键；按长度排序可直接key=len，不必再包一层lambda。reverse=True为降序，省略则升序。

题目要求长度升序，当前实现reverse=True是反向结果；优化版改为key=len并移除reverse=True。保留lambda示例以理解匿名函数，而不是将所有lambda一律改成def。

## 对应练习：代码、执行过程与改写


题目要求长度升序，当前实现reverse=True是反向结果；优化版改为key=len并移除reverse=True。保留lambda示例以理解匿名函数，而不是将所有lambda一律改成def。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [68 匿名函数(lambda表达式).py](<68 匿名函数(lambda表达式).py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。题目要求长度升序，当前实现reverse=True是反向结果；优化版改为key=len并移除reverse=True。保留lambda示例以理解匿名函数，而不是将所有lambda一律改成def。


**原始代码：**


```python
# 需求1: 打印分割线
# def out_line():
#     print("------------------------------------")

out_line = lambda: print("------------------------------------")
out_line()


# 需求2：计算两个数之和

# def add(x, y):
#     return x + y

add = lambda x, y: x + y
add(100, 200)

# 需求3：完成如下列表的排序操作，按照每一个元素的字符个数，从小到大排序；

data_list = ["C++", "C", "Python", "Jack", "PHP", "Java", "Go", "JavaScript", "Rust"]
print(data_list)


# 匿名函数典型的应用场景:作为方法调用的参数 or 高阶函数调用的参数来传递,
data_list.sort(key = lambda item : len(item), reverse=True)# sort是把列表中的每个元素作为参数，传给 key 指定的匿名函数。按照返回值的大小再排序,大小相同的按照原来的顺序
print(data_list)
```


**建议改写与行为差异：**



原文件第24行附近：原reverse=True为降序，与题目升序不符；len可直接作为key。**行为：**输出改为长度升序；同长项保持原次序。


原写法：
```python
data_list.sort(key = lambda item : len(item), reverse=True)
```

建议写法：
```python
data_list.sort(key=len)
```


[打开配套Python优化版](<68 匿名函数(lambda表达式)-优化版.py>)。新增的工具、条件或异常处理仅作为补充／前瞻，不代表用户已学或运行。


**完整优化实现：**


```python
# 原文件：68 匿名函数(lambda表达式).py
# 配套笔记：68 匿名函数(lambda表达式)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 需求1: 打印分割线
# def out_line():
#     print("------------------------------------")

out_line = lambda: print("------------------------------------")
out_line()


# 需求2：计算两个数之和

# def add(x, y):
#     return x + y

add = lambda x, y: x + y
add(100, 200)

# 需求3：完成如下列表的排序操作，按照每一个元素的字符个数，从小到大排序；

data_list = ["C++", "C", "Python", "Jack", "PHP", "Java", "Go", "JavaScript", "Rust"]
print(data_list)


# 匿名函数典型的应用场景:作为方法调用的参数 or 高阶函数调用的参数来传递,
# 原reverse=True为降序，与题目升序不符；len可直接作为key；输出改为长度升序；同长项保持原次序。
data_list.sort(key=len)# sort是把列表中的每个元素作为参数，传给 key 指定的匿名函数。按照返回值的大小再排序,大小相同的按照原来的顺序
print(data_list)
```


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。



## 参考与补漏

- [模块11_函数进阶：作用域、传参机制与 lambda 匿名函数_精读全书.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块11_函数进阶：作用域、传参机制与 lambda 匿名函数_精读全书.md>)：核心语法-函数进阶-匿名函数(lambda表达式)（本课P68对应内容）
- [笔记06_函数体系与类型注解作用域传参机制与 lambda_笔记.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记06_函数体系与类型注解作用域传参机制与 lambda_笔记.md>)：匿名函数与 lambda 表达式（本课P68对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“lambda 与排序键”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。
