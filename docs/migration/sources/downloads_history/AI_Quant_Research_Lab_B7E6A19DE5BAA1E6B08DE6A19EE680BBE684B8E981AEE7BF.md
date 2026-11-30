# AI Quant Research Lab

# 跨模块基础数据模型 V0.1.1.1 最终修订研究规范（送审稿）

| 项目 | 内容 |
|---|---|
| 文档编号 | AQL-DM-V0.1.1.1-SPEC |
| 文档名称 | AI Quant Research Lab 跨模块基础数据模型 V0.1.1.1 最终修订研究规范 |
| 版本 | V0.1.1.1 |
| 文档状态 | 第二轮审核补充修订送审稿，尚未批准生效 |
| 任务编号 | AQL-DM-V0.1 |
| 任务发布方 | A（项目经理） |
| 研究与技术负责人 | B2（项目最高技术负责人） |
| 前置规范 | TR-01 第五轮研究规范 V1.2.1.1（2026-11-29 正式生效） |
| 适用模块 | TR-01、TR-02、TR-03A、TR-03B、TR-04，以及未来市场状态与策略研究模块 |
| 研究边界 | 逻辑数据模型、字段语义、身份版本、时间、关系、生命周期、质量、运行追溯、存储方向与模块合同；不包含正式业务代码和物理数据库实施 |
| 上一版本 | V0.1.1 |
| 修订依据 | A 对 V0.1.1 的第二轮正式审核报告及 R07～R09 补充修订通知 |
| 生效状态 | 待 A 第二轮审核、B2 最终技术确认及 A 正式批准；本稿不得作为已生效工程合同使用 |

---

## 文档声明

本规范以已生效的 TR-01 V1.2.1.1 为上游约束，在 V0.1.1 基础上按 A 第二轮审核意见完成 R07～R09 补充修订。本文区分“已由 A 决定并落实的合同规则”“送审设计”“待实证验证”。A 已明确批准的 TD-01～TD-12 继续保持已批准状态；V0.1.1.2 整体仍是送审稿，未经 A 最终批准不得作为已生效工程合同或开发授权。

本 V0.1.1.2 送审稿仅完成 A 最后澄清项：统一 `Instrument.venue_id` 权威归属与 `InstrumentVersion.venue_id` 只读快照语义，并同步 R08 三层 Venue 一致性校验；不改变现有架构和其他已批准决策。

本规范不选择最终波段算法，不冻结 ATR 参数，不定义交易策略，不判断威科夫理论代理的实证有效性，也不批准任何 Python 业务实现。文中的 JSON、Mermaid、伪代码均为逻辑示例，不是已实现程序。

**V0.1 的核心目标不是把所有数据塞进一张表，而是建立一套跨模块一致、历史可追溯、时间因果正确、对象身份不混淆的数据合同。**

## 修订记录

| 版本 | 修订内容 | 状态 |
|---|---|---|
| V0.1 | 首轮完整研究规范 | 已提交 A 第一轮审核，未生效 |
| V0.1.1 | 按 R01～R06 统一创建时间、识别对象版本 ID、事实来源版本引用、Instrument/Venue 归属、AlgorithmRun 时间粒度及 TD 决策落实表 | 已提交第二轮审核，未生效 |
| V0.1.1.1 | 按 R07～R09 修正 Venue 关系图、MarketData 对 InstrumentVersion 的精确引用及 Event Fact 算法运行追溯字段 | 已提交 A 最终验收，因 Venue 字段语义澄清退回定向修订 |
| V0.1.1.2 | 按 A 最后澄清通知统一 Instrument.venue_id 权威归属与 InstrumentVersion.venue_id 只读快照语义 | 最终澄清送审，未生效 |

## 目录

1. 目标、范围与设计原则  
2. 总体架构与对象分类  
3. 核心对象字典（D01）  
4. 身份、版本与替代关系规范（D02）  
5. 统一时间规范（D03）  
6. 时间区间与关系有效性规范（D04）  
7. 跨模块对象关系模型（D05）  
8. 生命周期与状态管理（D06）  
9. 数据质量与异常处理（D07）  
10. 算法运行与结果追溯（D08）  
11. 存储与查询技术建议（D09）  
12. 模块数据合同（D10）  
13. 统一字段字典与示例（D11）  
14. 冲突、风险与待实证事项（D12）  
15. 技术决策清单（D13）  
16. V0.1 完整性检查与验收映射（D14）  
附录 A：对象关系图  
附录 B：关键 JSON 逻辑示例  
附录 C：时间线与历史回放示例  
附录 D：外部参考资料及核验状态

---

# 第一章 目标、范围与设计原则

## 1.1 总体目标

建立一套由全部研究模块共同遵守的基础数据模型，使系统能够：

- 在同一市场、标的、交易场所、数据源和周期语境下识别并引用同一数据对象；
- 区分客观行情事实、算法识别结果、理论解释、结构判断、人工标注和验证结论；
- 保留稳定对象身份与不可变版本记录，能够重建任一历史时点系统当时知道什么、依据什么、作出什么判断；
- 通过明确的时间字段和因果约束，避免未来数据泄漏及历史回填；
- 支持 TR-01 至 TR-04 分工协作，而不让下游模块私自重定义上游公共字段；
- 支持实时处理、历史回放、算法比较、样本验证和后续策略研究；
- 在不提前锁定数据库产品的情况下，为未来工程实施提供足够明确的逻辑数据合同。

## 1.2 范围内事项

V0.1 负责逻辑层的数据定义、关系、身份、版本、时间、生命周期、质量、可追溯性、模块接口和存储方向建议。它也负责提出后续开发前必须解决的约束与决策点。

## 1.3 范围外事项

本阶段不负责：

1. 选择或优化最终生产波段算法；
2. 决定 ATR 周期、倍数、阈值或六组实验胜出者；
3. 完整定义威科夫事件的量化代理和最终判定阈值；
4. 定义开仓、平仓、仓位、止损止盈或交易策略；
5. 设计交易所下单、跟单、账户管理和资金风控程序；
6. 确定最终数据库产品、云厂商、部署拓扑或消息队列；
7. 编写正式业务代码、迁移脚本或生产 API。

## 1.4 设计原则

| 原则 | 强制含义 |
|---|---|
| 单一语义源 | 公共字段只定义一次；模块不得为同名字段赋予不同含义 |
| 身份与版本分离 | 稳定逻辑身份、不可变版本记录 ID、版本序号是三个不同概念 |
| 追加优先 | 事实、解释、运行和关系的历史版本不原位覆盖；纠错以新版本表达 |
| 时间因果 | 决策只能使用 decision_time 前已可用且未超过 data_cutoff_time 的数据 |
| 事实与解释分离 | 原始事实、算法结果、理论解释、人工判断分别建模 |
| 可追溯 | 每个派生对象必须能够追溯输入数据、算法、参数、规则、运行和证据 |
| 模块自治但合同统一 | 模块可拥有内部字段，但公共输入输出必须符合统一合同 |
| 不过度建模 | V0.1 不引入无明确用途的对象，不提前建立交易执行域模型 |
| 失败显式化 | 缺失、冲突、歧义、延迟和运行失败必须显式记录，不静默猜测 |
| 规范分级 | 已批准合同规则、送审设计和待实证验证不得混写 |

## 1.5 设计结论分类

- **规范要求（MUST）**：由 TR-01 继承或本 V0.1 作为跨模块公共规则提出；V0.1 获批后适用。
- **推荐设计（SHOULD）**：B2 推荐的逻辑设计，需 A 审核后纳入合同。
- **可选（MAY）**：不影响基础语义的扩展能力。
- **已批准决策（APPROVED）**：A 已明确批准并由本稿落实的公共合同规则。
- **待实证验证（EXPERIMENT）**：需要样本、回放或统计检验，不能提前宣称正确。

---

# 第二章 总体架构与对象分类

## 2.1 五层逻辑数据域

建议采用五层逻辑域，而不是按单个研究模块各自建立互不兼容的数据表。

| 层级 | 数据域 | 主要对象 | 数据性质 |
|---|---|---|---|
| L0 | 参考与市场主数据 | Market、Instrument、Venue、Timeframe、DataSource | 相对稳定的定义与标识 |
| L1 | 原始与标准化行情 | MarketData、DataQuality、DataRevision | 原始事实、规范化事实、修订记录 |
| L2 | 识别与分析对象 | Pivot、Swing、TradingRange、RangeBoundary、WyckoffEventFact | 算法或规则生成的结构化结果 |
| L3 | 解释与研究对象 | EventInterpretation、MarketStructure、StructureInterpretation、MarketRegime、Evidence、Annotation | 解释、关系、研究判断与人工标注 |
| L4 | 运行与验证治理 | AlgorithmRun、AlgorithmVersion、ParameterSet、ValidationRecord、SchemaVersion | 运行追溯、验证、规范版本 |

注意：L0-L4 是逻辑分层，不是必须对应五个数据库、五个服务或五个物理存储。物理部署留待工程阶段。

## 2.2 对象类别

| 类别 | 对象 | 是否客观行情事实 | 是否算法/解释产物 |
|---|---|---:|---:|
| 主数据 | Market、Instrument、Timeframe、Venue、DataSource | 否 | 否 |
| 行情数据 | MarketData | 是（源数据记录） | 否 |
| 质量与修订 | DataQuality、DataRevision | 对源数据质量/修订的记录 | 否 |
| 市场识别 | Pivot、Swing、TradingRange、RangeBoundary | 否，属于识别对象 | 是 |
| 事件事实 | WyckoffEventFact | 只记录可观察市场事实，不含威科夫标签 | 是（事实抽取产物） |
| 解释 | EventInterpretation、StructureInterpretation | 否 | 是 |
| 结构与状态 | MarketStructure、MarketRegime | 否 | 是，且两者语义独立 |
| 证据与标注 | Evidence、Annotation | Evidence 指向证据来源；Annotation 是人工记录 | 是/人工 |
| 运行与验证 | AlgorithmRun、AlgorithmVersion、ParameterSet、ValidationRecord | 否 | 是 |

## 2.3 对象身份域

对象身份必须在各自类型内唯一。不同对象类型即使业务含义相关，也不得共享同一 ID 字段空间。例如 `swing_id` 不得用作 `pivot_id`，`event_fact_id` 不得用作 `event_interpretation_id`。

所有公共对象引用应使用类型明确的外键字段，例如 `source_market_data_version_id`、`related_swing_id`。不建议在核心合同中仅使用无类型的 `target_id`；如使用通用关联表，必须同时携带 `target_object_type` 并由完整性校验保证类型正确。

## 2.4 最小增补对象建议

任务书要求的 18 类对象是最低范围。B2 建议只增补以下 5 类辅助对象，理由均为跨模块必要：

| 增补对象 | 必要性 | 边界 |
|---|---|---|
| Venue | 每个具体 Instrument 在 V0.1 中归属于一个确定 Venue；跨场所的经济标的关联另行建模 | 不代表交易账户或经纪商 |
| DataSource | 数据来源、延迟、修订政策和质量差异需要独立管理 | 不等于数据文件本身 |
| DataRevision | 原始数据修订需保留新旧版本及影响范围 | 不覆盖原始数据 |
| ObjectRelationship | 父子、引用、证据、拆分合并等关系需要有身份、版本、时间和完整性约束 | 不取代对象本身 |
| ParameterSet | 参数集合需独立身份和版本，避免只记录散落参数值 | 不代表策略或最终算法 |

不建议 V0.1 增加订单、账户、仓位、交易信号、风险指令等执行域对象，避免越界。

---

# 第三章 核心对象字典（D01）

## 3.1 对象总表

| 对象 | 稳定身份字段 | 不可变版本 ID | 主要职责 | 主要归属域 |
|---|---|---|---|---|
| Market | `market_id` | `market_version_id`（如需修订） | 市场/资产类别/交易制度语境 | 主数据 |
| Instrument | `instrument_id` | `instrument_version_id` | 可交易标的身份，如 BTCUSDT 永续或某交易所现货对 | 主数据 |
| Venue | `venue_id` | `venue_version_id` | 交易场所/数据发布场所 | 主数据 |
| Timeframe | `timeframe_id` | `timeframe_version_id`（通常可选） | K 线周期定义与边界规则 | 主数据 |
| DataSource | `data_source_id` | `data_source_version_id` | 行情来源及数据政策 | 主数据 |
| MarketData | `market_data_id`（逻辑 bar/trade 身份） | `market_data_version_id` | 原始/标准化行情记录 | 行情 |
| DataQuality | `data_quality_id` | `data_quality_version_id` | 对特定数据版本的质量检查结果 | 质量 |
| DataRevision | `data_revision_id` | `data_revision_version_id` | 来源纠错、撤回、补录及影响追踪 | 质量 |
| Pivot | `pivot_id` | `pivot_version_id` | 候选或确认的局部转折对象 | 识别 |
| Swing | `swing_id` | `swing_version_id` | 方向性价格运动对象，继承 TR-01 | 识别 |
| TradingRange | `trading_range_id` | `trading_range_version_id` | 一段横向交易区间的逻辑身份 | 识别 |
| RangeBoundary | `range_boundary_id` | `range_boundary_version_id` | 区间上边界、下边界或其他边界对象 | 识别 |
| WyckoffEventFact | `event_fact_id` | `fact_version_id` | 可观察的价格、量能、突破、收回等事实 | 事实抽取 |
| EventInterpretation | 每条不可变解释记录使用 `event_interpretation_id`；可选谱系 `event_interpretation_lineage_id` | 与记录 ID 相同 | 对一个或多个 Event Fact 的威科夫/其他理论解释 | 解释 |
| MarketStructure | `structure_id` | `structure_version_id`（结构本体有变化时） | 持续存在的结构单元身份 | 结构 |
| StructureInterpretation | 每条不可变解释记录使用 `structure_interpretation_id`；可选谱系 `structure_interpretation_lineage_id` | 与记录 ID 相同 | 对结构单元的类型、阶段和上下文解释 | 解释 |
| MarketRegime | `market_regime_id` | `market_regime_version_id` | 趋势、震荡、过渡等市场状态识别结果 | 状态 |
| Evidence | `evidence_id` | `evidence_version_id`（证据引用/测量修订时） | 支持或反对某个判断的可追溯证据 | 证据 |
| Annotation | `annotation_id` | `annotation_version_id` | 人工标注、复核、仲裁与标注状态 | 人工标注 |
| AlgorithmRun | `algorithm_run_id` | 每次运行本身是独立记录，不以版本覆盖 | 一次具体算法执行实例 | 运行治理 |
| AlgorithmVersion | `algorithm_id` + `algorithm_version`；建议另设 `algorithm_version_id` | `algorithm_version_id` | 算法规则/实现版本定义 | 运行治理 |
| ParameterSet | `parameter_set_id` | `parameter_set_version_id` | 一组参数的不可变版本 | 运行治理 |
| ValidationRecord | `validation_record_id` | `validation_record_version_id` | 对象/算法/样本/假设的验证结果 | 验证治理 |
| ObjectRelationship | `relationship_id` | `relationship_version_id` | 对象间有时间和版本语义的关系 | 关系治理 |

## 3.2 Market

定义：项目统一识别的市场类别或市场制度语境，例如加密资产现货、加密资产永续合约、美股普通股等。

最低字段：`market_id`、`market_code`、`market_name`、`asset_class`、`market_type`、`quote_currency_policy`、`status`、`market_version_id`（版本化时）、`record_created_at`。

约束：Market 不等于 Venue，也不等于 Instrument。市场定义变化不得静默修改历史标的的交易语境。

## 3.3 Instrument

