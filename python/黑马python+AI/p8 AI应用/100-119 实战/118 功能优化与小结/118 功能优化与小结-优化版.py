# 原文件：118 功能优化与小结.py
# 配套笔记：118 功能优化与小结-优化版.md
# 全量重整日期：2026-12-01（北京时间）；原始文件保持不变。
# 原相对资源依赖cwd，明确脚本位置；启动目录改变时仍找到脚本旁资源。
import streamlit as st
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
import os
from openai import OpenAI
from datetime import datetime
# 原session目录依赖cwd，优化示例使用脚本旁独立目录；不写入原练习的真实session目录；旧JSON字段可手动复制后兼容读取。
import json
from uuid import uuid4
SESSION_DIR = BASE_DIR / "session-优化版"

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
# 原直接覆盖改为临时文件再replace；新增Path及try/finally；同一会话输出schema保持；不是断电保证或多人并发写入方案。
def save_session():
    if not st.session_state.current_session:
        return
    session_data = {
        "nick_name": st.session_state.nick_name,
        "character": st.session_state.character,
        "current_session": st.session_state.current_session,
        "messages": st.session_state.messages,
    }
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    target = SESSION_DIR / f"{st.session_state.current_session}.json"
    # 原w直接截断，先写临时文件再同目录替换；异常时保留原JSON。
    temporary = target.with_suffix(".json.tmp")
    try:
        with temporary.open("w", encoding="utf-8") as file:
            json.dump(session_data, file, ensure_ascii=False, indent=2)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)

# 加载所有的会话列表
# 原目录扫描统一到独立SESSION_DIR，过滤真实JSON文件；目录不存在返回空列表；P118保留降序，其他阶段不提前加排序。
def load_sessions():
    if not SESSION_DIR.is_dir():
        return []
    sessions = [path.stem for path in SESSION_DIR.glob("*.json") if path.is_file()]
    sessions.sort(reverse=True)
    return sessions
# 加载指定会话
# 原读取后直接逐项赋值改为先完整验证再提交；损坏会话不污染当前状态，失败不再无条件rerun。
def load_session(session_id):
    try:
        path = SESSION_DIR / f"{session_id}.json"
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            raise ValueError("会话内容必须为对象")
        messages = data["messages"]
        nick_name, character = data["nick_name"], data["character"]
        if not isinstance(nick_name, str) or not isinstance(character, str):
            raise ValueError("昵称与性格必须是字符串")
        if not isinstance(messages, list) or any(
            not isinstance(message, dict)
            or message.get("role") not in ("user", "assistant")
            or not isinstance(message.get("content"), str)
            for message in messages
        ):
            raise ValueError("消息列表结构错误")
        # 原逐项赋值可能半途失败；上方全部验证成功后才提交。
        st.session_state.update(messages=messages, nick_name=nick_name,
                                character=character, current_session=session_id)
        return True
    except (OSError, ValueError, KeyError, TypeError) as error:
        st.error(f"加载会话失败：{error}")
        return False

# 原文件不存在时不清当前状态，改为幂等移除再同步内存；已缺失文件也可清理当前会话；操作失败提示具体错误且不刷新。
def delete_session(session_id):
    try:
        (SESSION_DIR / f"{session_id}.json").unlink(missing_ok=True)
        if session_id == st.session_state.current_session:
            st.session_state.messages = []
            st.session_state.current_session = generate_session_id()
        return True
    except OSError as error:
        st.error(f"删除会话失败：{error}")
        return False


    
# 生成会话标识
# 原秒级ID改为微秒时间加UUID，文件名不用冒号；降低同秒覆盖风险；新ID格式变化，历史显示顺序需保持统一格式。
def generate_session_id():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f") + "_" + uuid4().hex[:8]
    


# 大标题
st.title("AI智能伴侣")

# logo
# 原无条件加载logo改为存在才显示；缺图时保留页面，存在时正常显示。
logo_path = BASE_DIR / "logo.png"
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

# 昵称
if 'nike_name' not in st.session_state:
    st.session_state.nick_name = "小言言"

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
# 原页面初始化即依赖密钥，改为延迟创建；无输入时可展示基础UI；提交后仍使用原供应方配置。
# 客户端在用户提交输入后创建，见下方if prompt分支。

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
            if st.button(session, width="stretch",icon = "📄", key = f"load_{session}", type = "primary" if session == st.session_state.current_session else "secondary"):
                # 原无条件切换改为保存当前后加载，成功才刷新；当前设置得以保存；加载失败保留当前界面。
                save_session()
                if load_session(session):
                    st.rerun()                

        with col2:
            if st.button("", width= 'stretch', icon = "❌", key = f"delete_{session}"):
                # 仅删除成功才重跑；失败留在原页面便于处理。
                if delete_session(session):
                    st.rerun() 

    # 分割线
    st.divider()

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

    # 保存会话
    save_session()
