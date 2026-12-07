# 39 连接MCPServer

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第3节. MCP; lines: 99-504 -->

> 来源：[第3节. MCP](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC3%E8%8A%82.%20MCP/%E7%AC%AC3%E8%8A%82.%20MCP.md)，导出文件第 99—504 行。

## 连接外部MCP服务



很多提供云服务的公司都提供了MCP服务，例如：

- Amap Maps : 高德地图提供的MCP

- Filesystem : 可以操作文件系统的MCP

- Time : 查询当前时间的MCP服务

- Kiwi : 查询航班、预定航班的MCP服务

- \.\.\.



大家可以在https://mcp\.so/zh/搜索各种MCP服务（国际的比较多）：

[https://mcp.so/zh/](https://mcp.so/zh/)



也可以在魔塔社区搜索MCP服务（国产的比较多）：

[https://modelscope.cn/mcp](https://modelscope.cn/mcp)





找好自己想要使用的MCP服务后，就可以用LangChain来对接了。



首先，我们需要安装LangChain的MCP client依赖库:

```Plain Text
uv add langchain-mcp-adapters
```



接下来，就可以用LangChain对接MCP服务，获取其提供的工具，创建Agent了。



接下来，我们以两个MCP服务为例来介绍LangChain对接MCP服务的方式：

- Time MCP ：基于stdio通信

- Kiwi MCP : 基于Streamable http通信



### Time MCP服务

Time是一个提供时间和时区转换功能的MCP服务。此服务使LLM能够获取当前时间信息，并使用 IANA 时区名称执行时区转换，同时具备自动检测系统时区的功能。

查看Time MCP的介绍页面，可以看到其介绍，以及集成方式：

[https://mcp.so/zh/server/time/modelcontextprotocol](https://mcp.so/zh/server/time/modelcontextprotocol)

![image\.png](assets/b76f9a5333f4cd3b-image%202.png)



需要注意的是，Time MCP是基于**stdio**的通信方式，也就是把这个MCP服务的脚本下载到本地，然后作为一个子进程运行。

其中，MCP脚本下载的方式取决于配置中的`command`，常见的有两种：

- `npx` : 基于node\.js的包管理工具

- `uvx` : 基于uv\(python的uv工具\)的包管理工具

因此，你的本地环境必须支持npx、uvx命令



另外，在LangChain中除了基本的服务器配置，还必须设置一个`transport`参数，指定MCP服务的通信方式，有两个可选值：

- `stdio`

- `http`或者`streamable_http`



与标准的mcp参数相比，LangChain的配置存在一些差异：

```JSON
{
  "mcpServers": {
    "time": {
      "command": "uvx",
      "args": [
        "mcp-server-time",
        "--local-timezone=America"
      ]
    }
  }
}

```

```JSON
client = MultiServerMCPClient(
    {
        "time": {
            "transport": "stdio",
            "command": "uvx",
            "args": [
                "mcp-server-time",
                "--local-timezone=A"
              ]
        }
    }
)
```





**注意**：如果是在**Notebook**运行，可能出现事件循环错误，需要加一段判断逻辑：

```Python
import sys
import asyncio

*# Fix for Windows issues in Jupyter notebooks*
if sys.platform == "win32":
    *# 1. Use ProactorEventLoop for subprocess support*
*    *if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    *# 2. Redirect stderr to avoid fileno() error when launching MCP servers*
*    *if "ipykernel" in sys.modules:
        sys.stderr = sys.__stderr__
```



示例代码（**以下代码必须在Notebook中运行**）：

```Python
*# 1.加载环境变量*
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

*# 2.初始化模型*
model = init_chat_model(
    model="deepseek-v4-flash",
    extra_body={"thinking": {"type": "disabled"}}
)

*# 3.定义工具，用MCP获取工具*
*# 3.1.定义mcp client*
client = MultiServerMCPClient(
    {
        "time": {
            "transport": "stdio",
            "command": "uvx",
            "args": [
                "mcp-server-time",
                "--local-timezone=Asia/Shanghai"
            ]
        }
    }
)

*# 3.2.用client拉取tool*
*# 注意MultiServerMCPClient是异步的，结果都是协程对象，需要await*
tools = await client.get_tools()


*# 4.创建Agent，绑定模型和工具*
agent = create_agent(
    model=model,
    tools=tools
)

*# 5.由于MCP的Tool是异步的，所以必须用ainvoke调用Agent，是异步调用*
response = await agent.ainvoke(
    {"messages": [HumanMessage("现在是什么时间")]}
)
print(response)
```

结果：

```JSON
================================ Human Message =================================

现在几点了？
================================== Ai Message ==================================

好的，我先获取一下当前的时间。
Tool Calls:
  get_current_time (call_00_LEeOqXUsKTiAo4abwEjn6951)
 Call ID: call_00_LEeOqXUsKTiAo4abwEjn6951
  Args:
    timezone: Asia/Shanghai
================================= Tool Message =================================
Name: get_current_time

[{'type': 'text', 'text': '{\n  "timezone": "Asia/Shanghai",\n  "datetime": "2026-05-12T10:47:13+08:00",\n  "day_of_week": "Tuesday",\n  "is_dst": false\n}', 'id': 'lc_ccf2b9d8-76e4-491e-839a-e3a1d703f7b8'}]
================================== Ai Message ==================================

现在是 **2026年5月12日 星期二 上午10:47**（北京时间，UTC+8）。
```



### Kiwi MCP服务

Kiwi Travel MCP 将 Kiwi\.com 的航班搜索功能直接引入到 AI 对话中。支持单程/往返、灵活日期、多名乘客以及所有舱位等级。

**注意**：

- Kiwi服务是基于http的通信方式，也就是说MCP client通过发送http请求与MCP server交互，在国内访问存在较大网络延迟。

- 通常这类外部的MCP服务都是需要收费的，需要申请API key才能使用，而Kiwi是仅有的免费航班搜索服务

查看Kiwi介绍页，可以找到它的使用方式：

[https://mcp.so/zh/server/kiwi-travel-mcp/Vytautas%20Dargis](https://mcp.so/zh/server/kiwi-travel-mcp/Vytautas%20Dargis)

![image\.png](assets/5c9c40f7adaf1219-image.png)



示例代码：

```Python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

*# 连接Kiwi MCP服务器*
client = MultiServerMCPClient(
    {
        "kiwi-com-flight-search": {
            "transport": "http",
            "url": "https://mcp.kiwi.com"
        }
    }
)

*# 注意MultiServerMCPClient是异步的，结果都是协程对象，需要await*
tools = await client.get_tools()


agent = create_agent(
    model="deepseek-chat",
    tools=tools,
    system_prompt="You are a travel agent. Help user find best flights. No follow up questions. If the user uses Chinese, use zh-cn as the locale value."
)

response = await agent.ainvoke({
    "messages": [HumanMessage("查一下2026年5月15日晚上从北京飞杭州的航班。")]
})

for message in response["messages"]:
    message.pretty_print()
```



**注意**：由于Kiwi中有地域参数（locale），但Tool描述中没说清楚，中文有两种：zh\-cn,zh\-tw，需要在系统提示词中说明，否则AI默认会传入zh，导致报错。



结果：

```JSON
================================ Human Message =================================

查一下2026年5月15日晚上从北京飞杭州的航班。
================================== Ai Message ==================================

好的，我来查一下2026年5月15日从北京飞杭州的航班。
Tool Calls:
  search-flight (call_00_pRivmQypfxROSByOOncn2383)
 Call ID: call_00_pRivmQypfxROSByOOncn2383
  Args:
    flyFrom: 北京
    flyTo: 杭州
    departureDate: 15/05/2026
    locale: zh-cn
    curr: CNY
================================= Tool Message =================================
Name: search-flight

[{'type': 'text', 'text': '[\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-14T18:35:00.000Z",\n      "local": "2026-05-15T02:35:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T06:40:00.000Z",\n      "local": "2026-05-15T14:40:00.000"\n    },\n    "totalDurationInSeconds": 43500,\n    "durationInSeconds": 43500,\n    "price": 2064,\n    "deepLink": "https://on.kiwi.com/R6Qfim",\n    "currency": "CNY",\n    "layovers": [\n      {\n        "at": "HKG",\n        "city": "Hong Kong",\n        "cityCode": "HKG",\n        "arrival": {\n          "utc": "2026-05-14T22:10:00.000Z",\n          "local": "2026-05-15T06:10:00.000"\n        },\n        "departure": {\n          "utc": "2026-05-15T04:15:00.000Z",\n          "local": "2026-05-15T12:15:00.000"\n        }\n      }\n    ]\n  },\n  {\n    "flyFrom": "PEK",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-14T23:00:00.000Z",\n      "local": "2026-05-15T07:00:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T01:20:00.000Z",\n      "local": "2026-05-15T09:20:00.000"\n    },\n    "totalDurationInSeconds": 8400,\n    "durationInSeconds": 8400,\n    "price": 2855,\n    "deepLink": "https://on.kiwi.com/gk6lb3",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-14T23:25:00.000Z",\n      "local": "2026-05-15T07:25:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T01:25:00.000Z",\n      "local": "2026-05-15T09:25:00.000"\n    },\n    "totalDurationInSeconds": 7200,\n    "durationInSeconds": 7200,\n    "price": 2997,\n    "deepLink": "https://on.kiwi.com/TaY2gW",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-14T23:30:00.000Z",\n      "local": "2026-05-15T07:30:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T01:30:00.000Z",\n      "local": "2026-05-15T09:30:00.000"\n    },\n    "totalDurationInSeconds": 7200,\n    "durationInSeconds": 7200,\n    "price": 2577,\n    "deepLink": "https://on.kiwi.com/8LKN8m",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PEK",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-14T23:55:00.000Z",\n      "local": "2026-05-15T07:55:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T02:15:00.000Z",\n      "local": "2026-05-15T10:15:00.000"\n    },\n    "totalDurationInSeconds": 8400,\n    "durationInSeconds": 8400,\n    "price": 2855,\n    "deepLink": "https://on.kiwi.com/tXsAO2",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T00:55:00.000Z",\n      "local": "2026-05-15T08:55:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T03:05:00.000Z",\n      "local": "2026-05-15T11:05:00.000"\n    },\n    "totalDurationInSeconds": 7800,\n    "durationInSeconds": 7800,\n    "price": 2567,\n    "deepLink": "https://on.kiwi.com/g1E8T1",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T01:15:00.000Z",\n      "local": "2026-05-15T09:15:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T03:15:00.000Z",\n      "local": "2026-05-15T11:15:00.000"\n    },\n    "totalDurationInSeconds": 7200,\n    "durationInSeconds": 7200,\n    "price": 2577,\n    "deepLink": "https://on.kiwi.com/MBY1DT",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T01:45:00.000Z",\n      "local": "2026-05-15T09:45:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T03:55:00.000Z",\n      "local": "2026-05-15T11:55:00.000"\n    },\n    "totalDurationInSeconds": 7800,\n    "durationInSeconds": 7800,\n    "price": 2567,\n    "deepLink": "https://on.kiwi.com/kxuUqk",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T03:00:00.000Z",\n      "local": "2026-05-15T11:00:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T05:00:00.000Z",\n      "local": "2026-05-15T13:00:00.000"\n    },\n    "totalDurationInSeconds": 7200,\n    "durationInSeconds": 7200,\n    "price": 2577,\n    "deepLink": "https://on.kiwi.com/TEGUnO",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PEK",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T03:55:00.000Z",\n      "local": "2026-05-15T11:55:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T06:15:00.000Z",\n      "local": "2026-05-15T14:15:00.000"\n    },\n    "totalDurationInSeconds": 8400,\n    "durationInSeconds": 8400,\n    "price": 2855,\n    "deepLink": "https://on.kiwi.com/JVoG0m",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T07:55:00.000Z",\n      "local": "2026-05-15T15:55:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T10:15:00.000Z",\n      "local": "2026-05-15T18:15:00.000"\n    },\n    "totalDurationInSeconds": 8400,\n    "durationInSeconds": 8400,\n    "price": 2567,\n    "deepLink": "https://on.kiwi.com/mzeQCO",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PEK",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T10:00:00.000Z",\n      "local": "2026-05-15T18:00:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T12:10:00.000Z",\n      "local": "2026-05-15T20:10:00.000"\n    },\n    "totalDurationInSeconds": 7800,\n    "durationInSeconds": 7800,\n    "price": 2855,\n    "deepLink": "https://on.kiwi.com/OdRGgW",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PKX",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T13:25:00.000Z",\n      "local": "2026-05-15T21:25:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T15:40:00.000Z",\n      "local": "2026-05-15T23:40:00.000"\n    },\n    "totalDurationInSeconds": 8100,\n    "durationInSeconds": 8100,\n    "price": 2567,\n    "deepLink": "https://on.kiwi.com/he76C4",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PEK",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T13:25:00.000Z",\n      "local": "2026-05-15T21:25:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T15:35:00.000Z",\n      "local": "2026-05-15T23:35:00.000"\n    },\n    "totalDurationInSeconds": 7800,\n    "durationInSeconds": 7800,\n    "price": 2855,\n    "deepLink": "https://on.kiwi.com/fpJyFp",\n    "currency": "CNY"\n  },\n  {\n    "flyFrom": "PEK",\n    "flyTo": "HGH",\n    "cityFrom": "Beijing",\n    "cityTo": "Hangzhou",\n    "departure": {\n      "utc": "2026-05-15T14:05:00.000Z",\n      "local": "2026-05-15T22:05:00.000"\n    },\n    "arrival": {\n      "utc": "2026-05-15T16:25:00.000Z",\n      "local": "2026-05-16T00:25:00.000"\n    },\n    "totalDurationInSeconds": 8400,\n    "durationInSeconds": 8400,\n    "price": 2855,\n    "deepLink": "https://on.kiwi.com/RHEvxA",\n    "currency": "CNY"\n  }\n]', 'id': 'lc_dfcd0ae5-f9b9-4a9c-b477-4f0a3e01078c'}]
================================== Ai Message ==================================

好的！以下是2026年5月15日（周五）从北京飞往杭州的航班信息。由于您说"晚上"，我特别筛选了下午到晚间出发的航班为您整理如下：

---

### 🌟 最便宜航班（性价比之选）

| 航线 | 时间 | 舱位 | 价格 | 预订链接 |
|------|------|------|:----:|:--------:|
| 北京大兴 PKX → 杭州 HGH（经香港转机） | **05/15 02:35 → 14:40**（12h 05m） | 经济舱 | **¥2,064** | [预订](https://on.kiwi.com/R6Qfim) |

### ⚡ 最短飞行（直飞最快）

| 航线 | 时间 | 舱位 | 价格 | 预订链接 |
|------|------|------|:----:|:--------:|
| 北京大兴 PKX → 杭州 HGH（直飞） | **05/15 07:25 → 09:25**（2h 00m） | 经济舱 | ¥2,997 | [预订](https://on.kiwi.com/TaY2gW) |
| 北京大兴 PKX → 杭州 HGH（直飞） | **05/15 07:30 → 09:30**（2h 00m） | 经济舱 | **¥2,577** | [预订](https://on.kiwi.com/8LKN8m) |
| 北京大兴 PKX → 杭州 HGH（直飞） | **05/15 09:15 → 11:15**（2h 00m） | 经济舱 | **¥2,577** | [预订](https://on.kiwi.com/MBY1DT) |
| 北京大兴 PKX → 杭州 HGH（直飞） | **05/15 11:00 → 13:00**（2h 00m） | 经济舱 | **¥2,577** | [预订](https://on.kiwi.com/TEGUnO) |

### ✈️ 其他可选航班（晚间出发）

| 航线 | 时间 | 舱位 | 价格 | 预订链接 |
|------|------|------|:----:|:--------:|
| 北京首都 PEK → 杭州 HGH（直飞） | **05/15 07:00 → 09:20**（2h 20m） | 经济舱 | ¥2,855 | [预订](https://on.kiwi.com/gk6lb3) |
| 北京首都 PEK → 杭州 HGH（直飞） | **05/15 07:55 → 10:15**（2h 20m） | 经济舱 | ¥2,855 | [预订](https://on.kiwi.com/tXsAO2) |
| 北京大兴 PKX → 杭州 HGH（直飞） | **05/15 08:55 → 11:05**（2h 10m） | 经济舱 | **¥2,567** | [预订](https://on.kiwi.com/g1E8T1) |
| 北京大兴 PKX → 杭州 HGH（直飞） | **05/15 09:45 → 11:55**（2h 10m） | 经济舱 | **¥2,567** | [预订](https://on.kiwi.com/kxuUqk) |
| 北京首都 PEK → 杭州 HGH（直飞） | **05/15 11:55 → 14:15**（2h 20m） | 经济舱 | ¥2,855 | [预订](https://on.kiwi.com/JVoG0m) |
| 北京大兴 PKX → 杭州 HGH（直飞） | **05/15 15:55 → 18:15**（2h 20m） | 经济舱 | **¥2,567** | [预订](https://on.kiwi.com/mzeQCO) |
| 北京首都 PEK → 杭州 HGH（直飞） | **05/15 18:00 → 20:10**（2h 10m） | 经济舱 | ¥2,855 | [预订](https://on.kiwi.com/OdRGgW) |
| 北京大兴 PKX → 杭州 HGH（直飞） | **05/15 21:25 → 23:40**（2h 15m） | 经济舱 | **¥2,567** | [预订](https://on.kiwi.com/he76C4) |
| 北京首都 PEK → 杭州 HGH（直飞） | **05/15 21:25 → 23:35**（2h 10m） | 经济舱 | ¥2,855 | [预订](https://on.kiwi.com/fpJyFp) |
| 北京首都 PEK → 杭州 HGH（直飞） | **05/15 22:05 → 00:25**（2h 20m） | 经济舱 | ¥2,855 | [预订](https://on.kiwi.com/RHEvxA) |

---

### 💡 推荐总结

- **💰 最便宜**：经香港转机的航班仅 **¥2,064**，但耗时较长（约12小时）
- **⚡ 最快**：大兴机场直飞仅需 **2小时**，价格 **¥2,577起**（如07:30出发的航班）
- **🌟 最佳推荐**：如果您想要晚上出发，推荐 **大兴 PKX 21:25→23:40（¥2,567）** 或 **首都 PEK 21:25→23:35（¥2,855）**，都是晚间直飞，到了杭州直接休息！

祝您旅途愉快！🎉 说到杭州，你知道吗？**杭州西湖在2011年被列入世界文化遗产，而著名的"断桥"其实从不断，只是因为冬雪消融时远看桥面像断了一样而得名哦！** 🏔️🌉
```





**说明**：Kiwi更擅长搜索国际航班，如果是国内航班更建议大家基于携程官方API开发Tool来实现航班搜索。



另外，有一个替代的国内航班查询MCP服务，地址是：https://mcp\.variflight\.com/



不过这个服务是收费的，而且价格比较贵，即便是优惠过后也需要0\.1元/次。



使用步骤是：

- 注册账号

- 申请API Key

- 接入MCP

代码示例：

```Python
from langchain_mcp_adapters.client import MultiServerMCPClient

*# 连接Kiwi MCP服务器*
client = MultiServerMCPClient(
    {
        "VariFlight-Aviation": {
            "transport": "http",
            "url": "https://ai.variflight.com/servers/aviation/mcp/?api_key=您在飞友AI开放平台申请的Key"
        }
    }
)

tools = await client.get_tools()

agent = create_agent(
    model="deepseek-chat",
    tools=tools,
    system_prompt="You are a travel agent. Help user find best flights. No follow up questions."
)

response = await agent.ainvoke({
    "messages": [HumanMessage("查一下2026年5月15日晚上从北京飞杭州的航班。")]
})

for message in response["messages"]:
    message.pretty_print()
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