定义：在指定市场和交易场所下可识别的交易标的。建议将“经济标的”与“具体可交易合约/交易对”区分：V0.1 的 `instrument_id` 指具体可交易实体，例如 BTCUSDT 现货交易对、BTCUSDT 永续合约，而不是泛指 BTC 资产。

最低字段：`instrument_id`、`market_id`、`venue_id`、`symbol`、`base_asset`、`quote_asset`、`instrument_type`、`contract_type`、`price_tick_size`、`quantity_step_size`、`listing_status`、`effective_from`、`effective_to`、`instrument_version_id`。

约束：同一 symbol 在不同 venue 或不同合约类型下不是同一个 Instrument。每个稳定 `instrument_id` 必须且只能归属一个确定 `venue_id`，且 `Instrument.venue_id` 是唯一、权威的 Venue 归属字段。该归属不得由 InstrumentVersion 或其他关系对象独立决定。若交易场所不同，应建立不同 Instrument 身份。精度、合约乘数、交易状态等版本化属性发生变化时应产生新的 InstrumentVersion；新增版本不得改变既有 `instrument_id` 的 Venue 归属。

## 3.4 Venue

定义：交易执行或行情发布的交易场所标识。最低字段：`venue_id`、`venue_code`、`venue_name`、`venue_type`、`timezone`、`status`。

约束：Venue 不是账户，也不是 API 连接配置。V0.1 中一个稳定 Instrument 身份对应且仅对应一个确定 Venue；`Instrument.venue_id` 是唯一、权威的归属字段。跨交易所的同一经济标的关系不通过复用 Instrument ID 表达，未来如有需要，应另建 EconomicAsset 等独立对象。

**Instrument / InstrumentVersion 的 Venue 字段语义（R04 保持 + 本轮澄清）：**

- `Instrument.venue_id` 是稳定 Instrument 身份的唯一、权威 Venue 归属字段，是所有归属判断的唯一主数据来源。
- `InstrumentVersion.venue_id` 如作为版本记录字段保留，只能是创建该不可变版本时对所属 `Instrument.venue_id` 的只读快照，用于历史核验；它不是第二个归属来源，不得被独立编辑或用于迁移 Instrument。
- 每条 InstrumentVersion 的 `venue_id` 必须等于其所属 Instrument 的 `venue_id`。两者不一致属于主数据完整性错误，必须拒绝发布或进入 DataQuality 隔离，不得进入正常算法输入。
- 新增 InstrumentVersion 只能记录同一 Instrument 身份下的版本化属性变化，不得改变其 Venue。若 Venue 不同，必须创建新的 `instrument_id`，不得通过新增或修订 InstrumentVersion 迁移既有身份。
- MarketDataVersion 的 `venue_id` 必须同时等于其精确引用的 InstrumentVersion 快照 `venue_id`，并等于该 InstrumentVersion 所属 Instrument 的权威 `venue_id`；任一不一致均进入异常/隔离流程。


## 3.5 Timeframe

定义：时间序列聚合周期的标准定义。最低字段：`timeframe_id`、`timeframe_code`、`duration_value`、`duration_unit`、`alignment_policy`、`calendar_policy`、`timezone_policy`。

注意：1h、4h 等周期在不同交易场所可能采用不同 K 线对齐规则；Timeframe 身份必须包含周期和对齐政策，不能只用字符串“1h”推断所有时间边界。

## 3.6 DataSource

定义：提供原始或规范化行情的来源。最低字段：`data_source_id`、`source_name`、`source_type`、`venue_id`（可空）、`timestamp_semantics`、`revision_policy`、`latency_class`、`schema_version`。

## 3.7 MarketData

定义：来自特定来源、针对特定 Instrument 和时间范围的一条行情记录。V0.1 首先支持 OHLCV Bar；逐笔成交、盘口深度等作为后续扩展，不强行纳入本轮必需字段。

OHLCV Bar 最低字段：`market_data_id`、`market_data_version_id`、`instrument_id`、`instrument_version_id`、`venue_id`、`data_source_id`、`timeframe_id`、`bar_open_time`、`bar_close_time`、`open`、`high`、`low`、`close`、`volume`、`volume_unit`、`trade_count`（可空）、`source_event_time`、`data_available_time`、`ingested_at`、`record_created_at`、`revision_number`、`quality_status`。

`ingested_at` 表示数据进入接入层的时间；`data_available_time` 表示该不可变行情版本实际可供判断模块读取的时间；`record_created_at` 表示该行情版本记录在持久化层首次创建的时间。三者语义不同，均不得互相替代。

**InstrumentVersion 精确引用与 Venue 三层一致性约束（R08 + 本轮澄清）：** 每个 `MarketDataVersion` 必须且只能引用一个 `instrument_version_id`。其 `instrument_id` 必须与该版本所属的稳定 `instrument_id` 匹配；`InstrumentVersion.venue_id` 必须等于所属 `Instrument.venue_id`；`MarketDataVersion.venue_id` 必须同时与被引用 `InstrumentVersion.venue_id` 快照及权威 `Instrument.venue_id` 完全一致。`Instrument.venue_id` 是唯一权威归属字段，`InstrumentVersion.venue_id` 仅为只读历史快照，不得成为第二个独立归属来源。`instrument_version_id` 是精确的不可变版本引用，不得仅凭稳定 `instrument_id` 推断历史规格、精度或交易状态。历史 `InstrumentVersion` 不得因新版本产生而覆盖；新增版本不得改变所属 Instrument 的 Venue。若引用不存在、身份不匹配、Instrument 与 InstrumentVersion 的 Venue 快照不一致或 MarketDataVersion Venue 不一致，该 MarketDataVersion 必须进入 DataQuality 异常/隔离流程，不得静默接受或进入正常算法输入。

唯一性候选键：`instrument_id + venue_id + data_source_id + timeframe_id + bar_open_time + source_partition`。若来源可对同一 bar 提供修订，则候选键定位逻辑 bar，`market_data_version_id` 定位不可变版本。

## 3.8 DataQuality

定义：针对一个数据版本、一个数据区间或一批输入的质量检查结果。质量结论必须说明检查规则版本、样本范围、严重级别和处置建议。

最低字段：`data_quality_id`、`data_quality_version_id`、`subject_object_type`、`subject_version_id`、`quality_rule_id`、`quality_rule_version`、`quality_status`、`severity`、`issue_codes`、`checked_at`、`decision_time`、`details_ref`。

## 3.9 DataRevision

定义：对来源数据修订、撤回、补录、重发或纠错的不可覆盖记录。最低字段：`data_revision_id`、`data_revision_version_id`、`target_market_data_id`、`old_market_data_version_id`、`new_market_data_version_id`、`revision_reason`、`source_notice_time`、`knowledge_time`、`impact_status`、`affected_run_ids`。

## 3.10 Pivot

定义：按指定规则识别的候选或确认转折点。Pivot 是转折对象，Swing 是由起止锚点构成的方向性运动；二者不可合并。Pivot 必须同时具备稳定 `pivot_id`、不可变版本记录 ID `pivot_version_id` 和版本序号 `pivot_version`。

最低字段：`pivot_id`、`pivot_version_id`、`pivot_version`、`instrument_id`、`venue_id`、`timeframe_id`、`pivot_direction`、`pivot_price`、`occurrence_time_start`、`occurrence_time_end`、`time_precision`、`recognition_time`、`knowledge_time`、`decision_time`、`lifecycle_status`、`algorithm_run_id`、`algorithm_version_id`、`input_data_snapshot_id`。

## 3.11 Swing

Swing 的定义、层级和算法约束完全继承 TR-01 V1.2.1.1。V0.1.1.1 只统一跨模块公共身份、版本和引用规则，不重新定义 Swing 识别算法。Swing 必须同时具备稳定 `swing_id`、不可变版本记录 ID `swing_version_id` 和版本序号 `swing_version`。

最低字段必须包含 TR-01 第十六章所列字段，并纳入本规范的公共元数据：`swing_id`、`swing_version_id`（不可变版本记录 ID，强制）、`swing_version`（版本序号）、`instrument_id`、`venue_id`、`timeframe_id`、`algorithm_id`、`algorithm_version_id`、`algorithm_fingerprint_id`、`direction`、锚点引用、`lifecycle_status`、`occurrence_time`、`recognition_time`、`knowledge_time`、`decision_time`、`data_cutoff_time`、`data_available_time`、`record_created_at`。

强制身份合同：Swing 必须同时具有稳定 `swing_id`、不可变版本记录 ID `swing_version_id` 和版本序号 `swing_version`。TR-01 既有 `swing_version` 继续表示版本序号；V0.1.1.1 通过跨模块接口增补 `swing_version_id`，不改变 TR-01 的波段识别算法或既有版本序号语义。不得把 `swing_version` 当作唯一版本 ID。

## 3.12 TradingRange

定义：由识别规则建立的横向交易区间逻辑身份，表示在特定 Instrument、周期和算法运行语境下的一段区间结构。它不是 MarketStructure 的同义词，也不是威科夫吸筹/派发标签。TradingRange 必须同时具备稳定 `trading_range_id`、不可变版本记录 ID `trading_range_version_id` 和版本序号 `trading_range_version`。

最低字段：`trading_range_id`、`trading_range_version_id`、`trading_range_version`、`instrument_id`、`venue_id`、`timeframe_id`、`start_time`、`recognition_time`、`knowledge_time`、`decision_time`、`range_status`、`algorithm_run_id`、`input_data_snapshot_id`。

## 3.13 RangeBoundary

定义：TradingRange 的一个边界对象，例如上边界、下边界或经后续研究定义的边界类型。边界对象有独立身份和版本，不因数值更新而创建新的 TradingRange 身份。RangeBoundary 必须同时具备稳定 `range_boundary_id`、不可变版本记录 ID `range_boundary_version_id` 和版本序号 `range_boundary_version`。

最低字段：`range_boundary_id`、`range_boundary_version_id`、`range_boundary_version`、`trading_range_id`、`boundary_type`、`boundary_value` 或 `boundary_geometry`、`valid_from`、`valid_to`、`knowledge_time`、`decision_time`、`evidence_ids`、`lifecycle_status`。

## 3.14 WyckoffEventFact

本对象严格继承 TR-01 第二十六章 Event Fact 原则：记录可观察事实，不直接写入 Spring、SOS、SC、吸筹等理论结论。

最低字段：`event_fact_id`、`fact_version_id`、`fact_version`、`instrument_id`、`venue_id`、`timeframe_id`、`fact_type`、价格/成交量测量、`occurrence_time` 或时间区间、`time_precision`、`source_market_data_version_ids`、`algorithm_run_id`、`algorithm_version_id`、`parameter_set_version_id`、`input_snapshot_id`、`data_cutoff_time`、`data_available_time`、`decision_time`、`fact_quality_status`、`supersedes_fact_version_id`、`record_created_at`。

来源引用约束：`source_market_data_version_ids` 必须引用不可变 `market_data_version_id`，用于精确还原事实生成时所依据的行情版本。若需要查询行情稳定逻辑身份，可另存可选 `source_market_data_ids`；稳定 ID 不得替代版本 ID，也不得作为历史输入快照的唯一来源引用。

**算法运行追溯约束（R09）：** Event Fact 是事实抽取/识别流程的输出时，每个不可变 `fact_version_id` 必须记录产生该版本的 `algorithm_run_id`、`algorithm_version_id`、`parameter_set_version_id` 和 `input_snapshot_id`。四者分别标识实际运行、算法规则/实现版本、参数不可变版本和完整输入快照。`source_market_data_version_ids` 仅表示直接支持该事实的精确行情版本集合，不能替代 `input_snapshot_id`；输入快照还应覆盖运行实际消费的其他输入、过滤条件、数据截止和版本清单。事实版本因纠错或重新抽取而产生新版本时，新版本必须记录其自身实际生成运行及输入快照，不得沿用旧版本的运行追溯字段。若事实由人工直接创建而非算法产生，应使用明确的人工来源/Annotation 追溯合同，不得伪造算法运行 ID。

字段映射：TR-01 当前 `supersedes_fact_version` 在跨模块合同中统一规范为 `supersedes_fact_version_id`，明确指向 `fact_version_id`。旧字段名只作为迁移期别名，不得用于新合同。

## 3.15 EventInterpretation

定义：对一个或多个 WyckoffEventFact 的理论解释。每个不可变解释版本拥有独立 `event_interpretation_id`；可用 `event_interpretation_lineage_id` 关联解释谱系。完全继承 TR-01 26.1、26.3、26.6。

最低字段：`event_interpretation_id`、`event_interpretation_lineage_id`（可空）、`interpretation_version`、`event_type`、`event_fact_version_ids`、`interpretation_status`、`interpretation_certainty`、支持/反对证据引用、`rule_version_id`、`source_reference_ids`、`valid_from`、`valid_to`、`knowledge_time`、`decision_time`、`supersedes_interpretation_id`、`record_created_at`。

## 3.16 MarketStructure

定义：持续存在的市场结构单元身份。结构类型或 Phase 的解释变化不自动改变 `structure_id`；只有达到 TR-01 规定的真实拆分/合并条件才建立新结构身份。

最低字段：`structure_id`、`structure_version_id`（结构本体/组成关系发生变化时）、`structure_version`、`instrument_id`、`venue_id`、`timeframe_id`、`structure_start_time`、`structure_status`、`valid_from`、`valid_to`、`decision_time`。

## 3.17 StructureInterpretation

定义：对某一 MarketStructure 的不可变解释版本。每个版本拥有独立 `structure_interpretation_id`，可选谱系 ID；不得把结构身份与解释记录 ID 混用。继承 TR-01 第二十六章。

最低字段：`structure_interpretation_id`、`structure_interpretation_lineage_id`、`structure_id`、`interpretation_version`、`structure_type`、`phase_context`、`event_interpretation_ids`、`event_fact_version_ids`、`swing_version_ids`、`trading_range_version_ids`、`boundary_version_ids`、支持/反对证据、`interpretation_certainty`、`valid_from`、`valid_to`、`knowledge_time`、`decision_time`、`supersedes_structure_interpretation_id`、`record_created_at`。

## 3.18 MarketRegime

定义：对市场价格行为状态的独立识别，例如 `UPTREND`、`DOWNTREND`、`RANGE`、`TRANSITION`、`UNKNOWN`。MarketRegime 与 MarketStructure 是不同维度：前者描述市场状态，后者描述结构单元及其理论解释。二者可以关联，但不得合并为一个对象或互相替代。

最低字段：`market_regime_id`、`market_regime_version_id`、`instrument_id`、`venue_id`、`timeframe_id`、`regime_type`、`confidence`、`valid_from`、`valid_to`、`knowledge_time`、`decision_time`、`algorithm_run_id`、`evidence_ids`。

## 3.19 Evidence

定义：可追溯的支持或反对证据。Evidence 不等于结论。可引用行情数据版本、Swing 版本、Pivot 版本、量价测量、边界测试、规则输出或人工材料。

最低字段：`evidence_id`、`evidence_version_id`、`evidence_type`、`source_object_type`、`source_object_version_id`、`observation_time`、`data_available_time`、`data_cutoff_time`、`measurement`、`unit`、`evidence_direction`、`rule_id`、`rule_version_id`、`record_created_at`。

## 3.20 Annotation

定义：人工标注或仲裁记录。Annotation 必须保留标注者/角色、标注规范版本、对象版本、标注时间、复核状态和争议状态。人工修改不能覆盖算法输出，也不能反向修改原始行情。

最低字段：`annotation_id`、`annotation_version_id`、`annotator_id`（内部匿名/角色 ID）、`annotation_guideline_version`、`target_object_type`、`target_object_version_id`、`label`、`rationale`、`evaluation_time`、`review_status`、`adjudication_id`（可空）、`record_created_at`。

## 3.21 AlgorithmRun

