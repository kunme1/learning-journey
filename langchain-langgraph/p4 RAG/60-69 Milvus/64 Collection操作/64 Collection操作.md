# 64 Collection操作

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节 Milvus向量库; lines: 482-833 -->

> 来源：[第2节 Milvus向量库](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93.md)，导出文件第 482—833 行。

## Collection操作

接下来，我们来演示Milvus的客户端操作collection。



创建一个Collection的操作分为3步：

- 定义Schema，也就是Field约束

- 定义Index，也就是添加索引

- 创建Collection，调用`client.create_collection`，传入

    - `collection_name`：collection名称

    - `schema`：前面定义的schema信息

    - `index_params`：前面定义的index信息



### Collection结构分析

我们准备好的文档结构是这样的：

```JSON
{
  "id": 1,
  "metadata": {
    "h1": "第一章 教育概述",
    "h2": "第一节 中外教育家及其教育思想",
    "h3": "（一）教育学萌芽时期代表作"
  },
  "page_content": "# 第一章 教育概述  \n## 第一节 中外教育家及其教育思想  \n### （一）教育学萌芽时期代表作  \n国内：《学记》，世界最早，成文于战国末期，作者是乐正克。  \n国外：昆体良《雄辩术原理》/《论演说家的教育》。",
  "type": "Document"
}
```



我们来分析下文档的Schema，也就是需要的Field：

- `id`：文档唯一标识，`INT`类型，一定需要，而且是主键

- `metadata`：元数据，也就是标题信息，可以作为过滤字段，我们存储一个h2进去演示用，`VARCHAR`类型

- `page_content`：原始文档内容，`VARCHAR`类型，稀疏和稠密向量都根据它生成

除了这3个基本字段，我们还需存储稀疏和稠密向量，用于检索文档。这两个字段属于是衍生字段，可以自定义：

- `dense`：稠密向量，类型是`FLOAT_VECTOR`

- `sparse`：稀疏向量，类型是`SPARSE_FLOAT_VECTOR`



所以，最终我们向Collection中存入的数据结构应该是这样的：

```Python
{
    "id": 1,
    "h2": "存h2的内容作为示例",
    "content": "存page_content，也就是文档内容",
    "dense": [0.1, ...], # 存稠密向量，也就是浮点数数组，值根据content用向量模型生成
    "sparse": [0.2, ...] # 存稀疏向量，也就是浮点数数组，值根据content用BM25生成
}
```



### GUI操作Collection

在之前的部署脚本中，我们已经安装了Milvus的GUI工具，访问http://192\.168\.150\.101:3000 即可查看到控制台：

![image\.png](assets/1450c502e008faf3-image%2020.png)



#### 查看Collection

进入后，点击侧边栏的【**`数据浏览器`**】按钮，可以查看Collection信息：

![image\.png](assets/383c7f8ce3f7cc29-image%2022.png)

初始状态没有任何Collection



#### 创建Collection

鼠标悬停在【**`default`**】上，旁边会出现【**`+`**】，点击即可创建Collection：

![image\.png](assets/fcbea6ac924487d0-image%2030.png)

在弹出的窗口中，选择【**`托管Collection`**】：

![image\.png](assets/425ba3d35a34a991-image%209.png)



##### A\. 填写Collection信息

在弹出的窗口中填写信息：

![image\.png](assets/11738ac06c298748-image%2033.png)



##### B\. 填写字段信息

然后继续添加新字段，例如添加一个存储原始文档内容的字段`content`，类型选文本\-VarChar：

![image\.png](assets/01f88a0c019de2ef-image%208.png)

继续填写信息：

![image\.png](assets/06717424a9566c53-image%203.png)



##### C\. 填写向量函数

Milvus支持自动的文本转向量，需要定义对应的转换函数：

- BM25\_Function：自动把文本转稀疏向量

- Embedding\_Function：自动把文本转稠密向量



首先是BM25函数：

![image\.png](assets/537bdd3429e76816-image%2028.png)

填写函数信息，最主要是输入字段名称：

![image\.png](assets/3f10556ec2520239-image.png)



再添加一个`Embedding_Function`：

![image\.png](assets/0a06fbe814b7261b-image%2035.png)



##### D\. 创建Collection

最后，点击创建即可：

![image\.png](assets/ff254a5e2f4524bf-image%2023.png)

可以看到，Collection创建成功了：

![image\.png](assets/20d37107e89f965e-image%2024.png)



##### E\. 添加索引

点击【**索引**】菜单，可以看到向量字段已经自动添加了索引：

![image\.png](assets/97121fcd6f4c8f8d-image%2031.png)

我们可以给任意字段添加新索引：

![image\.png](assets/aca1963f62b760d4-image%2017.png)

填写索引信息：

![image\.png](assets/26514cfc5630890b-image%2011.png)



#### 其它操作

创建Collection后，就可以向Collection插入数据，或者搜索数据了，当然也可以删除Collection：

![image\.png](assets/b06a3aa8edc44630-image%2010.png)







### SDK操作Collection

下面我们再看如何用Milvus的SDK操作Collection

#### 连接客户端

新建一个Cell，初始化Milvus的客户端，注意Milvus的地址写成你自己部署的机器IP：

