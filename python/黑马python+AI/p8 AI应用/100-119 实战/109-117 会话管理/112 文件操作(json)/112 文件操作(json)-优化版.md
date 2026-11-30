# 112 文件操作(json) · 优化笔记

整理日期（北京时间）：2026-11-28。对应 P112。学习日期：历史资料补齐，原学习日期未确认。

来源：[原笔记](<112 文件操作(json).md>)、[112 文件操作(json).py](<112 文件操作(json).py>)。本批截止 2026-11-28T02:31:58+08:00；原材料按触发后首次读取快照核对。

## 本课主线

顺序是对象与文件相互转换 → dump/load 示例 → 小结。原脚本写字典，再读回并输出字典及类型。`with` 负责关闭，JSON 编解码负责对象转换，这两层职责不同。

![image.png](image.png)

**图片文字版 · 来源 `image.png`**

JSON 是常用的文本数据交换格式，Python 标准库提供 `json`。图示 Python 对象经 `json.dump(...)` 写入 user.json，文件经 `json.load(...)` 恢复成对象。示意数据为 name、age、gender、hobbies 四个字段，hobbies 是含 reading、swimming 的列表。

![image-1.png](image-1.png)

**图片文字版 · 来源 `image-1.png`**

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

## 练习代码、执行过程与检查

### 112 文件操作(json).py

以下完整收录本次原文件，包括有学习意义的注释，不代表已实际运行网络或写入。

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

建议执行路径另存为 [Python 优化版](<112 文件操作(json)-优化版.py>)。下面是完整建议代码，方便与原实现对照。

```python
"""来源：112 文件操作(json).py
配套笔记：112 文件操作(json)-优化版.md
整理日期：2026-11-28；原始练习保留。
"""

import json
from pathlib import Path

# 原两处重复硬编码路径；data_path复用脚本同目录。
data_path = Path(__file__).resolve().parent / "user.json"

# 写入json数据文件
user = {
    "name": "张三",
    "age": 18,
    "gender": "男",
    "hobby": ["看电影", "听音乐", "看小说"]
}

with open(data_path, "w", encoding="utf-8") as json_file:  # 创建json文件
    # ensure_ascii只控制非ASCII字符转义；真正的UTF-8编码由open指定。
    # indent: 会在输出的json数据中添加缩进(格式化)
    json.dump(user, json_file, ensure_ascii=False, indent = 2)


# 读取json数据文件
with open(data_path, "r", encoding="utf-8") as json_file:  # 创建json文件
    # 原读取覆盖user；loaded_user明确这是读回的数据，不改JSON字段。
    loaded_user = json.load(json_file)
    print(loaded_user)
    print(type(loaded_user))
```

### 输入、过程与输出边界

输入来自代码中的诗文或 user 字典；输出为脚本约定的文本/JSON 文件，112 还在终端打印读回字典与类型。原始写入脚本没有直接执行；本批验证使用内存文件或隔离测试目录。111 的 ZeroDivisionError 是预期演示行为，不能宣称正常写完全部诗文。

### 错误修复与表达建议

**可读性改进 · 原主脚本约第 11 行**

同目录定位，loaded_user 表达“读回的用户资料”；保留 JSON 字段及原用户数据。hobby 是合法键，复数 hobbies 更准确，但直接改字段会改变文件结构，本批不改外部契约。

原写法／原逻辑：

```python
硬编码的 user.json 路径；读取覆盖 user
```

建议写法／替换逻辑：

```python
data_path = Path(__file__).resolve().parent / "user.json"
loaded_user = json.load(json_file)
```


## 小结与回顾

![image-2.png](image-2.png)

**图片文字版 · 来源 `image-2.png`**

小结：`dump()` 将 Python 对象编码为 JSON 并写入文件；`load()` 从文件读 JSON 并恢复 Python 对象。

**补充（参考课程资料）**：`dumps()`/`loads()` 处理字符串。JSON 的 `true`、`false`、`null` 对应 Python 的 `True`、`False`、`None`。不是任意对象都能序列化：函数对象不能直接交给 `dump()`。

**纠正**：默认 `ensure_ascii=True` 只是转义非 ASCII 字符，读回仍可还原中文，不是“编码错了”。JSON 顶层可以是数组或其他值，`load()` 不保证总返回字典。本课写入的是字典，所以本例读回类型为 `dict`。

## 英文命名检查

| 原名 | 建议名 | 中文含义 | 位置与原因 |
| --- | --- | --- | --- |
| `user = json.load` | `loaded_user = json.load` | 读回的用户资料 | 第 19 行：合法但复用变量不利于读写对照；user与hobby作为数据字段保留。 |
| `f` | `json_file` | 文件对象 | 第 11 行：f是常见合法短名；多个对象并存时语义名更清楚，非拼写错误。 |

其余已检查名称未发现需要修改的问题；本批新增名称遵循 snake_case，路径常量用大写。未发现关键字或内置函数被遮蔽。

## 效率与取舍

未发现值得专门做算法或性能优化的问题。改名、路径抽取与资源管理主要改善可读性和可靠性；未进行耗时比较，代码变短不等于运行更快。

## 参考与补漏

本次实际对照：P112：JSON序列化参数与反序列化。

- [模块19_AI应用：会话状态管理与文件持久化_精读全书](<../../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块19_AI应用：会话状态管理与文件持久化_精读全书.md>)。
- [笔记11_AI应用会话状态管理与文件持久化_笔记](<../../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记11_AI应用会话状态管理与文件持久化_笔记.md>)。

这些是只读参考资料，不计为个人已学范围；补充已就近标记，原有内容已覆盖的部分不机械增加后续章节。

已核对文件读写、资源清理、序列化参数和会话保存的相关小节。教材的“秒级时间全局唯一”“with保证任何情况下绝对安全”“json.load总返回字典”均需按正文所述边界理解。

## 复习练习

说明dump与dumps、load与loads的区别；ensure_ascii改变的是转义还是文件编码？

## 本批实际验证

原/优化版经内存文件对象对照，写入内容一致，文件均关闭；没有执行原文件写入磁盘。JSON读回结构及终端输出一致。