定义：一次具体执行。每次运行拥有独立 `algorithm_run_id`，不得因同算法、同参数或重跑而复用 Run ID。

最低字段见第十章。

## 3.22 AlgorithmVersion 与 ParameterSet

AlgorithmVersion 表示算法规则/实现的版本身份；ParameterSet 表示一组参数的不可变版本。算法版本与参数版本必须分开，以便同一算法版本在不同参数下进行受控实验。

## 3.23 ValidationRecord

定义：对算法、对象、样本、假设、标注一致性或质量规则的验证记录。必须说明验证目标、数据样本版本、方法版本、指标定义、结果、限制和审批状态。验证记录不能只保存一个胜率或评分数字。

---

# 第四章 身份、版本与替代关系规范（D02）

## 4.1 三种身份必须分离

| 概念 | 作用 | 示例 | 是否唯一定位一条不可变记录 |
|---|---|---|---|
| 稳定逻辑身份 ID | 表示持续存在的对象 | `swing_id`、`structure_id`、`event_fact_id` | 否 |
| 不可变版本记录 ID | 精确定位一个历史版本 | `swing_version_id`、`fact_version_id` | 是 |
| 版本序号 | 人类阅读、排序和展示 | `swing_version=3`、`fact_version=2` | 否 |

版本序号不得用作外键，不得作为 `supersedes` 的目标，不得独立作为跨模块引用。

**不可变记录创建时间继承规则：** 所有不可变版本记录均必须包含 `record_created_at`，包括 MarketDataVersion、PivotVersion、SwingVersion、TradingRangeVersion、RangeBoundaryVersion、FactVersion、Interpretation 记录、StructureVersion、EvidenceVersion、AnnotationVersion、AlgorithmVersion、ParameterSetVersion、关系版本及其他带 `*_version_id` 的记录。对象最低字段清单若未逐项重复列出该字段，仍视为继承本条公共强制字段；不得改用 `created_at` 或 `record_created_time` 新写入。

## 4.2 ID 生成建议

推荐 UUIDv7 或等价的全局唯一 ID 作为公共记录 ID。其优势是可排序、跨服务生成方便；但 ID 本身不得承载业务语义，也不得通过解析 ID 推断市场、周期、方向或时间。

- 稳定对象 ID：对象首次建立时生成，生命周期内不变；
- 版本记录 ID：每次不可变版本记录创建时新生成；
- Run ID：每次执行新生成；
- Fingerprint：对算法代码/规则、参数、输入策略等规范化内容计算摘要，用于比对，不代替 ID；
- 自然键：可用于查重和幂等校验，但不得替代公共 ID。

若未来需要确定性重放比对，可使用 `replay_equivalence_key` 或内容哈希作为辅助字段；不得仅凭哈希将两个独立运行的对象强行合并为同一身份。

## 4.3 各对象版本策略

| 对象 | 稳定身份是否持续 | 何时创建新版本 | 是否允许覆盖 |
|---|---|---|---|
| Market / Instrument | 是 | 元数据、合约规格、状态定义修订 | 否，追加版本 |
| MarketData | 逻辑 bar 身份持续 | 来源纠错、补录、撤回或规范化规则改变 | 否 |
| Pivot | 是 | 价格锚点、识别状态、算法解释变化 | 否 |
| Swing | 是，遵守 TR-01 | 候选锚点、确认状态、关系归属或相关识别结果变化 | 否 |
| TradingRange | 是 | 区间识别版本或组成关系变化 | 否 |
| RangeBoundary | 是 | 边界数值、边界来源、有效状态变化 | 否 |
| Event Fact | `event_fact_id` 稳定 | 原始事实纠错、来源撤回、事实规范修订 | 否 |
| Event Interpretation | 每个解释版本独立 ID | 每次解释调整生成新 ID | 否 |
| MarketStructure | 连续结构期间稳定 | 结构组成/边界身份发生实质变化时 | 否 |
| StructureInterpretation | 每个解释版本独立 ID | 每次解释变化生成新 ID | 否 |
| MarketRegime | 按连续状态段建立身份 | 状态区间、判断或模型版本改变 | 否 |
| Evidence | 证据逻辑身份可持续 | 测量或引用修订 | 否 |
| Annotation | 标注任务/标注对象身份持续 | 标注修订、复核或仲裁 | 否 |
| AlgorithmRun | 每次运行新身份 | 不适用 | 否 |
| ValidationRecord | 每次验证活动新身份 | 验证结果修订应新增版本/补充记录 | 否 |

## 4.4 替代关系命名

所有 `supersedes_*` 字段必须指向不可变版本记录 ID，而非版本序号。

| 关系字段 | 必须指向 |
|---|---|
| `supersedes_fact_version_id` | `fact_version_id` |
| `supersedes_swing_version_id` | `swing_version_id` |
| `supersedes_pivot_version_id` | `pivot_version_id` |
| `supersedes_trading_range_version_id` | `trading_range_version_id` |
| `supersedes_range_boundary_version_id` | `range_boundary_version_id` |
| `supersedes_interpretation_id` | 上一条 `event_interpretation_id` |
| `supersedes_structure_interpretation_id` | 上一条 `structure_interpretation_id` |

TR-01 的 `supersedes_fact_version` 是历史字段名。跨模块公共合同统一使用 `supersedes_fact_version_id`。迁移时旧字段只允许作为读取别名，不允许新写入。

## 4.5 创建、更新、失效、拆分与合并

- 更新：不覆盖原版本，新增版本并建立 supersedes 或版本谱系关系。
- 失效：记录失效状态、失效原因、decision_time 和证据；不得删除。
- 替代：旧版本标记 `SUPERSEDED`，新版本引用被替代版本；不得将 SUPERSEDED 混同 INVALIDATED。
- 拆分：新建两个或多个新稳定身份，建立 `SPLIT_FROM` 指向来源对象；旧对象保留。
- 合并：新建合并后对象身份，建立多条 `MERGED_FROM` 关系；来源对象保留。
- 重跑：每次 AlgorithmRun 新建 Run ID；输出对象默认归属于该 Run。是否跨 Run 维持同一稳定对象身份，必须由明确的连续运行/重建政策决定，不得自动按价格相似度合并。

## 4.6 跨 Run 身份边界

推荐规则：

1. 同一连续运行会话中，算法对同一逻辑 Swing 的候选更新，可沿用 `swing_id` 并新增 `swing_version_id`，符合 TR-01。
2. 全量历史重跑、算法版本变化、数据源变化或初始化条件变化时，默认建立新的 `algorithm_run_id` 和独立输出身份空间。
3. 若研究需要比较新旧运行的对应对象，建立 `ObjectCorrespondence` 类型关系（可由 ObjectRelationship 承载），如 `SAME_CONCEPT_AS`、`MATCHED_TO`，不直接复用 ID。
4. 只有经过明确的身份延续规则和审核，才允许跨 Run 维持同一稳定对象 ID。

这避免把“同一市场时段看起来相似的两个算法输出”错误地认定为同一个对象。

## 4.7 关系本身也需要身份和版本

每条关系建议具有：`relationship_id`、`relationship_version_id`、`relationship_type`、`source_object_type`、`source_object_id`、`source_object_version_id`、`target_object_type`、`target_object_id`、`target_object_version_id`、`valid_from`、`valid_to`、`knowledge_time`、`decision_time`、`record_created_at`、`supersedes_relationship_version_id`、`evidence_ids`。

---

# 第五章 统一时间规范（D03）

## 5.1 时间语义总表

所有时间统一以 UTC 时间点表达，保留源时间和原始精度；面向用户展示时再转换本地时区。禁止将无时区本地时间直接写入公共时间字段。

| 标准字段 | 定义 | 典型适用对象 | 可空性 | 来源 | 是否可修改 | 回测用途 | 因果要求 |
|---|---|---|---|---|---|---|---|
| `event_time` | 事件在市场/外部世界实际发生的时间 | Trade、Bar、Pivot、Fact | 条件可空；精度不足时用区间表达 | 交易所/来源时间或可验证推导 | 不原位改；纠错新版本 | 市场事件定位 | 不代表系统当时已知 |
| `knowledge_time` | 系统首次拥有足以形成该条记录/判断的信息的时间 | 事实、解释、关系、状态 | 判断类记录必填 | 系统接收/判定日志 | 不可修改 | Point-in-time 回放关键字段 | 不得早于必要输入的可用时间 |
| `decision_time` | 系统实际完成逻辑判断并形成决策记录的时间 | 算法输出、确认、失效、解释 | 所有判断记录必填 | 决策执行时钟 | 不可修改 | 防未来数据泄漏核心字段 | 所有输入必须在此时可用 |
| `data_available_time` | 某条数据或数据版本实际可供系统读取使用的时间 | MarketData、ATR、输入数据 | 原始数据入库后必填 | 接收系统/数据管道 | 不可修改；修订另记 | 实时回放核心字段 | 必须 <= decision_time 才能使用 |
| `data_cutoff_time` | 本次计算允许读取的市场事件时间上界 | AlgorithmRun、Decision、Validation | 计算类记录必填 | 运行配置/调度 | 不可修改 | 防止读入截止点之后的市场事件 | 输入 event_time 不得超过截止规则 |
| `record_created_at` | 当前不可变记录首次持久化创建的时间 | 全部版本记录、关系、运行 | 必填 | 持久化系统时钟 | 不可修改 | 审计，不等于 knowledge_time | 通常 >= decision_time；若先持久化再提交决策，须明确记录语义 |
| `record_updated_at` | 可变运维元数据最后一次修改时间 | 非核心配置/可变投影 | 可空 | 持久化系统时钟 | 可更新 | 不用于历史决策重建 | 不得替代版本记录 |
| `valid_from` | 关系/状态/解释在业务有效时间轴上的起点，左闭 | Relationship、状态区间、解释 | 必填 | 规则或事件 | 不可原位改；更正新增版本 | 有效时点查询 | 不代表系统当时知道 |
| `valid_to` | 关系/状态/解释业务有效时间轴的终点，右开；无终点为 NULL | Relationship、状态区间、解释 | 可空 | 后续状态变化/关闭事件 | 不可原位改；更正新增版本 | 有效时点查询 | NULL 表示当前开放，不表示无限确定 |
| `processing_started_at` | 处理/运行实际开始时间 | AlgorithmRun | 必填 | 运行时钟 | 不可修改 | 性能分析 | 不是决策时间 |
| `processing_completed_at` | 处理/运行实际完成时间 | AlgorithmRun | 运行结束后必填 | 运行时钟 | 不可修改 | 性能分析 | 可晚于某个输出对象的 `decision_time`；Run 完成时间与输出判断时间属于不同粒度，不得互相替代 |
| `source_event_time` | 上游来源系统声明的原始时间戳 | MarketData、消息 | 可空 | 来源原始载荷 | 保留原始值 | 来源对齐与延迟分析 | 不自动等于 event_time |
| `ingested_at` | 数据进入本系统接入层的时间 | MarketData | 必填 | 接入服务 | 不可修改 | 延迟诊断 | <= data_available_time 或与之按管道定义一致 |

## 5.2 Event Time、Knowledge Time、Decision Time 的区别

- Event Time 回答“市场什么时候发生了什么”。
- Knowledge Time 回答“系统什么时候第一次知道足以记录/解释这件事的信息”。
- Decision Time 回答“系统什么时候实际作出这项判断”。

三者不可互相代替。一个 10:00 发生的价格极值，可能在 10:05 才因数据到达而被系统获知，在 10:05.120 才完成 Swing 确认判断。

## 5.3 Data Available Time 与 Knowledge Time 的区别

`data_available_time` 是单条输入数据版本可读取的时间；`knowledge_time` 是某个事实/解释/对象的系统知识状态首次形成时间。一个判断通常依赖多条数据，其 knowledge_time 不得早于所有必要输入的可用时间，且必须不晚于 decision_time。

## 5.4 时间精度

推荐公共序列化格式采用 RFC 3339 UTC，例如 `2026-11-29T10:05:00.123456Z`。内部存储精度建议微秒；若来源提供纳秒，应在 `source_timestamp_raw` 或高精度字段中保留，不得静默截断而不记录精度。

同时必须保存 `time_precision`，至少支持：`TICK`、`MILLISECOND`、`MICROSECOND`、`NANOSECOND`、`BAR_CLOSE`、`BAR_INTERVAL`、`DATE_ONLY`、`UNKNOWN`。

若只有 OHLC 数据，无法确认极值在 K 线内的精确时刻，应保存 `event_time_start`、`event_time_end` 和 `time_precision=BAR_INTERVAL`，不得编造一个精确时间点。

## 5.5 因果约束

每个 AlgorithmRun/Decision 必须满足：

1. 所有被使用输入的 `data_available_time <= decision_time`；
2. 所有被使用输入的 `event_time` 不得违反 `data_cutoff_time`；
3. `knowledge_time <= decision_time`；
4. 对需要 ATR/阈值的判断，相关快照/阈值必须已发布并激活；
5. 后来收到的数据修订只能产生新的知识状态/运行结果，不得静默改写过去决策；
6. 历史回放按当时可用顺序重建，不能先读取全量历史再伪装成实时判断。

建议在每个决策输出保存 `input_version_ids` 或 `input_snapshot_id`，而不只保存一个最大时间戳。

## 5.6 统一字段命名：F03

V0.1.1.1 公共合同统一采用以下命名：

| 旧/混用字段 | 公共标准字段 | 处理决定 | 说明 |
|---|---|---|---|
| `created_at` | `record_created_at` | 迁移期读取别名，停止新写入 | 避免与业务事件创建时间混淆 |
| `record_created_time` | `record_created_at` | 迁移期读取别名，停止新写入 | TR-01 26.2 旧字段需映射 |
| `record_created_at` | `record_created_at` | 保留为标准 | 不可变记录持久化时间 |
| `record_updated_time` | `record_updated_at` | 迁移期读取别名 | 仅可变投影/运维元数据 |
| `updated_at` | `record_updated_at` | 迁移期读取别名 | 不得用于替代版本创建 |
| `processing_time` | `processing_started_at` / `processing_completed_at` | 拆分，不保留含混单字段 | 若旧数据无法拆分，映射为 `processing_time_legacy` 并标注不确定 |
| `recognition_time` | `knowledge_time`（仅当语义确为首次可知） | 需逐字段审查，不得机械改名 | Recognition 与 Knowledge 并非所有场景完全等价 |
| `candidate_time` | `candidate_created_at` 或 `decision_time` | 按实际语义迁移 | 候选的市场时间另存 event_time |
| `confirmation_time` | `decision_time` + `event_time`/`knowledge_time` | 拆分语义 | 不能只留一个时间 |

不得把字段名统一误解为所有对象都必须填满所有时间字段。字段是否必填取决于对象类型和记录行为。

## 5.7 时间字段写入责任

- 数据接入层产生 `ingested_at`、`data_available_time`。
- 数据源适配层保留 `source_event_time` 与原始时间格式。
- 行情标准化层确定 `event_time`、时间精度和 bar 边界。
- 算法运行层产生 `processing_started_at`、`processing_completed_at`、`data_cutoff_time`。
- 判断逻辑产生 `knowledge_time`、`decision_time`。
- 持久化层产生 `record_created_at`。

不得由下游模块重新计算并覆盖上游已经确定的时间字段。

---

# 第六章 时间区间与关系有效性规范（D04）

## 6.1 统一采用左闭右开区间

**B2 推荐并提请 A 批准：所有具有有效时间的关系和连续状态区间统一采用左闭右开区间 `[valid_from, valid_to)`。**

