# 48 MinerU · 练习与复盘

2026 年 12 月 13 日整理（北京时间） · 相关问答记录于 12 月 11 日 · [原课节笔记](48%20MinerU.md) · [原脚本（空）](48%20MinerU.py)

## 先确认 PDF 需要什么解析方式

文本顺序清楚的 PDF 可以先按页抽取。双栏论文、图文混排、跨页表格和扫描件需要核对阅读顺序、表格行列及 OCR。原笔记比较了 Docling、Marker 和 MinerU。选型时拿同一页检查标题、公式、表格和页码能否正确还原，原表的版本、许可和服务配额需要按实际使用时的资料另行核对。

## 注册与配置

![MinerU 操作顺序](assets/7cbc2cf377b39992-image%203.png)

**图 1 文字版（原图 3）**　截图地址为 `mineru.net/apiManage/token`。按标号依次选择顶部 API、左侧 API 管理、创建 Token，再点击已有条目的复制图标。左侧还有 API 文档与限流策略。示例显示 pipeline3.4.0/vlm3.4.0，今日文件 0/5000、优先解析 0/1000 页，Token 数量 1/5。截图写明有效期 90 天、到期重新创建，属于拍摄时的界面。

| 名称 | Token | 截图状态 | 创建时间 | 到期时间 | 操作 |
|---|---|---|---|---|---|
| hm-insurance | 已遮挡 | 有效，剩余 3 个月 | 2026-07-29 16:04 | 2026-10-27 16:04 | 复制、删除 |

本地客户端从环境变量 `MINERU_TOKEN` 读取凭证。调试时只查看是否已配置，避免打印值。云端解析会提交文件，练习使用可公开样本。

## SDK 的返回值与排障

配套 Notebook 第 1、3 格导入依赖、创建客户端，第 5 格用 `flash_extract`，第 7 格用 `extract` 解析同一论文，均保存了 Markdown 输出。第 8 格保存到 `resources/output`。这些是课程样本，不代表每次任务都成功。

**补充（参考课程资料）**　上传、服务端解析、获取结果包、提取正文是不同步骤。先检查手头已有对象。以下为替换原来直接读取 `result.markdown` 的检查片段，未提交新任务。

```python
# precise 指向刚才精准解析返回的对象
print(precise.state)
if precise.state == "done" and precise.markdown:
    print(precise.markdown[:150])
else:
    print(precise.error)
```

| 观察 | 判断与下一步 |
|---|---|
| 查询响应 code=0，文件 state=failed | 查询已成功返回，文件仍然失败。保留原批次 ID，查询同一批次，避免反复收费或重复上传。 |
| 重试 5 次耗尽，正文为 None | 12 月 11 日记录显示课程 PDF 和示例 URL 都出现过失败。使用标准 HTTPS 地址，不能把 Markdown 转义反斜杠粘进 Python URL。 |
| 同一文件换 pipeline 成功，显式 vlm 仍失败 | 问题集中在当时的 VLM 路径。未取得首个内部错误，无法确认根因。需要跟踪时，可在有权限的下一次测试用 submit 保留批次 ID，再用 get_batch 查询。 |
| No zip data available | 旧变量 result 仍指向失败对象。检查成功对象 precise 是否有结果包，保存时调用同一对象的 save_all。目录写入前还要确认输出位置。 |

**命名与执行顺序**　Notebook 第 5、7、10 格反复给 `result` 赋值。这个名字拼写正确，但多次单独运行会混淆结果。可将三次返回值依次命名为 `flash_result`（轻量结果）、`precise_result`（精准结果）、`ocr_result`（扫描结果），同步更改后续读取处。命名只改善追踪，无法缩短云端重试。

## OCR 与 LangChain

第 10 格对扫描样本设置 `ocr=True` 并保存了输出。抽查一段已知文字，检查数字和标点。

![OCR 示例旁的插图](assets/46ac25a499d52942-image%204.png)

**图 2 文字版（原图 4）**　画面中有人端碗吃饭，左下角字幕为“真香”。这是示例旁的插图，图中没有耗时或识别准确率。

