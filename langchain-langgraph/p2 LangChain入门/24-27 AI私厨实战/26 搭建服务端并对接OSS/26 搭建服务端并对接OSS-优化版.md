# 26 搭建服务端并对接OSS

整理日期 2026-12-10（北京时间）。2026-12-08 至 12-09。

来源　[原笔记](26%20%E6%90%AD%E5%BB%BA%E6%9C%8D%E5%8A%A1%E7%AB%AF%E5%B9%B6%E5%AF%B9%E6%8E%A5OSS.md) · [原练习](26%20%E6%90%AD%E5%BB%BA%E6%9C%8D%E5%8A%A1%E7%AB%AF%E5%B9%B6%E5%AF%B9%E6%8E%A5OSS.py)。

同目录原练习为空。代码和结果依据原笔记及下列 Notebook 的保存证据。
> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Agent入门实战（AI私厨）; lines: 682-944 -->

> 来源：[第2节. Agent入门实战（AI私厨）](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Agent%E5%85%A5%E9%97%A8%E5%AE%9E%E6%88%98%EF%BC%88AI%E7%A7%81%E5%8E%A8%EF%BC%89/%E7%AC%AC2%E8%8A%82.%20Agent%E5%85%A5%E9%97%A8%E5%AE%9E%E6%88%98%EF%BC%88AI%E7%A7%81%E5%8E%A8%EF%BC%89.md)，导出文件第 682—944 行。

## 实战开发

Agent跑通了，但目前还存在几个问题：

![第 26 节配图 image.png](image.png)

**图中文字（image.png）**

HTML → 聊天/会话入口 → Agent；Agent 可调 Tavily、checkpointer 及模型。


![第 26 节配图 image-1.png](image-1.png)

**图中文字（image-1.png）**

Studio Input JSON 的 image 块内包含 Base64 data 字段，转写省略载荷。

- 目前的图片信息还是采用base64方式提交给模型，会占用大量内存，性能差

- 我们没有开发自己的前端，用户体验不好


![第 26 节配图 image-2.png](image-2.png)

**图中文字（image-2.png）**

前端加 OSS 上传授权接口，取得上传权限后直传对象存储并获得地址。


接下来，我们就逐一解决这些问题。



在向模型提交多模态消息，比如：音频、视频、图片时，我们不建议直接发送文件数据（base64）给模型，这会大量占用内存和会话记忆。更常见的方案是：

- 先将多模态文件上传至通用的OSS服务，例如：阿里云OSS、腾讯云COS等

- 获取oss服务的文件url地址，组织多模态消息，发送给大模型



因此，我们需要单独开发一个文件上传的服务接口，让前端先上传好文件，再调用Agent\.


![第 26 节配图 cc7414b5befe9db1-image 20.png](assets/cc7414b5befe9db1-image%2020.png)

**图中文字（cc7414b5befe9db1-image 20.png）**

图示同一 OSS 架构，浏览器上传、应用收对象地址，模型接收图片。


我们的服务端需要具备以下接口：

- 对话接口：接收用户聊天消息，并调用Agent

- 会话管理接口：查询或删除会话历史

- 文件上传接口：调用OSS提供的客户端，实现文件上传授权，将来由前端完成文件上传，文件不经过服务器。




**补充（参考课程资料）**　直接运行 app/main.py 时模块搜索路径从脚本目录开始，from app... 可能找不到包。进入 notebooks 后用 & ..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --env-file ../.env --reload。历史记录已对 Swagger、OpenAPI 及历史接口验收 HTTP 200。

### FastAPI服务端

首先，我们需要安装一些依赖，包括FastAPI和阿里云的OSS：

```PowerShell
uv add fastapi alibabacloud-oss-v2
```



在资料中已经提供好了一个基于FastAPI开发的基础网关：


![第 26 节配图 08edcc26a52711f3-image 13.png](assets/08edcc26a52711f3-image%2013.png)

**图中文字（08edcc26a52711f3-image 13.png）**

资源管理器展示 app 下 agents、api、common、models、static 及 main.py。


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


![第 26 节配图 85b47c8cfc78e52e-image 16.png](assets/85b47c8cfc78e52e-image%2016.png)

