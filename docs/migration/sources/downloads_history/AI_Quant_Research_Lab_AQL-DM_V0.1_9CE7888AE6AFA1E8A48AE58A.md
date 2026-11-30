# AI Quant Research Lab

# AQL-DM V0.1 公共数据模型最终技术确认报告

| 项目 | 内容 |
|---|---|
| 文档编号 | AQL-DM-V0.1-FINAL-TECH-CONFIRM-01 |
| 确认对象 | 《跨模块基础数据模型 V0.1.1.2 最终澄清送审稿》 |
| 对象文件 SHA-256 | `86797801d8915cc394d993e73a5a5f6a61cfc8765e0ce0db95ec91c8a7ed0fae` |
| 修订差异报告 | 《V0.1.1.1 → V0.1.1.2 修订差异报告》 |
| 差异报告 SHA-256 | `4a046b1fcede7c8d97e3c98a47d11817bb934c464d16700a82431e837d52d016` |
| 上游规范 | TR-01 第五轮研究规范 V1.2.1.1 |
| 上游规范 SHA-256 | `79e6e367fb62c368731299d8d3a088fa58b53a4fd209f04dfc375b13b86afcd4` |
| 技术确认方 | B2（项目最高技术负责人） |
| 日期 | 2026-11-29 |
| 状态 | B2 最终技术确认完成，提交 A 最终审核与正式批准 |

---

## 一、最终技术结论

**B2 技术确认结论：AQL-DM V0.1 公共数据模型在逻辑数据合同层面，已具备提交 A 正式批准的技术条件。**

本结论基于 A 已完成的 V0.1.1.2 技术正文审核、R01～R09 修订闭环确认，以及本报告所列文件身份和静态一致性核验。

本报告不构成 A 的正式批准，不代表数据库物理设计、数据管道、Python 业务代码或生产系统已经实现，也不解除 B 窗口的开发冻结。AQL-DM V0.1 在 A 正式批准前仍不生效。

B2 未修改 V0.1.1.2 规范正文，未重新打开 R01～R09，未改变 TD-01～TD-12，未修改 TR-01 V1.2.1.1。

## 二、最终对象模型与版本模型确认

### 2.1 对象模型

确认规范采用五层逻辑数据域：

- L0：参考与市场主数据；
- L1：原始与标准化行情；
- L2：识别与分析对象；
- L3：解释与研究对象；
- L4：运行与验证治理。

核心对象覆盖 Market、Instrument、Venue、Timeframe、DataSource、MarketData、DataQuality、DataRevision、Pivot、Swing、TradingRange、RangeBoundary、WyckoffEventFact、EventInterpretation、MarketStructure、StructureInterpretation、MarketRegime、Evidence、Annotation、AlgorithmRun、AlgorithmVersion、ParameterSet、ValidationRecord、ObjectRelationship 等对象。

对象类别区分了客观行情事实、算法识别产物、理论解释、结构判断、人工标注及验证记录；MarketRegime 与 MarketStructure 独立建模，不以市场趋势状态替代威科夫结构类型。

### 2.2 身份与版本

确认以下身份边界清晰且可执行为逻辑合同：

1. 稳定逻辑身份 ID 表示持续存在的业务对象。
2. 不可变版本记录 ID 精确定位某一历史版本。
3. 版本序号只用于排序和展示，不作为外键或跨模块精确引用。
4. `supersedes_*` 必须指向不可变版本 ID。
5. 更新、纠错、撤回、失效、拆分、合并和重跑均保留历史记录，不以原位覆盖代替版本演进。
6. 跨 Run 默认隔离输出身份；需要比较时通过显式对应关系表达，不自动合并身份。
7. Pivot、Swing、TradingRange、RangeBoundary 采用稳定 ID、不可变版本 ID、版本序号三层身份。

### 2.3 Venue 唯一归属与历史快照

确认 V0.1.1.2 已统一：

- `Instrument.venue_id` 是唯一、权威的 Venue 归属字段。
- `InstrumentVersion.venue_id` 仅为所属 Instrument 权威归属的只读版本快照，不构成第二个归属来源。
- 两者必须一致；新增 InstrumentVersion 不得改变既有 `instrument_id` 的 Venue 归属。
- 不同 Venue 的同一经济标的必须使用不同 `instrument_id`。
- MarketDataVersion 的 `venue_id` 必须同时匹配 Instrument 权威字段和 InstrumentVersion 快照。