- 起点包含：在 `valid_from` 时刻关系/状态已经生效。
- 终点不包含：在 `valid_to` 时刻旧关系/状态不再生效。
- `valid_to = NULL` 表示当前没有已知终止时间。
- 区间必须满足 `valid_from < valid_to`；若 `valid_to` 为空则视为开放区间。

## 6.2 父级关系切换的唯一归属

假设旧 Primary Parent 关系 A 在 T 时刻切换到新关系 B：

- 旧关系 A：`[T0, T)`；
- 新关系 B：`[T, T1)`。

在恰好 T 时刻，只有新关系 B 有效。不存在双重归属，也不存在时间空档。

```text
时间轴：       T0 ---------------- T ---------------- T1
旧关系 A：     [==================)
新关系 B：                        [==================)
T 时刻归属：                       新关系 B
```

## 6.3 原子切换要求

父级切换必须在一个逻辑事务内完成：

1. 校验新父级不等于子级；
2. 校验新关系不会造成 Primary Parent 循环；
3. 校验旧关系和新关系的有效区间不冲突；
4. 关闭旧关系，将 `valid_to` 设为 T；
5. 创建新关系，将 `valid_from` 设为 T；
6. 保存相同的 `decision_time`、`knowledge_time`、`record_created_at` 和关系切换事务 ID；
7. 若任一校验失败，整个切换失败，旧关系继续有效。

物理数据库事务如何实现留待工程阶段，但逻辑合同必须保证原子性。

## 6.4 时间重叠约束

- 同一 `child_swing_id` 在任一有效时点最多一条 `PRIMARY_PARENT` 关系。
- 同一对象、同一状态维度在同一有效时点最多一个互斥状态；若业务允许多标签，必须定义状态维度和互斥组。
- 多个 Candidate Parent 可以重叠，因为候选关系不等于已确认父级。
- `RELATED_TO`、Evidence 引用等关系可重叠，但须明确关系类型。
- Event Interpretation 可以并存多个竞争解释，不得以单一唯一约束错误限制。

## 6.5 相同时间戳与排序

当多个逻辑事件具有相同时间戳时，不得仅靠时间戳推断先后。必须额外记录：

- `event_sequence` 或 `source_sequence`（来源可提供时）；
- `decision_sequence`（同一决策执行器内的单调序号）；
- `causation_id` / `correlation_id`（适用时）；
- `transaction_id`（需要原子提交的关系切换时）。

排序优先级：可验证来源序号 > 同一执行器单调序号 > 高精度时间戳 > 不确定并保留歧义。不得人工猜测。

## 6.6 时间区间与知识时间是两条不同时间轴

有效时间 `[valid_from, valid_to)` 描述“在市场/业务时间上何时成立”；`knowledge_time` 描述“系统何时知道该关系/状态”。历史回填关系可能具有较早的 valid_from，但 knowledge_time 必须记录实际发现/确认时间。查询“当时系统知道什么”必须同时按有效时间和知识时间过滤。

## 6.7 数据库实现提示（非物理设计承诺）

关系型数据库可通过区间类型、排斥约束或事务级校验实现互斥有效区间；PostgreSQL range/exclusion constraint 是一种候选实现参考，但 V0.1 不锁定 PostgreSQL，也不把特定数据库语法写成逻辑规范。[R1]

---

# 第七章 跨模块对象关系模型（D05）

## 7.1 关系总表

| 关系名称 | 起点 → 终点 | 基数 | 可空 | 时间有效 | 关系版本 | 失效/删除规则 |
|---|---|---:|---:|---:|---:|---|
| MARKET_HAS_INSTRUMENT | Market → Instrument | 1:N | Instrument 必须有 Market | 是 | 是 | 退市/停用，不删除 |
| INSTRUMENT_VENUE_OWNERSHIP（由权威字段表达） | Instrument.venue_id → Venue.venue_id | N:1（每个稳定 Instrument 身份恰有一个 Venue） | 否 | 随 Instrument 身份确定；不得因 InstrumentVersion 变化而迁移 | 不单独建立关系版本；InstrumentVersion.venue_id 仅保存只读快照 | Instrument 不迁移 Venue；不同 Venue 建立不同 Instrument 身份 |
| INSTRUMENT_HAS_DATA | Instrument → MarketData | 1:N | 否 | 数据记录有事件时间 | 数据修订版本 | 不删除原始记录 |
| MARKET_DATA_VERSION_USES_INSTRUMENT_VERSION（由字段表达） | MarketDataVersion.instrument_version_id → InstrumentVersion.instrument_version_id | N:1（每个 MarketDataVersion 恰有一个 InstrumentVersion） | 否 | 随行情版本固定 | 不单独建立可编辑关系记录；精确引用存于 MarketDataVersion | 引用不匹配进入 DataQuality 隔离；历史引用不改绑 |
| DATA_FROM_SOURCE | MarketData → DataSource | N:1 | 否 | 来源有效期可选 | 来源版本 | 来源撤回保留记录 |
| DATA_HAS_QUALITY | MarketDataVersion → DataQuality | 1:N | 可无 | 是 | 是 | 新检查新增质量记录 |
| DATA_REVISED_BY | DataRevision → MarketDataVersion | 1:N / N:1 | 否 | 是 | 是 | 只追加修订链 |
| DATA_SUPPORTS_PIVOT | MarketDataVersion → PivotVersion | N:M | 可无 | 证据关系有时间 | 是 | 关系关闭不删除源数据 |
| DATA_SUPPORTS_SWING | MarketDataVersion → SwingVersion | N:M | 可无 | 是 | 是 | 追溯关系保留 |
| PIVOT_ANCHORS_SWING | Pivot → Swing | N:M（按起终锚点角色） | Swing 必须有起点/候选终点 | 是 | 是 | 锚点变更新版本 |
| SWING_PRIMARY_PARENT | Swing → Swing | 1:0..1（任一有效时点） | 可无 | 是 | 是 | 按 TR-01 原子切换 |
| SWING_CANDIDATE_PARENT | Swing → Swing | N:M | 可无 | 是 | 是 | 可结束，不转成 Primary 前不构成层级 |
| SWING_ASSOCIATED_RANGE | Swing → TradingRange | N:M | 可无 | 是 | 是 | 关联变化留历史 |
| RANGE_HAS_BOUNDARY | TradingRange → RangeBoundary | 1:N | Range 应有边界候选 | 是 | 是 | 边界退役保留版本 |
| RANGE_HAS_EVENT_FACT | TradingRange → WyckoffEventFact | N:M | 可无 | 是 | 是 | 事实独立保留 |
| FACT_INTERPRETED_AS | WyckoffEventFact → EventInterpretation | N:M | 可无 | 是 | 是 | 解释新建版本，不覆盖事实 |
| STRUCTURE_HAS_INTERPRETATION | MarketStructure → StructureInterpretation | 1:N | 可无 | 是 | 是 | 新解释追加 |
| INTERPRETATION_USES_EVENT | StructureInterpretation → EventInterpretation | N:M | 可无 | 是 | 是 | 证据链保留 |
| STRUCTURE_CONTAINS_RANGE | MarketStructure → TradingRange | N:M | 可无 | 是 | 是 | 结构解释可变，Range 身份不变 |
| STRUCTURE_REFERENCES_SWING | MarketStructure → Swing | N:M | 可无 | 是 | 是 | 关系版本化 |
| REGIME_CONTEXT_FOR_STRUCTURE | MarketRegime ↔ MarketStructure | N:M | 是 | 是 | 是 | 仅有依据才建立，不强制一对一 |
| RUN_PRODUCES_OBJECT | AlgorithmRun → 输出对象版本 | 1:N | Run 可无输出 | 否（运行归属） | 输出版本独立 | Run 失败也保留 |
| RUN_USES_DATA | AlgorithmRun → MarketDataVersion/Snapshot | N:M | 否（有输入的运行） | 否 | 输入引用冻结 | 不可替换输入引用 |
| RUN_USES_ALGORITHM | AlgorithmRun → AlgorithmVersion | N:1 | 否 | 否 | 算法版本固定 | 不可改绑 |
| RUN_USES_PARAMETERS | AlgorithmRun → ParameterSetVersion | N:1 | 否 | 否 | 参数版本固定 | 不可改绑 |
| ANNOTATION_TARGETS | Annotation → 目标对象版本 | N:1 | 否 | 有标注时间 | 是 | 标注修订追加 |
| VALIDATION_TESTS | ValidationRecord → 被验证对象/运行/样本 | N:M | 否 | 验证时点 | 是 | 验证结果不可覆盖 |
| EVIDENCE_SUPPORTS | Evidence → 事实/解释/结构/验证 | N:M | 否 | 是 | 是 | 证据链保留 |

## 7.2 关键基数说明

1. 一个 Market 可包含多个 Instrument；一个 Instrument 的市场归属在任一有效时间内应明确。
2. 一个稳定 Instrument 身份通过权威字段 `Instrument.venue_id` 唯一归属一个 Venue。`InstrumentVersion.venue_id` 若存在，仅是该权威字段在版本创建时的只读快照，必须与 `Instrument.venue_id` 一致；它不是独立归属来源，新增 InstrumentVersion 不得改变 Venue。
3. 一个 Instrument 有多条 MarketData；每条 MarketDataVersion 必须归属一个稳定 `instrument_id`，并通过 `instrument_version_id` 精确引用且只引用一个 InstrumentVersion，同时归属一个 DataSource 和 Timeframe（逐笔数据可没有 Timeframe，但必须有数据类型）。其 `instrument_id` 必须与被引用 InstrumentVersion 的稳定身份匹配；被引用 InstrumentVersion 的 `venue_id` 快照必须与所属 Instrument 的权威 `venue_id` 一致；MarketDataVersion 的 `venue_id` 必须同时与该快照和权威字段一致。上述精确引用通过 MarketDataVersion 字段表达，不另建可独立编辑的第二套归属关系。
4. 一个 Swing 可以由多个 Pivot/Anchor 引用；一个 Pivot 也可能在不同算法运行中被多个 Swing 输出引用，但必须通过运行/版本范围区分。
5. 一个 TradingRange 有多个 RangeBoundary 版本；同一边界方向在同一有效时点的活动边界数量需由 TR-02/TR-03A 定义。
6. 一个 Event Fact 可对应多个 Event Interpretation；竞争解释允许并存。
7. 一个 Structure 可以有多个 StructureInterpretation；结构类型改变不自动创建新 Structure ID。
8. MarketRegime 与 MarketStructure 关系为可选多对多，不允许从 regime 标签直接推导威科夫结构类型。
9. AlgorithmRun 可以失败或无输出；失败 Run 仍然是可审计运行记录。

### 7.2.1 MarketDataVersion → InstrumentVersion 完整性约束（R08）

每条 MarketDataVersion 必须同时保存 `market_data_id`、`market_data_version_id`、`instrument_id`、`instrument_version_id` 和 `venue_id`，并满足以下不可绕过的约束：

1. `instrument_version_id` 必须存在且精确指向一条不可变 InstrumentVersion。
2. 该 InstrumentVersion 的稳定 `instrument_id` 必须等于 MarketDataVersion.instrument_id。
3. 该 InstrumentVersion 的 `venue_id` 快照必须等于其所属 Instrument 的权威 `Instrument.venue_id`；不一致属于主数据完整性错误。
4. MarketDataVersion.venue_id 必须同时等于被引用 InstrumentVersion.venue_id 快照和所属 Instrument.venue_id 权威字段。
5. MarketDataVersion 不得只引用稳定 `instrument_id` 而省略 `instrument_version_id`。
6. InstrumentVersion 后续新增版本不得改写既有 MarketDataVersion 的引用，也不得改变所属 Instrument 的 Venue 归属。
7. 任一条件不满足时，相关 InstrumentVersion 或 MarketDataVersion 标记为引用/主数据完整性异常并进入 DataQuality 隔离；在修复/核验完成前不得作为正常算法输入。修复应产生新的数据质量记录或新版本，不得静默改写历史版本。

此处是字段外键和一致性校验，不是新增 Instrument—Venue 独立关系对象，也不改变 R04 的唯一 Venue 归属原则：权威归属始终是 `Instrument.venue_id`；`InstrumentVersion.venue_id` 仅作只读快照。

## 7.3 ObjectRelationship 通用合同

通用关系表至少需要：

- `relationship_id`：稳定关系身份；
- `relationship_version_id`：不可变关系版本 ID；
- `relationship_type`：受控枚举；
- `source_object_type`、`source_object_id`、`source_object_version_id`；
- `target_object_type`、`target_object_id`、`target_object_version_id`；
- `valid_from`、`valid_to`；
- `knowledge_time`、`decision_time`、`record_created_at`；
- `relationship_status`、`reason_code`、`evidence_ids`；
- `supersedes_relationship_version_id`。

对于 Primary Parent 这种有严格图约束的关系，除通用关系表外，还必须执行专门校验：禁止自关联、禁止循环、同一有效时点最多一个 Primary Parent、切换原子性。

## 7.4 关系完整性规则

- 所有外键必须引用存在且类型匹配的对象身份/版本记录。
- 若合同要求引用“当时版本”，必须引用版本 ID，不得只引用稳定 ID。
- 对象版本失效不自动删除关联关系；需新增关系版本或显式标记关系状态。
- 关系端点的时间/知识时间必须与关系自身时间语义一致。
- 多对多关系必须有独立关系记录，不能只存数组而丢失关系属性、有效期和证据。
- 关系删除采用逻辑关闭/失效；不允许物理级联删除研究历史。

---

# 第八章 生命周期与状态管理（D06）

## 8.1 状态分类

状态必须标明归属域，不允许一个 `status` 字段同时表示数据质量、算法确认、理论解释和人工审核。

| 状态域 | 代表对象 | 示例 |
|---|---|---|
| 数据接入状态 | MarketData | RECEIVED、NORMALIZED、QUARANTINED、REVISED、WITHDRAWN |
| 数据质量状态 | DataQuality | PASS、WARN、FAIL、UNKNOWN |
| 算法识别状态 | Pivot、Swing、Range、Boundary | CANDIDATE、CONFIRMED、INVALIDATED、SUPERSEDED |
| 事实状态 | WyckoffEventFact | OBSERVED、CORRECTED、WITHDRAWN、DISPUTED |
| 解释状态 | EventInterpretation、StructureInterpretation | PROPOSED、SUPPORTED、WEAKENED、REJECTED、SUPERSEDED |
| 结构状态 | MarketStructure | FORMING、ACTIVE、SPLIT、MERGED、CLOSED、INVALIDATED（需定义原因） |
| 市场状态 | MarketRegime | UPTREND、DOWNTREND、RANGE、TRANSITION、UNKNOWN |
| 人工审核状态 | Annotation | DRAFT、SUBMITTED、REVIEWED、ADJUDICATED、REJECTED |
| 运行状态 | AlgorithmRun | QUEUED、RUNNING、SUCCEEDED、PARTIAL、FAILED、CANCELLED |
| 验证状态 | ValidationRecord | PLANNED、RUNNING、COMPLETED、INCONCLUSIVE、APPROVED、REJECTED |

## 8.2 不同状态是否产生新版本

| 行为 | 是否新版本 | 原因 |
|---|---|---|
| 数据质量检查从 WARN 变 PASS | 新建 DataQuality 记录/版本 | 检查事实发生变化，保留检查历史 |
| Swing 候选极值刷新 | 是 | TR-01 明确候选版本不可覆盖 |
| Swing 从 CANDIDATE 到 CONFIRMED | 是 | 状态变化是识别版本变化 |
| Swing 旧候选被新候选替代 | 是，旧版本 SUPERSEDED | 不等于 INVALIDATED |
| Event Fact 原始数据纠错 | 是 | 产生新的 fact_version_id |
| Event Interpretation 标签/置信度变化 | 是，新的 event_interpretation_id | 每个解释版本不可变 |
| StructureInterpretation Phase 改变 | 是，新的 structure_interpretation_id | 不自动更换 structure_id |
| MarketStructure 真正拆分/合并 | 新建结构身份 | 依 TR-01 拆分/合并条件 |
| AlgorithmRun 执行结束 | 更新 Run 生命周期状态可通过追加运行事件/终态记录表达 | Run 不应被误当成市场对象版本 |
| Annotation 复核 | 新 annotation_version_id | 保留标注/仲裁过程 |