**图中文字（85b47c8cfc78e52e-image 16.png）**

IDE 树里的课程 app 包，展开可看 Agents、API、公共逻辑及 Models。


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


![第 26 节配图 68cc5f7e0cee97bb-image 38.png](assets/68cc5f7e0cee97bb-image%2038.png)

**图中文字（68cc5f7e0cee97bb-image 38.png）**

localhost:8001 的私厨空会话与新建会话按钮。







**补充（参考课程资料）**　PUT 签名供上传，GET 签名供下载。私有对象的无签名读取曾返回 403；签名下载与本地图逐字节相同。百炼在换图后纯文本仍报 Arrearage，与早期下载失败原因不同。CORS 解决浏览器跨域，模型仍需可下载的 URL。图片修复版第 9–14 格用私有对象重签 GET，文件中无该版本真实推理输出。

### OSS配置

虽然资料已经帮大家实现了oss的文件上传，但是大家需要自己去oss注册服务，并申请API\_KEY



这里我们以阿里云OSS为例来说明



#### 注册阿里云

注册地址：

[https://oss.console.aliyun.com/overview](https://oss.console.aliyun.com/overview)

注册登录成功后，访问链接：https://oss\.console\.aliyun\.com/overview，即可看到oss控制台：


![第 26 节配图 eb99bca474570c5e-image 2.png](assets/eb99bca474570c5e-image%202.png)

**图中文字（eb99bca474570c5e-image 2.png）**

阿里云 OSS 概览有 Bucket 与容量、请求统计。




如果显示【**尚未开通**】，点击【**立即开通**】即可：


![第 26 节配图 4374957d637f3219-image 35.png](assets/4374957d637f3219-image%2035.png)

**图中文字（4374957d637f3219-image 35.png）**

未开通时显示立即开通。


默认为按量付费，价格非常便宜，几乎可以忽略不计：


![第 26 节配图 d148d92772aca1d8-image 15.png](assets/d148d92772aca1d8-image%2015.png)

**图中文字（d148d92772aca1d8-image 15.png）**

课程 OSS 配置与下单确认页。


开通成功后，即可进入控制台页面：


![第 26 节配图 bb286b64574a9acd-image 12.png](assets/bb286b64574a9acd-image%2012.png)

**图中文字（bb286b64574a9acd-image 12.png）**

开通成功页提供管理控制台入口。






#### 申请API\_KEY

访问链接：https://ram\.console\.aliyun\.com/overview?activeTab=workflow，进入RAM访问控制页面：


![第 26 节配图 2e7b6c1226182502-image 32.png](assets/2e7b6c1226182502-image%2032.png)

**图中文字（2e7b6c1226182502-image 32.png）**

RAM 用户列表的创建用户入口。


点击：`用户`\>`创建用户`，填写用户信息：


![第 26 节配图 7297abb475e8212b-image 3.png](assets/7297abb475e8212b-image%203.png)

**图中文字（7297abb475e8212b-image 3.png）**

创建用户例选择长期 AccessKey；页面同时提示短期 STS 选项。


创建完成后，一定要记住你的AccessKey的ID和Secret：


![第 26 节配图 f4fdfff7dea28aec-image 24.png](assets/f4fdfff7dea28aec-image%2024.png)

**图中文字（f4fdfff7dea28aec-image 24.png）**

创建完成页提供保存结果和复制键。图中凭据值遮蔽。




然后，给新添加的用户《新增授权》：


![第 26 节配图 349e13fdffa15aab-image 37.png](assets/349e13fdffa15aab-image%2037.png)

**图中文字（349e13fdffa15aab-image 37.png）**

用户列表的新增授权入口。


在授权页面，给新用户添加oss的绝对控制权限：


![第 26 节配图 2675e12e2ffcdb09-image 8.png](assets/2675e12e2ffcdb09-image%208.png)

**图中文字（2675e12e2ffcdb09-image 8.png）**

搜索并选择 OSS 权限，课图显示 AliyunOSSFullAccess。真实应用限制到需要的对象操作。




#### 开通OSS

访问链接：https://oss\.console\.aliyun\.com/overview，进入oss控制台，选择**创建Bucket**：


![第 26 节配图 0606c6f7c476b475-image 23.png](assets/0606c6f7c476b475-image%2023.png)

**图中文字（0606c6f7c476b475-image 23.png）**

Bucket 列表的创建 Bucket。


填写bucket信息：


![第 26 节配图 747a9f1f04256259-image 21.png](assets/747a9f1f04256259-image%2021.png)

**图中文字（747a9f1f04256259-image 21.png）**

创建时填写名称、地域、存储类型、冗余及公共访问设置。


#### 设置权限

目前，新建的Bucket还是无法访问的，是私有的。为了方便测试，这里我们**暂时**将其设置为**公共读**。

**注意**：

- 实际开发中oss中的图片应该设置为**私有**！不可对外暴露！！由额外的CDN服务对外暴露！

- 本例中，我们为了方便暂时将bucket设置为公共读，测试完毕后**请及时关闭权限**！



首先，进入Bucket管理页面：


![第 26 节配图 eeee2f37a19a7f10-image 4.png](assets/eeee2f37a19a7f10-image%204.png)

**图中文字（eeee2f37a19a7f10-image 4.png）**

点击 Bucket 名称进入详情。


进入具体的Bucket设置，关闭公共访问开关：


![第 26 节配图 919f222a0f3ec58b-image 36.png](assets/919f222a0f3ec58b-image%2036.png)

**图中文字（919f222a0f3ec58b-image 36.png）**

课图演示关闭阻止公共访问开关。私有上传可保留阻止公共访问。


设置权限为公共读：


![第 26 节配图 aeeaa44db6f82ba8-image 9.png](assets/aeeaa44db6f82ba8-image%209.png)

**图中文字（aeeaa44db6f82ba8-image 9.png）**

读写权限页展示私有、公共读和公共读写。课程选择公共读。




接着，我们要开启跨域访问权限：


![第 26 节配图 b041c1a17a4a3609-image 34.png](assets/b041c1a17a4a3609-image%2034.png)

**图中文字（b041c1a17a4a3609-image 34.png）**

跨域设置增加规则，示例允许 PUT。


点击《**创建规则**》，填写跨域规则：


![第 26 节配图 d60969d0f371816b-image 30.png](assets/d60969d0f371816b-image%2030.png)

**图中文字（d60969d0f371816b-image 30.png）**

CORS 规则含 Origin、Methods、Headers、缓存时间及 Vary: Origin。课图两处使用通配符。


#### 配置API\_KEY

最后，我们需要把阿里云OSS的API\_KEY配置到环境变量中，也就是项目的\.env文件内，格式如下：

```Properties
*# 阿里OSS*
OSS_ACCESS_KEY_ID=LTBI5tHzjC36KhCJfPqlbaCo
OSS_ACCESS_KEY_SECRET=aDPGBi1nIlYzcEmk5djWJGUv3w9Qkh
OSS_BUCKET=tmp9527
```





访问 http://localhost:8001，试试上传图片是否成功：

![第 26 节配图 image-3.png](image-3.png)

**图中文字（image-3.png）**

127.0.0.1:8001 页面等待用户上传食材。


![第 26 节配图 03e9f617cb41f1b7-image.png](assets/03e9f617cb41f1b7-image.png)

**图中文字（03e9f617cb41f1b7-image.png）**

课程网页通过左下角图片控件选文件。


选择图片，可以看到预览：


![第 26 节配图 0b53c739956c6ca2-image 39.png](assets/0b53c739956c6ca2-image%2039.png)

**图中文字（0b53c739956c6ca2-image 39.png）**

选图出现缩略图与删除按钮，发送按钮可用。


点击发送按钮，上传成功应该能在聊天窗看到结果：


![第 26 节配图 9835ee76c9d6053f-image 22.png](assets/9835ee76c9d6053f-image%2022.png)

**图中文字（9835ee76c9d6053f-image 22.png）**

发送后示例识别土豆、猪肉块及胡萝卜等食材。


<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->

## 服务端入口和上传接口

[main.py](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/app/main.py)

应用配置、路由与静态资源。源码还含导入、fallback 和启动入口。

~~~python
app = FastAPI(
    title="Personal Chief API",
    description="私厨",
    version="0.1.0"
)

# 1. 配置跨域资源共享 (CORS)
# 插件开发中，由于请求来自浏览器扩展环境，必须正确配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境建议指定插件的 ID 或具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2.挂载路由
app.include_router(chat.router, prefix="/api/v1", tags=["对话"])
app.include_router(oss.router, prefix="/api/v1", tags=["申请上传签名url"])

# 3.挂载前端资源
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
~~~

[oss.py](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/app/api/v1/oss.py)

上传签名接口。第 28 行 chat_endpoint 可以命名为 presign_upload，提高与聊天路由的区分度，装饰器路径保持。固定地域和 Content-Type 映射需与实际 Bucket 及前端 PUT 一致。

~~~python
import alibabacloud_oss_v2 as oss
from fastapi import APIRouter
from datetime import timedelta
import os

router = APIRouter()

# 从环境变量中加载凭证信息，用于身份验证
credentials_provider = oss.credentials.EnvironmentVariableCredentialsProvider()

# 加载SDK的默认配置，并设置凭证提供者
cfg = oss.config.load_default()
cfg.credentials_provider = credentials_provider

# 方式一：只填写Region（推荐）
# 必须指定Region ID，SDK会根据Region自动构造HTTPS访问域名
cfg.region = 'cn-beijing'

# 使用配置好的信息创建OSS客户端
client = oss.Client(cfg)

# OSS 域名配置
OSS_ENDPOINT = os.getenv("OSS_ENDPOINT", "oss-cn-beijing.aliyuncs.com")
OSS_BUCKET = os.getenv("OSS_BUCKET")


@router.get("/oss/presign")
def chat_endpoint(filename: str):
    # 根据文件扩展名判断 Content-Type
    content_type_map = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "gif": "image/gif",
        "webp": "image/webp",
    }
    ext = filename.split(".")[-1].lower() if "." in filename else "jpg"
    content_type = content_type_map.get(ext, "application/octet-stream")

    pre_result = client.presign(oss.PutObjectRequest(
        bucket=OSS_BUCKET,
        key=filename,
        content_type=content_type,
    ), expires=timedelta(seconds=3600))

    # 返回上传 URL 和可访问的图片路径
    return {
        "uploadUrl": pre_result.url.strip('"'),
        "contentType": content_type,
        "accessUrl": f"https://{OSS_BUCKET}.{OSS_ENDPOINT}/{filename}"
    }
