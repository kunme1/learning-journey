# 64 Collection操作 · 学习笔记

2026 年 12 月 15 日整理（北京时间），依据12 月 13 日集合与索引问答。

[原课节笔记](64%20Collection%E6%93%8D%E4%BD%9C.md) · [原脚本（0 字节）](64%20Collection%E6%93%8D%E4%BD%9C.py)。原脚本内无代码可评审。

## 先画 Collection 结构

课程 SDK 的 `my_collection_1` 采用手工输入 `id`，`dense` 是 1024 维稠密向量，`sparse` 是稀疏向量，`content` 存正文，`h2` 存二级标题。BM25 函数以 `content` 为输入。保存正文和标题，后续可以同时返回匹配段落及其来源。

## 在 Attu 中查看和创建

![课件或操作配图 5](assets/1450c502e008faf3-image%2020.png)

**原图文字版（1450c502e008faf3-image 20.png）**

Attu 概览显示课程环境使用 Milvus Standalone 3.0.0，容器网络连接目标为 `milvus:19530`。

![课件或操作配图 8](assets/383c7f8ce3f7cc29-image%2022.png)

**原图文字版（383c7f8ce3f7cc29-image 22.png）**

数据浏览器中左侧有 `default` 数据库，此时没有 Collection，右侧提示从左侧选择。

![课件或操作配图 16](assets/fcbea6ac924487d0-image%2030.png)

**原图文字版（fcbea6ac924487d0-image 30.png）**

在数据浏览器左栏，点默认数据库 `default` 右侧的加号进入集合创建。

![课件或操作配图 10](assets/425ba3d35a34a991-image%209.png)

**原图文字版（425ba3d35a34a991-image 9.png）**

创建入口有“托管 Collection（Milvus 托管存储）”与“External Collection（对象存储数据源）”，本例用前者。

### 配置字段

![课件或操作配图 4](assets/11738ac06c298748-image%2033.png)

**原图文字版（11738ac06c298748-image 33.png）**

“创建 Collection”表单中填写 `test`，选稠密字段 `dense`，维度 1024、度量 COSINE，最后可创建并加载。

![课件或操作配图 1](assets/01f88a0c019de2ef-image%208.png)

**原图文字版（01f88a0c019de2ef-image 8.png）**

在“添加字段”菜单选择“文本与 JSON → VarChar”，左侧当前已有主键 `id` 与稠密字段 `dense`。

![课件或操作配图 2](assets/06717424a9566c53-image%203.png)

**原图文字版（06717424a9566c53-image 3.png）**

在 VarChar 表单把字段命名为 `content`，填写最大长度，打开 Analyzer，选 Chinese 分词器。

### 配置向量函数

![课件或操作配图 11](assets/537bdd3429e76816-image%2028.png)

**原图文字版（537bdd3429e76816-image 28.png）**

在 Function 菜单点“添加 Function”，选择 BM25。菜单也可见 Text Embedding 与 MinHash。

![课件或操作配图 9](assets/3f10556ec2520239-image.png)

**原图文字版（3f10556ec2520239-image.png）**

BM25 函数命名为 `bm25_function`，输入正文 `content`，输出 `sparse_vector`。

![课件或操作配图 3](assets/0a06fbe814b7261b-image%2035.png)

**原图文字版（0a06fbe814b7261b-image 35.png）**

Text Embedding 设置为输入 `content`、输出 `dense`，图中服务提供商为 DashScope，模型为 `text-embedding-v3`。

### 创建后核对 Schema 和索引

![课件或操作配图 17](assets/ff254a5e2f4524bf-image%2023.png)

**原图文字版（ff254a5e2f4524bf-image 23.png）**

检查嵌入函数的输出字段、提供商和模型，再点“创建并加载”。

![课件或操作配图 6](assets/20d37107e89f965e-image%2024.png)

**原图文字版（20d37107e89f965e-image 24.png）**

Schema 页显示 `id` 为自动生成的 Int64 主键，`dense` 为 FloatVector，`content`、`h2` 为 VarChar，`sparse_vector` 为 SparseFloatVector。下方有 BM25 与 Text Embedding 两个函数。

![课件或操作配图 12](assets/97121fcd6f4c8f8d-image%2031.png)

**原图文字版（97121fcd6f4c8f8d-image 31.png）**

| 字段 | 索引 | 度量 |
|---|---|---|
| dense | AUTOINDEX | COSINE |
| sparse_vector | SPARSE_INVERTED_INDEX | BM25 |

![课件或操作配图 13](assets/aca1963f62b760d4-image%2017.png)

**原图文字版（aca1963f62b760d4-image 17.png）**

在索引页选 `h2 - VarChar`，再点“创建索引”。

![课件或操作配图 7](assets/26514cfc5630890b-image%2011.png)

**原图文字版（26514cfc5630890b-image 11.png）**

为 `h2` 建索引时，截图选择 `INVERTED`，索引名可留空自动生成。

![课件或操作配图 14](assets/b06a3aa8edc44630-image%2010.png)

**原图文字版（b06a3aa8edc44630-image 10.png）**

Attu 可在数据页查看、搜索、过滤记录，集合菜单提供导入、导出、重命名、移动、复制和删除功能。

## SDK 的执行顺序

《08.Milvus》第 6 格连接客户端，第 8 格先建 Schema、登记 BM25 和嵌入函数、准备索引，最后创建 Collection。`create_collection` 定义体可见，第 10 格的输出给出 `['test', 'my_collection_1']`。第 11 格的删除语句保持在注释里。对应 Attu 的 Schema 如下。

![课件或操作配图 15](assets/e28b328d1a447941-image%2032.png)

**原图文字版（e28b328d1a447941-image 32.png）**

| 字段 | Attu 中的类型 |
|---|---|
| id | Int64 主键 |
| dense | FloatVector（1024 维） |
| sparse | SparseFloatVector |
| h2 | VarChar（128） |
| content | VarChar（2048） |

图中 `my_collection_1` 有 `text_bm25_emb` 函数，列表显示三个索引。

**补充（参考课程资料）**　GUI 的 `test` 示例采用自动 ID，SDK 的 `my_collection_1` 用 `auto_id=False`。SDK 建表前先用只读调用核对实际 Schema 和索引。建库时选定的模型、向量维度和度量要与查询端对应。

```python
collection_name = "my_collection_1"
print(client.list_collections())
print(client.describe_collection(collection_name=collection_name))
print(client.list_indexes(collection_name=collection_name))
```

这段需已有连接的 `client`。第 15 格保存输出表明此前插入过 21 条，第 18–19 格保存了两条 upsert 和一次 delete 的结果。本轮未执行写入。复习时先从 Attu 或 `describe_collection` 核对 `id` 与两个向量字段，再判断插入时哪些字段由服务端生成。

## 参考与补漏

对照 [黑马飞书《Milvus 向量库》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93.md) 的“GUI、Schema 与 SDK 建表”与 [课程 Notebook《08.Milvus》](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/08.Milvus.ipynb)（格号从 1 起，包含 Markdown 格）。另检查 [Video2Book 模块 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md) 和 [Video2Book 复习笔记 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md) 中的集合元数据检查与创建。具体课程 API、权重和重排参数以上述同课材料为依据。
