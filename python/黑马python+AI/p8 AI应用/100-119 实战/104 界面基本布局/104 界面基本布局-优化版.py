# 原文件：104 界面基本布局.py
# 配套笔记：104 界面基本布局-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 原相对资源依赖cwd，明确脚本位置；启动目录改变时仍找到脚本旁资源。
import streamlit as st
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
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
# 原无条件加载logo改为存在才显示；缺图时保留页面，存在时正常显示。
logo_path = BASE_DIR / "logo.png"
if logo_path.is_file():
    st.logo(str(logo_path))

# 系统提示词
system_prompt = "你是一名非常可爱的AI助理，你的名字叫小言言，请你使用温柔可爱的语气回答用户的问题。"


# 创建与AI大模型交互的客户端对象(DEEPSEEK_API_KEY 环境变量的名字, 值就是deepseek的apikey)
# 原页面初始化即依赖密钥，改为延迟创建；无输入时可展示基础UI；提交后仍使用原供应方配置。
# 客户端在用户提交输入后创建，见下方if prompt分支。

# 消息输入框
prompt = st.chat_input("请输入您要问的问题")
# 提交后检查密钥，再创建客户端；缺少密钥时明确提示并停止该轮，不发送请求。
if prompt:# 字符串会自动转换为布尔值,如果字符串不为空，则返回True; 否则返回False
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        st.error("请先配置DEEPSEEK_API_KEY环境变量")
        st.stop()
    client = OpenAI(api_key=api_key,base_url="https://api.deepseek.com")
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
