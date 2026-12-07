# 33 预定义Middleware

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Middleware; lines: 59-191 -->

> 来源：[第2节. Middleware](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Middleware/%E7%AC%AC2%E8%8A%82.%20Middleware.md)，导出文件第 59—191 行。

## 预定义中间件（Prebuilt Middleware）

LangChain提供了多种预置中间件，可以直接使用。完整内置Middleware列表可以参考官方文档：

[https://docs.langchain.com/oss/python/langchain/middleware/built-in](https://docs.langchain.com/oss/python/langchain/middleware/built-in)



我们会以其中的3个为例来介绍预定义中间件的用法：

- PIIMiddleware

- ModelFallbackMiddleware

- HumanInTheLoopMiddleware



### PIIMiddleware \- 个人信息脱敏

PIIMiddleware是一种预定义的wrap\_model\_call中间件，可以在调用模型前后自动检测并脱敏输入、输出消息中的个人身份信息（PII），如邮箱、电话号码、身份证号等。

其中，PII的脱敏处理策略有四种：

- `'block'` \- 抛出异常

- `'redact'` \- 用 \[REDACTED\_\{PII\_TYPE\}\] 来替代

- `'mask'` \- 关键信息采用\*\*掩码 \(例如\., `****-****-****-1234`\)

- `'hash'` \- 用哈希值来替换



示例：

```Python
from langchain.messages import HumanMessage
from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware

*# =================1.定义PIIMiddleware==========================*
*# 也可以添加多个PII中间件来检测不同类型的敏感信息*
pii_middleware_email = PIIMiddleware(
    "email",
    strategy="redact",  *# mask*
*    *apply_to_input=False,
    apply_to_output=True
)

pii_middleware_phone = PIIMiddleware(
    "phone_number",
    *# 使用自定义正则表达式*
*    *detector=r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3,4}[\s.-]?\d{4}",
    strategy="block",
    apply_to_input=True
)

*# ====================2.在Agent中注册PIIMiddleware================*
agent_with_builtin_middleware = create_agent(
    model="deepseek-chat",
    middleware=[pii_middleware_email, pii_middleware_phone]
)

*# ======================3.测试=================================*
response = agent_with_builtin_middleware.invoke({
    "messages": [
        HumanMessage(
            "我的邮箱是: huge@itcast.cn,我的电话是13698023405,你要记住这些信息，后续要用到。如果记住了请确认一遍。")
    ]
})
for m in response['messages']:
    m.pretty_print()
```

由于手机号的处理策略是block，所以运行时会抛出异常：

![image\.png](assets/68e417ac10ef4daf-image%202.png)





### ModelFallbackMiddleware

ModelFallbackMiddleware的作用是在模型调用失败时给出降级处理方案。可以在创建时设置多个模型，如果主模型调用失败，会自动调用备用模型。

示例：

```Python
from langchain.agents.middleware import ModelFallbackMiddleware

model_fallback_middleware = ModelFallbackMiddleware(
    "deepseek-v",  *# 默认模型*
*    *"deepseek-flash"  *# 备用模型*
)
agent_with_model_fallback = create_agent(
    model="deepseek-v",
    middleware=[model_fallback_middleware]
)

*# 3.测试*
response = agent_with_builtin_middleware.invoke({
    "messages": [HumanMessage("你好")]
})
for m in response['messages']:
    m.pretty_print()
```

由于deepseek\-v模型不存在，所以调用时会走备用模型deepseek\-chat

```Python
=============================== Human Message ================================

你好
================================= Ai Message =================================

你好！很高兴见到你！😊 我是DeepSeek，由深度求索公司创造的AI助手。无论你有什么问题、需要什么帮助，或者只是想聊聊天，我都很乐意为你提供支持！

我可以帮你处理各种任务，比如：
- 回答问题和解释概念
- 协助写作和翻译
- 分析和处理文档
- 编程和技术支持
- 创意思考和头脑风暴

有什么我可以为你做的吗？请随时告诉我你的需求！✨
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
