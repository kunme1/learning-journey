# 94 HTTP请求数据格式 · 优化笔记

> 整理日期：2026-12-01（北京时间）。本次全量重整；历史资料补齐，原学习日期未确认。可靠的问答日期另见统一复盘，不把重整日期当成原学习日期。
> 来源：[94 HTTP请求数据格式.md](<94 HTTP请求数据格式.md>)；[94 HTTP请求数据格式.py](<94 HTTP请求数据格式.py>)。
> 版本边界：截止时间 2026-12-01T03:57:30+08:00，采用触发后首次读取快照；无法还原消息发送瞬间版本。原始文件、配图保留。新增说明及建议不代表用户已执行或掌握。

![原图 image.png](<image.png>)

**图片文字版（来源：image.png）：**

HTTP/1.1请求行、请求头、空行、请求体的截图转写：
```http
POST /api/courses HTTP/1.1
Accept: application/json, text/plain, */*
Accept-Encoding: gzip, deflate, br, zstd
Accept-Language: zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6
Connection: keep-alive
Content-Length: 139
Content-Type: application/json
Host: localhost:90
Origin: http://localhost:90
Referer: http://localhost:90/resource/course
Sec-Fetch-Dest: empty
Sec-Fetch-Mode: cors
Sec-Fetch-Site: same-origin
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/143.0.0.0

{"phone":"18808088080","channel":1,"name":"虎咆","gender":1,"age":"32"}
```

这是截图分区内容；Content-Length为图中139，截图body可能是节选，不能把这两者作为重新发送时可复用的长度。图写GET无请求体、POST大小无限制，下方作边界纠正。示例查询 `/api/courses?name=Python&status=1` 用?和&组织参数。

**纠正：**GET请求内容没有通用定义，不应依赖GET正文互通，不是语法绝对不能存在。POST也受服务器、网关与接口大小限制；查询参数并非GET独占，POST也可有URL参数。Content-Length按编码后**字节**计，不是字符数，交给客户端库生成。[HTTP语义](https://httpwg.org/specs/rfc9110.html#GET)。

![原图 image-1.png](<image-1.png>)

**图片文字版（来源：image-1.png）：**

响应分为状态行、响应头、空行、响应体。图示：
```http
HTTP/1.1 200
Server: nginx/1.24.0
Date: Tue, 16 Dec 2025 12:38:08 GMT
Content-Type: application/json
Transfer-Encoding: chunked
Connection: keep-alive

{code: 1, msg: "success", data: null}
```

截图body是开发工具样式，键没引号，若写成原始JSON须加双引号。状态码图例200成功、400请求参数错误、404资源不存在、500服务端错误；不据200单独判断业务一定成功。

**补充：**HTTP状态和JSON内业务code是两层；200表示HTTP请求成功语义，仍需核对业务字段和回答。405优先检查方法，401检查鉴权，不能把Missing credentials等客户端构造错误直接叫HTTP401。

### 补充与纠正：方法、参数和状态

GET常用查询参数，POST常用请求体，但具体接口取决于服务契约。不能说浏览器发出的请求全是GET，也不能说POST长度无限。HTTP 200只表示HTTP层成功，还需检查业务内容和字段。

把URL参数、请求头、JSON体分开辨认；JSON对象键为字符串，布尔值和空值写true/false/null，与Python字面量不同。

## 对应练习：代码、执行过程与改写


把URL参数、请求头、JSON体分开辨认；JSON对象键为字符串，布尔值和空值写true/false/null，与Python字面量不同。


### 命名检查


已检查英文拼写、数据含义、缩写、大小写与下划线、单位、关键字与内置名遮蔽。未发现需要修改的问题；短教学名保留，不擅自改写姓名、账号等示例数据。


### [94 HTTP请求数据格式.py](<94 HTTP请求数据格式.py>)


当前没有活动语句；注释中的练习不执行。原稿代码照录，不假称已有运行结果。

原始文件为空，没有可执行代码。


**表达与逻辑：**未发现需要修改的问题；保留当前教学写法。没有为凑文件另造优化脚本。


### 效率与验证边界


当前材料未发现值得专门优化的算法或数据结构瓶颈；命名、注释和排版不自动构成提速。未进行性能基准。


本批对源码与建议脚本做语法检查；受控运行结果、输入覆盖及未测项目统一列于本批复盘。未运行的输出只作推导，不标成实测。

# # 小结
![原图 image-2.png](<image-2.png>)

**图片文字版（来源：image-2.png）：**

小结：请求为请求行（方法／路径）、请求头key:value、可选请求体；响应为状态行、响应头key:value、响应体。重点记忆200、400、404、500及各自诊断方向。


## 参考与补漏

- [模块17_AI应用：大模型部署、网络协议与API调用_精读全书.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/textbooks/模块17_AI应用：大模型部署、网络协议与API调用_精读全书.md>)：HTTP 请求报文结构与参数传递（本课P94对应内容）
- [笔记09_AI应用大模型部署网络协议与API调用_笔记.md](<../../../../../../参考资料/黑马Python-AI课程笔记/计算机/编程语言/黑马程序员-Python-AI/notes/笔记09_AI应用大模型部署网络协议与API调用_笔记.md>)：超文本传输协议报文规范与测试（本课P94对应内容）

已对照本课概念、语法参数、执行过程、案例与边界；主线中补齐了“方法、参数和状态”的易混点。参考包为Video2Book二次整理，程序行为和接口边界以本稿纠正及验证为准；同模块后续章节不据此计作已学内容。图片文字版保留图片原意，补充与纠正另行标识。未声称重听原视频。