```Python
from pymilvus import MilvusClient

*# 初始化客户端*
client = MilvusClient(uri="http://192.168.150.101:19530")

*# Collection名称*
collection_name = "my_collection_1"
```



#### 创建collection

示例：

```Python
from pymilvus import Function, FunctionType, DataType

def create_collection():
    *# 1.schema*
*    *schema = client.create_schema(
        auto_id=False,  *# 不自动生成id*
*        *enable_dynamic_field=False,  *# 是否允许动态字段*
*    *)

    *# 1.1.主键字段*
*    *schema.add_field(field_name="id", datatype=DataType.INT64, is_primary=True)
    *# 1.2.稠密向量字段*
*    *schema.add_field(field_name="dense", datatype=DataType.FLOAT_VECTOR, dim=1024)
    *# 1.3.稀疏向量字段*
*    *schema.add_field(field_name="sparse", datatype=DataType.SPARSE_FLOAT_VECTOR)
    *# 1.4.普通元数据字段，用来做数据过滤*
*    *schema.add_field(field_name="h2", datatype=DataType.VARCHAR, max_length=128)
    *# 1.5.原始文档内容，需要被向量化*
*    *schema.add_field(
        field_name="content",
        datatype=DataType.VARCHAR,
        max_length=2048,
        enable_analyzer=True,  *# 允许对该字段分词，转BM25稀疏向量*
*        *analyzer_params={"type": "chinese"}  *# 指定分词方式，这里选择中文分词*
*    *)
    *# 1.6.添加BM25函数，可以自动把原始文档转BM25向量存储*
*    *bm25_function = Function(
        name="text_bm25_emb",  *# Function name*
*        *input_field_names=["content"],  *# 包含原始文档数据的字段的名称*
*        *output_field_names=["sparse"],  *# 稀疏向量字段的名称*
*        *function_type=FunctionType.BM25,  *# Set to `BM25`*
*    *)
    schema.add_function(bm25_function)
    *# 1.7.添加Embedding函数，可以自动把原始文档转稠密向量存储*
    text_embedding_function = Function(
        name="ali",                                     *# Embedding函数的名称*
    *    *function_type=FunctionType.TEXTEMBEDDING,       *# 函数类型，选择embedding function*
    *    *input_field_names=["content"],                  *# 用来转稠密向量的原始文本字段的名称*
    *    *output_field_names=["dense"],                   *# 存储稠密向量字段的名称*
    *    *params={                                        *# 向量模型提供者的相关参数*
    *        *"provider": "dashscope",                    *# 模型提供者名称，例如"dashscope"*
    *        *"model_name": "text-embedding-v3",          *# 向量模型名称*
    *        *"dim": "1024",                              *# 其它可选字段: 例如向量维度*
    *    *}
    )
    *# 将配置好的Embedding函数添加到现有的Schema中*
    schema.add_function(text_embedding_function)
    *# 2.索引*
*    *index_params = client.prepare_index_params()
    *# 2.1.稠密向量索引*
*    *index_params.add_index(
        field_name="dense",  *# 字段名*
*        *index_type="AUTOINDEX",  *# 稠密向量索引方式*
*        *metric_type="COSINE"  *# 相似度计算方式，COSINE、IP*
*    *)
    *# 2.2.稀疏向量索引*
*    *index_params.add_index(
        field_name="sparse",  *# 字段名*
*        *index_type="SPARSE_INVERTED_INDEX",  *# 稀疏向量，采用倒排索引*
*        *metric_type="BM25",  *# 相似度计算方式，支持 BM25、IP*
*    *)
    *# 2.3.普通字段索引*
*    *index_params.add_index(field_name="h2", index_type="AUTOINDEX")

    *# 3.创建collection*
*    *client.create_collection(
        collection_name=collection_name,
        schema=schema,
        index_params=index_params
    )

create_collection()
```



**说明：**

有关向量字段，我们不是手动把原始文档内容`content`转为稀疏向量，而是配置了Milvus内置的`bm25_function`和`embedding_function`，其关键配置是：

- `input_field_names`：输入字段，就是原始文档字段，本例中是`content`

- `output_field_names`：输出字段，就是保存稀疏或稠密向量的字段，本例中是`sparse`和`dense`



将来，Milvus会在存储阶段和检索阶段自动帮我们生成稀疏向量和稠密向量：

- 存储文档时：

    - `bm25_function`会自动根据`content`内容生成稀疏向量，存入`sparse`字段中

    - `embedding_function`会自动根据`content`内容生成稠密向量，存入`dense`字段中

- 检索文档时:

    - `bm25_function`会自动根据用户问题生成稀疏向量，作为检索条件

    - `embedding_function`会自动根据用户问题生成稠密向量，作为检索条件



但需要特别注意的是，`input_field_names`指定的字段必须配置两个参数：

- `enable_analyzer=True`：*允许对该字段分词，转BM25稀疏向量*

- `analyzer_params={"type": "chinese"}`：* 指定分词方式，这里选择中文分词*



#### 查看Collection

示例：

```Python
*# 查看Collection*
res = client.list_collections()

print(res)  *# ['my_collection_1']*
```



### 删除Collection

示例：

```Python
*# 删除Collection*
client.drop_collection(collection_name=collection_name)
```



进入GUI界面，可以查看新建的Collection

![image\.png](assets/e28b328d1a447941-image%2032.png)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
