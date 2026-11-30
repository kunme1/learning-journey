# 102 streamlit页面设置 · 优化笔记

整理日期（北京时间）：2026-11-28。对应 P102。学习日期：历史资料补齐，原学习日期未确认。

来源：[原笔记](<102 streamlit页面设置.md>)、[102 streamlit页面设置.py](<102 streamlit页面设置.py>)。本批截止 2026-11-28T02:31:58+08:00；原材料按触发后首次读取快照核对。

## 本课主线

本课在 101 的基础上增加页面配置：标签页标题、图标、`wide` 布局、展开的侧边栏和菜单链接。`initial_sidebar_state` 设置初始状态，不是每次重跑都强制打开。帮助与报错 URL 是演示值，正式应用需替换为实际目的地址。

![地球媒体素材](earth.jpg)

**素材说明 · 来源 `earth.jpg`**：已打开核对，为地球图像，无知识文字或代码需要转录；与原脚本图片/logo调用对应。

![地球媒体素材](earth-transparent.png)

**素材说明 · 来源 `earth-transparent.png`**：已打开核对，为地球图像，无知识文字或代码需要转录；与原脚本图片/logo调用对应。

## 练习代码、执行过程与检查

### 102 streamlit页面设置.py

以下完整收录本次原文件，包括有学习意义的注释，不代表已实际运行网络或写入。

```python
import streamlit as st

# 设置页面的配置项
st.set_page_config(
    page_title="streamlit 入门",
    page_icon="🧊",
    # 布局
    layout="wide",
    # 控制的是侧边栏的状态
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.baidu.com',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "# 这是一个Streamlit 的入门页面 ~"
    }
)

# 大标题
st.title("Streamlit 入门演示")
st.header("Streamlit 一级标题" )
st.subheader("Streamlit 二级标题")

# 段落文字
st.write("布偶猫是一种颜值极高、性格温顺的猫咪，因其优雅的外表和软萌的性格，被人们亲切地称为“猫界小仙女”。它拥有一双如蓝宝石般清澈明亮的眼睛，仿佛藏着一片深邃而宁静的海洋。它的毛发柔软浓密，摸起来像丝绸一样顺滑，蓬松的大尾巴宛如一把精致的羽毛扇。圆润的脸庞、粉嫩的鼻尖和灵动的耳朵，让它显得格外惹人喜爱。")
st.write("布偶猫不仅外表迷人，性格也十分讨喜。它温柔乖巧，喜欢亲近人类，常常像个小跟班一样跟在主人身后。当主人坐在沙发上休息时，它便会轻轻跳到主人的身旁，蜷缩成一个柔软的毛团，发出满足的呼噜声。阳光洒在它洁白柔软的毛发上，仿佛为它披上了一层金色的薄纱。无论是慵懒地趴在窗边，还是俏皮地追逐玩具，它都散发着独特的魅力。布偶猫就像一个降落在人间的小天使，用温柔与陪伴，为平凡的生活增添无限的温暖与快乐。")
# 图片
st.image("./earth.jpg")

# 音频
st.audio("./t-rex-roar.mp3")

# 视频
st.video("./flower.mp4")

# logo
st.logo("earth-transparent.png")


# 表格
student_data = {
    "姓名": ["王林", "李慕婉", "贝罗", "莫厉海", "石萧"],
    "学号": ["20260001", "20260002", "20260003", "20260004", "20260005"],
    "语文": [98, 90, 59, 29, 80],
    "数学": [88, 78, 65, 70, 39],
    "英语": [99, 89, 87, 59, 62],
    "总分": [285, 257, 211, 158, 181]
}
st.table(student_data)

# 输入框
name = st.text_input("请输入姓名")
st.write("您输入的姓名为:", name)

# 密码输入框
password = st.text_input("请输入密码:", type="password")
st.write("您输入的密码为:", password)

# 单选按钮
gender = st.radio("请输入您的性别", ["男", "女", "未知"], index=2)
st.write(f"您的性别为:{gender}")
```

建议执行路径另存为 [Python 优化版](<102 streamlit页面设置-优化版.py>)。下面是完整建议代码，方便与原实现对照。

