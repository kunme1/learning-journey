# 140 DataFrame · 优化笔记

整理日期：2026-12-02（北京时间）。历史资料补齐，原学习日期未确认；相关12月1日／2日问答日期只代表该次交流，不证明整课在该日新学。

来源：[140 DataFrame.md](<140 DataFrame.md>)；本课原Notebook、脚本及配图见下文。采用本批首次读取快照，无法还原你发送结束消息瞬间的历史版本。

![原图：image.png](<image.png>)

**对应文字版（来源：image.png）：**

图中展示四种等价建表思路（教学示例不能当作无意义重复删除）：

```python
import pandas as pd
rows = [('张三', 85, 92, 78), ('李四', 78, 88, 95), ('王五', 92, 96, 89)]
columns = ['姓名', '语文', '数学', '英语']
df1 = pd.DataFrame([
    {'姓名': name, '语文': chinese, '数学': math, '英语': english}
    for name, chinese, math, english in rows
])
df2 = pd.DataFrame({'姓名': ['张三', '李四', '王五'],
                    '语文': [85, 78, 92], '数学': [92, 88, 96], '英语': [78, 95, 89]})
df3 = pd.DataFrame(rows, columns=columns)
df4 = pd.DataFrame(rows, columns=columns, index=['a', 'b', 'c'])
```

上段按截图四种构造方式整理为可搜索代码，第一种用推导式展开同一数据，非逐字照抄；表格内容见本课另一原图文字版，自定义索引版把0、1、2替换为a、b、c。

![原图：image-1.png](<image-1.png>)

**对应文字版（来源：image-1.png）：**

|索引|姓名|语文|数学|英语|
|---:|---|---:|---:|---:|
|0|张三|85|92|78|
|1|李四|78|88|95|
|2|王五|92|96|89|

图示属性对应关系：`df.index` 是行索引；`df.columns` 是列名；`df.values` 是数据；`df.dtypes` 返回每列类型；`df.size` 为单元格数量；`df.shape` 为 `(行, 列)`。


## 本课理解与代码解释：DataFrame的构造与属性

四个df分别展示行字典、列列表、二维列表与自定义索引，具有不同教学目的，均保留。df4为3×4表，size=12，shape=(3,4)（推导）。多个裸属性放同一单元格通常只自动展示最后一个结果，可分别display或print。

**纠正：**原第0格注释 `object 是numpy中的字符串类型` 不准确。object可以存Python对象，包括字符串，也可以含混合对象；pandas另有专门string类型。不要推广成“所有文本永远是object”。

**补充（本轮问答）：** `df.dtypes` 是属性，结果为Series，索引为列名、值为各列dtype；`df.dtypes()` 会尝试调用这个Series而触发TypeError。[官方说明](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.dtypes.html)。`df.info()`、`df.head()`才是方法。

### 原Notebook代码与执行顺序

来源：[140 DataFrame.ipynb](<140 DataFrame.ipynb>)。以下按单元格原顺序完整收录代码与注释；不复制已保存输出作为本次运行证据。


**单元格0（从0开始计数）**

```python
import pandas as pd

# 创建DataFrame
df1 = pd.DataFrame([
    {'姓名': '王林', '语文': 80, '英语': 90, '数学': 88},
    {'姓名': '李慕婉', '语文': 92, '英语': 81, '数学': 93},
    {'姓名': '十三', '语文': 87, '英语': 83, '数学': 78}
])

df2 = pd.DataFrame({
    '姓名': ['王林', '李慕婉', '十三'],
    '语文': [80, 92, 87],
    '英语': [90, 81, 83],
    '数学': [88, 93, 78]
})

df3 = pd.DataFrame([
    ['王林', 80, 90, 88],
    ['李慕婉', 92, 81, 93],
    ['十三', 87, 83, 78]
], columns=['Name', 'Chinese', 'English', 'Math'])

df4 = pd.DataFrame([
    ['王林', 80, 90, 88],
    ['李慕婉', 92, 81, 93],
    ['十三', 87, 83, 78]
], columns=['姓名', '语文', '英语', '数学'], index=[1, 2, 3])

# DataFrame 常见属性 - index、columns、values、shape、dtypes ,size
df4.index.tolist()  # 获取索引列表
df4.columns.tolist()  # 获取列列表
df4.values  # 获取DataFrame中的数据
df4.shape  # 获取DataFrame的行数和列数
df4.dtypes  # 获取每一列的数据类型 object 是numpy中的字符串类型
df4.size  # 获取DataFrame的元素个数
```

## 命名、效率与复习

已检查英文拼写、含义、缩写、大小写下划线、单位、关键字及内置名。`df1—df4`、`s1—s4`、`ax/axes`等是可保留的教学名；需更明确业务含义时再命名，不机械替换。未发现阻止运行的命名问题。

循环与统计适合当前小练习；未发现值得专门做性能优化的问题。没有做耗时基准，改名、少写几行不等于更快。

复习建议：不用看原代码，解释本课输入→中间对象→统计或绘图输出，并说明至少一个边界条件。展示过优化写法不代表已掌握或已运行。

## 参考与补漏

本次实际对照：[模块22_数据分析：Pandas核心数据结构与清洗分组_精读全书.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块22_数据分析：Pandas核心数据结构与清洗分组_精读全书.md>)、[笔记14_数据分析Pandas核心数据结构与清洗分组_笔记.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记14_数据分析Pandas核心数据结构与清洗分组_笔记.md>)；核对小节：DataFrame构建与六大属性；P140。

对照结果：已把该小节的概念、语法、案例步骤和边界纳入上文；原材料已覆盖的保留，纠错与前瞻单独标注。课程资料为Video2Book二次整理；此处只核对本课，不把整册后续知识列作你已学内容。固定版本、绝对性能和编辑器行为不照搬为普遍事实。本批未重测IDE现场问题。