该语义保留 R04 决策，并使 R08 的历史版本精确引用成立。

## 三、统一时间模型确认

确认公共时间统一采用 UTC，保留来源原始时间和精度；展示层才转换本地时区。无时区本地时间不得直接写入公共时间字段。

确认以下时间语义不可互相替代：

- `event_time`：市场或外部事件发生时间；
- `knowledge_time`：系统首次拥有足以形成记录/判断的信息的时间；
- `decision_time`：系统实际形成判断的时间；
- `data_available_time`：某一输入数据版本实际可读取的时间；
- `data_cutoff_time`：本次计算允许读取的市场事件时间上界；
- `record_created_at`：不可变记录首次持久化时间；
- `valid_from` / `valid_to`：业务有效时间区间；
- `processing_started_at` / `processing_completed_at`：运行级处理时间。

确认因果约束：所有输入必须在对应判断时刻已可用；输入事件时间必须满足数据截止规则；知识时间不得晚于决策时间；后续数据修订不得静默改写历史决策。批量 Run 的完成时间不能替代每个输出对象版本自己的 `knowledge_time` 与 `decision_time`。

时间精度不足时必须保留区间和精度标识，不得将 OHLC bar 内未知的极值时刻伪装成精确时间点。

## 四、对象关系与生命周期确认

确认关系模型同时支持：

- 明确类型、基数、可空性、有效时间、版本和关闭规则；
- 关系自身具有 `relationship_id`、`relationship_version_id` 和端点对象/版本引用；
- 关系端点必须存在且类型匹配；
- 需要历史版本精确引用时，不得仅引用稳定对象 ID；
- 多对多关系以独立关系记录表达，保留有效期、证据和关系属性；
- 逻辑关闭/失效，不物理级联删除研究历史。

确认有效时间区间统一采用左闭右开 `[valid_from, valid_to)`。Primary Parent 切换要求在逻辑事务内原子完成，并校验自关联、循环、有效区间冲突和任一有效时点唯一归属。相同时间戳不能单独用于推断先后，需使用可验证来源序号、决策序号或事务标识。

生命周期状态域分别管理数据接入、数据质量、算法识别、事实、解释、结构、市场状态、人工审核、运行和验证；`INVALIDATED`、`SUPERSEDED`、`WITHDRAWN`、`CLOSED`、`REJECTED` 的语义不混用。

## 五、数据质量及完整性约束确认

确认数据层级区分 Raw、Canonical、Derived、Interpreted、Annotated。Raw 不被清洗覆盖，规范化行情保留来源版本与转换规则版本，派生和解释结果以新版本追加。

确认质量等级 Q0～Q5 与用途范围关联，缺失 K 线、重复数据、时间戳错位、异常价格/成交量、来源中断、多源冲突、OHLC 路径歧义、数据延迟、历史修订和来源撤回均有显式处理原则。

确认以下原则：

1. 不自动补造原始 OHLC；展示占位或特定用途补值必须显式标记。
2. 多源冲突保留来源分支，不通过逐字段混拼制造不存在的行情事实。
3. 历史修订创建新 DataRevision 和 MarketDataVersion，并追踪受影响的 Run 与派生对象。
4. 受影响的历史输出不原位改写；需要重算时创建新 Run 和新输出版本/身份。
5. Venue、Instrument 身份或 InstrumentVersion 引用不一致时，相关记录进入 DataQuality 异常/隔离，不得进入正常算法输入。

## 六、AlgorithmRun 与输入快照追溯机制确认

确认 AlgorithmRun 最低追溯信息包括 Run ID、算法身份/版本、参数版本、输入数据集、输入快照、输入版本 manifest、数据截止时间、最大输入可用时间、处理开始/完成时间、运行状态、输出版本清单及记录创建时间。

确认每个算法输出对象版本必须独立绑定：

- `algorithm_run_id`；
- `algorithm_version_id`；
- `parameter_set_version_id`；
- `input_snapshot_id`；
- 对应输出自己的 `knowledge_time` 与 `decision_time`。

`source_market_data_version_ids` 只表达直接来源行情版本，不能替代完整输入快照。Fingerprint 用于运行可比性摘要，不替代 Run ID，也不构成对象身份合并依据。

确认研究阶段可复现性目标至少为 R2（可精确定位输入数据版本/快照）；正式回测/生产前目标为 R3/R4，需补齐代码、依赖环境、随机种子、数值容差及输出核验。

