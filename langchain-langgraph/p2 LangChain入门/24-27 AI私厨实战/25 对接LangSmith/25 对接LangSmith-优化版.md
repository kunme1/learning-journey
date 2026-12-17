# 25 对接LangSmith

整理日期 2026-12-10（北京时间）。2026-12-08。

来源　[原笔记](25%20%E5%AF%B9%E6%8E%A5LangSmith.md) · [原练习](25%20%E5%AF%B9%E6%8E%A5LangSmith.py)。

同目录原练习为空。代码和结果依据原笔记及下列 Notebook 的保存证据。
> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节. Agent入门实战（AI私厨）; lines: 438-681 -->

> 来源：[第2节. Agent入门实战（AI私厨）](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82.%20Agent%E5%85%A5%E9%97%A8%E5%AE%9E%E6%88%98%EF%BC%88AI%E7%A7%81%E5%8E%A8%EF%BC%89/%E7%AC%AC2%E8%8A%82.%20Agent%E5%85%A5%E9%97%A8%E5%AE%9E%E6%88%98%EF%BC%88AI%E7%A7%81%E5%8E%A8%EF%BC%89.md)，导出文件第 438—681 行。

## LangSmith联调测试

LangChain的Agent底层是基于LangGraph实现的，而LangGraph提供了完整的后端部署功能，自带非常完善的API接口，无需我们额外处理。

同时，LangChain还提供了基于LangSmith的GUI控制台实现Agent的调试、监控、一键部署。



接下来我们就看看如何利用LangGraph在本地部署测试我们的Agent，并通过LangSmith做测试。



### 配置LangSmith

LangSmith提供了对Agent的GUI管理界面，而且还支持一键云部署功能。通常在测试阶段，建议大家在Agent中引入Simth，方便做测试和调试。



首先，我们要注册LangSmith，开通服务，生成API\_KEY。



注册地址：

