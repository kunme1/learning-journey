# 66 Search实现稠密和稀疏检索 · 学习笔记

2026 年 12 月 15 日整理（北京时间），依据12 月 14 日检索问答。

[原课节笔记](66%20Search%E5%AE%9E%E7%8E%B0%E7%A8%A0%E5%AF%86%E5%92%8C%E7%A8%80%E7%96%8F%E6%A3%80%E7%B4%A2.md) · [原脚本（0 字节）](66%20Search%E5%AE%9E%E7%8E%B0%E7%A8%A0%E5%AF%86%E5%92%8C%E7%A8%80%E7%96%8F%E6%A3%80%E7%B4%A2.py)。原脚本内无代码可评审。

## 单路检索的参数

先选向量字段，再选查询输入和返回范围。使用服务端 Embedding 或 BM25 函数的课例将原始问题包装为 `data=[query]`，在本地先得出稠密向量的写法则传 `data=[query_vector]`。`limit=3` 是每个查询最多返回 3 条。

![课件或操作配图 1](assets/49c8ef9eb7abc1cf-image%205.png)

**原图文字版（49c8ef9eb7abc1cf-image 5.png）**

IVF 示意先聚类，给每个簇找一个质心，并建立“质心 → 簇内向量”映射。查询时先对比各簇质心，找近簇，再在取回的候选向量中算相似度。

| 参数 | 本课作用 |
|---|---|
| `anns_field` | `dense` 或 `sparse`，选择要检索的字段 |
| `data` | 查询列表，元素类型取决于字段和向量化方式 |
| `output_fields` | 请求附带 `h2`、`content` 等字段 |
| `search_params` | 同度量及索引相关。课例展示 `IVF_FLAT` 的 `nprobe`，它决定搜索多少个簇 |
| `limit` | 最终最多返回多少条，每个查询分别计算 |

## 语义与专名案例

Notebook《08.Milvus》第 21–23 格是稠密检索，第 25–27 格是稀疏检索。比较“教育的负面作用是什么”和“给教师的建议是谁写的”时，观察 `id`、正文与分数。COSINE 和 BM25 分值的尺度不同，应用到混合检索前需统一处理。

**补充（12 月 14 日实测记录）**　第 22 格保存的稠密输出只有 `id=15`。记录中本机查到 61 条、普通查询见 21 个不同 ID。用库里 `id=15` 已存向量复查，`limit=3` 只有 15，`limit=10` 得 15、11、2、5。该数据里重复主键占用候选并在返回阶段合并。课程导入每次按同一顺序重新分配 ID，重跑 `insert` 会增加重复记录。需要按稳定主键更新时，再按数据需求用 `upsert`。

**可读性改进**　`result` 可留作整体返回值，循环变量建议 `hits` 与 `hit`，分别表示单个查询的命中列表和一条命中。需要逐条检查时，先让函数返回结果，再在调用处打印。这里沿用 `client`、`collection_name` 和函数输入形状。

```python
def search_dense(query: str):
    return client.search(
        collection_name=collection_name,
        data=[query],
        anns_field="dense",
        limit=3,
        output_fields=["h2", "content"],
    )
```

运行条件是现有 Collection 为 `dense` 配置了服务端文本嵌入，`client` 已连接。建议片段完成语法检查，服务端结果沿用课程与学习记录。

## 参考与补漏

对照 [黑马飞书《Milvus 向量库》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93.md) 的“Search 参数和两类检索”与 [课程 Notebook《08.Milvus》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/08.Milvus.ipynb)（格号从 1 起，包含 Markdown 格）。另检查 [Video2Book 模块 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md) 和 [Video2Book 复习笔记 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md) 中的Milvus 数据查询语言。具体课程 API、权重和重排参数以上述同课材料为依据。