## 8.3 状态迁移必须有依据

每次状态迁移至少记录：`from_status`、`to_status`、`transition_reason`、`rule_version_id`、`evidence_ids`、`decision_time`、`knowledge_time`、`actor_type`（SYSTEM/HUMAN）、`actor_id`（可匿名）、`record_created_at`。

## 8.4 失效、撤回、关闭的语义

- INVALIDATED：对象版本按明确规则不再成立；不等于历史删除。
- SUPERSEDED：对象版本被后续版本替代；旧版本仍是历史记录。
- WITHDRAWN：来源或责任主体撤回记录；须保留撤回事实和来源。
- CLOSED：生命周期自然结束或被业务关闭；不代表曾经无效。
- REJECTED：解释/标注/验证意见不被接受；不能用来否定底层客观行情事实。

## 8.5 状态与时间区间

状态具有持续有效期时，采用 `[valid_from, valid_to)`。瞬时事件不强行赋予持续区间；其 `event_time` 或 `decision_time` 表达发生/判断时刻。状态区间关闭时创建新的状态记录/版本，不原位删除旧状态。

---

# 第九章 数据质量与异常处理（D07）

## 9.1 数据分层

| 数据层 | 定义 | 是否允许覆盖 | 示例 |
|---|---|---|---|
| Raw | 原始来源载荷/原始行情 | 否；新到达或修订另存 | 交易所原始 K 线响应 |
| Canonical | 统一字段、单位、时区和精度后的规范行情 | 否；修订生成新版本 | 标准化 OHLCV Bar |
| Derived | 指标、Pivot、Swing、Range、事实抽取等派生结果 | 否；新运行/新版本追加 | ATR Snapshot、Swing Version |
| Interpreted | 理论解释、结构解释、MarketRegime | 否；新解释版本追加 | Spring 候选解释 |
| Annotated | 人工标注与仲裁 | 否；新标注版本追加 | 人工标记的 Spring 样本 |

清洗不能覆盖 Raw。规范化数据必须保留来源版本引用和转换规则版本。

## 9.2 质量等级

推荐质量等级：

- `Q0_UNKNOWN`：尚未完成质量检查；
- `Q1_VALID`：通过当前规则集；
- `Q2_VALID_WITH_WARNINGS`：可用，但存在已知限制；
- `Q3_DEGRADED`：部分数据可用，必须显式标记受影响区间；
- `Q4_INVALID`：不可用于指定用途；
- `Q5_WITHDRAWN`：来源撤回或已知错误，禁止新判断使用。

质量等级是用途相关的：某段数据可能足以做日线趋势研究，但不足以用于分钟级执行回放。质量记录必须带 `quality_profile` 或用途范围。

## 9.3 异常类型与处理

| 异常 | 检查规则 | 默认处理 | 是否可继续计算 |
|---|---|---|---|
| 缺失 K 线 | 预期时间栅格缺少 bar | 记录 GAP 区间，不自动补造 OHLC | 视算法容忍度；不得跨缺口伪装连续 |
| 重复 K 线 | 同自然键重复到达 | 完全相同记录可幂等去重并保留接收日志；冲突记录进入隔离 | 冲突未解决前不用于严格回测 |
| 时间戳错位 | bar_open/close 不符合 Timeframe 对齐规则 | 标记 TIME_ALIGNMENT_ERROR | 通常隔离 |
| 异常价格 | high<low、open/close 超出范围、非正价格等 | 规则校验、隔离、保留原始值 | 无法判定时禁止使用 |
| 异常成交量 | 负数、单位变化、突变或来源格式异常 | 单位校验、来源对比、质量警告 | 依研究用途决定 |
| 数据源中断 | heartbeat/接收延迟超过门槛 | 标记 DATA_SOURCE_GAP / STALE | 实时信号暂停或降级 |
| 多源冲突 | 同市场同 bar 来源数值不同 | 保留来源分支，应用已批准 source priority，不平均掩盖冲突 | 只有选定政策后才可使用 |
| OHLC 路径歧义 | 同一 bar 内 high/low 先后未知 | `OHLC_PATH_AMBIGUOUS` | 不得假设有利路径；可降级或使用更细数据 |
| 数据延迟 | data_available_time 晚于预期 | 标记 STALE/LATE | 实时判断只使用当时已可用数据 |
| 历史修正 | 来源修订历史数据 | 新建 DataRevision 和新 MarketDataVersion，计算影响范围 | 新回放可使用新版本，旧决策保留原输入 |
| 数据源撤回 | 来源宣布撤回数据 | 标记 WITHDRAWN，禁止新计算引用 | 既有运行不删除，另建影响评估 |

## 9.4 多源冲突政策

V0.1 不规定所有市场统一使用某一个数据源。每个 Instrument/venue/timeframe 必须配置可审计的 `data_source_policy_version`：主来源、备来源、优先级、冲突判定、切换条件、回退行为和数据延迟阈值。

禁止将不同来源的 OHLCV 逐字段混拼成一根看似真实、实际不存在的 K 线。若做融合数据，必须作为新的 Derived Dataset，保存融合规则、所有来源版本和算法运行 ID。

## 9.5 缺失数据与补值

- 原始层不补造缺失 K 线。
- 派生指标若需要 warm-up，记录预热区间和不可用状态。
- 允许为展示目的生成空白占位 bar，但必须标记 `synthetic=true`，不得作为真实行情事实。
- 前向填充价格、零成交量补齐等仅在特定分析用途批准后使用，必须有 `imputation_method` 和质量标记；默认不允许用于波段确认或严格回测。

## 9.6 数据修订的影响传播

当 MarketDataVersion 被修订：

1. 新建 DataRevision；
2. 保留旧/新版本 ID；
3. 通过输入依赖关系查找受影响的 AlgorithmRun、Swing、Pivot、Range、Event Fact、Interpretation 和 ValidationRecord；
4. 不直接修改受影响输出；
5. 创建影响评估记录；
6. 若需要重算，创建新的 AlgorithmRun 和新输出版本/身份；
7. 对旧输出标注其输入已被后续修订，但保留其“当时系统所知”的历史意义。

---

# 第十章 算法运行与结果追溯（D08）

## 10.1 AlgorithmRun 最低字段

| 字段 | 类型建议 | 定义 | 必填 |
|---|---|---|---|
| `algorithm_run_id` | UUID | 一次运行唯一 ID | 是 |
| `algorithm_id` | string/UUID | 算法逻辑身份 | 是 |
| `algorithm_version_id` | UUID | 不可变算法版本 ID | 是 |
| `algorithm_name` | string | 展示名称 | 是 |
| `parameter_set_version_id` | UUID | 固定参数版本 | 是 |
| `input_dataset_id` | UUID/string | 输入数据集身份 | 是 |
| `input_snapshot_id` | UUID/string | 输入数据快照身份 | 是 |
| `input_data_version_manifest` | URI/hash/ref | 实际输入版本清单 | 是 |
| `data_cutoff_time` | timestamp | 允许使用的数据事件时间上界 | 是 |
| `max_input_data_available_time` | timestamp | 本次输入最大可用时间 | 是 |
| `processing_started_at` | timestamp | 实际开始时间 | 是 |
| `processing_completed_at` | timestamp | Run 级实际完成时间 | 结束后是 |
| `run_status` | enum | QUEUED/RUNNING/SUCCEEDED/PARTIAL/FAILED/CANCELLED | 是 |
| `output_object_version_ids` | array/ref | 输出对象版本清单 | 可为空（失败/无输出） |
| `code_revision` | string | 代码提交/构建标识 | 正式开发后必填 |
| `environment_fingerprint` | string/hash | 运行环境依赖摘要 | 正式运行必填 |
| `random_seed` | integer/string | 随机过程种子，无随机过程可空 | 条件必填 |
| `error_code` / `error_details_ref` | string/ref | 错误信息 | 失败时必填 |
| `record_created_at` | timestamp | Run 记录持久化时间 | 是 |

**Run 与输出对象的时间粒度约束：** AlgorithmRun 只记录运行级时间和输入边界，包括 `processing_started_at`、`processing_completed_at`、`data_cutoff_time`、`max_input_data_available_time` 及运行记录的 `record_created_at`。AlgorithmRun 不设置可被解释为所有输出确认时刻的通用 `decision_time`。每个算法输出对象的每条不可变版本记录必须独立保存自己的 `knowledge_time` 和 `decision_time`。一个批量 Run 即使处理 10,000 根 K 线并输出 300 个 Swing，也必须分别记录 300 个输出版本各自的判断时间。Run 级完成时间不能替代、推导或回填输出对象的 `decision_time`。如未来为了统计需要增加 Run 汇总决策时间，必须使用不同字段名并明确其仅为汇总元数据，不属于输出对象判断时间。

## 10.2 AlgorithmVersion

至少记录：`algorithm_version_id`、`algorithm_id`、`algorithm_version`、`algorithm_family`、`specification_version`、`implementation_revision`（开发后）、`record_created_at`、`approval_status`、`change_summary`、`supersedes_algorithm_version_id`。

算法理论规范版本与代码实现版本应分开：同一研究规则可能有多个实现构建；不同研究规则不得只改代码 commit 而不提升 AlgorithmVersion。

## 10.3 ParameterSet

至少记录：`parameter_set_id`、`parameter_set_version_id`、`parameter_schema_version`、`parameter_values`、`unit_definitions`、`record_created_at`、`supersedes_parameter_set_version_id`、`approval_status`。

参数值必须带单位、精度和适用周期。不能只存 `atr=14` 而不说明 ATR 方法、周期、来源和 warm-up 规则。

## 10.4 Algorithm Fingerprint

Fingerprint 应覆盖足以判断运行可比性的内容：

- 算法规范版本；
- 代码/规则实现版本；
- 参数集版本；
- 输入数据源及数据版本清单/快照；
- Timeframe 对齐政策；
- 价格输入政策（OHLC/逐笔/成交价等）；
- 数据质量政策；
- 初始化和 warm-up 规则；
- 时区与时间精度政策；
- OHLC 路径歧义处理政策；
- 随机种子（适用时）；
- 依赖环境版本（实现阶段）。

Fingerprint 是内容摘要，不是 AlgorithmRun ID，也不保证不同运行的输出对象身份相同。

## 10.5 六组 ATR 实验隔离

TR-01 A1、A2、B1、C1、D1、D2 必须各自拥有独立 AlgorithmRun/运行状态和参数版本引用。六组可以共享同一个 CEXG-1 规范版本、同一输入政策和共同初始化规范，但不得合并候选状态、Swing 状态或阈值状态。候选路径因不同确认时间发生分叉时，记录首次分叉 decision_time、分叉前共同候选标识、各组触发确认事件及阈值版本。

## 10.6 可复现性分级

| 等级 | 名称 | 要求 |
|---|---|---|
| R0 | 不可复现 | 缺少输入或版本信息 |
| R1 | 逻辑可追溯 | 可知算法、参数、输入时间范围 |
| R2 | 数据可定位 | 可精确定位输入数据版本/快照 |
| R3 | 环境可复现 | 另有代码版本、依赖环境、随机种子 |
| R4 | 输出可核验 | 重跑可按预设容差核对输出对象和指标 |

研究阶段目标至少达到 R2；正式回测/生产前目标 R3/R4。浮点计算、并行执行或数据源修订可能导致非逐位一致，必须预先定义数值容差和等价判断。

## 10.7 运行与输出的追溯链

```mermaid
flowchart TD
  DS[DataSource] --> MD[MarketData Versions]
  MD --> SNAP[Input Snapshot / Manifest]
  AV[AlgorithmVersion] --> RUN[AlgorithmRun]
  PS[ParameterSet Version] --> RUN
  SNAP --> RUN
  RUN --> OUT[Output Object Versions]
  OUT --> EV[Evidence]
  OUT --> VAL[ValidationRecord]
```

每个输出对象版本必须能够反查产生它的 Run；每个 Run 必须能够反查输入快照、算法版本、参数版本和数据截止时间。

---

# 第十一章 存储与查询技术建议（D09）

## 11.1 推荐的逻辑存储分区

建议采用“关系型元数据/对象关系 + 不可变行情文件/快照 + 派生对象记录”的混合方向，但本阶段不锁定具体数据库产品。

| 数据类型 | 推荐存储方向 | 原因 |
|---|---|---|
| 主数据、对象身份、版本、关系、状态 | 关系型数据库 | 外键、唯一约束、事务、时间关系查询 |
| 原始行情与大规模历史行情 | 不可变文件对象存储 + Parquet 等列式格式 | 压缩、批量扫描、历史回测效率 |
| 小规模实时行情缓存 | 内存/时序缓存（工程阶段再定） | 低延迟，不作为历史真相唯一来源 |
| AlgorithmRun、参数、Fingerprint、ValidationRecord | 关系型元数据存储 + 文件/对象 artifact | 可检索元数据和大型运行产物分离 |
| 图关系查询 | 初期以关系型关系表为主 | 当前关系类型和约束明确，避免过早引入图数据库 |
| 大型图表、报告、样本文件 | 对象存储/文件存储 | 与核心事务数据解耦 |

## 11.2 备选方案比较

| 方案 | 优点 | 风险/成本 | B2 建议 |
|---|---|---|---|
| 单一关系型数据库存全部数据 | 结构统一、约束强、初期简单 | 大规模历史行情扫描和存储成本可能上升 | 可作元数据核心，不建议长期独占所有行情原始文件 |
| 关系型 + Parquet 文件层 | 元数据事务与历史分析分工，开放格式、适合批量研究 | 需维护数据清单、文件版本、快照一致性 | **首选逻辑方向** |
| 时序数据库承担全部数据 | 时间查询方便 | 可能让对象关系/不可变版本约束变得复杂，产品锁定 | 暂不作为唯一核心存储 |
| 文档数据库为主 | 灵活字段、快速迭代 | 外键/关系一致性及历史版本治理更复杂 | 不建议作为核心主存储 |
| 图数据库为主 | 多跳关系查询方便 | 初期运维复杂，核心约束仍需额外机制 | V0.1 不建议 |
| Event Sourcing 全量事件化 | 可重建状态、审计清楚 | 事件建模、投影、迁移复杂度高 | 借鉴追加历史思想，不要求全系统纯 Event Sourcing |

## 11.3 推荐技术路线（不锁定产品）

1. **元数据和事务层**：采用支持事务、外键、唯一约束和时间范围校验的关系型数据库作为候选核心。
2. **行情历史层**：原始与规范化行情以不可变文件分区保存，优先评估 Parquet；每个文件必须有 manifest、schema version、数据源、时间范围、校验和。
3. **查询/研究层**：批量回测读取文件快照；关系型数据库负责查找数据集、版本、Run、对象关系和验证结果。
4. **实时层**：实时行情可有缓存或消息管道，但缓存不是历史事实唯一来源；入库后仍须有数据版本和可用时间。
5. **API/合同层**：使用明确 schema version 的 JSON/消息合同；可用 JSON Schema 2020-12 或等价验证方案描述字段结构，但 schema 验证不能代替业务完整性约束。

## 11.4 快照与历史查询

必须支持两类查询：

- **市场有效时间查询**：在某个 event_time/valid_time，哪些对象/关系在市场时间上有效？
- **知识时间查询**：在某个 knowledge_time/decision_time，系统当时已经知道哪些数据和判断？