[https://smith.langchain.com/](https://smith.langchain.com/)


![第 25 节配图 89435f50db8a8cd1-image 29.png](assets/89435f50db8a8cd1-image%2029.png)

**图中文字（89435f50db8a8cd1-image 29.png）**

LangSmith 注册页先选数据地区，再通过邮箱或第三方账号进入。






注册成功后，登录，进入控制台，找到settings：


![第 25 节配图 56c80a756affef38-image 11.png](assets/56c80a756affef38-image%2011.png)

**图中文字（56c80a756affef38-image 11.png）**

左下角 Settings，首页 Tracing 表含项目、最新运行、错误率和时延。


在settings页面找到API Keys菜单，创建自己的API\_KEY：


![第 25 节配图 959dd13550c29ac3-image 7.png](assets/959dd13550c29ac3-image%207.png)

**图中文字（959dd13550c29ac3-image 7.png）**

Access and Security → API Keys，显示遮蔽片段及创建按钮。


千万要记住自己的API\_KEY，不要弄丢了。



接着，我们无需额外安装依赖，只需要在项目的\.env文件中添加配置即可：

```Properties
*# deepseek*
DEEPSEEK_API_KEY=sk-************************************
*# aliyun dashscope*
DASHSCOPE_API_KEY=sk-****************************************
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

*# web_search引擎*
TAVILY_API_KEY=*******************************************

*# langsmith*
LANGSMITH_API_KEY=*******************************************
LANGSMITH_TRACING=true
# project name
LANGSMITH_PROJECT=lc-course
```



### 开发Agent

首先，我们把刚才的代码集中到一个py文件中：


![第 25 节配图 d4d87b85668787e4-image 27.png](assets/d4d87b85668787e4-image%2027.png)

**图中文字（d4d87b85668787e4-image 27.png）**

IDE 树中的 app/agents/personal_chief.py 是 Agent 入口。


代码如下：

```Python
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
import os

*# 1.加载环境变量*
from dotenv import load_dotenv
load_dotenv()

*# 2.web搜索工具，使用tavily作为web搜索工具*
web_search = TavilySearch(
    max_results=5,
    topic="general"
)

*# 3.多模态模型*
model = init_chat_model(
    model="qwen3.5-plus",  *# 模型名称，这里选择qwen3.5-plus，这是一个多模态模型，支持图片、文本、音频、视频*
*    *model_provider="openai",
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    api_key=os.getenv("DASHSCOPE_API_KEY")
)

*# 4.Agent系统提示词*
system_prompt = """
你是一名私人厨师。收到用户提供的食材照片或清单后，请按以下流程操作：
1.识别和评估食材：若用户提供照片，首先辨识所有可见食材。基于食材的外观状态，评估其新鲜度与可用量，整理出一份“当前可用食材清单”。
2.智能食谱检索：优先调用 web_search 工具，以“可用食材清单”为核心关键词，查找可行菜谱。
3.多维度评估与排序：从营养价值和制作难度两个维度对检索到的候选食谱进行量化打分，并根据得分排序，制作简单且营养丰富的排名靠前。
4.结构化方案输出：把排序后的食谱整理为一份结构清晰的建议报告，要包含食谱信息、得分、推荐理由、食谱的参考图片，帮助用户快速做出决策。

请严格按照流程，优先调用 web_search 工具搜索食谱，搜索不到的情况下才能自己发挥。
"""

*# 5.创建Agent*
agent = create_agent(
    model=model,  *# 模型*
*    *tools=[web_search],  *# 工具*
*    *system_prompt=system_prompt  *# 系统提示词*
)
```



**注意**：

- LangGraph会自动托管Agent的记忆，因此代码中**不用自己添加checkpointer！**

- LangGraph**自带Restful的API接口**，我们只要定义好Agent就可以，其它不用管



### 本地部署

我们使用LangGraph命令行在本地部署，所以要先安装LangGraph的依赖。



使用uv安装：

```Bash
uv add langgraph-cli[inmem]
```



然后，在项目根目录添加一个langgraph配置文件：


![第 25 节配图 8613c7ed413caecc-image 28.png](assets/8613c7ed413caecc-image%2028.png)

**图中文字（8613c7ed413caecc-image 28.png）**

项目内 langgraph.json 与依赖文件同级。


添加下面的内容：

```JSON
{
    "dependencies": ["."],
    "graphs": {
        "chief_agent": "./app/agents/personal_chief.py:agent"
    },
    "env": ".env"
}
```

注意：其中的`agent`配置格式为：

```JSON
[Agent文件路径]:[Agent变量名]
```

例如，在我们的配置中：

- `./app/agents/personal_chief.py`：就是文件路径

- `agent`：就是文件中定义的Agent名字





最后，打开Pycharm终端：


![第 25 节配图 f4c9e9e41818daca-image 10.png](assets/f4c9e9e41818daca-image%2010.png)

**图中文字（f4c9e9e41818daca-image 10.png）**

编辑器展示 dependencies、graphs、env 三个字段。




使用LangGraph命令本地部署Agent：

```Bash
uv run langgraph dev
```

效果：


![第 25 节配图 c2b006b9ce34b8a6-image 5.png](assets/c2b006b9ce34b8a6-image%205.png)

**图中文字（c2b006b9ce34b8a6-image 5.png）**

uv run langgraph dev 输出本机 API、Studio 和 API Docs 链接，之后还应核对启动与健康日志。


看到这个，说明你的Agent已经在本地部署成功了！！

LangGraph提供了基于RestFull的完整的服务端API接口，可以访问http://127\.0\.0\.1:2024/docs查看。接下来，你就可以自己开发前端，与这些接口对接了。。





当然，LangGraph也支持Docker部署方案，可参考以下链接：

[https://docs.langchain.com/langsmith/deploy-with-control-plane#step-2-build-docker-image](https://docs.langchain.com/langsmith/deploy-with-control-plane#step-2-build-docker-image)






**补充（参考课程资料）**　排查分配置加载、本地运行、云端 trace。当前快照的 env 指向 ../.env；chief_agent 指向 app/agents/personal_chief.py 的 agent。此前 FileNotFoundError 伴随 Failed to fetch。服务起来后还要核对 LANGSMITH_TRACING=true、项目和工作区。历史记录中 tracer 在 os.getcwd 被阻塞检测拦截，开发服用 --allow-blocking 重启后，一次测试同时在云端和 Studio 找到 trace。参数只对应当时的本地开发排查。

### LangSmith Studio测试

由于我们部署时配置了LangSmith，所以可以直接访问LangSmith提供的调试GUI界面：

https://smith\.langchain\.com/studio/?baseUrl=http://127\.0\.0\.1:2024



这里可以非常方便的调试我们的Agent，查看我们Agent的运行细节：


![第 25 节配图 1630fe3b551b2266-image 40.png](assets/1630fe3b551b2266-image%2040.png)

**图中文字（1630fe3b551b2266-image 40.png）**

课程 Studio Chat 空白页含上传及 Show tool calls。记录中的新界面改用加号按钮和 Tool activity 卡片。


可以直接在界面中测试：


![第 25 节配图 59d148eea17acc3e-image 17.png](assets/59d148eea17acc3e-image%2017.png)

**图中文字（59d148eea17acc3e-image 17.png）**

上传 food2.png 后，示例回复含三文鱼烤蔬菜等食谱。




也可以查看详细的调用过程：


![第 25 节配图 af111c02bbed848a-image 1.png](assets/af111c02bbed848a-image%201.png)

**图中文字（af111c02bbed848a-image 1.png）**

Graph 图显示 start、model、tools、end，右栏展开 web_search 查询和结果字段。






同时，LangSmith还提供了一键云部署功能，可以把Agent部署到云端：


![第 25 节配图 0eeb7e950f7cb815-image 19.png](assets/0eeb7e950f7cb815-image%2019.png)

**图中文字（0eeb7e950f7cb815-image 19.png）**

Deployments 页面展示课程当时的升级入口。


但是要需要缴付昂贵的费用。。



所以，建议只在Agent测试阶段使用LangSmith吧\~

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->

## 当前本地配置快照

~~~json
{
    "dependencies": ["."],
    "graphs":{
        "chief_agent": "./app/agents/personal_chief.py:agent"
    },
    "env": "../.env"
}
~~~

Graph → Trace 可对同一次调用查询运行。课堂截图的 Connected 或工具按钮位置取决于界面版本。日志中的 402 出自模型服务，通过终端或线程 tasks.error 判断。历史私厨脚本只构建或导出 agent 时，真正执行来自 Studio 发起的调用。

## 参考与补漏

本次核对主题为LangSmith 可观测性及工具回合。Video2Book 是独立整理来源，分集和本地课节编号可能不同。

- 模块 02　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B002_%E5%8F%AF%E8%A7%82%E6%B5%8B%E6%80%A7%E6%8F%90%E7%A4%BA%E8%AF%8D%E5%B7%A5%E7%A8%8B%E4%B8%8E%E5%B7%A5%E5%85%B7%E8%B0%83%E5%BA%A6_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9702_%E5%8F%AF%E8%A7%82%E6%B5%8B%E6%80%A7%E3%80%81%E6%8F%90%E7%A4%BA%E8%AF%8D%E5%B7%A5%E7%A8%8B%E4%B8%8E%E5%B7%A5%E5%85%B7%E8%B0%83%E5%BA%A6%E4%BD%93%E7%B3%BB_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- 模块 03　[复习笔记](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B003_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%AC%94%E8%AE%B0.md) · [教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9703_%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA%E6%A8%A1%E5%BC%8F%E4%B8%8E%E6%99%BA%E8%83%BD%E4%BD%93%E6%A0%B8%E5%BF%83%E6%9E%84%E5%BB%BA_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)
- [2.7_实战.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC2%E7%AB%A0-LangChain%E5%85%A5%E9%97%A8/2.7_%E5%AE%9E%E6%88%98.ipynb)
- `实战(AI私厨)-1.ipynb`（本地练习）
- [应用结构](https://docs.langchain.com/langsmith/application-structure)
- [LangGraph 追踪](https://docs.langchain.com/langsmith/trace-with-langgraph)
