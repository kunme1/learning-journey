# PortLab　两港推演室

多方博弈决策的多智能体仿真系统。政府决定是否拨款，供应商报价，媒体发布建议，企业在看不到同期对手订单的条件下采购。你可以在一个决策点暂停，创建分支，改变订单或预算，比较成交和收益。

[在线试单](https://portlab-kunme1.stunningemu256.chatgpt.site/) · [两港分支对照](https://portlab-kunme1.stunningemu256.chatgpt.site/studio/index.html#compare/7ec1462cf3af57f4/1cb481a87f305d09) · [研究数据](https://portlab-kunme1.stunningemu256.chatgpt.site/research/index.html) · [本地模型配置](v8/studio/README.md)

## 先试一张订单

线材厂有 126 单位资金，北港和西港的含税单价分别为 2.36 和 2.00。需求为 80 单位，每单位收入为 2.15，超出需求的部分不计收入。在首轮无拨付、其余两家企业申报不变时，以下三种订单产生了不同结果。

| 线材厂的申报 | 实收 | 现金毛利 | 全市场缺口 |
| --- | ---: | ---: | ---: |
| 两港各报 300 | 54.694 | −2.200 | 104.615 |
| 停购 | 0.000 | 0.000 | 153.028 |
| 只向西港报 63 | 40.449 | +6.067 | 133.514 |

前两行来自本地模型的推演。第三行是固定其他条件后的事后试单。企业毛利提高时，市场缺口仍可能扩大。所有金额、货量均为仿真单位。

## 三项可复算的实验

- [政府选择](https://portlab-kunme1.stunningemu256.chatgpt.site/evidence/index.html#order)　从两种模型的 1,296 次归档回答中选择开局，按相同六票预算比较固定顺序和平衡顺序。平票单列。点击“看缺口相同的反例”，核对一致性和缺口的区别。
- [三厂偏离](https://portlab-kunme1.stunningemu256.chatgpt.site/deviation/index.html)　改变企业订单或目标，在固定报价的首轮采购中检查单方最优反应和相容的开工价值。两组均衡是构造解，A、B 是模型记录。
- [历史可达性](https://portlab-kunme1.stunningemu256.chatgpt.site/evidence/index.html#history)　逐局核对大豆进口货值。可执行基线只读取当时信息，事后整数方案会使用历史结果，只用来估计误差界。
- [论文与方法](https://portlab-kunme1.stunningemu256.chatgpt.site/evidence/index.html#reading)　列出九篇文献如何影响实验设计和结论范围。

在 PortLab 目录运行 `python3 -B tests/evidence.py` 和 `node tests/deviation.cjs` 可复算公开数据。目录 `web/evidence` 保存脱敏的选择矩阵、清算摘要及文献，`web/deviation` 为浏览器端求解器。均可直接打开各自的 `index.html`。公开站点不会调用本机模型或读取个人密钥。

## 两种运行方式

| 功能 | 浏览器公开版 | 本地 Python 版 |
| --- | --- | --- |
| 现成案例 | 四场脱敏回放，可查看输入及分支差异 | 支持档案持久化、校验和逐步重放 |
| 新局决策 | 人工操作或透明的规则策略，刷新前请留意页面提示 | 按角色选择本地 Qwen 模型，保留人工接管记录 |
| 数据 | 浏览器当前标签页 | 本地目录 `v8/studio/local/` |
| 依赖 | 现代浏览器 | Python 3.12，模型采样另需权重、llama-server 和 Python 依赖 |

从仓库获取本项目的单独目录，避免下载其他学习材料。

```sh
git clone --depth=1 --filter=blob:none --sparse -b portlab https://github.com/kunme1/learning-journey.git
cd learning-journey
git sparse-checkout set PortLab
cd PortLab
python3.12 -B v8/studio/server.py --no-browser
```

打开 [本机工作台](http://127.0.0.1:8742/)。未配置模型时可以查看已存回放。仅运行浏览器体验版可直接打开 `web/index.html`，或将 `web/` 作为静态站点根目录。模型推理通过 LangChain 封装，使用 LangSmith 本地追踪结构。示例中的请求标识已重新编码，未收录私有会话、云端密钥、模型文件及论文原件。

## 复核

```sh
python3.12 -B v8/studio/verify.py
python3.12 -B tests/cross.py
```

第二条命令及第一条中的前端测试需要 Node.js 18 或更新版本。交叉核验包含 8 个示例轮次、320 个随机市场及两个分支对。另行配置真实模型后的连通测试见 [本地说明](v8/studio/README.md)。

浏览器的研究页展示封存的实验汇总。四格重算只在历史可比时进行。订单分摊属于账本归因，单方最优反应只适用于固定其他买方的末轮。历史金额检验用于排除不相容的轨迹，不能据此预测政策效果。

交互推演思路参考 [TradeDocket](https://github.com/RoderickDevX/TradeDocket)。历史指标参考 [联合国 Comtrade](https://comtradeplus.un.org/)。本项目在独立仿真协议中实现交易结算、同源分支比较与策略检验。
