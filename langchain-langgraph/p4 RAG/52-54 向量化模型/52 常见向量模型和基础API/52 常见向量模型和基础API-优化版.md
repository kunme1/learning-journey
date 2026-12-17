# 52 常见向量模型和基础API · 练习与复盘

2026 年 12 月 13 日整理（北京时间） · 相关问答记录于 12 月 12 日 · [原课节笔记](52%20%E5%B8%B8%E8%A7%81%E5%90%91%E9%87%8F%E6%A8%A1%E5%9E%8B%E5%92%8C%E5%9F%BA%E7%A1%80API.md) · [原脚本（空）](52%20%E5%B8%B8%E8%A7%81%E5%90%91%E9%87%8F%E6%A8%A1%E5%9E%8B%E5%92%8C%E5%9F%BA%E7%A1%80API.py)

## 向量化阶段要保留什么

把文本映射到向量空间后，检索可以比较方向或距离。原笔记的模型表包含 Qwen3-Embedding、Jina 系列、BGE-M3 和 MiniLM 等候选。做选择时分别核对语言、文本长度、输出维度和资源成本。原表里的排行榜与版本数字不直接作为当前选型结论。

**补充（参考课程资料）**　同维度只是比较的必要条件之一。查询与文档还要使用彼此兼容的模型和预处理配置。切换到另一个嵌入空间后应重新计算已有文档向量，保留文本、来源和向量的对应关系。

## 两种输入、两种形状

| 接口 | 输入 | 返回 |
|---|---|---|
| embed_query | 一个问题字符串 | 一条浮点数向量 |
| embed_documents | 多段文本组成的列表 | 每段对应一条向量，外层保留输入顺序 |

配套 Notebook 第 2 格编码“我爱上班”，第 3 格批量编码 3 条候选文本，保存的输出为 3 条、每条 1024 维。第 4 格比较余弦相似度。第 6 格为另一平台示例，保留有弃用警告，未据此判定当前平台配置。下方只使用第 4 格已保存的分数。

## 用分数选中原始文本

余弦相似度等于点积除以两向量长度之积。示例中 [3, 4] 与 [5, 0] 的值为 15 ÷ 25，即 0.6。零向量没有可用方向，应先处理分母为零的情况。分数用于这组候选的相对比较，不能解释为命中概率。

```python
texts = ["我要躺平", "我爱工作", "拒绝加班"]
scores = [0.40952704102474247, 0.8738909040875059, 0.42264466004701556]
pairs = zip(texts, scores, strict=True)
best_text, best_score = max(pairs, key=lambda item: item[1])
print(best_text, round(best_score, 4))
```

**本次复算**　输出 `我爱工作 0.8739`。Python 3.10 及以上可用 strict 检查两组长度。遍历时出现长度不一致会抛出 ValueError。空输入也需单独处理，分数并列时先遇到的元素胜出。

**纠正与补充**　`key` 接收可调用对象或 None。这里的 lambda 是完整的匿名函数，接收一对文本和分数，返回第二项用于比较。max 返回整对数据，最后再解包。省略 key 会先按元组的第一项比较，传整数 1 则无法调用。可用普通函数替代匿名函数。

```python
def get_score(pair):
    return pair[1]
```

第 4 格原有 `for i, v in enumerate(vectors)` 逐条打印相似度。i、v 是合法短变量，较长循环可用 `text`（文本）与 `candidate_vector`（候选向量）直接配对。若只要第一名，用 max 单次遍历，省去完整排序与分数列表，代价是不会逐项打印。未测量速度。

**下一步**　改用全负分、并列分、空输入和长度不一致的数据，先预测结果，再对照第 53 节的实际向量接口。

## 参考与补漏

对照 [Video2Book 模块 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)（P111–P115）和[复习笔记 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md)，参照[学习者指南的 RAG 部分](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/02-%E5%AD%A6%E4%B9%A0%E8%80%85%E7%AC%94%E8%AE%B0-study-notes/langchain-langgraph/2.%20LangChain_LangGraph_%E5%AE%8C%E6%95%B4%E6%8C%87%E5%8D%97.md)与 Python [模块11](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/textbooks/%E6%A8%A1%E5%9D%9711_%E5%87%BD%E6%95%B0%E8%BF%9B%E9%98%B6%EF%BC%9A%E4%BD%9C%E7%94%A8%E5%9F%9F%E3%80%81%E4%BC%A0%E5%8F%82%E6%9C%BA%E5%88%B6%E4%B8%8E%20lambda%20%E5%8C%BF%E5%90%8D%E5%87%BD%E6%95%B0_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)、[笔记06](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/notes/%E7%AC%94%E8%AE%B006_%E5%87%BD%E6%95%B0%E4%BD%93%E7%B3%BB%E4%B8%8E%E7%B1%BB%E5%9E%8B%E6%B3%A8%E8%A7%A3%E4%BD%9C%E7%94%A8%E5%9F%9F%E4%BC%A0%E5%8F%82%E6%9C%BA%E5%88%B6%E4%B8%8E%20lambda_%E7%AC%94%E8%AE%B0.md)。本节重点核对了P68 匿名函数、查询与批量输入的形状。两套课程的分集编号独立。

[课程 Notebook · 05.向量模型](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/05.%E5%90%91%E9%87%8F%E6%A8%A1%E5%9E%8B.ipynb) 的格号从 1 开始，包含 Markdown 格。配套文件只用于对照，本目录未找到对应的个人 Notebook。原 .py 为 0 字节，没有可修改的原脚本逻辑、命名或性能问题。正文示例单独标注验证范围。
