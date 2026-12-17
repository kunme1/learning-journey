# 53 Ollama平台 · 练习与复盘

2026 年 12 月 13 日整理（北京时间） · 相关问答记录于 12 月 12 日 · [原课节笔记](53%20Ollama%E5%B9%B3%E5%8F%B0.md) · [原脚本（空）](53%20Ollama%E5%B9%B3%E5%8F%B0.py)

## 先分清服务、模型和 Python 客户端

Ollama 负责提供本地服务，`qwen3-embedding:0.6b` 决定本例使用的嵌入模型，`langchain-ollama` 将服务封装为 LangChain 接口。服务能响应、模型已安装、推理可用是三次不同的检查。

| 12 月 12 日记录中的现象 | 当时核对的结果 |
|---|---|
| olama ls 无法识别 | 少写了一个 l。用 where.exe ollama 定位程序，再用 ollama ls 列出模型。 |
| 登录返回 policy_denied | 具体原因未知。该公开模型的本地推理与云账号登录分开检查。 |
| 拉取约 200 MB 后回到 0% | 日志有分片超时与连接重置，7 个断点记录合计为 0 字节。预分配文件的长度不能当作下载完成量。 |
| 改从本地 GGUF 导入 | 历史记录核对了 Q8_0 文件摘要与模型层一致，使用 Modelfile 的 FROM 和 ollama create 注册。此后补齐同版本缺失的 CPU 运行组件。 |
| 怎样判断完成 | 已有记录中单条查询返回 1024 维向量，批量返回 3 条、每条 1024 维。本次未重新下载或启动服务。 |

## 从一条查询到三个候选

下列代码重排了课程 Notebook 第 2、3 格。要求服务可用、模型和依赖均已就绪。保留与原例一致的维度，此处没有向服务发送请求。

```python
from langchain_ollama import OllamaEmbeddings

embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b", dimensions=1024)
texts = ["我要躺平", "我爱工作", "拒绝加班"]
query_vector = embeddings.embed_query("我爱上班")
vectors = embeddings.embed_documents(texts)
print(len(query_vector), len(vectors), [len(v) for v in vectors])
```

**推导输出**　按历史测试应为 `1024 3 [1024, 1024, 1024]`。原名 vector 表意较泛，在与多个候选同时使用时改成 query_vector（查询向量）能减少混淆。这里只更改变量名和输出检查，不改变模型。

## 余弦检索与验证

**补充（参考课程资料）**　Notebook 第 4 格用点积和范数求相似度，保存结果依次约为 0.4095、0.8739、0.4226。下面接续前一段，保留逐条打印的教学目的。先对一维、非空且有限的输入做检查，查询范数只计算一次。

```python
import numpy as np

def unit(vector):
    values = np.asarray(vector, dtype=float)
    length = np.linalg.norm(values)
    if values.ndim != 1 or not np.isfinite(length) or length == 0:
        raise ValueError("需要非零、有限的一维向量")
    return values / length

query = unit(query_vector)
for text, candidate_vector in zip(texts, vectors, strict=True):
    print(text, float(query @ unit(candidate_vector)))
```

`@` 在这里计算两个归一化一维数组的点积。长度不匹配时无法点乘。原代码会对零向量除以零，改写明确报错。归一化会产生数组，不能仅凭减少范数计算就断言整体更快。此处只用小向量离线验证方向一致、正交、反向和非法输入。

**下一步**　先核对第 52 节的排序，然后给同一句查询换一组候选。保留模型、维度、输入与结果，检查语义变化是否符合预期。

## 参考与补漏

对照 [Video2Book 模块 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)（P111–P115）和[复习笔记 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md)，参照[学习者指南的 RAG 部分](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/02-%E5%AD%A6%E4%B9%A0%E8%80%85%E7%AC%94%E8%AE%B0-study-notes/langchain-langgraph/2.%20LangChain_LangGraph_%E5%AE%8C%E6%95%B4%E6%8C%87%E5%8D%97.md)与 Python [模块14](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/textbooks/%E6%A8%A1%E5%9D%9714_%E9%9D%A2%E5%90%91%E5%AF%B9%E8%B1%A1%E5%9F%BA%E7%A1%80%EF%BC%9A%E7%B1%BB%E4%B8%8E%E5%AF%B9%E8%B1%A1%E3%80%81%E5%AE%9E%E4%BE%8B%E6%96%B9%E6%B3%95%E5%8F%8A%E5%B1%9E%E6%80%A7%E4%BD%93%E7%B3%BB_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)、[笔记07](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/notes/%E7%AC%94%E8%AE%B007_%E6%A8%A1%E5%9D%97%E5%8C%96%E7%BB%84%E7%BB%87%E4%B8%8E%E9%9D%A2%E5%90%91%E5%AF%B9%E8%B1%A1%E7%BC%96%E7%A8%8B_%E7%AC%94%E8%AE%B0.md)。本节重点核对了实例方法、嵌入服务和向量比较的边界。两套课程的分集编号独立。

[课程 Notebook · 05.向量化-Ollama](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/05.%E5%90%91%E9%87%8F%E5%8C%96-Ollama.ipynb) 的格号从 1 开始，包含 Markdown 格。配套文件只用于对照，本目录未找到对应的个人 Notebook。原 .py 为 0 字节，没有可修改的原脚本逻辑、命名或性能问题。正文示例单独标注验证范围。