## 七、五模块数据合同确认

确认五个模块合同均继承统一公共规则：

| 模块 | 输入/输出边界确认 | 关键约束 |
|---|---|---|
| TR-01 | 消费主数据、行情版本、质量、算法与参数版本；输出 Pivot、Swing、关系、ATR 快照及证据 | 严格继承 TR-01 V1.2.1.1；不改变其波段规则、CEXG-1、ATR 六组实验及 A2 时间因果 |
| TR-02 | 消费 SwingVersion、PivotVersion、MarketDataVersion；输出 TradingRange、RangeBoundary 候选及证据 | 精确引用上游版本；不得将事后确认的区间伪装成实时已知 |
| TR-03A | 消费 TradingRange、RangeBoundary、MarketDataVersion；输出边界新版本、关系/状态和运行记录 | 边界状态分离；有效区间左闭右开；质量降级时暂停自动切换 |
| TR-03B | 消费区间、边界、Swing、Pivot、行情和证据；输出 Event Fact、解释、结构及相关状态 | 事实与解释分离；四项算法运行追溯齐全；证据不足时保持未决 |
| TR-04 | 消费 Run、算法/参数、数据快照、对象版本、标注和证据；输出 ValidationRecord 与统计结果 | 样本隔离、精确版本引用、统计方法可追溯；证据不足时输出 INCONCLUSIVE |

凡消费 MarketDataVersion 的模块，均须保留 `market_data_version_id`、`instrument_id`、`instrument_version_id`、`venue_id`，并执行 Instrument 权威归属、InstrumentVersion 快照、MarketDataVersion Venue 三层一致性校验。

## 八、TD-01～TD-12 最终决策确认

B2 确认规范第十五章已完整保留并落实 A 已批准的十二项决策：

| 决策 | 最终公共规则 | 技术确认 |
|---|---|---|
| TD-01 | 有效时间统一 `[valid_from, valid_to)` | 已落实 |
| TD-02 | `supersedes_*` 指向不可变版本 ID | 已落实 |
| TD-03 | 公共记录创建时间统一 `record_created_at` | 已落实 |
| TD-04 | 公共时间 UTC，保留源时间与精度 | 已落实 |
| TD-05 | 算法输出绑定 Run、AlgorithmVersion、ParameterSetVersion、InputSnapshot | 已落实 |
| TD-06 | 原始数据不可覆盖，修订另存 | 已落实 |
| TD-07 | MarketRegime 与 MarketStructure 独立建模 | 已落实 |
| TD-08 | 关系记录有自身 ID、版本和有效时间 | 已落实 |
| TD-09 | 关系型元数据 + 不可变行情文件层作为优先评估方向，不锁定产品 | 已落实 |
| TD-10 | 跨 Run 默认隔离输出身份 | 已落实 |
| TD-11 | Pivot、Swing、TradingRange、RangeBoundary 采用三层身份 | 已落实 |
| TD-12 | 旧时间字段按映射表迁移，不机械改写语义 | 已落实 |

本报告不修改上述决策，也不将其重新列为待决事项。

## 九、R01～R09 修订闭环确认

根据 A 已提交的审核结论及最终验收通知，B2 确认：

- R01～R06：维持 A 此前审核通过结论；
- R07：Venue 关系图独立关系线删除，图示与权威字段语义统一；
- R08：MarketDataVersion 精确引用 InstrumentVersion，并落实三层 Venue 一致性及异常隔离；
- R09：Event Fact 补齐 Run、算法版本、参数版本和输入快照四项追溯字段。

A 已确认 V0.1.1.2 技术正文审核通过，且差异报告 SHA-256 修正通过。B2 本轮不重新开启任何 R 项。

## 十、尚存风险、限制及未解决事项

以下事项属于真实数据、统计实证或工程实施阶段的验证任务，不构成当前逻辑数据合同的未决技术决策：

