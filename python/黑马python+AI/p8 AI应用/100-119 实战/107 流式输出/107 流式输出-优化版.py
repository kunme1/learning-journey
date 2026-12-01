# 原文件：107 流式输出.py
# 配套笔记：107 流式输出-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 原相对资源依赖cwd，明确脚本位置；启动目录改变时仍找到脚本旁资源。
import streamlit as st
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
import os
from openai import OpenAI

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

# 大标题
st.title("AI智能伴侣")

# logo
# 原无条件加载logo改为存在才显示；缺图时保留页面，存在时正常显示。
logo_path = BASE_DIR / "logo.png"
if logo_path.is_file():
    st.logo(str(logo_path))

# 系统提示词
system_prompt = "你是一名非常可爱的AI助理，你的名字叫小言言，请你使用温柔可爱的语气回答用户的问题。"

# 初始化聊天信息
if 'messages' not in st.session_state:# 检查键值是否存在
    st.session_state.messages = []# 和st.session_state["messages"]等价

# 展示聊天信息
for message in st.session_state.messages:
    # 简化
    st.chat_message(message["role"]).write(message["content"])
    # if message["role"] == "user":
    #     st.chat_message("user").write(message["content"])
    # else:
    #     st.chat_message("assistant").write(message["content"])
    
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
        {"role": "system", "content": system_prompt},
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
    response_message = st.empty()# 创建一个空的组件对象, 用于展示大模型model返回的结果
    
    full_response = ""
    for chunk in response:
        # 原直接索引choices[0]增加空列表保护；跳过无choices的元信息块；已有文本块输出保持。
        if chunk.choices and chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)

    # 保存大模型返回的结果
    st.session_state.messages.append({"role": "assistant", "content": full_response})
