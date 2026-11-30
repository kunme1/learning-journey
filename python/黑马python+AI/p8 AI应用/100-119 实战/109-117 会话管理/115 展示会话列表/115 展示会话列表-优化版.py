"""来源：115 展示会话列表.py
配套笔记：115 展示会话列表-优化版.md
整理日期：2026-11-28；原始练习保留。
"""

# 原流式循环手动拼接全文并多次重绘；用生成器逐块提供文本。
# 新知识 yield：调用函数得到迭代器，消费到 yield 时返回当前片段并暂停。
# choices 可能为空，content 可能为 None；只让正文字符串进入 write_stream。
def text_chunks(response):
    for chunk in response:
        if chunk.choices:
            content = chunk.choices[0].delta.content
            if content:
                yield content

import streamlit as st
from pathlib import Path
import os
from openai import OpenAI
from datetime import datetime
from uuid import uuid4
import json

print("-------> 重新执行此文件, 渲染展示页面")

# 设置页面的配置项
st.set_page_config(
    page_title="AI智能伴侣",
    page_icon="🤖",
    # 布局
    layout="wide",
    # 控制的是侧边栏的状态
    initial_sidebar_state="expanded",
    menu_items={}
)

# 原session目录基于终端工作目录；改为每个课节脚本旁，旧目录不自动迁移。
SESSION_DIR = Path(__file__).resolve().parent / "session"

# 原113含冒号，114/115只有秒；文件名使用安全字符、微秒和随机后缀。
# uuid4 是标准库随机标识；降低重名风险，不把时间戳说成绝对全局唯一。
def generate_session_id():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f") + "_" + uuid4().hex[:8]


def valid_session_id(value):
    # 旧版曾保存函数对象，也可能保留带冒号的字符串；仅给这类旧状态换ID。
    return (isinstance(value, str) and bool(value)
            and value not in {".", ".."}
            and not value.endswith((".", " "))
            and not any(ch in value for ch in '<>:"/\\|?*')
            and not any(ord(ch) < 32 for ch in value))

# 保存会话信息函数
def save_session():
    if st.session_state.current_session:# session_stage里面有很多其他信息
        # 构建新的会话对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "character": st.session_state.character,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }

        # 原先exists再mkdir；exist_ok允许目录已存在，parents补齐父目录。
        SESSION_DIR.mkdir(parents=True, exist_ok=True)

        # 保存会话数据
        with open(SESSION_DIR / f"{st.session_state.current_session}.json", "w", encoding="utf-8") as f: # 创建文件对象
            json.dump(session_data, f, ensure_ascii=False, indent=2)

    


# 原115与114相同，没有历史列表；此处补齐扫描，缺目录返回[]。
# Path.stem去后缀，glob筛选json；目录扫描有外部依赖，不能称为纯函数。
def load_sessions():
    if not SESSION_DIR.is_dir():
        return []
    return sorted((p.stem for p in SESSION_DIR.glob("*.json") if p.is_file()), reverse=True)


# 大标题
st.title("AI智能伴侣")

# logo
# 原logo按工作目录查找；改按脚本旁定位，缺少素材时不阻止其他界面。
logo_path = Path(__file__).resolve().parent / "logo.png"
if logo_path.is_file():
    st.logo(str(logo_path))

# 系统提示词
system_prompt = """
    你叫%s，现在是用户的真实伴侣，请完全代入伴侣角色。：
    规则：
    1. 每次只回复1条消息
    2. 禁止任何场景或状态描述性文字
    3. 匹配用户的语言
    4. 回复简短，像微信聊天一样
    5. 有需要的话可以用💕🌸等emoji表情
    6. 用符合伴侣性格的方式对话
    7. 回复的内容，要充分体现伴侣的性格特征
    伴侣性格：
    - %s
    你必须严格遵守上述规则来回复用户。
"""

# 初始化聊天信息
if 'messages' not in st.session_state:# 检查键值是否存在
    st.session_state.messages = []# 和st.session_state["messages"]等价

