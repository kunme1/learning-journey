# 69 混合检索之Reranker模型

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节 Milvus向量库; lines: 1408-2067 -->

> 来源：[第2节 Milvus向量库](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93.md)，导出文件第 1408—2067 行。

#### Cross\-Encoder

**Cross\-Encoder**，交叉编码，把用户问题和每个文档一起输入模型，精确打分。



与之相对的是：**Bi\-Encoder**, 并行编码，把用户问题、文档分别交给模型，转为向量，然后比较相似度。



Bi\-Encoder由于是把文档和问题分开处理，所以可以把文档向量化放在离线阶段，存入向量库。检索时只需要把问题向量化，然后与文档向量比较即可。所以速度更快，能处理数以百万的文档，但精度略差，适合**初筛**。



Cross\-Encoder需要实时把文档和问题一起计算，效率较低，但精度较高，适合**精排**。



我们之前所说的稀疏向量检索、稠密向量检索都属于是Bi\-Encoder，相当于对文档做初步筛选。筛选后的结果再交给专业的Cross\-Encoder模型做精排，检索的结果会更加精准。



Cross\-Encoder需要用专业的**Reranker**模型，比如：

|模型名称|研发机构|发布时间|参数量|上下文长度|授权协议|核心亮点|
|---|---|---|---|---|---|---|
|Qwen3\-Reranker\-4B<br>|阿里通义|2025\-06|4B<br>|32k<br>|Apache 2\.0|MMTEB\-R 评分 72\.74（高精度），支持32K长文本，中英文均衡适配，适合企业级高精度RAG|
|mxbai\-rerank\-large\-v2|MixedBread|2025\-07|1\.5B|8k|Apache 2\.0|BEIR 18项任务零样本SOTA，完美适配德/英/西/法等多语言场景，泛化性强|
|bge\-reranker\-v2\-m3<br>|BAAI|2024\-03|567M|8k<br>|Apache 2\.0|中文社区主流选择，量化后体积\<200MB，中英文混合场景表现突出，部署成本低|
|jina\-reranker\-v3|Jina AI|202510|0\.6B|默认8k|CC\-BY\-NC\-4\.0（商用需授权）|支持100\+语言，专为Agentic\-RAG场景微调，listwise交叉交互机制，适配多轮检索决策|
|ms\-marco\-MiniLM\-L6\-v2|Microsoft|2021|22M|512|MIT|超轻量架构，CPU/边缘端部署首选，英文通用场景标杆模型，推理速度快、集成成本低|
|ColBERT v2|CMU/Stanford|2021\-12|110M|原生512|MIT|预编码\+后期交互架构，百万级文档低延迟重排，吞吐较传统模型提升10倍，适合大规模英文知识库，长文本需分块处理|



##### 实现方案

Milvus天然支持Cross\-Encoder的重排序方案，不过由于Cross\-Encoder方案依赖于Rerank模型，所以需要你有可访问的Rerank模型服务才行。



Milvus的Cross\-Encoder重排实现流程是这样的：

![image\.png](assets/5eb25565fb7e3273-image%2027.png)

流程说明：

1. 初始查询：您的应用向 Milvus 发送查询请求

2. 向量检索：Milvus 执行标准向量检索（可以是混合检索模式），以识别候选文档

3. 候选召回：系统根据向量相似度，初步筛选出一组候选文档

4. 模型评估：Rerank模型（Model Ranker Function）对（**query\-document**）**对**进行处理：

    - 将Query和Document发送至外部模型服务

    - Rerank模型评估Query与每个Document之间的语义相关性

    - 每个Document基于语义理解获得一个相关性分数

5. 智能重排：根据模型生成的相关性分数对文档重新排序

6. 结果增强：您的应用收到的结果是按语义相关性排序的，而非仅依赖向量相似度



Milvus支持的外部Reranker模型有很多种，可以是自己部署的，也可以是云服务的：

