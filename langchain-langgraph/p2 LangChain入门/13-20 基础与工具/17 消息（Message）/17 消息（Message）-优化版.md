# 17 消息（Message） · 完善笔记

整理日期 2026-12-06 批次（北京时间）。学习记录 2026-12-06 的答疑。

来源 [17 消息（Message）.md](17%20%E6%B6%88%E6%81%AF%EF%BC%88Message%EF%BC%89.md)。[17 消息（Message）.py](17%20%E6%B6%88%E6%81%AF%EF%BC%88Message%EF%BC%89.py) 是空课节脚本。下文以原笔记和配图顺序叙述，并补入实际练习与答疑。

## 消息（Messages）
![image.png](image.png)

**图文对照（image.png）**

| 类型 | 角色 | 用途 |
| --- | --- | --- |
| `SystemMessage` | `system` | 为对话设定角色、背景或行为 |
| `HumanMessage` | `user` | 用户输入 |
| `AIMessage` | `assistant` | 助手消息，可含工具调用 |
| `ToolMessage` | `tool` | 工具执行结果 |

图左先传角色说明、用户问题和历史回复，再传本次追问。

在调用模型时，发送给LLM的消息、LLM返回的消息都包含以下几部分内容：

- role：消息所属角色，可以是system、user、assistant

- content：消息的内容

- metadata（可选）：消息的元数据，例如：消息的ID、消耗的token等



之前我们都是自己用dict模拟消息：

```Python
response = agent.invoke({
    "messages": [{"role": "user", "content": "月亮的首都是哪里？"}]
})
```

这太麻烦了。在LangChain中发送给LLM的消息、LLM返回的消息都统一被封装为BaseMessage，它是中基本的上下文单元。



### 消息类型

在LangChain中，我们并不需要自己创建BaseMessage对象，LangChain已经把常见消息根据角色（Role）创建了对应的BaseMessage的子类：

- SystemMessage：role是system，代表系统消息，用于设定模型角色和交互背景

- HumanMessage：role是user，代表用户输入的消息

- AIMessage：role是assistant，代表LLM生成的响应，包含：文本、工具调用、元数据

- ToolMessage：role是tool，代表工具调用时产生的结果



所以，我们可以这样传递消息列表：

```Python
from langchain.messages import HumanMessage, AIMessage
from langchain.agents import create_agent

# 创建Agent
agent = create_agent(model="deepseek-chat")

# 调用Agent，发送消息
response = agent.invoke({
    "messages": [
        HumanMessage(content="你好，我是虎哥"),
        AIMessage(content="你好，虎哥，很高兴认识你。"),
        HumanMessage(content="我的名字是什么？")
    ]
})

print(response)
```

注意看，Agent的返回结果中包含完整的消息列表（Messages）：

```Plain Text
{'messages': [HumanMessage(content='你好，我是虎哥', additional_kwargs={}, response_metadata={}, id='f5703ee9-f567-48d6-8e07-e6ddaf24547e'), AIMessage(content='你好，虎哥，很高兴认识你。', additional_kwargs={}, response_metadata={}, id='5c654447-828c-43b7-9505-a341e0d21b8a', tool_calls=[], invalid_tool_calls=[]), HumanMessage(content='我的名字是什么？', additional_kwargs={}, response_metadata={}, id='a3390334-85b8-4f5f-8528-782a18671ac9'), AIMessage(content='你刚才提到你的名字是“虎哥”。如果这是你希望我称呼你的方式，我会记住的。如果有其他偏好，随时告诉我哦！ 😊', additional_kwargs={'refusal': None}, response_metadata={'token_usage': {'completion_tokens': 33, 'prompt_tokens': 26, 'total_tokens': 59, 'completion_tokens_details': None, 'prompt_tokens_details': {'audio_tokens': None, 'cached_tokens': 0}, 'prompt_cache_hit_tokens': 0, 'prompt_cache_miss_tokens': 26}, 'model_provider': 'deepseek', 'model_name': 'deepseek-chat', 'system_fingerprint': 'fp_eaab8d114b_prod0820_fp8_kvcache', 'id': '9ea39267-c54a-4523-82e0-1377435ffde4', 'finish_reason': 'stop', 'logprobs': None}, id='lc_run--019cad79-8b7a-7861-855b-5a87ba11d38c-0', tool_calls=[], invalid_tool_calls=[], usage_metadata={'input_tokens': 26, 'output_tokens': 33, 'total_tokens': 59, 'input_token_details': {'cache_read': 0}, 'output_token_details': {}})]}
```

我们可以通过遍历Messages数组，更友好的打印结果：