# 原键nike_name表达昵称拼错；迁移旧状态，再统一用nick_name。
if 'nick_name' not in st.session_state and 'nike_name' in st.session_state:
    st.session_state.nick_name = st.session_state['nike_name']

# 昵称
if 'nick_name' not in st.session_state:
    st.session_state.nick_name = "小甜甜"

# 性格
if 'character' not in st.session_state:
    st.session_state.character = "活泼开朗的东北姑娘"

# 原初始化只看键是否存在，旧函数对象/带冒号ID会跨rerun保留。
# get取值，valid_session_id检查类型与文件名字符；调用必须带()。
if not valid_session_id(st.session_state.get('current_session')):
    st.session_state.current_session = generate_session_id()

# 展示聊天信息
for message in st.session_state.messages:
    # 简化
    st.chat_message(message["role"]).write(message["content"])
    # if message["role"] == "user":
    #     st.chat_message("user").write(message["content"])
    # else:
    #     st.chat_message("assistant").write(message["content"])
    
# 创建与AI大模型交互的客户端对象(DEEPSEEK_API_KEY 环境变量的名字, 值就是deepseek的apikey)
# 客户端移到实际请求分支；不在无输入的每次重跑时创建。

# 左侧的侧边栏
# st.sidebar.subheader("伴侣信息")
# nick_name = st.sidebar.text_input("昵称")

# 官方建议使用with结构:streamlit 中的上下文管理器
with st.sidebar:
    # 会话信息
    st.subheader("AI控制面板")

    # 新建会话
    if st.button("新建会话", width="stretch", icon = "🆕"):
        # 从上到下渲染一遍再执行if内的逻辑

        # 原第一次save在非空判断之前；先判断，空会话不再重复写盘。
        if st.session_state.messages:
            save_session()
            st.session_state.messages = []
            st.session_state.current_session = generate_session_id()
            save_session()
            st.rerun()

    st.subheader("历史会话")
    # 本课只展示名称；点击加载和删除留给P116/P117对应实现。
    for session_name in load_sessions():
        st.write(session_name)

    # 伴侣信息
    st.subheader("伴侣信息")
    # 昵称输入框
    nick_name = st.text_input("昵称", placeholder= "请输入伴侣昵称", value = st.session_state.nick_name)
    if nick_name: # 昵称不为空
        st.session_state.nick_name = nick_name
    # 性格输入框
    character = st.text_area("性格", placeholder="请输入伴侣性格", value = st.session_state.character)
    if character: # 性格不为空
        st.session_state.character = character

# 消息输入框
prompt = st.chat_input("请输入您要问的问题")

if prompt:# 字符串会自动转换为布尔值,如果字符串不为空，则返回True; 否则返回False
    # 原客户端在顶层创建，环境缺少Key时页面也打不开。只在请求前校验。
    if not os.environ.get("DEEPSEEK_API_KEY"):
        st.error("请先配置 DEEPSEEK_API_KEY")
        st.stop()
    client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),base_url="https://api.deepseek.com")
    st.chat_message("user").write(prompt)
    print("-------> 调用AI大模型, 提示词: ", prompt)
    # 添加用户输入的提示词
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 调用AI大模型
    # print(
    #     {"role": "system", "content": system_prompt},
    #             *st.session_state.messages
    # )
    response = client.chat.completions.create(
    model="deepseek-flash",
    messages=[
        {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.character)},
        *st.session_state.messages
    ],
    stream=True,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}},
    )

    # 输出大模型返回的结果("非流式输出的解析方式")
    # print(f"<-------- 大模型返回的结果: {response.choices[0].message.content}") 
    # st.chat_message("assistant").write(response.choices[0].message.content)

    # 输出大模型返回的结果("流式输出的解析方式")
    # 原手动拼接/重绘改为生成器 + 内置流式组件；正文全为str时返回完整str。
    with st.chat_message("assistant"):
        full_response = st.write_stream(text_chunks(response))

    # 保存大模型返回的结果
    st.session_state.messages.append({"role": "assistant", "content": full_response})