1. **数据源政策配置**：各 Instrument/Venue/Timeframe 的主备来源、优先级、切换阈值和回退行为仍需按实际数据源配置与验证。
2. **时间质量**：交易所时钟、接入延迟、系统时钟同步误差和时间精度分布需实测。
3. **OHLC 路径歧义**：单根 K 线内 High/Low 先后未知，回测需采用更细数据或保守规则。
4. **质量阈值**：Q0～Q5 的用途门槛需结合周期和研究目的校准，不能仅凭文档推定有效。
5. **跨 Run 对象对应**：不同算法版本、数据源和重跑结果之间的对象匹配策略需样本验证，不得自动合并身份。
6. **结构拆分/合并**：TradingRange、MarketStructure 等对象的拆分合并一致性需真实样本验证。
7. **存储与查询性能**：数据规模、查询延迟、回测并发、归档与存储成本需基准测试后再做物理选型。
8. **工程完整性约束**：外键、时间区间互斥、三层 Venue 校验、原子关系切换和 DataQuality 隔离需在选定技术栈中实现并测试。
9. **R3/R4 可复现性**：代码构建、依赖环境、随机性、数值容差和输出核验须在正式回测/生产前补齐。
10. **模式演进治理**：Schema Version、枚举版本、兼容策略、迁移记录及消费者清单需在工程实施中建立治理流程。

另有一项**文档控制提示**：当前送审文件正文开头的标题/文档编号元数据仍保留 V0.1.1.1 字样，而修订记录、文档声明、V0.1.1.2 JSON 示例和文件名均指向 V0.1.1.2。该问题不改变已审核的数据模型字段语义，但正式归档/发布时应以本报告列明的完整文件 SHA-256 作为本次技术确认对象的唯一文件身份；如 A 要求封面元数据完全一致，可在正式发布副本中另行做纯文控勘误，不应借此重新打开模型决策或改变规范正文语义。

## 十一、与 TR-01 V1.2.1.1 的兼容性确认

B2 已核对当前可用的 TR-01 V1.2.1.1 规范文件及 V0.1.1.2 的接口继承条款。未发现需要推翻 TR-01 原有波段识别规则的原则性冲突。

确认以下边界保持不变：

- TR-01 波段识别规则、CEXG-1、ATR 六组实验、A2 时间因果和三层事件/结构解释原则不被本报告改写；
- `swing_version_id` 等跨模块接口字段增补不改变 TR-01 原有算法规则；
- 旧时间字段按实际语义映射，不机械改写历史记录；
- 未经 A 批准，不反向修改 TR-01 V1.2.1.1 正式文本。

## 十二、文件身份与核验记录

| 文件 | SHA-256 | 用途 |
|---|---|---|
| V0.1.1.2 最终澄清送审稿 | `86797801d8915cc394d993e73a5a5f6a61cfc8765e0ce0db95ec91c8a7ed0fae` | 本次最终技术确认对象 |
| V0.1.1.1 → V0.1.1.2 修订差异报告 | `4a046b1fcede7c8d97e3c98a47d11817bb934c464d16700a82431e837d52d016` | 增量修订与完整性记录 |
| TR-01 V1.2.1.1 规范文件 | `79e6e367fb62c368731299d8d3a088fa58b53a4fd209f04dfc375b13b86afcd4` | 上游约束核对对象 |

本轮静态核验：

- V0.1.1.2 文件 SHA-256 与 A 已独立核验值一致；
- 修订差异报告 SHA-256 与 A 已验收值一致；
- 规范内 4 个 JSON 代码块全部解析成功，其中 3 个示例明确使用 `AQL-DM-0.1.1.2`，第 4 个为关系示例且未声明 schema_version；
- 附录 A 不存在旧的独立 `VENUE—INSTRUMENT` Mermaid 关系线；
- TD-01～TD-12、R07～R09、五模块合同及三层 Venue 约束均可在规范中定位；
- 本轮未修改规范正文。

## 十三、正式生效条件与权限边界

B2 的技术意见为：**AQL-DM V0.1 已具备逻辑数据合同层面的正式批准条件，建议 A 批准其生效。**

但正式生效仍须依次满足：

1. A 独立审核本《最终技术确认报告》；
2. A 明确批准 AQL-DM V0.1 生效，并确定正式合同基线文件及版本身份；
3. A 发布或确认后续工程阶段任务书，明确 B 的工程范围、交付物、测试门槛和授权边界。

在 A 正式批准前：

- AQL-DM V0.1 仍为待批准状态；
- B 窗口继续冻结正式 Python 业务开发；
- 不启动数据库物理设计、迁移脚本或生产 API 实施；
- 本报告不构成任何开发授权。

---

**提交方：B2（项目最高技术负责人）**  
**提交日期：2026-11-29**  
**报告状态：最终技术确认完成，提交 A 独立审核**
