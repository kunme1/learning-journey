# 97 本地DeepSeek · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[97 本地DeepSeek.md](<97 本地DeepSeek.md>)；[97 本地DeepSeek.py](<97 本地DeepSeek.py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

本机命令行 `ollama run deepseek-r1:8b`，随后出现 `>>> Send a message (/? for help)`。说明CLI交互已启动，不据此推断每次HTTP请求会自动带历史。

![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

本地接口POST `http://localhost:11434/api/chat`；图中复制了官方请求的thinking和reasoning_effort字段：
```json
{
  "model": "deepseek-r1:8b",
  "messages": [
    {
      "role": "system",
      "content": "你是一名非常可爱的AI助理，你的名字叫小言言，请你使用温柔可爱的语气回答用户的问题。"
    },
    {
      "role": "user",
      "content": "我现在有12个苹果，3个人，怎么均分？"
    }
  ],
  "thinking": {
    "type": "enabled"
  },
  "reasoning_effort": "high",
  "stream": false
}
```

这里是图中原样参数，原生Ollama契约与官方DeepSeek不同，正确最小参数见下方纠正。

**纠正：**Ollama原生/api/chat用其自己的参数；图中的thinking对象／reasoning_effort来自另一服务，200不证明它们有作用。最小请求可去掉它们；如需控制思考，核对模型支持的原生think。原生非流式响应取message.content，官方SDK取choices[0].message.content，路径不同。[Ollama聊天API](https://docs.ollama.com/api/chat)。

![原图 image-2.png](<image-2.png>)

**图片文字版（来源：image-2.png）：**

同一请求成功截图200；原生响应核心：model=deepseek-r1:8b、message.role=assistant、message.content回答12÷3=4、message.thinking另列、done=true、done_reason=stop。图中指标total_duration=14999116900、load_duration=6341082200、prompt_eval_count=42、prompt_eval_cached_count=0、prompt_eval_duration=336227000、eval_count=277、eval_duration=8311183999，时长单位为纳秒。模型长篇修辞与中间推理不逐句复写；结构和结论保留，不把图中15s当成本批测速。

本地模型也没有上下文记忆
![原图 image-3.png](<image-3.png>)

**图片文字版（来源：image-3.png）：**

仅把user替换为“两个人呢？”而没有苹果历史；本地服务200，content转为对“两个人”关系的泛化回答而不是均分计算。done=true，输入token31、缓存27、输出254、total_duration=7475696900（纳秒）。这不能作为跨请求带会话记忆的证据；缓存命中与应用历史是不同概念。

![原图 image-4.png](<image-4.png>)

**图片文字版（来源：image-4.png）：**

messages加入第一次user苹果问题、assistant每人4个，再追加user“2个人呢？”；图示回答12÷2=6。响应message包含content与thinking，done=true，输入149、缓存27、输出330；total_duration=9493474800（纳秒）。文本结构转写省略冗长人设修辞：
```json
{
  "model": "deepseek-r1:8b",
  "messages": [
    {
      "role": "system",
      "content": "你是一名非常可爱的AI助理，你的名字叫小甜甜，请你使用温柔可爱的语气回答用户的问题。"
    },
    {
      "role": "user",
      "content": "我现在有12个苹果，3个人，怎么均分？"
    },
    {
      "role": "assistant",
      "content": "12个苹果分给3个人，每个人4个。"
    },
    {
      "role": "user",
      "content": "那两个人呢？"
    }
  ],
  "stream": false
}
```

截图未展示当前请求thinking参数是否真的生效，不能由200反推每个多余字段都被支持。

原笔记“本地模型也没有上下文记忆”在这些独立HTTP请求中成立：仍要发送历史。CLI能连续对话，是客户端替你维护上下文；服务不自动按同一机器识别上一问。原生接口默认stream=true，初学抓整包时显式false，不将其默认与官方接口混为一谈。

### 补充与纠正：本地服务的HTTP调用

本地模型服务同样通过地址、端口和协议接收请求；服务已安装、进程已启动、模型已加载是不同状态。请求失败先区分连接、超时、HTTP状态，再检查响应格式。

不为验证笔记而启动服务或联网。当前概念和请求示例按原材料收录，实际运行状态留作环境验证。

## 对应练习：代码、执行过程与改写


不为验证笔记而启动服务或联网。当前概念和请求示例按原材料收录，实际运行状态留作环境验证。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [97 本地DeepSeek.py](<97 本地DeepSeek.py>)


当前没有活动语句；注释中的练习不执行。原稿代码照录，不假称已有运行结果。

原始文件为空，没有可执行代码。


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。没有为凑文件另造优化脚本。


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。



## 参考与补漏

- [模块17_AI应用：大模型部署、网络协议与API调用_精读全书.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块17_AI应用：大模型部署、网络协议与API调用_精读全书.md>)：基于 DeepSeek 官方开放接口的接入准备（本课P97对应内容）
- [笔记09_AI应用大模型部署网络协议与API调用_笔记.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记09_AI应用大模型部署网络协议与API调用_笔记.md>)：大模型接口协议与会话记忆架构（本课P97对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“本地服务的HTTP调用”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。