历史回测必须同时约束两条时间轴。仅按 K 线时间查询，无法保证没有使用后来补到的数据。

数据快照至少记录：`input_snapshot_id`、数据源版本、数据版本清单/manifest、起止事件时间、最大 data_available_time、创建时间、schema version、checksum、构建规则版本。

## 11.5 Schema 演进

- 公共字段新增：默认向后兼容，明确可空/默认语义；
- 字段改名：提供迁移映射和弃用周期，不直接删除旧字段；
- 字段语义改变：必须提升 schema version，禁止只改文档不改版本；
- 枚举扩展：消费者必须能处理未知值（拒绝、隔离或 UNKNOWN），不得静默映射到错误状态；
- 删除字段：须证明无消费者依赖，并由 A 批准；
- 历史记录：保留当时 schema version，必要时通过版本化读取适配，不批量覆盖旧数据。

## 11.6 为什么不在 V0.1 锁定数据库

当前最重要的是确定逻辑合同、身份和时间因果。过早选择数据库会把设计讨论带入索引、分区、ORM、部署等物理细节，偏离 AQL-DM-V0.1 的目标。待 V0.1 获批、模块数据量和查询模式有初步实测后，再单独进行技术选型。

---

# 第十二章 模块数据合同（D10）

## 12.1 公共合同规则

每个模块必须遵守：

1. 只消费明确声明的输入对象及版本；
1a. 凡消费 MarketDataVersion，必须同时保留 `market_data_version_id`、`instrument_id`、`instrument_version_id`、`venue_id`；并验证 `Instrument.venue_id` 权威归属、`InstrumentVersion.venue_id` 只读快照及 `MarketDataVersion.venue_id` 三者一致，不得仅用 instrument_id 进行历史元数据推断；
2. 对所有判断输出保存 `algorithm_run_id`、`algorithm_version_id`、`parameter_set_version_id`、`input_snapshot_id`，并在每个输出对象版本上独立记录 `knowledge_time` 与 `decision_time`；
3. 引用上游对象时优先引用稳定 ID + 精确版本 ID；
4. 不得修改上游对象记录；
5. 产生解释时不得写回事实对象；
6. 输出失败、部分成功、质量降级均必须显式标记；
7. 不得在下游重新解释上游字段含义；
8. 若公共合同不足，提交变更申请，不得私自扩字段语义。

## 12.2 TR-01 波段识别

**输入对象**：Market、Instrument、Venue、Timeframe、DataSource、MarketDataVersion、DataQuality、AlgorithmVersion、ParameterSet。

**输出对象**：Pivot、Swing、Swing Anchor、Swing Relationship、ATR Snapshot、Threshold Version、AlgorithmRun、Evidence。

**必需字段**：`instrument_id`、`instrument_version_id`、`venue_id`、`timeframe_id`、`data_source_id`、输入版本引用、`data_cutoff_time`、`data_available_time`、`decision_time`、`algorithm_version_id`、`parameter_set_version_id`、`algorithm_fingerprint_id`。

**质量要求**：数据缺口、OHLC 路径歧义、预热不足必须显式记录；六组 ATR 实验独立运行状态；CEXG-1 统一规则。

**版本依赖**：严格继承 TR-01 V1.2.1.1；Swing 稳定身份、Swing 版本、候选版本、父子关系按该规范执行。

**输出合同**：向 TR-02 提供 Swing 身份/版本、方向、锚点、确认状态、事件/知识/决策时间、数据截止和质量信息；向 TR-03A 提供完整版本与极值更新历史；向 TR-03B 提供可用的 Swing 序列与量价证据；向 TR-04 提供算法运行和版本历史。

**错误处理**：缺失/冲突数据导致无法安全判断时，Run 进入 PARTIAL/FAILED 或输出 UNKNOWN/待定状态，不允许静默跨缺口连接。

## 12.3 TR-02 交易区间识别

**输入对象**：SwingVersion、PivotVersion、MarketDataVersion、Evidence、AlgorithmRun 元数据。

**输出对象**：TradingRange、RangeBoundary 候选、Evidence、AlgorithmRun。

**必需字段**：所有输入 Swing/Pivot 精确版本 ID、Instrument/InstrumentVersion/Timeframe、每条 MarketDataVersion 的 `instrument_id`、`instrument_version_id`、`venue_id` 精确引用及一致性校验、区间起点、识别/决策时间、算法/参数版本、输入快照、质量状态。

**质量要求**：不得将事后确认的 Range 伪装成实时已知；边界来源必须可追溯到 Swing/Pivot/价格事实。

**版本依赖**：必须引用 TR-01 的 Swing 版本，不得复制并重新生成 Swing ID。

**错误处理**：无法形成唯一边界时输出候选/未决状态，不强行输出已确认 Range。

## 12.4 TR-03A 边界生命周期管理

**输入对象**：TradingRangeVersion、RangeBoundaryVersion、MarketDataVersion、Evidence。

**输出对象**：RangeBoundary 新版本、Boundary Relationship/State、DataQuality/AlgorithmRun。

**必需字段**：`trading_range_id`、`trading_range_version_id`、`range_boundary_id`、`range_boundary_version_id`、每条输入 MarketDataVersion 的 `instrument_id`、`instrument_version_id`、`venue_id` 精确引用，以及 Instrument 权威 Venue、InstrumentVersion 快照 Venue、MarketDataVersion Venue 三者一致性校验、`valid_from`、`valid_to`、`knowledge_time`、`decision_time`、数据截止/可用时间、证据引用。

**质量要求**：边界漂移、触及、突破、收回、失效等状态必须分别定义；旧边界版本不得覆盖。

**版本依赖**：RangeBoundary 身份与 TradingRange 身份分离；关系区间采用左闭右开。

**错误处理**：数据质量降级或区间本体发生争议时，暂停自动关闭/切换边界，输出待核验状态。

## 12.5 TR-03B 区间内部结构、Phase 与威科夫事件

**输入对象**：TradingRangeVersion、RangeBoundaryVersion、SwingVersion、PivotVersion、MarketDataVersion、DataQuality、Evidence。

**输出对象**：WyckoffEventFact、EventInterpretation、MarketStructure、StructureInterpretation、Evidence、MarketRegime（如由独立模型计算）。

**必需字段**：事实来源数据版本 `source_market_data_version_ids`、每条输入 MarketDataVersion 的 `instrument_id`、`instrument_version_id`、`venue_id` 精确引用，以及 Instrument 权威 Venue、InstrumentVersion 快照 Venue、MarketDataVersion Venue 三者一致性校验、`algorithm_run_id`、`algorithm_version_id`、`parameter_set_version_id`、`input_snapshot_id`、`event_time`、`data_available_time`、`knowledge_time`、`decision_time`、事实版本 ID、解释记录 ID、支持/反对证据、规则版本、输入结构/区间版本引用。四项算法追溯字段必须绑定产生该事实版本的实际运行；`input_snapshot_id` 不得由行情来源数组替代。

**质量要求**：事实与解释严格分离；Spring/SOS/SC 等标签不得写入 Event Fact；多个竞争解释允许并存；MarketRegime 不等于 Wyckoff Structure。

**版本依赖**：严格继承 TR-01 第二十六章的 `event_fact_id`、`fact_version_id`、`event_interpretation_id`、`structure_id`、`structure_interpretation_id` 语义。

**错误处理**：证据不足时使用 PROPOSED/UNRESOLVED，不强行定性；数据修订只创建新事实版本和影响评估。

## 12.6 TR-04 历史样本验证

**输入对象**：AlgorithmRun、AlgorithmVersion、ParameterSet、MarketData Snapshot、Swing/Pivot/Range/Boundary/Event/Structure 版本、Annotation、Evidence、ValidationRecord。

**输出对象**：ValidationRecord、指标、误差分析、样本分层结果、数据/算法限制、复核记录。

**必需字段**：样本集版本、数据快照 ID、数据快照中每条 MarketDataVersion 的 `instrument_id`、`instrument_version_id`、`venue_id` 精确引用及一致性校验、算法/参数版本、切分规则、时间范围、指标定义版本、标注规范版本、统计方法、结果、限制、decision_time/record_created_at。

**质量要求**：训练/开发/验证/封存测试样本隔离；标注一致性不等于理论正确性；不得用封存测试集反复调参；所有结果可追溯到输入和方法。

**版本依赖**：被验证对象必须引用精确版本 ID；重跑验证新建 ValidationRecord，不覆盖历史结果。

**错误处理**：样本不足、数据缺陷、标签争议或统计功效不足时输出 INCONCLUSIVE，不宣称通过。

## 12.7 未来 Market Regime 与策略模块

MarketRegime 可以作为独立研究模块的输出，策略模块只能消费已声明版本的 MarketRegime、Swing、Range、Structure、Evidence 和验证结果。策略执行对象不属于本 V0.1 核心范围；策略不能反向改写市场事实或研究对象。

---

# 第十三章 统一字段字典与示例（D11）

## 13.1 公共元数据字段

| 字段 | 类型建议 | 语义 | 规则 |
|---|---|---|---|
| `object_id` / 类型化 `*_id` | UUID | 稳定逻辑身份 | 创建后不变 |
| `*_version_id` | UUID | 不可变版本记录 ID | 每条版本唯一 |
| `*_version` | integer/string | 版本序号 | 不作外键 |
| `schema_version` | string | 数据合同版本 | 每条记录/消息可追溯 |
| `venue_id` | UUID | Venue 稳定身份引用 | `Instrument.venue_id` 为唯一权威归属字段；`InstrumentVersion.venue_id` 仅为只读快照，必须与所属 Instrument 一致；MarketDataVersion.venue_id 必须与二者一致 |
| `instrument_version_id` | UUID | MarketDataVersion 精确引用的不可变 InstrumentVersion | 每条 MarketDataVersion 必填；须与 instrument_id 匹配，并通过三层 Venue 一致性校验 |
| `source_market_data_version_ids` | UUID array/ref | Event Fact 直接来源行情版本集合 | Event Fact 算法抽取输出必填；引用 market_data_version_id |
| `algorithm_run_id` | UUID | 产生该输出的运行 | 算法输出必填 |
| `algorithm_version_id` | UUID | 算法规则版本 | 算法输出必填 |
| `parameter_set_version_id` | UUID | 参数版本 | 算法输出必填 |
| `input_snapshot_id` | UUID/string | 输入数据快照 | 算法输出必填 |
| `event_time` | timestamp | 事件发生时间 | 保留精度 |
| `knowledge_time` | timestamp | 首次可知时间 | 判断类记录必填 |
| `decision_time` | timestamp | 实际判断时间 | 决策类记录必填 |
| `data_available_time` | timestamp | 数据可用时间 | 输入数据必填 |
| `data_cutoff_time` | timestamp | 允许读取的事件时间上界 | 运行/判断必填 |
| `valid_from` / `valid_to` | timestamp/null | 左闭右开有效时间 | 关系/状态必填 |
| `record_created_at` | timestamp | 持久化创建时间 | 所有不可变记录必填 |
| `record_updated_at` | timestamp | 可变元数据更新时间 | 仅可变投影/配置使用 |
| `supersedes_*_version_id` | UUID/null | 指向被替代的版本记录 ID | 必须是版本 ID |
| `evidence_ids` | UUID array/ref | 证据引用 | 需类型和版本明确 |
| `quality_status` | enum | 质量状态 | 不与生命周期状态混用 |

## 13.2 数值、价格和单位

- 价格、成交量、ATR、边界值等必须使用明确数值精度和单位。
- 货币价格应明确 quote asset；成交量必须明确 base volume、quote volume、contracts 或交易笔数。
- `tick_size`、`step_size`、合约乘数应从 Instrument 对应版本读取，不能写死在算法模块。
- 不建议用二进制浮点作为精确价格比较的唯一依据；工程实现应评估 Decimal/整数 tick 表示。
- 数值缺失不得用 0 代替，除非 0 在该字段语义中确实是有效值；缺失原因应由 `missing_reason` 或质量状态表达。

## 13.3 枚举管理

枚举必须有受控字典及版本。新增枚举值不得改变旧值含义。未知枚举值的消费者应拒绝、隔离或映射到显式 UNKNOWN，不得默认映射成最接近的已知值。

## 13.4 逻辑 JSON 示例：MarketDataVersion（R08）

```json
{
  "schema_version": "AQL-DM-0.1.1.2",
  "market_data_id": "uuid-market-data-stable-001",
  "market_data_version_id": "uuid-market-data-version-004",
  "instrument_id": "uuid-instrument-btcusdt-perp-001",
  "instrument_version_id": "uuid-instrument-version-003",
  "venue_id": "uuid-venue-binance-001",
  "data_source_id": "uuid-source-001",
  "timeframe_id": "uuid-timeframe-1h",
  "bar_open_time": "2026-11-29T10:00:00Z",
  "bar_close_time": "2026-11-29T11:00:00Z",
  "open": "90000.0",
  "high": "90500.0",
  "low": "89800.0",
  "close": "90300.0",
  "volume": "1250.5",
  "volume_unit": "BASE_ASSET",
  "ingested_at": "2026-11-29T11:00:01.000000Z",
  "data_available_time": "2026-11-29T11:00:02.000000Z",
  "record_created_at": "2026-11-29T11:00:02.100000Z",
  "quality_status": "Q1_VALID"
}
```

示例中 `instrument_id` 必须与 `instrument_version_id` 指向的 InstrumentVersion 所属稳定身份一致；该 InstrumentVersion 的 `venue_id` 快照必须与所属 Instrument 的权威 `Instrument.venue_id` 一致；MarketDataVersion 的 `venue_id` 必须同时与两者一致。UUID 和数值均为示意值。

## 13.5 逻辑 JSON 示例：Event Fact

```json
{
  "schema_version": "AQL-DM-0.1.1.2",
  "event_fact_id": "uuid-fact-stable-001",
  "fact_version_id": "uuid-fact-version-002",
  "fact_version": 2,
  "instrument_id": "uuid-instrument-001",
  "venue_id": "uuid-venue-001",
  "timeframe_id": "uuid-timeframe-1h",
  "fact_type": "PRICE_RECLAIM_AFTER_BREAKDOWN",
  "occurrence_time_start": "2026-11-29T10:00:00Z",
  "occurrence_time_end": "2026-11-29T11:00:00Z",
  "time_precision": "BAR_INTERVAL",
  "source_market_data_version_ids": ["uuid-bar-version-101", "uuid-bar-version-102"],
  "algorithm_run_id": "uuid-run-event-fact-001",
  "algorithm_version_id": "uuid-algorithm-version-fact-extractor-003",
  "parameter_set_version_id": "uuid-parameter-set-version-fact-002",
  "input_snapshot_id": "uuid-input-snapshot-fact-001",
  "data_cutoff_time": "2026-11-29T11:00:00Z",
  "data_available_time": "2026-11-29T11:00:02.120000Z",
  "knowledge_time": "2026-11-29T11:00:02.120000Z",
  "decision_time": "2026-11-29T11:00:02.150000Z",
  "fact_quality_status": "Q1_VALID",
  "supersedes_fact_version_id": "uuid-fact-version-001",
  "record_created_at": "2026-11-29T11:00:02.180000Z"
}
```

以上 UUID 为示意值，不是实际系统记录。

## 13.6 逻辑 JSON 示例：Swing Version

