# 60 认识Milvus并安装部署

> 资料导入：2026-12-03（北京时间）。以下为用户下载的飞书课程导出正文，按课节主题拆分；不代表已经学习或执行其中代码。原件另有完整归档。

<!-- feishu-source: 第2节 Milvus向量库; lines: 1-98 -->

> 来源：[第2节 Milvus向量库](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/04-%E9%A3%9E%E4%B9%A6%E5%8E%9F%E5%A7%8B%E5%AF%BC%E5%87%BA-2026-12-03/%E8%A7%A3%E5%8E%8B%E5%8E%9F%E6%96%87/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93/%E7%AC%AC2%E8%8A%82%20Milvus%E5%90%91%E9%87%8F%E5%BA%93.md)，导出文件第 1—98 行。

## 第2节 Milvus向量库

之前我们都是使用`InMemoryVectorStore`这样的测试用向量库，而在项目中就必须使用企业级的高性能向量库了。今天我们就来学习企业最常用的高性能向量库就是Milvus





学习目标：

- 能使用Milvus定义Collection的Schema约束

- 能使用Milvus定义Collection的稀疏和稠密索引

- 能使用Milvus创建Collection

- 能使用Milvus保存数据

- 能使用Milvus混合检索

- 能实现查询结果重排



## 认识Milvus

本节我们先认识下Milvus，然后安装部署。

### 什么是Milvus



Milvus 由 Zilliz 开发，并即将捐赠给 Linux 基金会旗下的 LF AI \& Data Foundation，现已成为全球领先的开源向量数据库项目之一。 该项目采用 Apache 2\.0 许可证发布，大多数贡献者来自高性能计算（HPC）领域的专家，他们专长于构建大规模系统和优化硬件感知代码。核心贡献者包括来自 Zilliz、ARM、NVIDIA、AMD、Intel、Meta、IBM、Salesforce、阿里巴巴和微软的专业人士。



有趣的是，Zilliz 的每个开源项目都以鸟类命名，这一命名惯例象征着自由、远见以及技术的敏捷演进。Milvus是鹰科，鸢属的一种猛禽，以其飞行速度快、视力敏锐和非凡的适应能力而著称。



Milvus 提供三种部署模式，覆盖广泛的数据规模——从 Jupyter Notebook 中的本地原型设计，到管理数百亿向量的大型 Kubernetes 集群：

- Milvus Lite 是一个 Python 库，可轻松集成到您的应用程序中。作为 Milvus 的轻量级版本，它非常适合在 Jupyter Notebook 中进行快速原型设计，或在资源有限的边缘设备上运行。[了解更多](https://milvus.io/docs/zh/milvus_lite.md)。

- Milvus Standalone 是一种单服务器部署方案，所有组件打包到单个 Docker 镜像中，便于部署。[了解更多](https://milvus.io/docs/zh/install_standalone-docker.md)。

- Milvus Distributed 可部署在 Kubernetes 集群上，采用专为数十亿量级甚至更大规模场景设计的云原生架构。该架构确保了关键组件的冗余性。[了解更多](https://milvus.io/docs/zh/install_cluster-milvusoperator.md)。



### 安装Milvus

本地开发建议使用Milvus Standalone模式，由于Milvus依赖一些其它服务，因此部署时不仅需要Milvus，还要把依赖服务一起部署。这就需要用到DockerCompose了。



在课前资料中有一个《deploy》目录，其中有准备好的部署材料（资料会不断更新，下载比较早的同学可以重新下载看看有没有）：

![image\.png](assets/549d3fd387cf5dc8-image%2025.png)



使用docker compose命令即可一键部署：

```Python
docker compose up -d
```



如图：

![image\.png](assets/017b7a7c861bb90d-image%201.png)





### Milvus连接

Milvus有一个web控制台叫`attu`，端口是3000，在浏览器输入地址：http://192\.168\.150\.101:3000即可访问：

![image\.png](assets/a2d3feca7ec1c8f3-image%2016.png)

首次访问，需要注册一个管理员的用户名和密码，密码必须8位以上，且必须有大写、小写、数字、下划线中的3个类型。例如：admin/admin\_123

注册后即可登录：

![image\.png](assets/4837ab88184cb821-image%2026.png)



登录后，可以看到Milvus信息：

![image\.png](assets/359042ee5df21568-image%2019.png)

<!-- 参考与补漏：本次仅迁移上述飞书导出原文，不额外进行课程知识补写或学习完成判定。 -->