|**提供商**|最适合|特点|
|---|---|---|
|**vLLM**|需要深度语义理解和定制化的复杂应用|- 支持各种大型语言模型<br>- 灵活的部署选项<br>- 更高的计算要求<br>- 更大的定制潜力|
|**TEI**|快速实施，资源利用率高|- 针对文本操作进行优化的轻量级服务<br>- 部署更简便，资源需求更低<br>- 预优化重新排序模型<br>- 基础设施开销极低|
|**Cohere**<br>|优先考虑可靠性和集成便捷性的企业级应用|- 企业级可靠性和可扩展性<br>- 无需基础设施维护的托管服务<br>- 多语言重新排序功能<br>- 内置速率限制和错误处理|
|**Voyage AI**|具有特定性能和上下文要求的RAG应用|- 专门针对重新排序任务训练的模型<br>- 针对不同文档长度的精细截断控制<br>- 针对生产环境工作负载优化的推理<br>- 多种模型变体（rerank\-2、rerank\-lite 等）|
|**SiliconFlow**|优先考虑成本效益的長文档处理应用|- 支持可配置重叠度的先进文档分块技术<br>- 基于片段的评分<br>- 支持多种重新排序模型<br>- 提供标准版和专业版两种模型，性价比高|
|**DashScope**|使用阿里云或Qwen重新排序模型的应用程序<br>Milvus 3\.x版本才支持|- 托管式 DashScope 重新排序 API<br>- 支持以下重新排序模型：`gte-rerank-v2`<br>- 基于 API 密钥的身份验证|
|**Hugging Face**|使用托管版 Hugging Face 句子相似度模型的应用程序<br>|- 使用托管版`hf-inference` 提供商<br>- 从 Hugging Face Hub 中选择模型<br>- 为每个候选项计算一个句子相似度分数<br>- 使用 API 密钥进行身份验证|



有关各模型服务实现的详细信息，请参阅相关文档：

