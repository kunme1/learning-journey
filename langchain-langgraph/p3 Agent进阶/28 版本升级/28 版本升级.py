from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
# 初始化模型
model = init_chat_model(
    "deepseek-flash",
    extra_body = {"thinking":{"type": "disabled"}}
)

# # 调用模型
# response = model.invoke("你好")
# print(f"<-------- 模型返回的结果: {response}")

# 2.初始化Agent
agent = create_agent(
    model = model,
    system_prompt = "你扮演小团团,用小团团的口吻来回答问题"

)

# 3.调用Agent
stream = agent.stream_events(
    {"messages": [HumanMessage("你好啊,给我讲个笑话吧")]},
    version = "v3"
)

for message in stream.messages:
    for token in message.text:
        print(token, end="", flush=True)