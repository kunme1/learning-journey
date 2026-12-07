# 06 注册DeepSeek

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1章. AI通识与基础; lines: 453-573 -->

> 来源：[第1章. AI通识与基础](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E7%AB%A0.%20AI%E9%80%9A%E8%AF%86%E4%B8%8E%E5%9F%BA%E7%A1%80/%E7%AC%AC1%E7%AB%A0.%20AI%E9%80%9A%E8%AF%86%E4%B8%8E%E5%9F%BA%E7%A1%80.md)，导出文件第 453—573 行。

### DeepSeek模型服务



官方平台地址：

[https://platform.deepseek.com/](https://platform.deepseek.com/)

#### 注册

首次访问，必须注册：

![image\.png](assets/2951544f99533328-image%2042.png)



#### 充值

DeepSeek官方对外提供的大模型API服务是需要收费的，因此我们必须注册账号，充值少量金额（1元也行）。



注册成功后即可进入平台管理页面，点击**充值**选项，进入充值页面：

![image\.png](assets/5ecc89be0c652540-image%203.png)

选择合适的价格充值后，即可使用DeepSeek的官方API服务。



#### 创建API\_KEY

由于是收费服务，为了防止别人盗用你的账号，DeepSeek的所有API都有权限校验功能。我们需要创建一个鉴权用的`API_KEY`可以。



点击**API Keys**选项卡，进入对应页面。第一次进入应该没有API key，可以点击创建`API key`:

![image\.png](assets/ec3e53e05be47a61-image%2033.png)

**注意**：API key只有在创建时可以查看，以后都无法查看了。所以需要在创建时妥善保管自己的API key



OK，准备工作完成。



#### API文档

访问公共大模型都是通过API的形式，不同模型的API标准略有差异，但基本都兼容OpenAI规范。



接下来，我们一起学习DeepSeek的官方API文档。地址如下：

[https://api-docs.deepseek.com/zh-cn/](https://api-docs.deepseek.com/zh-cn/)



可以看到，在文档中有这样一段调用对话的API示例：

```Bash
curl https://api.deepseek.com/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <DeepSeek API Key>" \
  -d '{
        "model": "deepseek-chat",
        "messages": [
          {"role": "system", "content": "You are a helpful assistant."},
          {"role": "user", "content": "Hello!"}
        ],
        "stream": false
      }'
```

这段信息就描述了调用DeepSeek大模型的API要求：

- **请求URL**：https://api\.deepseek\.com/chat/completions

- **请求头**：

    - Content\-Type: application/json，请求参数的格式，必须是application/json

    - Authorization: Bearer \<DeepSeek API Key\>，上一节创建的API\_KEY

- **请求体**：json格式，稍后解释

    ```JSON
    {
        "model": "deepseek-chat",
        "messages": [
          {"role": "system", "content": "You are a helpful assistant."},
          {"role": "user", "content": "Hello!"}
        ],
        "stream": false
    }
    ```

- **请求方式**：虽然没说，但是由于带请求体，所以这里用POST方式



#### 测试

我们可以使用任意的Http客户端来测试API：

![image\.png](assets/7678c900d5e7d78c-image%2011.png)



注意：需要在请求头中添加刚刚我们注册时准备的API\_KEY：

![image\.png](assets/41e7aa6a8ea2b0be-image%2014.png)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