```Python
for message in response['messages']:
    message.pretty_print()
```

结果：

```Plain Text
================================ Human Message =================================

你好，我是虎哥
================================== Ai Message ==================================

你好，虎哥，很高兴认识你。
================================ Human Message =================================

我的名字是什么？
================================== Ai Message ==================================

你刚才提到你的名字是“虎哥”。如果这是你希望我称呼你的方式，我会记住的。如果有其他偏好，随时告诉我哦！ 😊
```



**提示**：

通过刚才的实现可以发现，拼接message列表可以让AI记住会话历史，产生记忆。不过手动拼接Message太麻烦了，后面我们学习如何实现自动的会话记忆功能。



### 多模态消息



之前我们都是向模型发送文本消息，但是 LangChain 也支持向模型发送多模态消息，比如图片、音频、视频、文本等。但前提是必须是多模态模型才支持。



一些支持多模态的模型有：

- qwen3\.5\-plus

- gpt\-5\-nano

- \.\.\.

我们以qwen3\.5\-plus为例，演示向模型发送图片消息



#### 在线图片

首先，我们演示如何发送一个在线图片给模型，也就是指定模型的url地址。

图片如下：

![9eeaa87013b4e800-dog_and_girl.jpeg](assets/9eeaa87013b4e800-dog_and_girl.jpeg)

**图文对照（9eeaa87013b4e800-dog_and_girl.jpeg）**

一名女子和一只狗坐在海边沙滩上，狗抬起前爪，女子伸手与它相触。画面有海浪、夕阳。该图用作在线多模态输入。




消息格式如下：

```JSON
{
    "role": "user",
    "content": [
        {"type": "image", "url": "https://xxx.com/a.jpeg"},
        {"type": "text", "text": "这些图描绘了什么内容？"}
    ]
}
```





示例代码：

```Python
from langchain.chat_models import init_chat_model
import os

# 1.初始化模型
model = init_chat_model(
    model="qwen3.5-plus",  *# 这里选择qwen3.5-plus，这是一个多模态模型，支持图片、文本、音频、视频*
*    *model_provider="openai",
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    api_key=os.getenv("DASHSCOPE_API_KEY")
)

# 2.创建智能体
agent = create_agent(model=model)

# 3.*组织多模态消息*
multimodal_message = HumanMessage(
    content=[
        {"type": "image",
         "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241022/emyrja/dog_and_girl.jpeg"},
        {"type": "text", "text": "这些图描绘了什么内容？"}
    ])

# 4.调用Agent，发送多模态消息
for token, metadata in agent.stream({
    "messages": [multimodal_message]
}, stream_mode="messages"):
    if token.content:
        print(token.content, end="", flush=True)
```

结果：

```Plain Text
这张图片描绘了一个非常温馨、和谐的场景，主要包含以下内容：

1.  **人物与动物**：
    *   一位年轻女性坐在沙滩上，她留着长发，身穿黑白格纹衬衫和深色长裤（裤脚卷起），看起来非常休闲。
    *   在她对面坐着一只体型较大的浅色犬（看起来像金毛寻回犬或拉布拉多），狗狗身上戴着带有彩色花纹的胸背带。

2.  **互动动作**：
    *   这是画面的核心：狗狗乖巧地抬起一只前爪，放在女子的手掌中，就像是在玩“握手”的游戏。
    *   女子面带灿烂的笑容，温柔地注视着狗狗，一只手握着狗爪，另一只手似乎拿着小零食或者正准备抚摸它。这展现了人与宠物之间亲密无间的信任与爱。

3.  **环境与背景**：
    *   场景设定在海滩上，地面是细腻的沙子，上面布满了脚印和纹理。
    *   背景是大海，可以看到海浪正在向岸边涌来。

4.  **光影与氛围**：
    *   光线非常温暖柔和，从画面右侧照射过来（看起来像是日落时分的“黄金时刻”），给女子的头发和沙滩镀上了一层金色的光晕。
    *   整体氛围宁静、美好且充满幸福感。

此外，还可以看到一条红色的牵引绳散落在狗狗身后的沙地上，说明它们正在享受一段放松的散步时光。
```



#### 对应 Notebook 中的操作

[2.3_messages.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC2%E7%AB%A0-LangChain%E5%85%A5%E9%97%A8/2.3_messages.ipynb) 第 1 格显式载入共享 `.env`，设置了 `override=True`，存有 `True`；第 3–4 格用 DeepSeek、系统提示、两条历史消息与用户追问展示天气工具链。第 6–8 格改用千问 `qwen3.5-omni-plus` 的兼容适配器并准备文本和在线图片，第 9 格保存对沙滩上女子与狗的描述。第 13–16 格保存上传控件、文件描述、Base64 转换与第二段图片说明。保存输出表明文件有成功结果，但没有运行时间或相应请求日志说明每次成功与前面失败间的精确时间，也没有本批重新请求。