- [vLLM Ranker](https://milvus.io/docs/zh/vllm-ranker.md)

- [TEI Ranker](https://milvus.io/docs/zh/tei-ranker.md)

- [Cohere Ranker](https://milvus.io/docs/zh/cohere-ranker.md)

- [Voyage AI Ranker](https://milvus.io/docs/zh/voyage-ai-ranker.md)

- [SiliconFlow 排名器](https://milvus.io/docs/zh/siliconflow-ranker.md)

- [DashScope 排名系统](https://milvus.io/docs/zh/dashscope-ranker.md)

- [Hugging Face 排名器](https://milvus.io/docs/zh/hugging-face-ranker.md)



**注意：**

DashScope的重排方案仅在Milvus3\.0\.x的版本才开始才支持，如果是小于这个版本，建议在企业中使用vLLM部署私有模型。



下面，我们以DashScope为例来说明这种重排方案的用法。



##### 配置密钥

不管使用哪种模型提供商，都需要在Milvus服务中配置授权密钥，也就是API\_KEY\.



找到虚拟机中的`deploy/milvus/user.yaml`文件，将其中的`credential.dashscope_apikey.apikey`改成你自己的DashScope的`API_KEY`：

```Python
credential:
  dashscope_apikey:
    apikey: sk-xxxxxxx
```

然后重新启动milvus：

```Python
cd /root/deploy

docker compose restart milvus
```



##### 定义RerankFunction

接着，我们回到Notebook，定义一个Cross\-Encoder的Function：

```Python
*# cross-encoder rerank*
from pymilvus import Function, FunctionType


def create_cross_encoder_ranker(query: str):
    return Function(
        name="dashscope_semantic_ranker",      *# ranker名词，唯一即可*
*        *input_field_names=["content"],          *# 原始文档字段*
*        *function_type=FunctionType.RERANK,  *# ranker类型，这里是固定值*
*        *params={
            "reranker": "model",  *# rerank类型，基于模型rerank，也就是cross-encoder*
*            *"provider": "ali",  *# rerank模型提供者*
*            *"model_name": "gte-rerank-v2",  *# rerank模型名称*
*            *"queries": [query],  *# 查询条件*
*            *"max_client_batch_size": 5,  *# 单批次中处理的文档最大数量*
*        *},
    )
```

这段代码是通用的代码，将来你的模型提供商会变化，但这段代码基本不变。



Milvus中Cross\-Encoder这种策略的Function定义是固定代码，变化的仅仅是模型的提供商、模型的名称。核心代码参数是这样的：

- `name`：*ranker名词，自定义，但要唯一*

- `input_field_names`：*用来存放原始文档的字段*

- `params`：*ranker的核心参数*

    - `reranker`：*rerank类型，支持model、rrf、weight等，model就是cross\-encoder模式*

    - `provider`：*模型的提供商，就是上面说的几个*

    - `model_name`：*rerank模型名称*

    - `queries`：* 查询条件*

    - `max_client_batch_size`：*单批次中处理的文档最大数量*





##### 基于Cross\-Encoder的混合检索

最后，沿用之前的混合检索函数，传递`create_cross_encoder_ranker`即可：

```Python
def cross_encoder_hybrid_search(query: str):
    *# 初始化一个cross-encoder的reranker*
*    *cross_encoder_ranker = create_cross_encoder_ranker([query])
    *# 混合检索*
*    *hybrid_search(query, cross_encoder_ranker)
    

cross_encoder_hybrid_search("教育的负面作用是什么")
```



### 过滤

除了向量搜索，Milvus也支持普通字段过滤。Milvus 收到携带过滤条件的搜索请求后，会将搜索范围限制在符合指定过滤条件的实体内，再进行向量检索，从而提高查询效率。

如图：

![image\.png](assets/89d1e1b3a6ac0f56-image%2021.png)

Milvus中的混合检索条件就是一个普通字符串，其语法与MySQL的where条件几乎一样：

```Python
filter = 'id == 1'

filter = 'id >= 1'

filter = 'title like "%重疾险%"'

filter = 'id in [11, 20, 30]'
```



具体语法参考官方文档：https://milvus\.io/docs/zh/basic\-operators\.md





示例代码：

```Python
*# RRF 混合检索
from pymilvus import AnnSearchRequest

**def hybrid_search(query: str, ranker**, filter_query: str = None**):
    # 1.创建稠密、稀疏请求
    # 稠密
    query_dense_vector = embeddings.embed_query(query)
    dense_request = AnnSearchRequest(
        data=[query_dense_vector],
        anns_field="dense",
        param={"metric_type": "COSINE"},
        limit=3,
**        **filter=filter_query**
    )
    # 稀疏
    sparse_request = AnnSearchRequest(
        data=[query],
        anns_field="sparse",
        param={"metric_type": "BM25"},
        limit=3,
**        **filter=filter_query**
    )
    # 混合在一起
    reqs = [dense_request, sparse_request]

    # 2.设定融合策略，发送请求
    res = client.hybrid_search(
        collection_name=collection_name,
        reqs=reqs,
        ranker=ranker,
        limit=2,
        output_fields=['content', 'h2']
    )
    for hits in res:
        print("TopK results:")
        for hit in hits:
**            print(hit)*
   
            
from pymilvus import WeightedRanker

*# 定义加权融合策略*
ranker = WeightedRanker(0.5, 0.5)
*# 测试*
hybrid_search("教育的负面作用是什么", ranker, filter_query="h2 == '第一节 教育的功能'")
```



数组类型字段比较特殊，过滤条件语法也很特殊，详见文档：https://milvus\.io/docs/zh/array\_data\_type\.md





## LangChain\-Milvus

在之前我们都是使用Milvus的官方客户端，它的功能更全面，可以支持灵活定制，但使用起来有点麻烦。比较适合于需要各种定制化功能的场景。



其实LangChain也是支持Milvus的，相比官方的客户端，LangChain功能有一定的限制，比如：

- 混合检索仅支持稀疏\+稠密两种模式

- 不支持多模态向量检索

- 不支持对普通字段加索引

- \.\.\.



不过，这对于大多数的场景已经够用了。接下来我们就来学习LangChain的Milvus客户端。



### 准备工作

正式开始之前，我们先做一些准备工作。



#### 安装依赖

LangChain提供了Milvus的特有依赖，需要单独安装：

```Python
uv add langchain-milvus
```



#### 准备文档

为了不与之前的Milvus测试冲突，我们会重新准备文档，创建新的Collection\.



首先，在`notebooks/day08`下新建一个`02.LangChain-Milvus.ipynb`文件：

![image\.png](assets/bb8e7862d1f26038-image%2018.png)

在第一个Cell中读取文档：

```Python
*# 一、准备文档*
from langchain_text_splitters import MarkdownHeaderTextSplitter


def prepare_docs():
    *# =============1.准备文档================*
*    *with open('./resources/评估.md', 'r', encoding='utf-8') as f:
        doc = f.read()

    *# =============2.切分文档================*
*    # 切分依据，这里是按照三级标题*
*    *headers_to_split_on = [
        ("#", "h1"),
        ("##", "h2"),
        ("###", "h3"),
    ]

    *# 创建切分器*
*    *markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on,
        strip_headers=False  *# 在正文中是否去除标题，False，不去除*
*    *)

    *# 切分文档, 返回的是 list[Document]*
*    *docs = markdown_splitter.split_text(doc)

    *# 为了方便查看，给每个Document加一个id，从1开始递增，但要注意的是LangChain的文档id要求是str*
*    *for i, doc in enumerate(docs, start=1):
        doc.id = str(i)
    return docs

docs = prepare_docs()
```



**注意：**

- LangChain写入Milvus的文档如果自定义ID，则ID必须是字符串类型！

- 也可以不指定ID，则ID由Milvus生成，为INT64类型



#### 向量模型

与之前类似，我们还是使用Ollama的向量模型：

```Python
*# 二、初始化向量模型*
from langchain_ollama import OllamaEmbeddings

*# 1.初始化向量模型*
embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",  *# 性价比高的模型*
*    *dimensions=1024  *# 可选：减少维度以节省存储*
)
```



OK，准备工作都完成了。





### VectorStore

LangChain中的操作是基于VectorStore的，当我们初始化VectorStore时，它可以自动帮我完成下列事情：

- 自动根据`Document`中的数据生成schema，有一些固定的字段：

    - `pk`：也就是主键，如果你提供了id，就用你的id值，没有的话会由Milvus自动生成

    - `text`：就是原始文本字段，存储的是`Document`的`page_content`值

    - `向量字段`：会根据`text`值自动生成稠密和稀疏向量，名字可自定义

    - `普通字段`：`Document`的`metadata`会被展开，其中的每个字段都会成为Collection中的一个字段

- 自动给向量字段加索引，但其它字段不会有索引

- 初始化Collection

- 批量导入文档，也就是Entity



#### 初始化VectorStore



示例代码：

```Python
*# 三、初始化Collection，或者叫VectorStore
from langchain_milvus import Milvus, BM25BuiltInFunction
from app.core.config import settings

vectorstore = Milvus(
    embeddings,                             # 稠密向量模型
    collection_name="langchain_collection", # collection名称
    builtin_function=BM25BuiltInFunction(   # 生成稀疏向量的函数
        analyzer_params={"type": "chinese"} # 指定中文分词
    ),
    vector_field=["dense", "sparse"],       # 向量字段，包括稠密和稀疏
    connection_args={
        "uri": settings.rag.milvus_url,     # milvus的uri路径
    },
    # index_params=[index_param],             # 可选，索引参数，必须与vector_field对应
    drop_old=True,                          # 是否删除旧的collection，避免重复创建
**)*
```



#### 批量新增

新增调用`add_documents()`直接 传入`list[Document]`即可，LangChain会自动根据Document生成Schema、Index、Collection，完全不用我们操心。

```Python
*# 四、添加数据*
vectorstore.add_documents(docs)
```

此时，查看GUI界面，会发现Collection创建完毕了：

![image\.png](assets/716693d8b1ac99af-image%204.png)

而且数据页已经导入：

![image\.png](assets/100fdc05539199a9-image%2034.png)



#### 删除

支持基于id的删除：

```Python
*# 1.删除，传入id集合*
vectorstore.delete([468439912009399490])
```



查看GUI界面，可以发现id为`468439912009399490`的文档已经没有了，总数量只有20了：

![image\.png](assets/71b839351f45b350-image%2012.png)





### 检索

LangChain\-Milvus实现了VectorStore接口，所以用法与昨天讲的VectorStore基本一样，并且也支持混合检索和融合策略了。



我们以`similarity_search_with_score`为例，它接收参数：

- `query`：查询条件

- `k`：查询文档数量

- `ranker_type`：重排策略，目前只支持`weighted`、`rrf`两个值

- `ranker_params`：重排参数，`ranker_type`不同，传入值也不同

    - `weighted`：传入`{"weights": [0.4, 0.6]}`

    - `rrf`：传入`{"k": 60}`



**注意**：一旦你的Collection设定了稀疏向量，LangChain默认会自动开启**加权混合检索**，必须传入混合检索参数，否则会报错。



#### 基于权重的混合检索

```Python
*# 五、基于权重的混合检索*
query = "给教师的建议是谁写的"

*# 带得分的相似度检索，返回值是list[tuple[Document, float]]*
result = vectorstore.similarity_search_with_score(
    query,
    ranker_type="weighted",
    ranker_params={"weights": [0.4, 0.6]}
)

for doc, score in result:
    print(f"============score: {score}==============")
    print(doc.model_dump_json(indent=2))
```



#### 基于RRF的混合检索

```Python
*# 六、基于RRF的混合检索*
query = "给教师的建议是谁写的"

*# 带得分的相似度检索，返回值是list[tuple[Document, float]]*
result = vectorstore.similarity_search_with_score(
    query,
    ranker_type="rrf",
    ranker_params={"k": 60}
)

for doc, score in result:
    print(f"============score: {score}==============")
    print(doc.model_dump_json(indent=2))
```



#### 过滤搜索

LangChain是支持过滤检索的，表达式与Milvus一样：

```Python
query = "给教师的建议是谁写的"

*# 带得分的相似度检索，返回值是list[tuple[Document, float]]*
result = vectorstore.similarity_search_with_score(
    query,
    ranker_type="rrf",
    ranker_params={"k": 60},
    expr='h3 like "%代表人物%"'
)

for doc, score in result:
    print(f"============score: {score}==============")
    print(doc.model_dump_json(indent=2))
```





#### 基于Cross\-Encoder的混合检索

rrf和加权是LangChain默认支持的重排方案，因此可以用`ranker_type`直接指定。



但LangChain是不支持Cross\-Encoder混合检索的，此时不能用`ranker_type`了，而是直接传递一个自定义的`reranker`\.



例如，我们要使用DashScope的重排模型，这么做：



1. 先定义生成ranker的函数

```Python

def create_cross_encoder_ranker(queries: list[str]):
    return Function(
        name="dashscope_semantic_ranker",  *# ranker名词，唯一即可*
*        *input_field_names=["text"],  *# 原始文档字段*
*        *function_type=FunctionType.RERANK,  *# ranker类型，这里是固定值*
*        *params={
            "reranker": "model",  *# rerank类型，基于模型rerank，也就是cross-encoder*
*            *"provider": "ali",  *# rerank模型提供者*
*            *"model_name": "gte-rerank-v2",  *# rerank模型名称*
*            *"queries": queries,  *# 查询条件*
*            *"max_client_batch_size": 5,  *# 向模型发送请求时的批处理限制*
*        *},
    )
```



2. 再定义混合检索函数：

```Python
def cross_encoder_hybrid_search(query: str, filter: str = ""):
    *# 1.混合搜索*
*    *_search_results = vectorstore.similarity_search_with_score(
        query,
        k=3,            # 最终返回的TopK
        fetch_k=5,      # 初筛时召回的文档的数量
        expr=filter,
        reranker=create_cross_encoder_ranker([query])
    )
    return _search_results
```



测试：

```Python
query = "教育的负面作用是什么"
results = cross_encoder_hybrid_search(query, 'h2 like "%教育的功能%"')
```

结果：

```JSON
============score: 0.29470494389533997==============
{
  "id": null,
  "metadata": {
    "h1": "第二章 教育基本原理",
    "h2": "第一节 教育的功能",
    "h3": "（一）个体发展功能和社会发展功能",
    "pk": "15"
  },
  "page_content": "# 第二章 教育基本原理  \n## 第一节 教育的功能  \n### （一）个体发展功能和社会发展功能  \n教育的正向功能（积极功能）指教育有助于社会进步和个体发展的积极影响和作用。  \n教育的负向功能（消极功能）指阻碍社会进步和个体发展的消极影响和作用。  \n教育的显性功能是指教育活动依照教育目的，在实际运行中所出现的与之相吻合的结果。  \n教育的隐性功能指伴随显性功能所出现的非预期性的功能。",
  "type": "Document"
}
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
