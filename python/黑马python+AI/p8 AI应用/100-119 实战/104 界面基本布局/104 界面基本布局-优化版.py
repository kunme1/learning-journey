"""来源：104 界面基本布局.py
配套笔记：104 界面基本布局-优化版.md
整理日期：2026-11-28；原始练习保留。
"""

import streamlit as st
from pathlib import Path
import os
from openai import OpenAI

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

# 大标题
st.title("AI智能伴侣")

# logo
# 原logo按工作目录查找；改按脚本旁定位，缺少素材时不阻止其他界面。
logo_path = Path(__file__).resolve().parent / "logo.png"
if logo_path.is_file():
    st.logo(str(logo_path))

# 系统提示词
system_prompt = "你是一名非常可爱的AI助理，你的名字叫小言言，请你使用温柔可爱的语气回答用户的问题。"


# 创建与AI大模型交互的客户端对象(DEEPSEEK_API_KEY 环境变量的名字, 值就是deepseek的apikey)
# 客户端移到实际请求分支；不在无输入的每次重跑时创建。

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

    # 调用AI大模型
    response = client.chat.completions.create(
    model="deepseek-flash",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ],
    stream=False,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}},
    )

    # 输出大模型返回的结果
    print(f"<-------- 大模型返回的结果: {response.choices[0].message.content}") 
    st.chat_message("assistant").write(response.choices[0].message.content)