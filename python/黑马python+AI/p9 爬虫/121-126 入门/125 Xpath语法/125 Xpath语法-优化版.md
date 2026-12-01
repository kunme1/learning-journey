# 125 Xpath语法 · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[125 Xpath语法.md](<125 Xpath语法.md>)；[125 Xpath语法.py](<125 Xpath语法.py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

|表达式|含义|示例|
|---|---|---|
|/|逐级路径|/html/body/div/h1|
|//|后代节点|//h1|
|.|当前上下文|./a、.//a|
|[n]|位置筛选，从1开始|//p[2]|
|[last()]|相应集合末项|//p[last()]|
|[@attr]|具有属性|//p[@color]|
|[@attr='value']|属性值匹配|//p[@color='red']|
|*|任意元素|//body/div/*|
|@*|全部属性|//body/div/a/@*|
|text()|直接文本节点|//div/p/text()|

![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

页脚结构：
```html
<footer class="footer"><div class="container">
  <p>© 2026 仙逆人物志 - <span>修真界档案系统</span></p>
  <p class="xn">探索修真世界的奥秘，记录修仙路上的传奇</p>
</div></footer>
```
第一段有直接文本和span后代文本；p/text()与string(p)的结果因此不同。

### 补充与纠正：XPath位置与返回类型

XPath位置从1开始；/逐级、//后代、.当前节点，谓词筛选节点。//tr[1]是各相应父节点下第一个tr，(//tr)[1]才是整个结果的第一个。a[h2]保留含h2的a，而不是返回h2。

节点集合常返回列表，但string()返回str，count()返回float，boolean()返回bool；纠正“xpath总返回列表”的教材简化。text()只取相应文本节点，string(.)可整合后代文本。

## 对应练习：代码、执行过程与改写


节点集合常返回列表，但string()返回str，count()返回float，boolean()返回bool；纠正“xpath总返回列表”的教材简化。text()只取相应文本节点，string(.)可整合后代文本。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [125 Xpath语法.py](<125 Xpath语法.py>)


源码中的输入由input或调用参数提供；从上到下执行活动语句，被注释的案例保留为对照，不自动启用。节点集合常返回列表，但string()返回str，count()返回float，boolean()返回bool；纠正“xpath总返回列表”的教材简化。text()只取相应文本节点，string(.)可整合后代文本。


**原始代码：**


```python
from lxml import html


# 读取 html 文件
with open( "D:\\专业技能\\仙逆\\仙逆人物志.html", "r", encoding="utf-8")as f:
    html_text = f.read()

    # 解析html文本,将其转换为一个文档对象
    doc = html.fromstring(html_text)

    # 解析表头 - xpath语法
    # /html/body/div/div/table/thead/tr/th/text() : 表示从根节点开始匹配
    # //table/thead/tr/th/text() : 表示从任意节点开始匹配
    # th_list = doc.xpath("/html/body/div/div/table/thead/tr/th/text()")
    th_list = doc.xpath("//thead/tr/th/text()")
    print(th_list)

    # tr[1]表示匹配第一个tr标签
    td_list = doc.xpath("//tbody/tr[1]/td/text()")
    print(td_list)

    # tr[last()]表示匹配最后一个tr标签
    td_list = doc.xpath("//tbody/tr[last()]/td/text()")
    print(td_list)

    # tr[last()-1]表示匹配倒数第二个tr标签
    td_list = doc.xpath("//tbody/tr[last() - 1]/td/text()")
    print(td_list)

    # p[@class]: 表示匹配class属性的p标签
    p_list = doc.xpath("//p[@class]/text()")
    print(p_list)

    # p[@class = 'xn']: b表示匹配class属性值为xn的p标签
    p_list = doc.xpath("//p[@class = 'xn']/text()")
    print(p_list)

    # * : 表示匹配任意标签的文本
    th_list = doc.xpath("//thead/tr/*/text()")
    print(th_list)

    # @src : 匹配img标签的src属性
    # @* : 匹配img标签的所有属性
    # a_list = doc.xpath("//td/img/@src")
    a_list = doc.xpath("//td/img/@*")
    print(a_list)
```


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。没有为凑文件另造优化脚本。


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。

# # 小结

## 参考与补漏

- [模块20_网络机器人：网络爬虫基础、网页结构与Xpath解析_精读全书.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块20_网络机器人：网络爬虫基础、网页结构与Xpath解析_精读全书.md>)：XPath定位机制与节点路径语法（本课P125对应内容）
- [笔记12_网络机器人网络爬虫基础网页结构与Xpath解析_笔记.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记12_网络机器人网络爬虫基础网页结构与Xpath解析_笔记.md>)：XPath 路径语言与结构化提取（本课P125对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“XPath位置与返回类型”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。
