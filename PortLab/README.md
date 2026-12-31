# PortLab　两港推演室

多方博弈决策的多智能体仿真系统。政府决定是否拨款，供应商报价，媒体发布建议，企业在看不到同期对手订单的条件下采购。你可以在一个决策点暂停，创建分支，改变订单或预算，比较成交和收益。

[在线试单](https://portlab-kunme1.stunningemu256.chatgpt.site/) · [评测中心](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html) · [两港分支对照](https://portlab-kunme1.stunningemu256.chatgpt.site/studio/index.html#compare/7ec1462cf3af57f4/1cb481a87f305d09) · [研究数据](https://portlab-kunme1.stunningemu256.chatgpt.site/research/index.html) · [本地模型配置](v8/studio/README.md)

## 先试一张订单

线材厂有 126 单位资金，北港和西港的含税单价分别为 2.36 和 2.00。需求为 80 单位，每单位收入为 2.15，超出需求的部分不计收入。在首轮无拨付、其余两家企业申报不变时，以下三种订单产生了不同结果。

| 线材厂的申报 | 实收 | 现金毛利 | 全市场缺口 |
| --- | ---: | ---: | ---: |
| 两港各报 300 | 54.694 | −2.200 | 104.615 |
| 停购 | 0.000 | 0.000 | 153.028 |
| 只向西港报 63 | 40.449 | +6.067 | 133.514 |

前两行来自本地模型的推演。第三行是固定其他条件后的事后试单。企业毛利提高时，市场缺口仍可能扩大。所有金额、货量均为仿真单位。

## 评测中心

[零售市场](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market) · [跨模型比较](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#models) · [故障诊断](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#failures) · [系统性能](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#load)

**从终标追到成交。** 在[甲局第五期](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/form/R01/5)查看 R01。这家店买入 14 件，售出 13 件，收入与已售商品成本相等。期末仍持有 1 件，发生 8 点持有费。第六期终标因超预算被拒，这家店仍能卖出最后 1 件库存。

**同一笔预算怎样分给两种商品？** 在[甲局第一期的整单核算](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/form/R01/1/bill)中，R01 对两种商品各报 75 件，单价均为 800，合计 120,000，远超现金 22,500。若按同一比例缩量再向下取整，每种可报 14 件，合计 22,400。这是事后试算，原订单和实际成交记录保持不变。

**三个问题需要分开看。**

- [整局对照](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/form/compare)比较同一随机种子、相同席位分配下的干预。核算单提示初标总价、余额和单项上限。整单参考针对只超预算的初标。若没有重复商品、所有正数量出价达到底价，就把每项数量乘以同一比例「可用现金 ÷ 初标总价」，向下取整并保留单价。仅在参考单仍非空时提供给模型，模型可改写、照用或不采购。终标仍由模型提交，随后正常竞价和零售。参与者互为对手，不能把 120 张终标当成 120 场独立实验。
- [甲局配对重问](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/form/joint)固定历史、席位和采样种子，只在第二次出价前追加可选的整单算例。67 个入选位置中，合规非空终标从 0 张增至 47 张，其中 26 张与算例完全相同。重问没有进入拍卖，不能推出利润提高。
- [乙局支付上限](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/rotate/ceiling/5)检查结论对买家支付意愿有多敏感。乙局具名组原利润为 1,616。若各期分别拒绝售价超过底价 5 倍的交易，六次单期重算的利润合计变为 −335。每期都恢复原采购后的状态，没有把重算库存传到下期。

**同一种核算单，两局结果相反。** 甲局增加核算单后，销量从 179 件降至 18 件，乙局从 16 件升至 39 件。乙局干预组 46,634 的利润还受到一笔高价交易影响。第 5 期一名买家以底价的 446 倍买了 2 件商品，共支付 44,600。按底价的 5 倍逐期限制支付价后，[六期利润之和](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/paired/ceiling/5)降至 282.5。两场对照不足以证明干预能稳定改善市场表现。

**销量上升后，亏损来自哪里？** [乙局整单参考组](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/wallet/losses)六期售出 900 件，原组售出 16 件。整单参考组中 411 件低于各自的移动加权成本售出，468 件按成本售出，21 件高于成本售出。亏本销售涉及 17 家店，毛损合计 222,863。其他商品贡献毛利 2,140，扣除持有费 1,472.5 后，累计利润为 −222,195.5。销售收入 433,277 减去已售商品成本 654,000 和持有费，也可核对这一结果。

| 可追溯的账本 | 原始成交与毛损 |
| --- | --- |
| [R13 第 3 期](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/wallet/R13/3/loss) | 商品 1 以 22,500 中标 1 件，售出单价 200，毛损 22,300。 |
| [R01 第 2 期](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/wallet/R01/2/loss) | 商品 6 和 7 各售出 7 件，单位成本 800，售价 75，各亏 5,075。 |
| [R16 第 6 期](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/wallet/R16/6/loss) | [第 2 期购入](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/wallet/R16/2/orders)的 4 件商品 8，每件成本 2,000，第 6 期以每件 50 售完，毛损 7,800。 |

每种商品单独按账面价值核算。期初库存成本与本期实际中标支出相加，除以进货后可售件数，得到单位成本。单价只接受整数，页面给出的保本价取该成本向上取整，未计持有费。它只说明原销量对应的成本门槛，未模拟买家在新价格下的选择，也没有改写原订单。

**销量低是因为市场无法成交吗？** 在[甲局固定规则对照](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/form/control)中，20 家店同时按固定目标补货、加价 10% 销售，六期共售出 5,344 件。这个结果说明现有预算与供给允许更高的成交量。它同时改变了所有商店的行为，不能预测其中一家单独改用规则后的收益。另可打开[逐期销量集中度](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/form/shares)，点选销量居前的店铺查看账本。

零售市场与两港推演使用不同的交易协议。零售市场采用 [Market-Bench](https://arxiv.org/abs/2604.05523) 公开方法，在本地另行实现。模型实验每场由 Qwen3-4B 和 Qwen2.5-0.5B 各经营 10 家店，共六期，包含首标、终标与零售三步。表 4 向量原组与整单参考组使用 Qwen3-Embedding-8B 的本地量化权重。甲、乙两局使用词典匹配并收取持有费。仅有两个决策模型，没有复刻原论文的 20 种模型与十次重复。结果不能与原榜单直接排名。买家权重、浏览范围、生成温度和持有费率等参数也随表 4 对照一起变化，无法单独识别广告向量的作用。

**为什么表 4 向量原组没有成交？** [向量原组](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/ref)的 120 张终标全部超预算，没有一家店买到货，六期销量为零。买家在采购结算后才选店，这个结果无法说明向量匹配的效果。

[向量环境的整单参考组](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/refwallet/compare)是观察到这次失败后追加的探索性对照。两组均用种子 1701、相同席位和买家设置，每名买家看 12 家店，生成温度和持有费率均为零。干预组只在符合条件的初标后追加可选参考单，再完整运行六期。后续现金、库存和市场历史会随终标改变。每个条件只运行一场，差异不能归因为模型能力或单个机制的稳定作用。两组均未做词典场次的支付上限重算。

评测中心按甲局简写、甲局具名、甲局核算单、乙局具名、乙局核算单、乙局整单参考、表 4 向量原组和表 4 整单参考排列场次。为方便追查实际成交，首次打开时优先展示有销量的表 4 整单参考组，否则展示乙局整单参考组。零成交场次仍可在菜单中查看。

公开评测中心可直接离线打开 `web/evaluation/index.html`。在 PortLab 目录运行 `python3 -B tests/evaluation.py` 可以从随附数据重放竞价，核对逐商品库存、现金、利润及九项指标。词典组还能重放买家访问。向量组将公开成交和匹配统计视为观测值，未公开原始向量。同一脚本还会重放三个全市场固定规则对照组。重问、故障注入和本机计时仅核对汇总的一致性。另可运行 `node tests/concentration.cjs`，从逐商品销量复核网页表格中的成交店数、前四店份额、HHI 和基尼系数。运行 `node tests/margins.cjs` 可按期重建商品账面价值，逐行核对亏本件数、毛损、保本价和追溯入口。以上脚本均不发出模型请求。

故障诊断借鉴 [MAST](https://arxiv.org/abs/2503.13657) 的分类。七项协议规则覆盖预设的可见错误，另有 [33 个盲区样本](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#failures/blind)检验逐步重放的必要性。性能页测量本机回环服务，计时不含模型生成。

在[表 4 参数的整单组](https://portlab-kunme1.stunningemu256.chatgpt.site/evaluation/index.html#market/refwallet/losses)，120 张终标中 66 张合规非空，销量从 0 增至 954 件。827 件亏本、127 件平价，合计亏损 302,645 点，持有费为零。76 次展示的整单参考中，有 50 张终标与参考逐项相同。该对照揭示了成本和零售价之间的偏差，不能据此判定模型独立学会了预算分配。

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

打开 [本机工作台](http://127.0.0.1:8742/)。未配置模型时可以查看已存回放。在推演现场点「核验本局」，工作台会逐步重放该场已保存的记录和它的父级档案。此功能需要本机服务，静态站点没有该按钮。仅运行浏览器体验版可直接打开 `web/index.html`，或将 `web/` 作为静态站点根目录。模型推理通过 LangChain 封装，使用 LangSmith 本地追踪结构。示例中的请求标识已重新编码，未收录私有会话、云端密钥、模型文件及论文原件。

### 本机服务与历史读取

服务只监听 `127.0.0.1`，端口被占用时按终端给出的地址访问。按 Control+C 停止。你可以用 `--port 8750 --data ./my-sessions` 指定其他端口和独立档案目录。手动提交、结算、分支与回放只需 Python 标准库。自动推理需单独配置模型，同一时间推进一场。

本地版首次列出场次时，按场次编号记住初始行动计划的总步数。后续读取仍会更新进度、版本和分支状态。重启后从档案重建，原有文件格式不变。在单机、64 条档案、4 个并发读取客户端的四轮对照中，完整场次读取的第 95 百分位耗时从 16.609 毫秒降至 3.006 毫秒。该测试使用本机 HTTP 接口，未启动模型，未计浏览器渲染。

## 复核

```sh
python3.12 -B v8/studio/verify.py
python3.12 -B tests/cross.py
python3.12 -B tests/evaluation.py
node tests/concentration.cjs
node tests/margins.cjs
```

前端脚本与跨实现检查需要 Node.js 18 或更新版本。交叉核验包含 8 个示例轮次、320 个随机市场及两个分支对。另行配置真实模型后的连通测试见 [本地说明](v8/studio/README.md)。

浏览器的研究页展示封存的实验汇总。四格重算只在历史可比时进行。订单分摊属于账本归因，单方最优反应只适用于固定其他买方的末轮。历史金额检验用于排除不相容的轨迹，不能据此预测政策效果。

交互推演思路参考 [TradeDocket](https://github.com/RoderickDevX/TradeDocket)。历史指标参考 [联合国 Comtrade](https://comtradeplus.un.org/)。本项目在独立仿真协议中实现交易结算、同源分支比较与策略检验。
