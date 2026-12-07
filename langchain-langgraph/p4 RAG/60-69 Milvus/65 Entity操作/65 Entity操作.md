# 65 Entity操作

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节 Milvus向量库; lines: 834-992 -->

> 来源：[第2节 Milvus向量库](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93.md)，导出文件第 834—992 行。

## Entity操作

准备好了Collection，就可以开始写入文档数据了，也就是Entity\.



Entity有三种常见操作：

- `insert`：新增Entity，Entity格式为`dict`，可以是单个，也可以是`list`

- `upsert`：新增或更新，原理是先根据id删除旧的，再填入新的，如果id不存在则等同于新增

- `delete`：删除，可以根据filter条件（非向量字段）删除、根据id删除



### insert

新增数据前先要做数据处理，把LangChain的`Document`处理成Milvus需要的`Dict`格式。



#### 准备数据

我们准备好的文档结构是这样的：

```JSON
{
  "id": null,
  "metadata": {
    "h1": "第一章 教育概述",
    "h2": "第一节 中外教育家及其教育思想",
    "h3": "（一）教育学萌芽时期代表作"
  },
  "page_content": "昆体良《雄辩术原理》",
  "type": "Document"
}
```

最终我们向Collection中存入的数据结构应该是这样的：

```Python
{
    "id": 1,
    "h2": "存h2的内容作为示例",
    "content": "存page_content，也就是文档内容",
    "dense": [0.1, ...], # 存稠密向量
    "sparse": [0.2, ...] # 存稀疏向量
}
```



其中，稠密和稀疏向量可以由创建Collection时定义的`bm25_function`和`embedding_function`来生成，我们无需处理，因此最终写入的数据是这样：

```Python
{
    "id": 1,
    "h2": "存h2的内容作为示例",
    "content": "存page_content，也就是文档内容",
}
```



**注意**

如果希望用本地模型生成稠密向量和稀疏向量，就需要手动把文档转向量。例如，用ollama\_embeddings生成稠密向量：
`vectors = embeddings.embed_documents([doc.page_content for doc in docs])`



数据转换示例：

```Python
*# milvus接收的是dict，所以先做数据转换*
data = [
    {
        "id": i+1,
        "content": doc.page_content,
        "h2": doc.metadata.get("h2", ""),
        # "dense": vectors[i],  # 稠密向量字段，如果配置了embedding_function，就无需手动指定
    }
    for i, doc in enumerate(docs)
]
```



#### 插入数据

插入数据调用insert即可：

```Python
*# 插入*
res = client.insert(collection_name, data)
print(res)

#{'insert_count': 21, 'ids': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]}
```





查看GUI，也能看到数据已经插入：

![image\.png](assets/e7941495e81f8b68-image%2015.png)



### upsert

upsert会先根据id删除旧的，再新增一条数据：

- 如果id存在，等同于更新

- 如果id不存在，等同于新增



```Python
*# 1.准备两条数据

# id为1的数据，修改其h2字段值，模拟更新
data1 = data[0]
data1['h2'] = "测试一下"

 # id为2的数据，将其id修改为88，模拟新增
data2 = data[1]
data2['id'] = 88

# 2.测试upsert
res = client.upsert(collection_name, [data1, data2])
**print(res)# {'upsert_count': 2, 'ids': [1, 88]}*
```

打开GUI控制台，可以看到`id`为`1`的数据其字段`h2`已经被修改：

![image\.png](assets/fc6fc093fbeed83f-image%2013.png)

同时，翻到最后一页，可以看到新增一条id为88的数据：

![image\.png](assets/db3173bb5cdfe5aa-image%206.png)



### delete

```Python
*# 根据id删除
res = client.delete(collection_name, ids=[88])
**print(res) # {'delete_count': 1, 'cost': 0}*
```

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
