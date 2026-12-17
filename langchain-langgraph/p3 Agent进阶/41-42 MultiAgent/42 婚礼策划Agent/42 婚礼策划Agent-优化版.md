# 42 婚礼策划Agent

整理日期 2026-12-11（北京时间）。历史资料补齐，原学习日期未确认。

来源　[原笔记](42%20%E5%A9%9A%E7%A4%BC%E7%AD%96%E5%88%92Agent.md) · [原练习](42%20%E5%A9%9A%E7%A4%BC%E7%AD%96%E5%88%92Agent.py)。

原目录的 `.py` 为 0 字节占位。

## 案例与需求分析

课件希望协调婚礼场地、航班和歌单。先问清出发地、目的地、宾客人数和音乐风格，再分别委派旅行、场地和歌单任务，最后统一回复。

![婚礼策划 Agent](image.png)

**图中文字（`image.png`）**　User request → Coordinator 主 Agent → Response。下方三条双向边分别连接 `travel_agent`、`venue_agent` 和 `playlist_agent`，代表调用与结果返回。

### 旅行 Agent

[2.4_multi_agent.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.4_multi_agent.ipynb) 第 5–7 格先发现 Kiwi 和 Time 工具，再创建旅行 Agent。Notebook 已用 `streamable_http` 配 Kiwi。第 7 格有历史输出，课件航班日期、价格和链接属于当时的示例快照。

### 场地 Agent

第 9–11 格用 `TavilySearch(max_results=5, topic="general")` 构建搜索工具。场地任务需要目的地与人数，示例结果由本地笔记和保存输出提供，未复核当期价格。

### 歌单 Agent

![课程目录里的 Chinook.db](assets/6b9e55e2f985b52d-image%204.png)

**图中文字（`6b9e55e2f985b52d-image 4.png`）**　旧版课程目录在 `notebooks/第2章-Agent高级/resources` 下含 `Chinook.db`、`agents-loop.png`、`hooks.png`、`mcp-concepts.png`。截图里 Notebook 名为 `2.5_multi_agent.ipynb`，此次对照的现存文件是 `第3章-LangChain高级/2.4_multi_agent.ipynb`。

第 13–16 格用 SQLite 播放列表数据查询，`sqlite:///resources/Chinook.db` 依赖启动目录。实际项目应从配置或已知文件路径构造地址，并把只读任务限制在只读数据库连接。该课程 SQL 片段未执行。

### 主 Agent

第 18 格定义四个状态字段。第 21 格用 `Command(update=...)` 把收集到的字段与正确的 `tool_call_id` 写回状态，第 23 格定义三个委派工具，第 25 格组装协调者，第 27 格保存一次整链响应。

```python
# 原 Notebook 第 21 格返回 Command，原签名声明 -> str
@tool
def update_state(origin: str, destination: str, guest_count: str,
                 genre: str, runtime: ToolRuntime) -> Command:
    """把已确认的婚礼需求写入当前状态。"""
    return Command(update={
        "origin": origin, "destination": destination,
        "guest_count": guest_count, "genre": genre,
        "messages": [ToolMessage("Successfully updated state",
                                 tool_call_id=runtime.tool_call_id)],
    })
```

**建议（静态核对）**　先修正 `update_state` 返回注解，实际仍返回 `Command`。第 23 格直接按键读取有缺字段时的 `KeyError` 风险，提示词里的调用顺序只提供引导。后续可在委派前检查状态完整性，给模型明确的缺项结果。`guest_count` 表示可计数的宾客数，若未来按数值筛选场地，考虑把 schema、工具和调用方一起改为正整数。三项子任务可能独立，测过模型、远端工具和数据库的实际开销后，再决定是否并行。

## 参考与后续练习

对照 [2.4_multi_agent.ipynb](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC3%E7%AB%A0-LangChain%E9%AB%98%E7%BA%A7/2.4_multi_agent.ipynb) 第 3–27 格、[同课 T15 多 Agent 系统设计](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/01-%E5%90%8C%E8%AF%BE%E7%AC%94%E8%AE%B0-AgentByHeiMa/LangChain_Notes/chapter3/T15-%E5%A4%9AAgent%E7%B3%BB%E7%BB%9F%E8%AE%BE%E8%AE%A1.md) 与 [Video2Book LangChain 模块 05 教材](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md) 的分工场景。本节原 `.py` 为空。历史保存的输出用于理解委派顺序，未重跑真实航班、Tavily、模型或数据库。离线练习可以用三个替身验证主 Agent 在状态不全时暂停委派，四项齐全后收到三个可归因的结果。
