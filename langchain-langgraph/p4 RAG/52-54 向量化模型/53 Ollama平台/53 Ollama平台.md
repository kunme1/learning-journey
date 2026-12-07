# 53 Ollama平台

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 1300-1386 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 1300—1386 行。

#### Ollama Embeddings

ollama只是模型服务，关键是你基于ollama部署的模型是什么。



**注意：**

使用Ollama之前一定要启动你的Ollama服务！！！

使用Ollama之前一定要启动你的Ollama服务！！！

使用Ollama之前一定要启动你的Ollama服务！！！



比如，我们采用阿里提供的`qwen3-embedding:0.6b`这个模型，它在小模型中算是效果比较好的一个，不管是Huggingface还是Ollama都支持下载和部署这个模型。



首先，你可以通过命令下载安装这个模型：

```Python
ollama pull qwen3-embedding:0.6b
```



接着，你需要安装LangChain的Ollama依赖：

```Plain Text
uv add langchain-ollama
```

然后就可以使用了：

```Python
from langchain_ollama import OllamaEmbeddings

*# 创建Embedding模型*
ollama_embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",  *# 性价比高的模型*
*    *dimensions=1024  *# 可选：减少维度以节省存储*
)

*# 向量化单条文本*
text = "我爱上班"
vector = ollama_embeddings.embed_query(text)


*# 批量向量化*
texts = ["我要躺平", "我爱工作", "拒绝加班"]
vectors = ollama_embeddings.embed_documents(texts)
print(f"\n批量向量化: {len(vectors)} 条, 维度: {len(vectors[0])}")


print('==============衡量相似度===============')
import numpy as np


def cosine_similarity(vec1, vec2):
    *"""余弦相似度函数"""*
*    *dot = np.dot(vec1, vec2)
    return dot / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

*# 比较向量相似度*
for i, v in enumerate(vectors):
    similarity = cosine_similarity(vector, v)
    print(f"{texts[i]}:", similarity)
```



输出结果：

```Python
Cosine Similarity: 0.40952704102474247
Cosine Similarity: 0.8738909040875059
Cosine Similarity: 0.42264466004701556
```

效果不错，“我爱工作”与“我要上班”的相似度值是0\.8738909040875059，相似度最高。

## 相关资料

- [构建知识库（旧）](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/%E6%9E%84%E5%BB%BA%E7%9F%A5%E8%AF%86%E5%BA%93%EF%BC%88%E6%97%A7%EF%BC%89.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
