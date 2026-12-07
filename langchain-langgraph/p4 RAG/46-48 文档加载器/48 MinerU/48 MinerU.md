# 48 MinerU

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 547-841 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 547—841 行。

#### MinerU

某些行业的PDF文件结构非常复杂，可能包含：左右分栏、复杂表格、图文混排、图片扫描件等情况。针对这样的PDF文件就需要用到诸如：文档结构识别模型、多模态模型、表格处理、OCR等专用工具，非常复杂。

用LangChain默认的PDF加载工具就不行了。



好在市面上已经有很多专业的工具，帮我们实现了这些功能。



##### 常见PDF处理工具



常见的复杂PDF处理工具有：

|**维度**|**Docling \(IBM\)**|**Marker**|**MinerU \(上海AI实验室\)**|**Unstructured**|
|---|---|---|---|---|
|核心定位|企业级多格式文档处理与AI集成平台|轻量、快速的PDF/图像转Markdown工具|高精度中文及复杂文档解析专家|非结构化数据的通用ETL预处理平台|
|开发背景|IBM苏黎世研究院，现为Linux基金会项目|个人开发者Vik Paruchuri创建，后获商业支持|上海人工智能实验室 \(OpenDataLab\)|Unstructured Technologies Inc\. \(商业公司\)|
|**开源协议**|MIT \(极其宽松，商用友好\)|GPL\-3\.0 / 商业授权 \(商用受限\)|Apache\-2\.0 \(商用友好\)|Apache\-2\.0 \(核心库开源，高级功能闭源\)|
|**多格式支持**|极强。原生支持 PDF、Word、PPT、Excel、HTML、图片等|专注于 PDF 及部分图片|原生支持 PDF、Word、PPT、Excel、HTML、图片等|全能型。支持数十种文件格式（Epub, EML, Docx 等）|
|**公式识别 \($LaTeX$\)**|支持（通过内置模型解析）|极强。专门针对论文公式进行了大量黑盒优化|顶级。内置专门的公式识别模型，学术论文还原度极高|较弱，通常只做普通文本提取或依赖第三方|
|**表格提取能力**|优秀（采用 IBM 专门的 Table Transformer 模型）|良好|极强。能精准识别复杂表格并转为 HTML/Markdown|良好（但开源版本较基础，高级提取需付费 API）|
|**多栏/复杂排版**|极强（对多栏阅读顺序的恢复非常精准）|优秀（基于启发式规则和模型结合）|极强。对双栏、多栏论文的去页眉页脚及版面分析极佳|良好（依赖分区模型，但在极端复杂排版下可能错序）|
|**性能与速度**|综合性能均衡，一篇学术基准论文中表现最优（RAG准确率达94\.1%）|速度最快，在H100 GPU批处理模式下可达25页/秒，单页约0\.6秒|处理速度较快，约为200页/分钟，私有化部署下200页文档解析需18秒|速度一般，但通过API和多种分割策略，可在速度与质量间权衡|
|**RAG 生态对接**|原生深度集成 LangChain 和 LlamaIndex|需要手动处理输出的 Markdown|适合作为预处理流，生态对接需自行封装|管道（Pipeline）生态极其成熟，原生适配各种向量数据库|

RAG Flow\(RAG的服务器\) \-\-\> DeepDoc



总结一下，对于商业友好的开源产品有三款：

- Docling

- MinerU

- Unstructured

这三款中，文档处理能力最强的有两个：

- Docling

- MinerU

而这两个里，MinerU是国人开发，不管是处理速度还是精度都非常优秀。推荐使用。



另外，需要说明的是，无论是MinerU还是Docling都是可以本地部署使用的，要追求最佳性能需要本地GPU加速、部署本地视觉模型、OCR、Cuda工具。对于数据隐私要求较高的用户，可以选择本地部署。



MinerU提供了公共的API服务、桌面客户端、SDK等工具，每天可以免费处理5000个不超过200页的文档，小于20页的文档则不限数量。如果对数据隐私要求不高，而且希望降低运维成本的企业非常友好。



接下来我们就以MinerU为例来看看这种高级工具的PDF处理能力。



##### 注册MinerU

MinerU的公共API服务提供两种模式：

- 🎯 精准解析 API — 需申请 Token，支持单文件/批量、表格/公式/多格式输出，限制页数\<=200

- ⚡ Agent 轻量解析 API — 免登录，IP 限频防滥用，专为 AI Agent 工作流设计，限制页数\<=20

如果要使用**精准解析**模式，就必须注册账号，开通API Token，不过不用担心，并不需要收费\~嘿嘿



注册地址：https://mineru\.net/