```json
{
  "schema_version": "AQL-DM-0.1.1.2",
  "swing_id": "uuid-swing-001",
  "swing_version_id": "uuid-swing-version-003",
  "swing_version": 3,
  "instrument_id": "uuid-instrument-001",
  "venue_id": "uuid-venue-001",
  "timeframe_id": "uuid-timeframe-1h",
  "direction": "UP",
  "lifecycle_status": "CONFIRMED",
  "start_pivot_version_id": "uuid-pivot-version-010",
  "candidate_end_pivot_version_id": "uuid-pivot-version-014",
  "algorithm_run_id": "uuid-run-a2-001",
  "algorithm_version_id": "uuid-algorithm-version-001",
  "parameter_set_version_id": "uuid-parameter-a2-v1",
  "input_snapshot_id": "uuid-input-snapshot-001",
  "data_cutoff_time": "2026-11-29T11:00:00Z",
  "data_available_time": "2026-11-29T11:00:02Z",
  "knowledge_time": "2026-11-29T11:00:02Z",
  "decision_time": "2026-11-29T11:00:02.150000Z",
  "record_created_at": "2026-11-29T11:00:02.180000Z"
}
```

## 13.7 逻辑 JSON 示例：ObjectRelationship

```json
{
  "relationship_id": "uuid-rel-001",
  "relationship_version_id": "uuid-rel-version-002",
  "relationship_type": "PRIMARY_PARENT",
  "source_object_type": "SWING",
  "source_object_id": "uuid-child-swing",
  "source_object_version_id": "uuid-child-swing-version-004",
  "target_object_type": "SWING",
  "target_object_id": "uuid-parent-swing",
  "target_object_version_id": "uuid-parent-swing-version-008",
  "valid_from": "2026-11-29T12:00:00Z",
  "valid_to": null,
  "knowledge_time": "2026-11-29T12:00:00.010000Z",
  "decision_time": "2026-11-29T12:00:00.010000Z",
  "record_created_at": "2026-11-29T12:00:00.020000Z",
  "supersedes_relationship_version_id": "uuid-rel-version-001"
}
```

## 13.8 字段兼容与弃用规则

所有公共字段变更必须提供：旧字段、目标字段、语义差异、转换规则、是否有损、兼容期限、消费者清单、批准记录。仅字段改名但语义不变可提供 alias；语义变化必须新字段并提升 schema version。

---

# 第十四章 冲突、风险与待实证事项（D12）

## 14.1 已识别风险

| 编号 | 风险 | 影响 | 缓解措施 | 当前状态 |
|---|---|---|---|---|
| R-DM01 | TR-01 `swing_version` 为版本序号，跨模块需要独立 `swing_version_id` | 跨模块历史引用精度 | V0.1.1.1 对 Pivot、Swing、TradingRange、RangeBoundary 统一采用稳定 ID、版本 ID、版本序号三层身份 | 已按 A 决定落实 |
| R-DM02 | TR-01 及旧数据存在 `created_at`、`record_created_time`、`record_created_at` 混用 | 时间语义混淆 | 统一 `record_created_at`，旧字段仅按迁移映射读取 | 已按 A 决定落实 |
| R-DM03 | TR-01 历史字段 `supersedes_fact_version` 未体现 ID 语义 | 可能错误引用版本序号 | 公共合同统一 `supersedes_fact_version_id`，精确指向 `fact_version_id` | 已按 A 决定落实 |
| R-DM04 | 市场事件时间与系统知识时间混淆 | 未来数据泄漏 | 统一时间字段及 PIT 查询 | 已提出方案 |
| R-DM05 | 多源行情冲突 | 算法输入不可复现 | 数据源政策版本化，保留来源分支 | 待配置 |
| R-DM06 | OHLC bar 内价格路径未知 | 回测路径偏差 | 显式标记歧义，使用更细数据或保守规则 | 已定义原则 |
| R-DM07 | 跨 Run 输出身份可能被错误合并 | 研究比较和历史追溯失真 | Run 隔离身份空间，使用 correspondence 关系 | 已提出方案 |
| R-DM08 | 通用关系表过度泛化 | 关系完整性校验困难 | 通用模型 + 关键关系专用约束 | 已提出方案 |
| R-DM09 | 物理数据库过早定型 | 形成技术锁定 | 本阶段只定逻辑合同 | 已规避 |
| R-DM10 | 过度版本化导致存储增长 | 存储和查询成本上升 | 追加历史 + 快照/归档策略，不能删除审计所需历史 | 后续工程评估 |
| R-DM11 | 对象生命周期枚举被不同模块私自扩展 | 状态语义不一致 | 公共枚举字典和 schema version | 待 A 批准 |
| R-DM12 | MarketRegime 与 Wyckoff Structure 混为一体 | 市场状态判断与结构理论互相污染 | 两类对象独立建模，仅建立有依据关联 | 已明确 |

## 14.2 TR-01 与 V0.1 的潜在冲突/差异

目前未发现必须推翻 TR-01 的原则性冲突。以下属于 V0.1.1 跨模块字段映射/接口增补，不改变 TR-01 已批准的算法与研究规则：

1. `swing_version` 是版本序号；V0.1.1 将 `swing_version_id` 作为跨模块不可变记录 ID，并对 Pivot、TradingRange、RangeBoundary 同样强制采用各自版本 ID。该增补不改变 TR-01 的 Swing 识别规则或版本序号语义。
2. `supersedes_fact_version` 建议统一为 `supersedes_fact_version_id`，明确指向 `fact_version_id`。
3. TR-01 旧 `created_at`、`record_created_time` 与 `record_created_at` 需迁移映射；语义按本规范统一，不追溯性篡改历史记录。
4. TR-01 的 `recognition_time`、`candidate_time`、`confirmation_time` 不应机械映射为一个 `knowledge_time` 或 `decision_time`；需要按每个字段的实际语义拆分保留。
5. TR-01 26.2 的 Event Fact 事实版本语义保持不变；V0.1 只统一命名和引用方式。

若 A 认为上述增补构成对 TR-01 已批准规范的修改，应将其作为正式变更请求审批；未经批准不得反向修改 TR-01 原文。

## 14.3 尚待实证验证事项

- Pivot/Swing/TradingRange/Boundary 的算法输出身份在多算法、多周期、多次重跑下的最佳关联策略；
- 质量等级对不同周期/研究用途的具体门槛；
- 多源行情冲突时来源优先级策略的稳定性；
- 时间精度从交易所数据到内部判断的实际延迟分布；
- 结构拆分/合并规则在真实历史样本中的一致性；
- MarketRegime 与 MarketStructure 之间关联是否能提供研究价值；
- 存储方案在实际数据量、回测并发和查询模式下的性能成本。

这些均不能在 V0.1 规范阶段宣称已通过实证。

---

## 本轮补充修订记录（R07～R09 及 Venue 字段语义澄清）

| 编号 | 修订内容 | 同步位置 | 状态 |
|---|---|---|---|
| R07 | 删除附录 A 独立 VENUE—INSTRUMENT 关系线；Venue 权威归属由 Instrument.venue_id 表达，InstrumentVersion.venue_id 仅为只读快照 | 附录 A 图及图注 | A 已审核通过；本轮语义澄清同步保持 |
| R08 | MarketDataVersion 增加 instrument_version_id，并建立精确版本引用、稳定身份匹配、Instrument 权威归属 / InstrumentVersion 快照 / MarketDataVersion 三层 Venue 一致性和质量隔离约束 | 第三章 3.7、第七章关系表/完整性约束、五模块输入合同、字段与 JSON 示例 | 主体修订已通过；本轮 Venue 字段语义澄清待 A 最终验收 |
| R09 | Event Fact 增加 algorithm_run_id、algorithm_version_id、parameter_set_version_id、input_snapshot_id | 第三章 3.14、第十二章 TR-03B 合同、第十三章 Event Fact JSON | A 已审核通过；本轮未改动 |
| A 最后澄清项 | 明确 Instrument.venue_id 为唯一权威归属字段；InstrumentVersion.venue_id 仅为只读快照；建立 Instrument、InstrumentVersion、MarketDataVersion 三层 Venue 一致性约束 | 第三章 3.3/3.4/3.7、第七章 7.1/7.2/7.2.1、第十二章输入合同、第十三章字段字典与 JSON、附录 A 图注 | 已修订，待 A 最终验收 |

R07～R09 及本轮 Venue 字段语义澄清不改变 R01～R06 已通过的定义，不改变 TD-01～TD-12 的 A 决策，也不修改 TR-01 V1.2.1.1 的既有研究规则。

# 第十五章 技术决策清单（D13）

## 15.1 A 已批准的 TD-01～TD-12 决策

| 决策 ID | A 的决定/公共合同规则 | 理由 | 决策状态 |
|---|---|---|---|
| TD-01 | 所有有效时间区间采用 `[valid_from, valid_to)` | 切换点唯一归属、无重叠/空档 | 已批准并落实 |
| TD-02 | 所有 `supersedes_*` 指向不可变版本 ID | 避免版本序号误作身份 | 已批准并落实 |
| TD-03 | 公共记录时间统一为 `record_created_at` | 统一时间语义 | 已批准并落实 |
| TD-04 | 所有公共时间使用 UTC，保留源时间和精度 | 跨交易场所和回放一致 | 已批准并落实 |
| TD-05 | 所有算法输出绑定 AlgorithmRun、AlgorithmVersion、ParameterSetVersion、InputSnapshot | 可追溯与可复现 | 已批准并落实 |
| TD-06 | 原始数据不可覆盖，修订另存 | 历史可追溯 | 已批准并落实 |
| TD-07 | MarketRegime 与 MarketStructure 独立建模 | 避免概念混淆 | 已批准并落实 |
| TD-08 | 关系记录具有自身 ID、版本和有效时间 | 支持历史关系重建 | 已批准并落实 |
| TD-09 | 关系型元数据 + 不可变行情文件层作为首选方向 | 兼顾事务约束与批量研究 | 已批准并落实 |
| TD-10 | 跨 Run 默认隔离输出身份 | 防止不同算法输出被错误合并 | 已批准并落实 |
| TD-11 | Pivot、Swing、TradingRange、RangeBoundary 均采用稳定 ID、不可变版本 ID、版本序号三层身份 | 满足版本记录精确引用 | 已批准并落实 |
| TD-12 | 旧时间字段按映射表迁移，不机械改语义 | 防止错误迁移 | 已批准并落实 |

## 15.2 TD-01～TD-12 决策落实核对表

以下十二项均已由 A 在第一轮正式审核中明确批准。本表逐项记录决定、落实位置、修订前后状态、TR-01 影响和额外审批要求；不得再将其列为待 A 决策事项。

| 决策 | A 的决定 | V0.1.1 落实位置 | 修订前状态 | 修订后状态 | 是否影响 TR-01 | 是否需要额外变更审批 |
|---|---|---|---|---|---|---|
| TD-01 | 批准统一 `[valid_from, valid_to)` | 第六章 6.1～6.6；第七章关系表 | B2 建议，待 A 决定 | 已批准并作为公共时间区间合同 | 不改变 TR-01 已有时间因果；补充跨模块统一边界 | 否 |
| TD-02 | 批准所有 `supersedes_*` 指向不可变版本 ID | 第四章 4.4；第三章 3.14；第十三章 | 原则已提出，字段命名待统一 | 已批准；`supersedes_fact_version_id` 指向 `fact_version_id` | 只统一引用精度，不改变 TR-01 事实身份原则 | 否；若改动 TR-01 原文另走变更 |
| TD-03 | 批准所有不可变记录统一使用 `record_created_at` | 第四章 4.1；第五章 5.6～5.7；第三章 3.7、3.22 | 有统一建议，但对象字段存在遗漏/旧别名 | 已批准；旧名仅迁移读取别名 | 不改变 TR-01 既有时间含义，按映射迁移 | 否；不追溯改写历史记录 |
| TD-04 | 批准公共时间统一 UTC，并保留源时间与精度 | 第五章及附录时间线 | 已提出，待确认 | 已批准并作为公共时间合同 | 不改变 TR-01 时间因果 | 否 |
| TD-05 | 批准算法输出绑定 Run、AlgorithmVersion、ParameterSetVersion、InputSnapshot | 第十章；第十二章五模块合同；第十三章公共元数据 | 已提出，待确认输出级完整性 | 已批准；每个输出版本独立追溯 | 继承并落实 TR-01 的运行/输入追溯，不改变算法规则 | 否 |
| TD-06 | 批准原始行情不可覆盖，修订另存 | 第九章；第十一章；DataRevision 对象 | 已提出，待确认 | 已批准为数据保全规则 | 不改变 TR-01，强化其输入历史可追溯 | 否 |
| TD-07 | 批准 MarketRegime 与 MarketStructure 独立建模 | 第二章；第三章 3.16～3.18；第七章 | 已提出，待确认 | 已批准为强制概念边界 | 与 TR-01 三层事件/结构解释原则兼容 | 否 |
| TD-08 | 批准关系记录具有自身 ID、版本和有效时间 | 第四章；第六章；第七章 7.3～7.4 | 已提出，待确认 | 已批准为关系公共合同 | 继承 TR-01 Primary Parent 关系完整性，不改变其规则 | 否 |
| TD-09 | 批准关系型元数据 + 不可变行情文件层作为优先评估方向 | 第十一章 | 方向建议，未确定产品 | 方向性批准；不构成数据库产品/物理设计选型 | 不影响 TR-01 | 否；后续产品选型另审 |
| TD-10 | 批准跨 Run 默认隔离输出身份 | 第四章；第十章；第七章 RUN_PRODUCES_OBJECT | 已提出，待确认 | 已批准；跨 Run 比较通过显式关联，不合并身份 | 与 TR-01 六组 ATR 独立运行原则一致 | 否 |
| TD-11 | 批准 Pivot、Swing、TradingRange、RangeBoundary 全部采用三层身份 | 第三章 3.10～3.13；第四章；第十三章 | 对 Swing 已建议，其余对象存在待决歧义 | 已批准；四类对象均有稳定 ID、版本 ID、版本序号 | Swing 版本 ID 属跨模块接口增补，不改变 TR-01 算法/原文规则 | 不需修改 TR-01；如需改动其原文另走变更 |
| TD-12 | 批准旧时间字段按映射表迁移，不机械改变语义 | 第五章 5.6～5.7；第十四章 14.2 | 已提出迁移方案，待确认 | 已批准；逐字段按真实语义映射 | 保留 TR-01 既有 recognition/candidate/confirmation 时间语义 | 否；历史记录不追溯改写 |

## 15.3 仍需后续实证/工程验证的事项

- 时间戳精度和时钟同步误差；
- 实际行情数据源延迟和修订行为；
- 数据量增长、查询延迟和归档成本；
- 关系约束在目标数据库中的可实现性；
- 历史回放重现性与浮点容差；
- 各模块数据合同在真实样本上的完整性。

---

# 第十六章 V0.1 完整性检查与验收映射（D14）

## 16.1 任务书交付物映射

| 交付编号 | 任务书要求 | 本稿位置 | 完成状态 |
|---|---|---|---|
| D01 | 核心对象字典 | 第二、三章 | 已形成送审定义 |
| D02 | 身份与版本规范 | 第四章 | 已形成送审规则 |
| D03 | 统一时间规范 | 第五章 | 已形成送审规则 |
| D04 | 时间区间规范 | 第六章 | 已形成送审规则 |
| D05 | 对象关系图/关系约束 | 第七章、附录 A | 已形成送审图表 |
| D06 | 生命周期规范 | 第八章 | 已形成送审规则 |
| D07 | 数据质量规范 | 第九章 | 已形成送审规则 |
| D08 | 算法运行规范 | 第十章 | 已形成送审规则 |
| D09 | 存储与查询建议 | 第十一章 | 已形成技术比较与推荐方向 |
| D10 | 模块数据合同 | 第十二章 | 已形成五模块合同 |
| D11 | 字段字典 | 第十三章 | 已形成公共字段字典及 JSON 示例 |
| D12 | 冲突与风险清单 | 第十四章 | 已形成风险与未决事项 |
| D13 | 技术决策落实表 | 第十五章 | TD-01～TD-12 已逐项落实，等待 A 对修订稿验收 |
| D14 | 完整研究规范 | 全文 | 已形成 V0.1.1.1 送审稿，含 R07～R09 图示、引用完整性及运行追溯修订 |