**纠正**　第 6 格注释中的 `qwen3.5-plus` 与实际失败排查使用的模型字符串 `qwen3.5-omni-plus` 有差异。排查以当前代码及实际请求为准，确认模型和协议支持所传图片块。第 14 格保存类型为 `image/png`，第 16 格却将 `mime_type` 固定成 `image/jpeg`。Base64 仍然编码原来的 PNG 字节。重做本地上传时应传实际确认的格式，并在取第一个文件前检查有没有上传。

#### 本地图片

所谓本地图片，就是用户上传的图片数据或者本地存在的图片，而不是图片的url地址。我们需要将图片数据转换成base64字符串，然后发送给模型。



本地图片的消息格式：

```JSON
{
    "role": "user",
    "content": [
        {"type": "text", "text": "Describe the content of this image."},
        {
            "type": "image",
            "base64": "AAAAIGZ0eXBtcDQyAAAAAGlzb21tcDQyAAACAGlzb2...",
            "mime_type": "image/jpeg",
        },
    ]
}
```



示例：

```Python
import base64

# 例如，有一个用户上传的文件，是字节格式img_bytes，*我们先将其进行base64编码*
img_b64 = base64.b64encode(img_bytes).decode("utf-8")

# 组织多模态消息
multimodal_question = HumanMessage(content=[
    {
        "type": "image",
        "base64": img_b64,
        "mime_type": "image/jpeg",
    },
    {"type": "text", "text": "给我讲讲图片中的城市"}
])

# 调用Agent，发送消息
response = agent.invoke(
    {"messages": [multimodal_question]}
)

print(response['messages'][-1].content)
```



### 诊断路径与本地图片改写

12 月 6 日的记录分三步。客户端缺少 `api_key` 时，在发出第一条请求前就可能失败。指向 OpenAI 控制台的 401 是接入主机可能错误的线索，需要看异常对象的请求地址。第二次 404 已从当时的内核异常确认请求打到了 `/api/v1/chat/completions`，同时磁盘已经切到兼容路径，属于运行中旧值和客户端仍在生效。修正顺序是显式加载正确文件并覆盖变量，再创建兼容模型及 Agent。重启时的日志记录先显示 `Restarted`，随后关闭的 socket 写入失败，首先用 `1 + 1` 检查内核执行通道。

**前瞻优化**　下面替换 Notebook 第 15–16 格中准备图片消息的部分。空上传时给明确提示，图片类型取上传信息，调用仍由后续原有 `agent.stream` 执行。实际接收陌生文件时还应按文件内容判断 MIME。语法与本地样例已验证，未发起在线请求。

```python
import base64

from langchain_core.messages import HumanMessage

if not uploader.value:
    raise ValueError("请先上传图片")

uploaded_file = uploader.value[0]
mime_type = uploaded_file["type"]
if mime_type not in {"image/png", "image/jpeg"}:
    raise ValueError("本练习仅支持 PNG 或 JPEG")

encoded_image = base64.b64encode(uploaded_file["content"]).decode("ascii")
multimodal_question = HumanMessage(content=[
    {"type": "image", "base64": encoded_image, "mime_type": mime_type},
    {"type": "text", "text": "给我讲讲图片中的内容"},
])
```

**补充（参考课程资料）**　`HumanMessage` 在这里的正文是内容块列表。角色表示消息的来源，内容块决定传递文本还是图片，二者都属于消息结构。工具结果用 `ToolMessage` 与对应的调用 ID 关联。 [LangChain 消息文档](https://docs.langchain.com/oss/python/langchain/messages)

## 参考与补漏

- 消息驱动的输入输出协议。[模块03_结构化输出模式与智能体核心构建_精读全书.md](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9703_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- 消息列表与系统提示词。[笔记03_结构化输出模式与智能体核心构建_笔记.md](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B003_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%AC%94%E8%AE%B0.md)
- 消息历史的用法。[2. LangChain_LangGraph_完整指南.md](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/02-%E5%AD%A6%E4%B9%A0%E8%80%85%E7%AC%94%E8%AE%B0-study-notes/langchain-langgraph/2.%20LangChain_LangGraph_%E5%AE%8C%E6%95%B4%E6%8C%87%E5%8D%97.md)

Video2Book 是另一门课程的补充资料，按主题对照。已保存的输出和共享答疑是本批的历史证据。
