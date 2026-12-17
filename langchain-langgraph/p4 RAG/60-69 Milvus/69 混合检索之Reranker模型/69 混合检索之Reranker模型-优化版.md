# 69 混合检索之Reranker模型 · 学习笔记

2026 年 12 月 15 日整理（北京时间），依据12 月 14 日重排问答。

[原课节笔记](69%20%E6%B7%B7%E5%90%88%E6%A3%80%E7%B4%A2%E4%B9%8BReranker%E6%A8%A1%E5%9E%8B.md) · [原脚本（0 字节）](69%20%E6%B7%B7%E5%90%88%E6%A3%80%E7%B4%A2%E4%B9%8BReranker%E6%A8%A1%E5%9E%8B.py)。原脚本内无代码可评审。

## Cross-Encoder 给候选正文重新打分

![课件或操作配图 2](assets/5eb25565fb7e3273-image%2027.png)

**原图文字版（5eb25565fb7e3273-image 27.png）**

用户问题进入 Milvus，向量搜索取候选，Model Ranker Function 把问题与候选正文送至外部模型服务，按服务给出的相关性分数重排并返回。

两路召回仍由《08.Milvus》第 29 格构造。第 37–38 格让 `FunctionType.RERANK` 使用 `content`、`provider="ali"` 和 `model_name="gte-rerank-v2"`。`queries=[query]` 提供配对评分的原始问题，召回请求中的 `data=[query]` 用于生成检索向量。每路最多 3 条，最多有 6 个候选条目参与合并，重排之后返回总共最多 2 条。两路重合会减少不同候选的数目。

**错误修复**　SDK 这一段 `create_cross_encoder_ranker(query: str)` 已在内部包装 `[query]`。传入 `[query]` 会导致列表多套一层。按课程 Notebook 第 37–38 格的写法，把原来的调用改成下面这样。该调用还依赖上方课程定义、服务与模型授权。

```python
def cross_encoder_hybrid_search(query: str):
    cross_encoder_ranker = create_cross_encoder_ranker(query)
    hybrid_search(query, cross_encoder_ranker)
```

**输出核对**　第 38 格保存的结果 ID 为 15、16。12 月 14 日记录还按课程 Compose 的 Milvus v3.0.0 查过服务端源码。`shardDelegator.Search` 循环内通过 `conc.Go` 调度子查询，再用 `conc.AwaitAll` 等候。运行完成顺序取决于环境。`hybridSearchReduceOperator` 先接收子查询候选，外部服务再做问题与正文配对。`max_client_batch_size=5` 描述模型调用批大小，与两层 `limit` 分开。查询延迟还包括向量检索、服务调用和模型开销，本轮未做在线性能实验。

原笔记的凭证配置用于已部署的模型服务。这里用 Notebook 核对了传参和保存输出，练习时凭证从环境或私有配置读取。

## 结合标量过滤

![课件或操作配图 5](assets/89d1e1b3a6ac0f56-image%2021.png)

**原图文字版（89d1e1b3a6ac0f56-image 21.png）**

图中请求使用 `chunk like '%red%'` 且 `limit=3`，先按文本条件过滤，再做 ANN，在符合条件的向量中取 Top K。

标准过滤先保留满足条件的记录，再在限定范围内向量检索。SDK 的 `AnnSearchRequest` 接收 `filter`。本地形参可叫 `filter_expr`，表示字符串过滤表达式，并避开内置函数 `filter`。

## LangChain-Milvus 包装

![课件或操作配图 6](assets/bb8e7862d1f26038-image%2018.png)

**原图文字版（bb8e7862d1f26038-image 18.png）**

课程目录图里在 `notebooks/day08` 下框出 `02.LangChain-Milvus.ipynb`，同目录可见 `01.Milvus.ipynb`。已下载副本按章节编号存放。

在《09.LangChain-Milvus》第 1–3 格，先准备带标题元数据的 `Document`，再配置嵌入、BM25 函数和向量字段。第 4 格添加文档后保存了生成的主键列表。

![课件或操作配图 3](assets/716693d8b1ac99af-image%204.png)

**原图文字版（716693d8b1ac99af-image 4.png）**

| 字段 | 类型 |
|---|---|
| text、pk、h1、h2、h3 | VarChar，pk 为主键 |
| dense | FloatVector（1024 维） |
| sparse | SparseFloatVector |

Schema 下方列有 BM25 函数。

![课件或操作配图 1](assets/100fdc05539199a9-image%2034.png)

**原图文字版（100fdc05539199a9-image 34.png）**

数据页显示 `langchain_collection` 的 `text`、主键 `pk`、稠密向量和系统生成的稀疏字段，并可看到标题列。

第 5 格示范按主键删除，保存结果是 `True`。Attu 数据页可用于核对剩余记录。本轮只读课程材料。

![课件或操作配图 4](assets/71b839351f45b350-image%2012.png)

**原图文字版（71b839351f45b350-image 12.png）**

Attu 的数据表以每个文档记录为一行，可以按 `pk` 核对它、正文、稠密值和稀疏字段。

第 6–8 格留下加权、RRF 和带过滤的输出。第 9 格的辅助函数明确接收 `queries: list[str]`，此处在调用端传 `[query]` 合法。第 10–11 格保存了模型重排输出。复习时先打印单路候选 ID，再比较加权、RRF 与模型重排的顺序，能看出变化发生在哪个阶段。

## 参考与补漏

对照 [黑马飞书《Milvus 向量库》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93.md) 的“Cross-Encoder、过滤与 LangChain-Milvus”与 [课程 Notebook《08.Milvus》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/08.Milvus.ipynb)（格号从 1 起，包含 Markdown 格）。另检查 [Video2Book 模块 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md) 和 [Video2Book 复习笔记 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md) 中的数据查询与客服检索流程的前置概念。具体课程 API、权重和重排参数以上述同课材料为依据。另对照 [课程 Notebook《09.LangChain-Milvus》第 3–11 格](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/09.LangChain-Milvus.ipynb)。