[https://mineru.net/](https://mineru.net/)

登录后，访问【**API**】页面，点击【**API管理**】菜单，然后点击【**创建 Token**】按钮，即可生成一个Token，它是你的访问凭证。

![image\.png](assets/7cbc2cf377b39992-image%203.png)



##### 配置TOKEN

为了使用方便，我们需要把刚刚注册TOKEN配置到项目的`.env`中，像这样：

```Python
*# MinerU*
MINERU_TOKEN=sk-dvxHfoIjDAlhat0iTobAh
```



##### 使用MinerU的SDK

MinerU的API是基于Http协议，理论上我们可以直接基于Http请求调用。不过，这样做太麻烦了。



MinerU还提供了多种不同的访问API接口的方式，例如：

- 基于Skills和MCP

- 基于CLI

- 基于SDK，支持Python、JS、TS、GO

- 基于RAG框架，支持LangChain、Dify、RAGFlow、LlamaIndex等

- \.\.\.

详见官方文档：https://mineru\.net/ecosystem?tab=cli



这里重点说两种：

- **SDK **: 原生SDK，兼容性最好，可以自由的处理MinerU解析好的markdown、images、json

- **LangChain** : 完美适配LangChain，但解析PDF时只能得到markdown，其它内容无法获取



MinerU的其它用法可以参考官方教学文档：[03课：MinerU 在线 API 实战教程](https://aicarrier.feishu.cn/wiki/GtAmwcXKWivnGRk4nghcXaiNnrg)

MinerU的本地部署可以参考官方教学文档：[02课：MinerU 多环境部署实践：从开源容器化到信创生态适配](https://aicarrier.feishu.cn/wiki/B8EpwqoGyi2RpbkYIZGcRdJ6nng)



官方提供的SDK更加灵活，这里我们学习官方sdk的用法。



###### SDK用法

首先来说SDK方式，我们先安装依赖：

```Plain Text
uv add mineru-open-sdk
```



然后就可以使用了：

- 初始化客户端：

```Python
from mineru import MinerU
import os
from dotenv import load_dotenv
load_dotenv()

*# 1.创建客户端*
client = MinerU(token = os.getenv("MINERU_TOKEN"))
```

- Flash（快速模式）：

```Python
*# 解析文件*
result = client.flash_extract("./resources/sample.pdf")

# 获取markdown
print(result.markdown)
```

- Precision（精准模式）：

```Python
*# 解析文件*
result = client.extract("./resources/sample.pdf")

# 获取markdown
print(result.markdown)

*# 保存数据到本地
**result.save_all("resources/output")*
```



###### OCR功能

对于扫描件类型的PDF，MinerU处理起来也毫不费力，只需要把OCR参数改为True即可：

```Python
*# 解析文件，支持各种自定义参数，例如：ocr、*
result = client.extract('./resources/small_ocr.pdf', ocr=True)

# 获取markdown
print(result.markdown)
*# 输出到本地*
result.save_markdown('./resources/output/ocr.md')
```



MinerU不仅处理PDF是一把好手，它也能处理Html、ppt、pptx、doc、docx、xls、xlsx、图片等多种格式，理论上有这一种加载器就能满足99%的企业需求了。



更何况还免费，真香！

![image\.png](assets/46ac25a499d52942-image%204.png)







##### **基于LangChain**

基于SDK方式虽然可以读取到图片，但输出格式只是普通文本。如果你的项目是基于LangChain，后续就需要我们自己把markdown封装为LangChain的Document\.



所以，如果你的PDF不包含图片，或者图片中不包含重要信息，完全可以直接使用MinerU官方提供的LangChain版本SDK，解析完成后直接得到LangChain的Document对象。



首先，同样是安装依赖：

```Plain Text
uv add langchain-mineru
```



接着，需要将MinerU的API Token配置到你的\.env文件，key必须是 MINERU\_TOKEN:

```Plain Text
MINERU_TOKEN=M1MTIifQ.eyJqdGkiOiI5.dwadax
```



###### 2\.1\.3\.5\.1\.基本用法

然后就可以用代码调用了：

```Python
from langchain_mineru import MinerULoader

*# 初始化客户端*
loader = MinerULoader(
    source="./resources/贵州茅台研报.pdf",
    mode="flash" *# 可选: flash 、 precision*
)
*# 解析文档，返回值直接是LangChain的 Document集合*
docs = loader.load()

print(docs[0].metadata) *# 元数据*
# print(docs[0].page_content) *# 文档内容*

*# 写到本地看看*
with open("./resources/output/r1.md", "w", encoding="utf-8") as f:
    f.write(docs[0].page_content)
```



###### OCR功能

对于扫描件类型的PDF，MinerU处理起来也毫不费力，只需要把OCR参数改为True即可：

```Python
from langchain_mineru import MinerULoader

*# 初始化客户端*
loader = MinerULoader(
    source="./resources/small_ocr.pdf",
    mode="precision",
    ocr= True
)
*# 解析文档，返回值直接是LangChain的 Document集合*
docs = loader.load()

print(docs[0].metadata) *# 元数据*
print(docs[0].page_content) *# 文档内容*

*# 写到本地看看*
with open("./resources/output/r2.md", "w", encoding="utf-8") as f:
    f.write(docs[0].page_content)
```

## 相关资料

- [构建知识库（旧）](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/%E6%9E%84%E5%BB%BA%E7%9F%A5%E8%AF%86%E5%BA%93%EF%BC%88%E6%97%A7%EF%BC%89.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
