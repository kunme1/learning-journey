# 95 Apifox接口测试 · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[95 Apifox接口测试.md](<95 Apifox接口测试.md>)；[95 Apifox接口测试.py](<95 Apifox接口测试.py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

浏览器地址栏发起的都是get格式,请求大小有限制
调用ai大模型的提示词比较大只能用post格式
![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

Apifox为API设计、开发、测试协作工具。图中功能关系：API设计／接口文档为核心，连接API开发调试、API Mock、API文档分享、API自动化测试。

原笔记“浏览器地址栏发起get，提示词大只能post”需区分：普通地址栏导航通常GET，网页脚本／表单也能POST；此接口用POST首先因为服务契约要求，并非所有AI协议都只因体积大才POST。

![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

课件旧版DeepSeek文档与curl调用：URL `https://api.deepseek.com/chat/completions`；请求头Content-Type: application/json、Authorization: Bearer ${DEEPSEEK_API_KEY}；请求体model/messages/stream。旧示例结构：
```json
{
  "model": "deepseek-chat",
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant."
    },
    {
      "role": "user",
      "content": "Hello!"
    }
  ],
  "stream": false
}
```

图中旧模型名仅作为当时文档，当前源码名称按本次官方文档核对。

![原图 image-2.png](<image-2.png>)

**图片文字版（来源：image-2.png）：**

JSON：对象用{}、数组用[]、字符串和键用双引号、数字如12和3.14、布尔true/false。图内完整请求：
```json
{
  "model": "deepseek-chat",
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant."
    },
    {
      "role": "user",
      "content": "Hello!"
    }
  ],
  "stream": false
}
```

补齐null是JSON类型之一；“值可以任意类型”应限定为JSON支持的类型，不包括任意Python对象。

![原图 image-3.png](<image-3.png>)

**图片文字版（来源：image-3.png）：**

用户Apifox截图为POST同一官方端点，Body JSON如下：
```json
{
  "model": "deepseek-flash",
  "messages": [
    {
      "role": "system",
      "content": "你是一名非常可爱的AI助理，你的名字叫小甜甜，请你使用温柔可爱的语气回答用户的问题。"
    },
    {
      "role": "user",
      "content": "你是谁"
    }
  ],
  "thinking": {
    "type": "enabled"
  },
  "reasoning_effort": "high",
  "stream": false
}
```

可见HTTP200，返回chat.completion、choices[0].message.role=assistant、content为小甜甜自我介绍，另有reasoning_content、finish_reason=stop；usage为prompt_tokens=53、completion_tokens=77、total_tokens=130，reasoning_tokens=35、cached_tokens=0。请求头只显示Headers 2，具体键值不可见，不能据此确认实际密钥。响应ID／时间戳及冗长生成修辞不影响本课结构，文字版省略。

**今日纠错：**405截图当时用GET，官方Chat Completions要求POST；当前图已POST并显示200，两阶段不混同。JSON数组元素用半角逗号，全角逗号仅能在字符串内作普通文字。当前官方契约接受deepseek-flash、thinking.enabled和reasoning_effort=high，不按旧图把它们判错。[DeepSeek接口契约](https://api-docs.deepseek.com/api/create-chat-completion/)。

### 补充与纠正：调试HTTP接口

接口调试工具帮助显式设置方法、URL、请求头和请求体，再观察状态与响应体。先对齐接口文档，不根据“内容较长”自行把GET改POST。鉴权失败、网络失败与响应结构错误是不同层次。

图中URL和模型请求属于课程样例，没有本批真实发出请求或验证当前额度。请求体是JSON时需要有效JSON语法。

## 对应练习：代码、执行过程与改写


图中URL和模型请求属于课程样例，没有本批真实发出请求或验证当前额度。请求体是JSON时需要有效JSON语法。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [95 Apifox接口测试.py](<95 Apifox接口测试.py>)


当前没有活动语句；注释中的练习不执行。原稿代码照录，不假称已有运行结果。

原始文件为空，没有可执行代码。


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。没有为凑文件另造优化脚本。


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。

# # 小结
![原图 image-4.png](<image-4.png>)

**图片文字版（来源：image-4.png）：**

system消息设定人设／风格／行为规则，user消息包含实际问题。图中system设名小甜甜、亲切可爱回答；user问“你是谁”。角色是消息字段值，不是Python类。


## 参考与补漏

- [模块17_AI应用：大模型部署、网络协议与API调用_精读全书.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块17_AI应用：大模型部署、网络协议与API调用_精读全书.md>)：Python 代码调用大模型接口（本课P95对应内容）
- [笔记09_AI应用大模型部署网络协议与API调用_笔记.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记09_AI应用大模型部署网络协议与API调用_笔记.md>)：大模型接口协议与会话记忆架构（本课P95对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“调试HTTP接口”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。
