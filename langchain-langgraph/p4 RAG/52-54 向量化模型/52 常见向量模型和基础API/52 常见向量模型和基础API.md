# 52 常见向量模型和基础API

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第1节 RAG Agent; lines: 1191-1299 -->

> 来源：[第1节 RAG Agent](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC1%E8%8A%82%20RAG%20Agent/%E7%AC%AC1%E8%8A%82%20RAG%20Agent.md)，导出文件第 1191—1299 行。

### 向量化（Embeddings）

文档切分成块后，下一步就是把文本向量化了。



向量化是将文本转换为高维向量的过程。语义相似的文本在向量空间中距离更近，这是语义检索的基础。

目前比较常见的**小规模、开源**文本向量模型有：

|模型|参数量|维度|最大长度|核心特点|
|---|---|---|---|---|
|Qwen3\-Embedding\-0\.6B|0\.6B|1024|32K|MTEB多语言榜64\.34分，支持MRL维度压缩，多语言能力强|
|jina\-code\-embeddings\-0\.5B|0\.5B|896|32K|代码检索SOTA，MTEB Code平均78\.72%，支持15\+编程语言，Last\-token池化|
|jina\-embeddings\-v5\-omni\-nano|\~1\.0B|768|8K|全模态\(文本/图像/音频/视频/PDF\)，冻结底座仅训练0\.35%参数，支持MRL维度压缩|
|jina\-embeddings\-v5\-omni\-small|\~1\.6B|1024|32K|全模态四模态平均53\.93分，文本侧与v5\-text逐字节兼容，MMTEB文本67\.0分|
|jina\-code\-embeddings\-1\.5B|1\.5B|1536|32K|代码检索AVG 79\.04%，匹配voyage\-code\-3闭源模型，支持GGUF量化|
|BGE\-M3|0\.56B|1024|8K|支持稠密\+稀疏\+多向量混合检索，MIT协议，多语言表现优异|
|all\-MiniLM\-L6\-v2|\~0\.08B|384|512|纯英文优化，仅80M参数，推理速度比12层快50%，STS英文表现优|



还有一些**参数规模大**一点的向量模型，性能更强：

|模型名称|开发方|参数量|维度|最大长度|权威基准表现 \(MTEB\)|核心特点与适用场景|
|---|---|---|---|---|---|---|
|Llama\-Embed\-Nemotron\-8B<br>|NVIDIA|8B|4096|32K|MMTEB 排名第 1 \(截至2025\.10\) |当前的性能之王。基于Llama\-3\.1\-8B，采用了创新的注意力池化机制，在多语言和跨语言任务上表现极佳。|
|Qwen3\-Embedding\-8B|阿里通义|8B|4096|32K|MMTEB 排名第 3 \(70\.58分\) |综合性能极强，紧随NVIDIA之后，是目前开源社区最流行、最成熟的顶级模型之一。|
|C2LLM\-7B|蚂蚁集团 \& 上海交大|7B|\-|\-|MTEB\-Code榜单第 1 \(80\.75分\) |代码检索专用，专为代码理解和检索设计，号称“代码检索新王”。|
|gte\-Qwen2\-7B\-instruct|阿里达摩院|7B|3584|8K|优秀 \(62\.51分\) |阿里上一个世代的代表作，性能依然强劲且成熟稳定。|
|Gemini Embedding 2|Google DeepMind|未公开<br>|\-|\-|MMTEB 69\.9分 \(纯文本\) |谷歌官方多模态王牌。原生支持文本、图像、视频、音频的统一向量化，多模态检索能力最强。|
|OpenAI text\-embedding\-3\-large|OpenAI|\-|3072|8K|MTEB约64\.8分|商业API首选，性能强大且稳定，按量付费，适合不想自己部署、追求省心的团队。|

其中的开源模型我们可以本地部署，也可以使用模型平台提供的服务。



LangChain支持多种Embedding模型平台，你可以自由选择：

|模型|提供方|
|---|---|
|`OpenAIEmbeddings`|OpenAI|
|`DashScopeEmbeddings`|阿里云百炼|
|`HuggingFaceEmbeddings`|本地开源模型|
|`OllamaEmbeddings`|本地开源模型|



更多LangChain支持的向量模型参考官方文档：https://docs\.langchain\.com/oss/python/integrations/embeddings



**注意**：

生产中本地模型通常采用vLLM部署，不过由于vLLM只支持Linux系统，所以我们就不用了，本地暂时用Ollama代替。



#### 基础API

为了便于开发，降低学习成本，LangChain提供了向量化模型的统一接口`Embeddings`，并且提供了向量化的两个核心方法：

```Python
class Embeddings(ABC):
    *"""Interface for embedding models."""*

*    *@abstractmethod
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        *"""Embed search docs.*

*        Args:*
*            texts: List of text to embed.*

*        Returns:*
*            List of embeddings.*
*        """*

*    *@abstractmethod
    def embed_query(self, text: str) -> list[float]:
        *"""Embed query text.*

*        Args:*
*            text: Text to embed.*

*        Returns:*
*            Embedding.*
*        """*
```

其中：

- `embed_query`：问题向量化函数，一次处理一个字符串

    - 参数：接收一个字符串（一个问题）

    - 返回值：一个浮点数数组（多维向量）

- `embed_documents`：是文档向量化函数，一次处理多个字符串

    - 参数：接收一个字符串列表（一批文档片段）

    - 返回值：一个浮点数数组的列表（多个多维向量）



后续学习的所有向量模型，都具备这两个函数，操作方式也都统一。

## 相关资料

- [构建知识库（旧）](../../../%E8%A1%A5%E5%85%85%E8%B5%84%E6%96%99/%E6%9E%84%E5%BB%BA%E7%9F%A5%E8%AF%86%E5%BA%93%EF%BC%88%E6%97%A7%EF%BC%89.md)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
