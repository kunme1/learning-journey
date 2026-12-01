# 76 包(package) · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[76 包(package).md](<76 包(package).md>)；[76 包(package).py](<76 包(package).py>)；[circle_fun.py](<../my_module/circle_fun.py>)；[main.py](<../my_module/main.py>)；[my_fun.py](<../utils/my_fun.py>)；[my_var.py](<../utils/my_var.py>)；[__init__.py](<../utils/__init__.py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

包用文件夹组织多个模块。图示utils下有my_fun.py、my_var.py、my_config.py及__init__.py；最外层包，下一层模块，模块内函数／变量／类。图中__init__.py用于标识本课的普通包并描述信息。

**纠正（核对P76逐字稿与官方定义）：**本课使用带__init__.py的普通包；缺少该文件也可能形成命名空间包，不能一概说绝对无法导入。__init__.py可以为空，第一次加载包时执行顶层初始化；不是只能写作者和版本。

![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

有包时的五种导入与调用：

|导入|调用|
|---|---|
|import utils.my_fun|utils.my_fun.log_separator1()|
|from utils import my_fun|my_fun.log_separator1()|
|from utils import *|my_fun.log_separator1()（本包all列出它时）|
|from utils.my_fun import log_separator1|log_separator1()|
|from utils.my_fun import *|log_separator1()（模块公开导出时）|

![原图 image-2.png](<image-2.png>)

**图片文字版（来源：image-2.png）：**

再次列出五种导入。图中补充：若希望 `from utils import *` 导入指定子模块，在__init__.py写：
```python
__all__ = ["my_fun", "my_var"]
```

此清单约定星号导出名，不是访问权限，也不等于仅import utils就已经加载全部子模块。

**纠正：**包未定义__all__，`from utils import *` 本身仍合法，只是不自动遍历硬盘加载所有子模块；它导出当时包中已有的公开名字。当前utils只定义__all__，当 `from utils import *` 时可以按清单自动加载存在的my_fun、my_var；静态工具是否能推断此规则是另一个问题。具体实现见[utils独立笔记](<../utils/学习笔记-优化版.md>)。依据：[Python包和通配导入说明](https://docs.python.org/3.12/tutorial/modules.html#packages)。

### 补充与纠正：包、路径与独立运行

常规包用__init__.py组织初始化；Python也支持命名空间包，不能说没有此文件就绝不是包。相对导入的点基于包层级，直接运行单文件与python -m包.模块的查找环境不同。

编号脚本导入相邻utils时需使p5模块目录在搜索路径中。my_module/main.py缺少circle_area导入，单独运行会NameError。优化版在对应位置修复，保留原模块与3.14约定。

## 对应练习：代码、执行过程与改写


编号脚本导入相邻utils时需使p5模块目录在搜索路径中。my_module/main.py缺少circle_area导入，单独运行会NameError。优化版在对应位置修复，保留原模块与3.14约定。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [76 包(package).py](<76 包(package).py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。编号脚本导入相邻utils时需使p5模块目录在搜索路径中。my_module/main.py缺少circle_area导入，单独运行会NameError。优化版在对应位置修复，保留原模块与3.14约定。


**原始代码：**


```python
# 1. 导入模块
# 形式1
# import utils.my_fun

# utils.my_fun.log_separator1()
# utils.my_fun.log_separator2()

# from utils import my_fun

# my_fun.log_separator1()

# 注意：如果要通过 from utils import * 导入包下的所有模块，需要在 __init__.py 文件中添加 __all__=[]

# from utils import *
# my_fun.log_separator1()
# my_fun.log_separator3()

# print(my_var.PI)
# print(my_var.NAME)

# 2. 导入模块中的功能
# from 绝对路径:从项目的根目录下找,相对路径: 在.py的同文件夹下
from utils.my_fun import log_separator1, log_separator3

log_separator1()
log_separator3()
```


**建议改写与行为差异：**



原文件第23行附近：原直接运行编号目录脚本找不到相邻utils；明确加入课程模块根目录。**行为：**直接运行可找到原utils；这是教学脚本的路径修复，包项目宜使用-m入口。


原写法：
```python
from utils.my_fun import log_separator1, log_separator3
```

建议写法：
```python
from pathlib import Path
import sys
module_root = str(Path(__file__).resolve().parents[1])
if module_root not in sys.path:
    sys.path.insert(0, module_root)
from utils.my_fun import log_separator1, log_separator3
```


[打开配套Python优化版](<76 包(package)-优化版.py>)。新增的工具、条件或异常处理仅作为补充／前瞻，不代表用户已学或运行。


**完整优化实现：**


```python
# 原文件：76 包(package).py
# 配套笔记：76 包(package)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 1. 导入模块
# 形式1
# import utils.my_fun

# utils.my_fun.log_separator1()
# utils.my_fun.log_separator2()

# from utils import my_fun

# my_fun.log_separator1()

# 注意：如果要通过 from utils import * 导入包下的所有模块，需要在 __init__.py 文件中添加 __all__=[]

# from utils import *
# my_fun.log_separator1()
# my_fun.log_separator3()

# print(my_var.PI)
# print(my_var.NAME)

# 2. 导入模块中的功能
# from 绝对路径:从项目的根目录下找,相对路径: 在.py的同文件夹下
# 原直接运行编号目录脚本找不到相邻utils；明确加入课程模块根目录；直接运行可找到原utils；这是教学脚本的路径修复，包项目宜使用-m入口。
from pathlib import Path
import sys
module_root = str(Path(__file__).resolve().parents[1])
if module_root not in sys.path:
    sys.path.insert(0, module_root)
from utils.my_fun import log_separator1, log_separator3

log_separator1()
log_separator3()
```


### [circle_fun.py](<../my_module/circle_fun.py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。编号脚本导入相邻utils时需使p5模块目录在搜索路径中。my_module/main.py缺少circle_area导入，单独运行会NameError。优化版在对应位置修复，保留原模块与3.14约定。

`circle_area`（第2行，函数）：包、路径与独立运行。

`circle_len`（第8行，函数）：包、路径与独立运行。


**原始代码：**


```python
# 根据半径计算圆的面积
def circle_area(r):
    pi = 3.14
    return round(pi * r * r, 1)


# 根据半径计算圆的周长
def circle_len(r):
    pi = 3.14
    return round(2 * pi * r, 1)
```


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。没有为凑文件另造优化脚本。


### [main.py](<../my_module/main.py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。编号脚本导入相邻utils时需使p5模块目录在搜索路径中。my_module/main.py缺少circle_area导入，单独运行会NameError。优化版在对应位置修复，保留原模块与3.14约定。


**原始代码：**


```python



print("======= 计算披萨成本 ========")

# 披萨尺寸（半径，厘米）
s_radius = 10  # 小号披萨
m_radius = 15  # 中号披萨
l_radius = 20  # 大号披萨

# 计算面积
small_area = circle_area(s_radius)
medium_area = circle_area(m_radius)
large_area = circle_area(l_radius)

# 成本计算
small_cost = small_area * 0.05
medium_cost = medium_area * 0.05
large_cost = large_area * 0.05

print(f"小披萨面积：{small_area} cm²，成本：{small_cost:.1f} 元")
print(f"中披萨面积：{medium_area} cm²，成本：{medium_cost:.1f} 元")
print(f"大披萨面积：{large_area} cm²，成本：{large_cost:.1f} 元")
```


**建议改写与行为差异：**



原文件第4行附近：修复缺失导入，并保留上一稿列表/循环统一披萨计算的有效改进。**行为：**由NameError变为正常输出；面积、成本、顺序与原公式一致，导入不执行入口。


原写法：
```python
print("======= 计算披萨成本 ========")

# 披萨尺寸（半径，厘米）
s_radius = 10  # 小号披萨
m_radius = 15  # 中号披萨
l_radius = 20  # 大号披萨

# 计算面积
small_area = circle_area(s_radius)
medium_area = circle_area(m_radius)
large_area = circle_area(l_radius)

# 成本计算
small_cost = small_area * 0.05
medium_cost = medium_area * 0.05
large_cost = large_area * 0.05

print(f"小披萨面积：{small_area} cm²，成本：{small_cost:.1f} 元")
print(f"中披萨面积：{medium_area} cm²，成本：{medium_cost:.1f} 元")
print(f"大披萨面积：{large_area} cm²，成本：{large_cost:.1f} 元")
```

建议写法：
```python
# 原main.py未导入circle_area；同目录有文件不会自动注入函数名。
from circle_fun import circle_area

def main():
    print("======= 计算披萨成本 ========")
    # 原小中大复制三套面积、成本计算；保留上一优化版有效的列表解包循环。
    # 0.05的单位为元/平方厘米；新增尺寸只需修改数据，不声称实测提速。
    cost_per_square_cm = 0.05
    for label, radius_cm in [("小", 10), ("中", 15), ("大", 20)]:
        area_cm2 = circle_area(radius_cm)
        cost = area_cm2 * cost_per_square_cm
        print(f"{label}披萨面积：{area_cm2} cm²，成本：{cost:.1f} 元")

# 原顶层调用移入入口；直接执行输出不变，被导入不再打印。
if __name__ == "__main__":
    main()
```


[打开配套Python优化版](<../my_module/main-优化版.py>)。新增的工具、条件或异常处理仅作为补充／前瞻，不代表用户已学或运行。


**完整优化实现：**


```python
# 原文件：main.py
# 配套笔记：../76 包(package)/76 包(package)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 修复缺失导入，并保留上一稿列表/循环统一披萨计算的有效改进；由NameError变为正常输出；面积、成本、顺序与原公式一致，导入不执行入口。
# 原main.py未导入circle_area；同目录有文件不会自动注入函数名。
from circle_fun import circle_area

def main():
    print("======= 计算披萨成本 ========")
    # 原小中大复制三套面积、成本计算；保留上一优化版有效的列表解包循环。
    # 0.05的单位为元/平方厘米；新增尺寸只需修改数据，不声称实测提速。
    cost_per_square_cm = 0.05
    for label, radius_cm in [("小", 10), ("中", 15), ("大", 20)]:
        area_cm2 = circle_area(radius_cm)
        cost = area_cm2 * cost_per_square_cm
        print(f"{label}披萨面积：{area_cm2} cm²，成本：{cost:.1f} 元")

# 原顶层调用移入入口；直接执行输出不变，被导入不再打印。
if __name__ == "__main__":
    main()
```


### [my_fun.py](<../utils/my_fun.py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。编号脚本导入相邻utils时需使p5模块目录在搜索路径中。my_module/main.py缺少circle_area导入，单独运行会NameError。优化版在对应位置修复，保留原模块与3.14约定。

`log_separator1`（第3行，函数）：包、路径与独立运行。

`log_separator2`（第7行，函数）：包、路径与独立运行。

`log_separator3`（第11行，函数）：包、路径与独立运行。

`log_separator4`（第15行，函数）：包、路径与独立运行。


**原始代码：**


```python
# 函数
# *： 字符串重复输出
def log_separator1():
    print("- " * 30)


def log_separator2():
    print("+" * 30)


def log_separator3():
    print("#" * 30)


def log_separator4():
    print("*" * 30)
```


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。没有为凑文件另造优化脚本。


### [my_var.py](<../utils/my_var.py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。编号脚本导入相邻utils时需使p5模块目录在搜索路径中。my_module/main.py缺少circle_area导入，单独运行会NameError。优化版在对应位置修复，保留原模块与3.14约定。


**原始代码：**


```python
# 常量(不会发生变化的数据; 常量的名称为全部大写; 但是可以修改，一般不修改)
PI = 3.1415926
NAME = "kunme1"
```


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。没有为凑文件另造优化脚本。


### [__init__.py](<../utils/__init__.py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。编号脚本导入相邻utils时需使p5模块目录在搜索路径中。my_module/main.py缺少circle_area导入，单独运行会NameError。优化版在对应位置修复，保留原模块与3.14约定。


**原始代码：**


```python
# 描述包信息
__version__ = "1.0.0"
__author__ = "kunme1"

__all__ = ["my_fun", "my_var"] # pyright: ignore[reportUnsupportedDunderAll]
```


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。已有配套文件同步核对：[__init__-优化版.py](<../utils/__init__-优化版.py>)


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。

# # 小结
![原图 image-3.png](<image-3.png>)

**图片文字版（来源：image-3.png）：**

小结三问：包是什么、有什么作用？用目录归类模块便于管理维护。__init__.py有什么作用？标记普通包，并可做初始化和描述信息。包如何导入？整体模块、指定模块、包通配、指定成员、模块通配，共五种，调用形式取决于导入绑定的名字。

旧记录的 `76 包(package)/utils/__inti__.py` 当前不存在；本轮看到的是上一级 `utils/__init__.py`，拼写正确。记录说明当时曾改名或加显式导入，但当前文件没有那两条导入；不能拿历史界面通过当成当前版本已通过。先前AttributeError的原始运行现场不足，当前可复现的是路径导致ModuleNotFoundError，不能把所有错误都归因于init拼写。

VS Code可用“新建文件”输入 `utils/__init__.py` 建目录和文件；它不必像PyCharm有专门Python包菜单。目录图标取决于图标主题，不是解释器判包的证据。本轮只整理问答，未改主题或编辑器配置。用户片段 `main` / `__main__` 的建议、python.json设置和实际Ctrl+Space是否出现，是不同层次证据；记录中出现过已配置但列表未见，原因尚未确认。JSON截图与磁盘版本若不同，不能声称当前仍多套大括号；本轮未重读或改配置。

**复习：**为什么把文件放回p5后可能能导入，放进76子目录后失败？`__all__`控制的是哪种导入？为什么静态红线不等于运行必失败？


## 参考与补漏

- [模块13_模块与包：跨文件代码组织与导入机制_精读全书.md](<../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块13_模块与包：跨文件代码组织与导入机制_精读全书.md>)：核心语法-模块-包(package)（本课P76对应内容）
- [笔记07_模块化组织与面向对象编程_笔记.md](<../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记07_模块化组织与面向对象编程_笔记.md>)：软件包与包的导入（本课P76对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“包、路径与独立运行”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。

实际模块练习分目录复习：[my_module独立笔记](<../my_module/学习笔记-优化版.md>)。

实际模块练习分目录复习：[utils独立笔记](<../utils/学习笔记-优化版.md>)。