原文随后使用 `MinerULoader(source=..., mode="flash")` 和精准模式加载文档。先检查 `docs` 是否为空，再取 `docs[0].metadata` 与 `docs[0].page_content`，需要 OCR 时沿用对应加载器的参数。SDK 的结果对象与加载器返回的 Document 列表接口不同。

**下一步**　从已有结果中各挑一页普通文本和扫描页，记录页码、标题和一条漏识别的内容。如无结果文件，先保留待验证标记。

## 参考与补漏

对照 [Video2Book 模块 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/textbooks/%E6%A8%A1%E5%9D%9705_RAG%E7%B3%BB%E7%BB%9F%E3%80%81Milvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E7%9F%A5%E8%AF%86%E5%BA%93%E5%AE%9E%E6%88%98_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)（P104–P110）和[复习笔记 05](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/03-%E5%85%B6%E4%BB%96%E8%AF%BE%E7%A8%8B%E8%A1%A5%E5%85%85-Video2Book/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/AI%E5%BA%94%E7%94%A8/2026%E7%89%88LangChain%E6%95%99%E7%A8%8B/notes/%E7%AC%94%E8%AE%B005_RAG%E7%B3%BB%E7%BB%9FMilvus%E5%90%91%E9%87%8F%E6%95%B0%E6%8D%AE%E5%BA%93%E4%B8%8E%E5%AE%A2%E6%9C%8D%E5%AE%9E%E6%88%98_%E7%AC%94%E8%AE%B0.md)，参照[学习者指南的 RAG 部分](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/02-%E5%AD%A6%E4%B9%A0%E8%80%85%E7%AC%94%E8%AE%B0-study-notes/langchain-langgraph/2.%20LangChain_LangGraph_%E5%AE%8C%E6%95%B4%E6%8C%87%E5%8D%97.md)与 Python [模块17](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/textbooks/%E6%A8%A1%E5%9D%9717_AI%E5%BA%94%E7%94%A8%EF%BC%9A%E5%A4%A7%E6%A8%A1%E5%9E%8B%E9%83%A8%E7%BD%B2%E3%80%81%E7%BD%91%E7%BB%9C%E5%8D%8F%E8%AE%AE%E4%B8%8EAPI%E8%B0%83%E7%94%A8_%E7%B2%BE%E8%AF%BB%E5%85%A8%E4%B9%A6.md)、[笔记09](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACPython-AI%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/%E8%AE%A1%E7%AE%97%E6%9C%BA/%E7%BC%96%E7%A8%8B%E8%AF%AD%E8%A8%80/%E9%BB%91%E9%A9%AC%E7%A8%8B%E5%BA%8F%E5%91%98-Python-AI/notes/%E7%AC%94%E8%AE%B009_AI%E5%BA%94%E7%94%A8%E5%A4%A7%E6%A8%A1%E5%9E%8B%E9%83%A8%E7%BD%B2%E7%BD%91%E7%BB%9C%E5%8D%8F%E8%AE%AE%E4%B8%8EAPI%E8%B0%83%E7%94%A8_%E7%AC%94%E8%AE%B0.md)。本节重点核对了接口凭证、异步解析任务和文件状态的区别。两套课程的分集编号独立。

[课程 Notebook · 02.文档加载器-MinerU](../../../../../%E5%8F%82%E8%80%83%E8%B5%84%E6%96%99/%E9%BB%91%E9%A9%ACLangChain-LangGraph%E8%AF%BE%E7%A8%8B%E7%AC%94%E8%AE%B0/05-%E8%AF%BE%E7%A8%8B%E9%85%8D%E5%A5%97%E6%BA%90%E7%A0%81/%E8%B5%84%E6%96%99/jupyter/notebooks/%E7%AC%AC4%E7%AB%A0-RAG/02.%E6%96%87%E6%A1%A3%E5%8A%A0%E8%BD%BD%E5%99%A8-MinerU.ipynb) 的格号从 1 开始，包含 Markdown 格。配套文件只用于对照，本目录未找到对应的个人 Notebook。原 .py 为 0 字节，没有可修改的原脚本逻辑、命名或性能问题。正文示例单独标注验证范围。
