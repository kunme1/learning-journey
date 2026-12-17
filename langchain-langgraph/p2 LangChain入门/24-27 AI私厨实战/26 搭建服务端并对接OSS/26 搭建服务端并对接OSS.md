# 26 搭建服务端并对接OSS

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Agent入门实战（AI私厨）; lines: 682-944 -->

> 来源：[第2节. Agent入门实战（AI私厨）](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Agent%E5%85%A5%E9%97%A8%E5%AE%9E%E6%88%98%EF%BC%88AI%E7%A7%81%E5%8E%A8%EF%BC%89/%E7%AC%AC2%E8%8A%82.%20Agent%E5%85%A5%E9%97%A8%E5%AE%9E%E6%88%98%EF%BC%88AI%E7%A7%81%E5%8E%A8%EF%BC%89.md)，导出文件第 682—944 行。

## 实战开发

Agent跑通了，但目前还存在几个问题：
![alt text](image.png)
![alt text](image-1.png)
- 目前的图片信息还是采用base64方式提交给模型，会占用大量内存，性能差

- 我们没有开发自己的前端，用户体验不好

![alt text](image-2.png)

接下来，我们就逐一解决这些问题。



在向模型提交多模态消息，比如：音频、视频、图片时，我们不建议直接发送文件数据（base64）给模型，这会大量占用内存和会话记忆。更常见的方案是：

- 先将多模态文件上传至通用的OSS服务，例如：阿里云OSS、腾讯云COS等

- 获取oss服务的文件url地址，组织多模态消息，发送给大模型



因此，我们需要单独开发一个文件上传的服务接口，让前端先上传好文件，再调用Agent\.

![image\.png](assets/cc7414b5befe9db1-image%2020.png)

我们的服务端需要具备以下接口：

- 对话接口：接收用户聊天消息，并调用Agent

- 会话管理接口：查询或删除会话历史

- 文件上传接口：调用OSS提供的客户端，实现文件上传授权，将来由前端完成文件上传，文件不经过服务器。



### FastAPI服务端

首先，我们需要安装一些依赖，包括FastAPI和阿里云的OSS：

```PowerShell
uv add fastapi alibabacloud-oss-v2
```



在资料中已经提供好了一个基于FastAPI开发的基础网关：

![image\.png](assets/08edcc26a52711f3-image%2013.png)

项目结构：

```Bash

  app/
  ├── main.py                    # FastAPI 入口，配置路由和静态文件
  │
  ├── agents/
  │   └── personal_chief.py      # AI 代理核心逻辑
  │ 
  ├── api/
  │   └── v1/
  │       ├── chat.py             # 对话 API
  │       │   ├── POST /chat/stream     流式对话
  │       │   ├── GET  /chat/messages   获取历史
  │       │   └── DELETE /chat/messages 清空历史
  │       │
  │       └── oss.py              # OSS 上传签名 URL
  │
  ├── models/
  │   └── schemas.py              # Pydantic 数据模型，请求/响应数据结构定义  
  │
  ├── common/
  │   └── logger.py               # 日志配置
  │
  └── static/                     # Next.js 编译产出的静态网页 
      ├── index.html              # 前端入口
      ├── _next/                  # Next.js 构建资源
      └── ...                     # 其他静态资源
```



将所有内容复制到我们的app目录下：

![image\.png](assets/85b47c8cfc78e52e-image%2016.png)

main\.py作为程序入口：

```Python
import os

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import chat
from app.api.v1 import oss
from app.common.logger import setup_logging

*# 初始化日志配置*
setup_logging()

# 初始化FastAPI
app = FastAPI(
    title="Personal Chief API",
    description="私厨",
    version="0.1.0"
)

# ...中间代码略...

if __name__ == "__main__":
    import uvicorn
    *# 启动命令：python -m app.main*
*    *uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=True)
```

直接运行main\.py，访问：http://localhost:8001即可：

![image\.png](assets/68cc5f7e0cee97bb-image%2038.png)





### OSS配置

虽然资料已经帮大家实现了oss的文件上传，但是大家需要自己去oss注册服务，并申请API\_KEY



这里我们以阿里云OSS为例来说明



#### 注册阿里云

注册地址：

[https://oss.console.aliyun.com/overview](https://oss.console.aliyun.com/overview)

注册登录成功后，访问链接：https://oss\.console\.aliyun\.com/overview，即可看到oss控制台：

![image\.png](assets/eb99bca474570c5e-image%202.png)



如果显示【**尚未开通**】，点击【**立即开通**】即可：

![image\.png](assets/4374957d637f3219-image%2035.png)

默认为按量付费，价格非常便宜，几乎可以忽略不计：

![image\.png](assets/d148d92772aca1d8-image%2015.png)

开通成功后，即可进入控制台页面：

![image\.png](assets/bb286b64574a9acd-image%2012.png)





#### 申请API\_KEY

访问链接：https://ram\.console\.aliyun\.com/overview?activeTab=workflow，进入RAM访问控制页面：

![image\.png](assets/2e7b6c1226182502-image%2032.png)

点击：`用户`\>`创建用户`，填写用户信息：

![image\.png](assets/7297abb475e8212b-image%203.png)

创建完成后，一定要记住你的AccessKey的ID和Secret：

![image\.png](assets/f4fdfff7dea28aec-image%2024.png)



然后，给新添加的用户《新增授权》：

![image\.png](assets/349e13fdffa15aab-image%2037.png)

在授权页面，给新用户添加oss的绝对控制权限：

![image\.png](assets/2675e12e2ffcdb09-image%208.png)



#### 开通OSS

访问链接：https://oss\.console\.aliyun\.com/overview，进入oss控制台，选择**创建Bucket**：

![image\.png](assets/0606c6f7c476b475-image%2023.png)

填写bucket信息：

![image\.png](assets/747a9f1f04256259-image%2021.png)

#### 设置权限

目前，新建的Bucket还是无法访问的，是私有的。为了方便测试，这里我们**暂时**将其设置为**公共读**。

**注意**：

- 实际开发中oss中的图片应该设置为**私有**！不可对外暴露！！由额外的CDN服务对外暴露！

- 本例中，我们为了方便暂时将bucket设置为公共读，测试完毕后**请及时关闭权限**！



首先，进入Bucket管理页面：

![image\.png](assets/eeee2f37a19a7f10-image%204.png)

进入具体的Bucket设置，关闭公共访问开关：

![image\.png](assets/919f222a0f3ec58b-image%2036.png)

设置权限为公共读：

![image\.png](assets/aeeaa44db6f82ba8-image%209.png)



接着，我们要开启跨域访问权限：

![image\.png](assets/b041c1a17a4a3609-image%2034.png)

点击《**创建规则**》，填写跨域规则：

![image\.png](assets/d60969d0f371816b-image%2030.png)

#### 配置API\_KEY

最后，我们需要把阿里云OSS的API\_KEY配置到环境变量中，也就是项目的\.env文件内，格式如下：

```Properties
*# 阿里OSS*
OSS_ACCESS_KEY_ID=LTBI5tHzjC36KhCJfPqlbaCo
OSS_ACCESS_KEY_SECRET=aDPGBi1nIlYzcEmk5djWJGUv3w9Qkh
OSS_BUCKET=tmp9527
```





访问 http://localhost:8001，试试上传图片是否成功：
![alt text](image-3.png)
![image\.png](assets/03e9f617cb41f1b7-image.png)

选择图片，可以看到预览：

![image\.png](assets/0b53c739956c6ca2-image%2039.png)

点击发送按钮，上传成功应该能在聊天窗看到结果：

![image\.png](assets/9835ee76c9d6053f-image%2022.png)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
