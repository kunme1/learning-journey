import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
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

# 保存会话信息函数
def save_session():
    if st.session_state.current_session:# session_stage里面有很多其他信息
        # 构建新的会话对象
        session_data = {
            "nick_name": st.session_state.nike_name,
            "character": st.session_state.character,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }

        # 健壮性判断
        # 如果 session 目录不存在 ,则创建
        if not os.path.exists("session"):
            os.mkdir("session")

        # 保存会话数据
        with open(f"session/{st.session_state.current_session}.json", "w", encoding="utf-8") as f: # 创建文件对象
            json.dump(session_data, f, ensure_ascii=False, indent=2)

# 加载所有的会话列表
def load_sessions():
    session_list = []
    # 加载sessions目录下的文件
    if os.path.exists("session"):
        file_list = os.listdir("session")
        for file_name in file_list:
            if file_name.endswith(".json"):
                session_list.append(file_name[:-5])
# '''session_list.reverse()# 不能使用reverse,返回值是None 
#     return session_list
# '''
    session_list.sort(reverse=True)
    
    return session_list
# 加载指定会话
def load_session(session_id):
    # 判断文件是否存在
    try:
        if os.path.exists(f"session/{session_id}.json"):
            # 读取文件内容
            with open(f"session/{session_id}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
            # 赋值给session_state
                st.session_state.messages = session_data["messages"]
                st.session_state.nike_name = session_data["nick_name"]
                st.session_state.character = session_data["character"]
                st.session_state.current_session = session_id
    except Exception:
        st. error("加载会话失败")

def delete_session(session_id):
    try:
        if os.path.exists(f"session/{session_id}.json"):
            os.remove(f"session/{session_id}.json")# 删除文件
            # 如果删除的是文件是当前会话文件, 则需要更新消息列表
            if session_id == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_id()
    except Exception:
        st. error("删除会话失败")


    
# 生成会话标识
def generate_session_id():
    return datetime.now().strftime("%Y-%m-%d %H-%M-%S")# 模块.功能.方法 or 功能.方法; strftime: 进行格式化
    


# 大标题
st.title("AI智能伴侣")

# logo
st.logo("./logo.png")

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

# 昵称
if 'nike_name' not in st.session_state:
    st.session_state.nike_name = "小言言"

# 性格
if 'character' not in st.session_state:
    st.session_state.character = "活泼开朗的东北姑娘"

# 会话标识
if 'current_session' not in st.session_state:
    st.session_state.current_session = generate_session_id()

# 展示聊天信息
st.text(f"会话名称: {st.session_state.current_session}")
for message in st.session_state.messages:
    # 简化
    st.chat_message(message["role"]).write(message["content"])
    # if message["role"] == "user":
    #     st.chat_message("user").write(message["content"])
    # else:
    #     st.chat_message("assistant").write(message["content"])
    
# 创建与AI大模型交互的客户端对象(DEEPSEEK_API_KEY 环境变量的名字, 值就是deepseek的apikey)
client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),base_url="https://api.deepseek.com")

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

        # 1.保存当前会话信息
        save_session()

        # 2.创建新的会话并保存
        if st.session_state.messages: # 如果有聊天记录, True; 否则为False
            st.session_state.messages = []
            # 会话标识
            st.session_state.current_session = generate_session_id()
            save_session()
            st.rerun()# 刷新页面


    # 会话列表
    st.text("会话列表")
    session_list = load_sessions()
    for session in session_list:
        # st.button("session", width="stretch", icon = "📄")
        # st.button("删除会话", width="stretch", icon = "🗑️")
        col1, col2 = st.columns([4,1])
        with col1:
             # 加载会话信息
            # 三元运算符: 值1 if 条件 else 值2
            if st.button(session, width="stretch",icon = "📄", key = f"losd_{session}", type = "primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()                

        with col2:
            if st.button("", width= 'stretch', icon = "❌", key = f"delete_{session}"):
                delete_session(session)
                st.rerun() 

    # 分割线
    st.divider()

    # 伴侣信息
    st.subheader("伴侣信息")
    # 昵称输入框
    nick_name = st.text_input("昵称", placeholder= "请输入伴侣昵称", value = st.session_state.nike_name)
    if nick_name: # 昵称不为空
        st.session_state.nike_name = nick_name
    # 性格输入框
    character = st.text_area("性格", placeholder="请输入伴侣性格", value = st.session_state.character)
    if character: # 性格不为空
        st.session_state.character = character

# 消息输入框
prompt = st.chat_input("请输入您要问的问题")

if prompt:# 字符串会自动转换为布尔值,如果字符串不为空，则返回True; 否则返回False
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
        {"role": "system", "content": system_prompt % (st.session_state.nike_name, st.session_state.character)},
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
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            response_message.chat_message("assistant").write(full_response)

    # 保存大模型返回的结果
    st.session_state.messages.append({"role": "assistant", "content": full_response})

    # 保存会话
    save_session()