```python
"""来源：102 streamlit页面设置.py
配套笔记：102 streamlit页面设置-优化版.md
整理日期：2026-11-28；原始练习保留。
"""

import streamlit as st
from pathlib import Path

# 原./素材路径依赖工作目录；这里按脚本位置定位。
BASE_DIR = Path(__file__).resolve().parent

# 设置页面的配置项
st.set_page_config(
    page_title="streamlit 入门",
    page_icon="🧊",
    # 布局
    layout="wide",
    # 控制的是侧边栏的状态
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.baidu.com',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "# 这是一个Streamlit 的入门页面 ~"
    }
)

# 大标题
st.title("Streamlit 入门演示")
st.header("Streamlit 一级标题" )
st.subheader("Streamlit 二级标题")

# 段落文字
st.write("布偶猫是一种颜值极高、性格温顺的猫咪，因其优雅的外表和软萌的性格，被人们亲切地称为“猫界小仙女”。它拥有一双如蓝宝石般清澈明亮的眼睛，仿佛藏着一片深邃而宁静的海洋。它的毛发柔软浓密，摸起来像丝绸一样顺滑，蓬松的大尾巴宛如一把精致的羽毛扇。圆润的脸庞、粉嫩的鼻尖和灵动的耳朵，让它显得格外惹人喜爱。")
st.write("布偶猫不仅外表迷人，性格也十分讨喜。它温柔乖巧，喜欢亲近人类，常常像个小跟班一样跟在主人身后。当主人坐在沙发上休息时，它便会轻轻跳到主人的身旁，蜷缩成一个柔软的毛团，发出满足的呼噜声。阳光洒在它洁白柔软的毛发上，仿佛为它披上了一层金色的薄纱。无论是慵懒地趴在窗边，还是俏皮地追逐玩具，它都散发着独特的魅力。布偶猫就像一个降落在人间的小天使，用温柔与陪伴，为平凡的生活增添无限的温暖与快乐。")
# 图片
st.image(str(BASE_DIR / "earth.jpg"))

# 音频
st.audio(str(BASE_DIR / "t-rex-roar.mp3"))

# 视频
st.video(str(BASE_DIR / "flower.mp4"))

# logo
st.logo(str(BASE_DIR / "earth-transparent.png"))


# 表格
student_data = {
    "姓名": ["王林", "李慕婉", "贝罗", "莫厉海", "石萧"],
    "学号": ["20260001", "20260002", "20260003", "20260004", "20260005"],
    "语文": [98, 90, 59, 29, 80],
    "数学": [88, 78, 65, 70, 39],
    "英语": [99, 89, 87, 59, 62],
    "总分": [285, 257, 211, 158, 181]
}
st.table(student_data)

# 输入框
name = st.text_input("请输入姓名")
st.write("您输入的姓名为:", name)

# 密码输入框
password = st.text_input("请输入密码:", type="password")
# 原回显password会显示明文；这里有意只显示状态。
st.write("密码已输入" if password else "尚未输入密码")

# 单选按钮
gender = st.radio("请输入您的性别", ["男", "女", "未知"], index=2)
st.write(f"您的性别为:{gender}")
```

### 输入、过程与输出边界

### 错误修复与表达建议

**错误修复 · 原主脚本约第 27 行**

相对资源路径依赖工作目录；按脚本目录定位图片、音频、视频及 logo。新增 pathlib.Path；素材名和显示顺序保持。

原写法／原逻辑：

```python
st.image("./earth.jpg")
```

建议写法／替换逻辑：

```python
st.image(str(BASE_DIR / "earth.jpg"))
```

**逻辑改进 · 原主脚本约第 56 行**

password 类型只遮住控件，原回显仍显示明文。这里有意改变页面输出，不显示密码正文；用条件表达式选择状态文字。

原写法／原逻辑：

```python
st.write("您输入的密码为:", password)
```

建议写法／替换逻辑：

```python
st.write("密码已输入" if password else "尚未输入密码")
```

## 英文命名检查

命名检查：未发现需要修改的问题。现有 `st`、`prompt`、`message`、`student_data` 等按实际出现情况表达清楚；教学短名可保留。已检查拼写、数据含义、缩写、大小写/下划线、单位及内置名称遮蔽，未发现额外冲突。

## 效率与取舍

未发现值得专门做算法或性能优化的问题。改名、路径抽取与资源管理主要改善可读性和可靠性；未进行耗时比较，代码变短不等于运行更快。

**纠正（课程资料与版本核对）**：教材写“set_page_config 必须是首个 Streamlit 调用”，这是旧版本约束。本机 1.51.0 官方文档允许同一次运行多次调用并叠加指定参数。放在开头仍清晰，但不写成该版本必然报错的规则；layout=None 会继承之前设置，无先前设置才默认 centered。见 [1.51.0 配置文档](https://docs.streamlit.io/1.51.0/develop/api-reference/configuration/st.set_page_config)。

## 参考与补漏

本次实际对照：P102：页面全局配置。

- [模块18_AI应用：Streamlit界面开发与多轮交互_精读全书](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块18_AI应用：Streamlit界面开发与多轮交互_精读全书.md>)。
- [笔记10_AI应用Streamlit界面开发与多轮交互_笔记](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记10_AI应用Streamlit界面开发与多轮交互_笔记.md>)。

这些是只读参考资料，不计为个人已学范围；补充已就近标记，原有内容已覆盖的部分不机械增加后续章节。

## 复习练习

分别说明 page_title、layout、initial_sidebar_state 影响哪一部分。

## 本批实际验证

原/优化脚本语法编译通过；优化版在 Streamlit 1.51.0 AppTest 中完成初次加载与模拟输入。真实网络返回由测试客户端替换，未调用付费API，未验证凭证有效性、真实响应耗时和服务端参数接受情况。