~~~

开发环境用 /docs 与 /openapi.json 验证服务，再分开验证签名 PUT、签名 GET 和模型请求。课图的公共读、通配 CORS 属于课堂演示。本地测试改用私有对象和限时 GET。

## 参考与补漏

本次核对主题为Agent 工具、配置加载与流式网关对照。OSS 操作以同课截图和运行记录为主。Video2Book 是独立整理来源，分集和本地课节编号可能不同。

- 模块 02　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B002_%E5%8F%AF%E8%A7%82%E6%B5%8B%E6%80%A7%E6%8F%90%E7%A4%BA%E8%AF%8D%E5%B7%A5%E7%A8%8B%E4%B8%8E%E5%B7%A5%E5%85%B7%E8%B0%83%E5%BA%A6_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9702_%E5%8F%AF%E8%A7%82%E6%B5%8B%E6%80%A7%E3%80%81%E6%8F%90%E7%A4%BA%E8%AF%8D%E5%B7%A5%E7%A8%8B%E4%B8%8E%E5%B7%A5%E5%85%B7%E8%B0%83%E5%BA%A6%E4%BD%93%E7%B3%BB_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- 模块 03　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B003_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9703_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- [2.7_实战.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC2%E7%AB%A0-LangChain%E5%85%A5%E9%97%A8/2.7_%E5%AE%9E%E6%88%98.ipynb)
- [2.7_实战-图片修复版.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC2%E7%AB%A0-LangChain%E5%85%A5%E9%97%A8/2.7_%E5%AE%9E%E6%88%98-%E5%9B%BE%E7%89%87%E4%BF%AE%E5%A4%8D%E7%89%88.ipynb)
