# 112 文件操作(json) · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[112 文件操作(json).md](<112 文件操作(json).md>)；[112 文件操作(json).py](<112 文件操作(json).py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

 ![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

JSON 是常用的文本数据交换格式，Python 标准库提供 `json`。图示 Python 对象经 `json.dump(...)` 写入 user.json，文件经 `json.load(...)` 恢复成对象。示意数据为 name、age、gender、hobbies 四个字段，hobbies 是含 reading、swimming 的列表。

 ![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

读写 JSON 示例：

```python
import json
obj = {"name": "张三", "age": 18, "gender": "男", "hobbies": ["reading", "swimming"]}
with open("resources/session.json", "w", encoding="utf-8") as f:
    json.dump(obj, f, ensure_ascii=False, indent=2)
with open("resources/session.json", "r", encoding="utf-8") as f:
    obj = json.load(f)
    print(obj)
```

图中标注写入为序列化，读回为反序列化。`ensure_ascii=False` 保留可见中文，`indent=2` 使用两空格缩进；编码仍由 `open(..., encoding="utf-8")` 决定。

 ## 小结
 ![原图 image-2.png](<image-2.png>)

**图片文字版（来源：image-2.png）：**

小结：`dump()` 将 Python 对象编码为 JSON 并写入文件；`load()` 从文件读 JSON 并恢复 Python 对象。

**补充（参考课程资料）**：`dumps()`/`loads()` 处理字符串。JSON 的 `true`、`false`、`null` 对应 Python 的 `True`、`False`、`None`。不是任意对象都能序列化：函数对象不能直接交给 `dump()`。

**纠正**：默认 `ensure_ascii=True` 只是转义非 ASCII 字符，读回仍可还原中文，不是“编码错了”。JSON 顶层可以是数组或其他值，`load()` 不保证总返回字典。本课写入的是字典，所以本例读回类型为 `dict`。

### 补充与纠正：JSON序列化

dump写入文件、dumps返回JSON字符串；load读文件、loads解析字符串。ensure_ascii=False控制非ASCII字符是否转义，文件编码仍由open的encoding决定。元组会变成JSON数组，再读回通常是列表；集合不能直接序列化。

保留教学对照，优化版只固定输出位置及上下文关闭。不能把Python repr当作JSON，也不能以单引号字符串直接冒充合法JSON。

## 对应练习：代码、执行过程与改写


保留教学对照，优化版只固定输出位置及上下文关闭。不能把Python repr当作JSON，也不能以单引号字符串直接冒充合法JSON。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [112 文件操作(json).py](<112 文件操作(json).py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。保留教学对照，优化版只固定输出位置及上下文关闭。不能把Python repr当作JSON，也不能以单引号字符串直接冒充合法JSON。


**原始代码：**


```python
import json

# 写入json数据文件
user = {
    "name": "张三",
    "age": 18,
    "gender": "男",
    "hobby": ["看电影", "听音乐", "看小说"]
}

with open("D:/专业技能/learning-journey/python/黑马python+AI/p8 AI应用/100-119 实战/109-117 会话管理/112 文件操作(json)/user.json", "w", encoding="utf-8") as f:  # 创建json文件
    # ensure_ascii: 默认为True，确保输出的json数据是ASCII编码(非ASCII编码的会转成ASCII编码); False: 非ASCII编码的会保持不变
    # indent: 会在输出的json数据中添加缩进(格式化)
    json.dump(user, f, ensure_ascii=False, indent = 2)


# 读取json数据文件
with open("D:/专业技能/learning-journey/python/黑马python+AI/p8 AI应用/100-119 实战/109-117 会话管理/112 文件操作(json)/user.json", "r", encoding="utf-8") as f:  # 创建json文件
    user = json.load(f)
    print(user)
    print(type(user))
```


**建议改写与行为差异：**



原文件第1行附近：将固定绝对路径收敛为脚本旁独立输出。**行为：**读写同一优化示例JSON，不覆盖原user.json。


原写法：
```python
import json
```

建议写法：
```python
import json
from pathlib import Path
output_path = Path(__file__).with_name("user-优化示例.json")
```


[打开配套Python优化版](<112 文件操作(json)-优化版.py>)。新增的工具、条件或异常处理仅作为补充／前瞻，不代表用户已学或运行。


**完整优化实现：**


```python
# 原文件：112 文件操作(json).py
# 配套笔记：112 文件操作(json)-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 将固定绝对路径收敛为脚本旁独立输出；读写同一优化示例JSON，不覆盖原user.json。
import json
from pathlib import Path
output_path = Path(__file__).with_name("user-优化示例.json")

# 写入json数据文件
user = {
    "name": "张三",
    "age": 18,
    "gender": "男",
    "hobby": ["看电影", "听音乐", "看小说"]
}

with open(output_path, "w", encoding="utf-8") as f:  # 创建json文件
    # ensure_ascii: 默认为True，是否把非ASCII字符转成\u转义；文件实际编码由open的encoding决定
    # indent: 会在输出的json数据中添加缩进(格式化)
    json.dump(user, f, ensure_ascii=False, indent = 2)


# 读取json数据文件
with open(output_path, "r", encoding="utf-8") as f:  # 创建json文件
    user = json.load(f)
    print(user)
    print(type(user))
```


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。



## 参考与补漏

- [模块19_AI应用：会话状态管理与文件持久化_精读全书.md](<../../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块19_AI应用：会话状态管理与文件持久化_精读全书.md>)：Python 文本文件读写机制与 JSON 会话数据持久化（本课P112对应内容）
- [笔记11_AI应用会话状态管理与文件持久化_笔记.md](<../../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记11_AI应用会话状态管理与文件持久化_笔记.md>)：结构化数据交换与 JSON 序列化（本课P112对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“JSON序列化”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。