## 16.2 A 的验收标准逐项响应

| 验收标准 | B2 自评 | 说明 |
|---|---|---|
| 核心对象无明显遗漏/重复 | 基本满足，待 A 审核 | 18 类最低对象 + 5 个必要辅助对象；未扩展交易执行域 |
| 稳定身份与版本身份清楚 | 满足送审要求 | 统一三层身份概念，明确 按 A 已批准的 V0.1.1 跨模块合同增补执行 |
| 时间语义统一且无因果冲突 | 满足送审要求 | 区分事件、知识、决策、可用、截止、创建和有效时间 |
| 时间区间切换明确 | 满足送审要求 | 左闭右开建议，父级切换原子化 |
| 跨模块关系可追溯 | 满足送审要求 | 关系总表、通用关系合同及专用约束 |
| 生命周期清楚 | 满足送审要求 | 区分事实、算法、解释、结构、质量、人工和运行状态 |
| 原始与派生数据隔离 | 满足送审要求 | Raw/Canonical/Derived/Interpreted/Annotated 分层 |
| 算法运行可追溯 | 满足送审要求 | Run、算法、参数、输入快照、Fingerprint 和输出关联 |
| 模块合同可指导后续开发 | 基本满足，待 A 审核 | 定义输入、输出、字段、质量、版本、时间、错误处理 |
| A 第一轮 R01～R06 修订落实 | 本稿逐项落实，待 A 第二轮验收 | 创建时间、对象版本 ID、行情版本来源引用、Venue 归属、Run/输出时间粒度、TD 决策表 |
| 未擅改 TR-01 | 满足 | 按 A 已批准的 V0.1.1 跨模块接口增补执行，不改变 TR-01 原有算法和研究规则 |
| 未解决问题明确记录 | 满足 | 第十四、十五章列出风险、已批准决策落实情况和待实证事项 |

## 16.3 尚未满足“正式进入工程阶段”的条件

本稿仍为送审稿。以下事项必须完成后才可转为正式数据合同：

1. A 对核心对象字典、身份版本、时间、区间、关系和模块合同完成审核；
2. A 对 V0.1.1.1 最终修订及 TD-01～TD-12 落实情况完成第二轮审核；
3. B2 根据审核意见提交修订版并完成最终技术确认；
4. A 正式批准 V0.1 生效；
5. A 另行向 B 下达工程搭建/开发任务书。

---

# 附录 A：跨模块对象关系图

```mermaid
erDiagram
    MARKET ||--o{ INSTRUMENT : has
    INSTRUMENT ||--o{ MARKET_DATA : has
    DATA_SOURCE ||--o{ MARKET_DATA : provides
    MARKET_DATA ||--o{ DATA_QUALITY : checked_by
    MARKET_DATA ||--o{ DATA_REVISION : revised_by
    MARKET_DATA }o--o{ PIVOT : supports
    MARKET_DATA }o--o{ SWING : supports
    PIVOT }o--o{ SWING : anchors
    SWING }o--o| SWING : primary_parent_of
    SWING }o--o{ TRADING_RANGE : associated_with
    TRADING_RANGE ||--o{ RANGE_BOUNDARY : has
    TRADING_RANGE }o--o{ WYCKOFF_EVENT_FACT : contextualizes
    WYCKOFF_EVENT_FACT }o--o{ EVENT_INTERPRETATION : interpreted_as
    MARKET_STRUCTURE ||--o{ STRUCTURE_INTERPRETATION : has
    STRUCTURE_INTERPRETATION }o--o{ EVENT_INTERPRETATION : references
    MARKET_STRUCTURE }o--o{ TRADING_RANGE : contains
    MARKET_STRUCTURE }o--o{ SWING : references
    MARKET_REGIME }o--o{ MARKET_STRUCTURE : optionally_related
    ALGORITHM_RUN }o--o{ MARKET_DATA : consumes
    ALGORITHM_RUN ||--o{ SWING : produces
    ALGORITHM_RUN ||--o{ TRADING_RANGE : produces
    ANNOTATION }o--|| SWING : annotates
    VALIDATION_RECORD }o--o{ ALGORITHM_RUN : validates
```

**Venue 归属图注（R07 + V0.1.1.2 语义澄清）：** 本图不绘制独立的 `VENUE—INSTRUMENT` 关系线。Venue 归属的唯一权威字段是稳定身份 `Instrument.venue_id`；`InstrumentVersion.venue_id` 若保留，仅为所属 Instrument 权威归属的不可变只读版本快照，二者必须一致，不构成第二个归属来源。新增 InstrumentVersion 不得改变既有 `instrument_id` 的 Venue 归属；不同 Venue 的同一交易标的必须使用不同 `instrument_id`。MarketDataVersion 通过 `instrument_version_id` 精确引用 InstrumentVersion，其 `venue_id` 必须同时匹配 InstrumentVersion 快照和所属 Instrument 的权威 `venue_id`。不得另建可独立编辑的第二套 Instrument—Venue 归属关系。

说明：该图展示主要逻辑关系，不表示所有关系必须直接存储在一张物理关系表中。图中的基数在特定运行、版本、有效时间范围内解释；例如一个 Swing 在同一有效时点最多一个 Primary Parent，但可以有多个 Candidate Parent。

# 附录 B：关键身份关系示例

## B.1 Event Fact 修订

```text
event_fact_id = EF-001（稳定）
  fact_version_id = EFV-001, fact_version = 1
  fact_version_id = EFV-002, fact_version = 2
      supersedes_fact_version_id = EFV-001
```

事实身份稳定；版本 ID 唯一；序号只用于排序。EFV-001 不删除。

## B.2 Event Interpretation 更新

```text
EI-001: SPRING_CANDIDATE, interpretation_version=1
EI-002: TEST_OF_SPRING, interpretation_version=2
  supersedes_interpretation_id = EI-001
```

两条解释是两个不可变记录；可以有独立谱系 ID。解释变化不修改 Event Fact。

## B.3 Structure 与 Structure Interpretation

```text
structure_id = S-001（持续稳定）
  structure_interpretation_id = SI-001, version=1, ACCUMULATION_CANDIDATE
  structure_interpretation_id = SI-002, version=2, REACCUMULATION_CANDIDATE
      supersedes_structure_interpretation_id = SI-001
```

结构解释改变不自动创建新 `structure_id`。真实拆分/合并按 TR-01 条件创建新结构身份并保留来源关系。

# 附录 C：时间线与历史回放示例

## C.1 一条数据的到达和决策

| 时间 | 发生事项 | 时间字段 |
|---|---|---|
| 10:00:00.000 | 市场 bar 结束/事件发生区间终点 | `event_time` / bar close |
| 10:00:02.100 | 数据到达接入层 | `ingested_at` |
| 10:00:02.120 | 数据规范化后可供算法读取 | `data_available_time` |
| 10:00:02.130 | 系统获得足够数据形成候选事实 | `knowledge_time` |
| 10:00:02.150 | 算法完成候选/确认判断 | `decision_time` |
| 10:00:02.180 | 结果写入持久化记录 | `record_created_at` |

此例中，不能把 10:00:00 的市场时间写成系统确认时间，也不能把 10:00:02.180 的持久化时间当成决策时间。

## C.2 历史修订后如何回放

```text
原始来源版本 M1 到达（10:00:02）
       |
       v
Run R1 在 10:00:03 使用 M1 作出判断 D1
       |
       v
来源在次日通知修订，产生 M2（Knowledge Time = 次日）
       |
       +--> D1/R1 保留：表示当时系统基于 M1 所作的判断
       |
       +--> 新建 DataRevision，记录 M1 -> M2
       |
       +--> 如需重算，新建 Run R2 使用 M2
       |
       +--> R2 输出与 R1 输出通过比较关系关联，不覆盖 R1
```

## C.3 双时间查询语义

查询“市场时间 T 时实际有效的结构”使用 valid/event time；查询“系统在知识时间 K 当时认为的结构”还必须限制 knowledge_time/decision_time 不晚于 K。若只按市场时间查询，可能看到后来才发现或确认的信息，造成回测前视偏差。

# 附录 D：外部参考资料及核验状态

本节只记录支持数据架构设计的公开技术资料，不将技术文档误作交易理论证据。资料的存在不代表本项目已经完成工程验证。

| 编号 | 资料 | 支持论点 | 核验状态 | 备注 |
|---|---|---|---|---|
| R1 | PostgreSQL 官方文档：Range Types（第 8.17 节）与 Exclusion Constraints | 时间范围表达、边界包含/排除和防止区间重叠的候选实现 | VERIFIED（官方文档章节已核对） | 本规范只引用为实现候选，不锁定 PostgreSQL |
| R2 | Martin Fowler, “Bitemporal History” | Valid/actual time 与 record/transaction time 是两条不同时间轴 | VERIFIED（文章存在及核心概念已核对） | 概念参考，不替代数据库标准 |
| R3 | W3C, PROV-DM: The PROV Data Model, Recommendation, 2013 | Entity、Activity、Agent、派生与来源追溯 | VERIFIED（规范存在及核心模型已核对） | 作为 provenance 概念参考 |
| R4 | OpenTelemetry, Semantic Conventions for Events | Event Timestamp 与 ObservedTimestamp 应区分；事件属性应结构化 | PARTIALLY_VERIFIED | 资料当前标注 Development，非本项目规范 |
| R5 | Apache Iceberg Specification | Snapshot、schema evolution、time travel 与不可变数据集管理的参考 | VERIFIED（规范页面及核心能力已核对） | 仅作为数据湖候选技术参考 |
| R6 | Apache Parquet Documentation | 列式文件格式适合批量存储与分析 | VERIFIED（官方概述已核对） | 不代表已决定采用 Parquet |
| R7 | MLflow Tracking Documentation | Run、参数、代码版本、指标、artifact 和数据集追溯 | VERIFIED（官方文档及概念已核对） | 仅参考运行追踪概念，不要求采用 MLflow |
| R8 | JSON Schema Draft 2020-12 | JSON 数据结构描述与结构验证 | VERIFIED（官方规范页面已核对） | Schema 校验不能替代业务约束 |
| R9 | FIX/SBE 时间编码参考 | UTC 时间戳、时间单位与精度表达 | PARTIALLY_VERIFIED | 不同协议/交易场所时间语义需逐来源核验 |

### 参考资料链接

- R1: https://www.postgresql.org/docs/current/rangetypes.html
- R2: https://martinfowler.com/articles/bitemporal-history.html
- R3: https://www.w3.org/TR/prov-dm/
- R4: https://opentelemetry.io/docs/specs/semconv/general/events/
- R5: https://iceberg.apache.org/spec/
- R6: https://parquet.apache.org/docs/overview/
- R7: https://mlflow.org/docs/latest/ml/tracking/
- R8: https://json-schema.org/draft/2020-12/
- R9: https://github.com/FIXTradingCommunity/fix-simple-binary-encoding

注：R4、R9 的规范状态/适用范围需要在实施前再次确认。任何资料状态均不得因本规范提交而自动升级。

---

# B2 最终提交说明

## 一、本轮完成内容

B2 已按 AQL-DM-V0.1 任务书建立完整研究送审稿，并在 V0.1.1 基础上完成 R07～R09 最后定向修订，覆盖：

1. 核心对象字典及必要增补对象；
2. 稳定身份、不可变版本 ID、版本序号和替代关系；
3. Event Time、Knowledge Time、Decision Time、Data Available Time、Data Cutoff Time、Record Created Time、Valid From/To 等统一时间语义；
4. 左闭右开区间建议及 Primary Parent 原子切换规则；
5. 跨模块关系表、基数、有效期、版本和完整性约束；
6. 对象生命周期与状态域区分；
7. Raw、Canonical、Derived、Interpreted、Annotated 数据分层和异常处理；
8. AlgorithmRun、AlgorithmVersion、ParameterSet、Fingerprint 和重现等级；
9. 存储/查询方向比较与推荐；
10. TR-01、TR-02、TR-03A、TR-03B、TR-04 五个模块的数据合同；
11. 公共字段字典和 JSON 逻辑示例；
12. 风险、冲突、已批准决策落实情况和待实证事项。

### 本轮 R07～R09 补充修订落实

- R07：A 已审核通过；附录 A 独立 `VENUE—INSTRUMENT` 关系线已删除，本轮图注同步明确 `Instrument.venue_id` 是唯一权威归属字段，`InstrumentVersion.venue_id` 仅为只读快照。
- R08：MarketData 最低字段增加 `instrument_version_id`；关系表、7.2.1 完整性约束、五模块数据合同和 MarketDataVersion JSON 示例均已同步。每个 MarketDataVersion 精确引用一个 InstrumentVersion，且 `instrument_id` 必须匹配；Instrument 权威 Venue、InstrumentVersion 快照 Venue、MarketDataVersion Venue 三者必须一致，不一致进入 DataQuality 隔离。
- R09：A 已审核通过；Event Fact 最低字段、TR-03B 合同和 JSON 示例均已增加 `algorithm_run_id`、`algorithm_version_id`、`parameter_set_version_id`、`input_snapshot_id`；明确行情来源版本数组不能替代完整输入快照。Swing JSON 原有四项运行追溯字段已核对保留。

## 二、已经形成的技术建议

- 时间区间统一 `[valid_from, valid_to)`；
- `supersedes_fact_version_id` 指向 `fact_version_id`；
- `record_created_at` 作为公共标准创建时间；
- 所有公共时间采用 UTC 并保留来源精度；
- 算法输出必须绑定 Run、AlgorithmVersion、ParameterSetVersion 和 InputSnapshot；
- 原始行情不可覆盖，历史修订另存；
- MarketRegime 与 MarketStructure 独立；
- 关系型元数据 + 不可变行情文件层作为首选评估方向；
- 跨 Run 默认隔离输出身份空间；
- 为 Swing 增补独立 `swing_version_id`，以便跨模块精确引用。

## 三、仍存在争议或需 A 决策的事项

TD-01～TD-12 已由 A 批准并在第十五章逐项落实。当前仍需后续实证/工程验证的事项仅限于数据源延迟、时钟精度、存储性能、跨 Run 对象匹配策略等，不构成 V0.1.1.1 公共合同待决事项。

## 四、需要后续实证或工程验证的事项

数据源延迟、时钟精度、实际数据量、存储性能、跨 Run 对象匹配、质量阈值、结构拆分/合并一致性等需要真实数据和工程试验，不能由本研究稿宣称已经验证。

## 五、与 TR-01 的冲突检查

未发现需要推翻 TR-01 的原则性冲突。发现的字段映射和版本 ID 补充均已列入第十四、十五章，未经 A 批准不改变 TR-01 已生效文本。TR-01 的波段识别规则、CEXG-1、ATR 六组实验、A2 时间因果和三层事件对象原则均保留。

## 六、是否满足进入下一阶段条件

**B2 判断：满足提交 A 审核的条件；不满足直接进入 B 正式开发的条件。**

本稿是一份完整的 V0.1 研究送审稿，不是已批准的数据合同。必须由 A 完成逐项审核和技术决策，再由 B2 根据意见修订并完成最终技术确认，最后由 A 正式批准生效。A 未批准前，B 窗口继续冻结正式开发。

---

**提交方：B2（项目最高技术负责人）**  
**提交日期：2026-11-29**  
**文档状态：V0.1.1.1 研究规范送审稿，待 A 最终验收**
