# AI Quant Research Lab

# V0.1.1 → V0.1.1.1 修订差异报告

| 项目 | 内容 |
|---|---|
| 文档编号 | AQL-DM-V0.1.1-DIFF-02 |
| 基线版本 | V0.1.1 定向修订送审稿 |
| 修订版本 | V0.1.1.1 最终修订送审稿 |
| 修订依据 | A 对 V0.1.1 的第二轮正式审核报告及 R07～R09 补充修订通知 |
| 修订执行方 | B2（项目最高技术负责人） |
| 修订范围 | 仅限 R07～R09 及必要的全文一致性同步 |
| 生效状态 | 尚未批准生效，等待 A 最终验收及后续 B2 技术确认 |

## 一、修订总览

本轮不推翻 V0.1.1 架构，不重新打开 R01～R06，不改变 TD-01～TD-12 的 A 决策，不修改 TR-01 V1.2.1.1 已生效研究规则。仅完成 A 指定的三项补充修订，并同步对象字典、关系表、完整性约束、五模块数据合同、字段字典、JSON 示例、附录关系图及文档状态。

## 二、R07～R09 逐项修订记录

### R07：修正 Instrument—Venue 关系图

**修订前问题：** 正文及第七章已规定 Venue 归属通过 `Instrument.venue_id` / InstrumentVersion 的归属字段表达，不建立第二套可独立编辑的 Instrument—Venue 关系；但附录 A Mermaid 图仍保留 `VENUE ||--o{ INSTRUMENT : lists_or_trades`，与正文冲突。

**修订内容：**
- 删除附录 A 中 `VENUE ||--o{ INSTRUMENT : lists_or_trades` 独立关系线。
- 在关系图后增加明确图注：Venue 归属通过每个 `InstrumentVersion.venue_id` 字段表达。
- 明确不同 Venue 的同一交易标的使用不同 `instrument_id`。
- 图注同时说明 MarketDataVersion 通过 `instrument_version_id` 精确引用 InstrumentVersion，并校验 `venue_id` 一致。

**修订位置：** 附录 A Mermaid 关系图及图后说明。

**修订后状态：** 图示与 R04 正文规则一致；不存在独立、可单独编辑的 Instrument—Venue 第二套归属关系。

### R08：MarketData 精确引用 InstrumentVersion

**修订前问题：** MarketData 最低字段只有 `instrument_id` 和 `venue_id`，但正文要求校验被引用 InstrumentVersion 的 Venue，缺少精确版本引用字段，无法仅凭数据合同还原行情当时适用的 Instrument 元数据版本。

**修订内容：**
- MarketData/MarketDataVersion 最低字段正式增加 `instrument_version_id`。
- 规定每个 MarketDataVersion 必须且只能引用一个不可变 InstrumentVersion。
- 规定 `instrument_id` 必须与该 InstrumentVersion 所属稳定身份一致。
- 规定 `venue_id` 必须与该 InstrumentVersion 的 `venue_id` 完全一致。
- 历史 InstrumentVersion 不得因新版本出现而覆盖，MarketDataVersion 不得仅依赖稳定 `instrument_id` 推断历史规格、精度或交易状态。
- 引用不存在、身份不匹配或 Venue 不一致时，必须进入 DataQuality 异常/隔离流程，不得静默接受或进入正常算法输入。
- 在第七章关系表增加 `MARKET_DATA_VERSION_USES_INSTRUMENT_VERSION（由字段表达）`，明确该精确引用由 MarketDataVersion 字段承载，不另建可独立编辑关系对象。
- 在 7.2.1 增加六项可检查的完整性约束。
- 在五个模块合同中同步明确，凡消费 MarketDataVersion，必须保留并校验 `market_data_version_id`、`instrument_id`、`instrument_version_id`、`venue_id`。
- 增加 MarketDataVersion 逻辑 JSON 示例。
- 在统一字段字典增加 `instrument_version_id` 的字段定义。

**修订位置：** 第三章 3.7、第七章关系总表及 7.2.1、第十二章 12.1～12.6 五模块合同、第十三章字段字典及 MarketDataVersion JSON 示例。

**修订后状态：** MarketDataVersion 到 InstrumentVersion 的引用、身份匹配、Venue 一致性和异常隔离形成闭环。

### R09：Event Fact 算法运行追溯

**修订前问题：** 公共合同要求所有算法输出关联 Run、算法版本、参数版本和输入快照，但 Event Fact JSON 示例未完整体现四项字段，造成示例与公共合同不一致。

**修订内容：**
- Event Fact 最低字段增加 `algorithm_run_id`。
- 增加 `algorithm_version_id`。
- 增加 `parameter_set_version_id`。
- 增加 `input_snapshot_id`。
- 明确四项字段属于产生该 `fact_version_id` 的实际运行追溯信息。
- 明确 `source_market_data_version_ids` 只表达直接支持事实的精确行情版本集合，不能替代完整 `input_snapshot_id`。
- 明确事实版本因纠错或重新抽取产生新版本时，必须记录新版本自己的生成 Run 和输入快照，不得沿用旧版本追溯字段。
- 对人工直接创建而非算法产生的事实，要求使用明确的人工来源/Annotation 追溯合同，不得伪造 AlgorithmRun ID。
- 同步更新 TR-03B 的必需字段合同。
- 更新 Event Fact JSON 示例；同时核对 Swing JSON 示例，确认其已包含四项运行追溯字段。

**修订位置：** 第三章 3.14、第十二章 12.1 与 12.5、第十三章 Event Fact JSON 示例及 B2 最终提交说明。

**修订后状态：** Event Fact 的直接行情来源与完整运行输入快照各自表达不同语义，且每个不可变事实版本均可追溯到实际生成运行。

## 三、全文一致性检查

本轮同步核对并处理：

- 附录 A 图示与 Instrument/Venue 正文规则；
- MarketData 最低字段清单与 R08 精确引用约束；
- 第七章关系表与关系完整性规则；
- 五个模块对 MarketDataVersion 的输入合同；
- Event Fact 最低字段、TR-03B 合同、公共字段字典与 JSON 示例；
- `source_market_data_version_ids` 与 `input_snapshot_id` 的不同语义；
- Swing JSON 示例已有的四项运行追溯字段；
- 文档版本、修订记录、JSON `schema_version` 和最终状态声明。

JSON 代码块共 4 个，已逐一解析验证，语法有效。附录 A 中原冲突关系线检索结果为 0。

## 四、对既有审核结论的处理

- R01～R06：保持 A 第二轮审核结论，不重新打开、不改变定义。
- TD-01～TD-12：保持 A 已批准状态，不改写决策。
- TR-01 V1.2.1.1：不修改其已生效研究规则、CEXG-1、六组 ATR 实验独立运行原则、A2 时间因果或三层事件对象身份规则。
- R07～R09：本轮完成定向修订，等待 A 最终验收。

## 五、尚未解决事项

本轮不新增待 A 决策事项。以下事项仍属于后续实证或工程阶段验证：

- InstrumentVersion 主数据的真实来源、版本切换及数据供应商映射；
- MarketData 引用异常的隔离恢复流程在实际数据管道中的性能；
- InputSnapshot 清单的存储、校验和大规模回放性能；
- Event Fact 事实抽取算法在真实样本中的准确性与稳定性。

这些事项不构成对本轮逻辑合同修订的阻断性声明，也不得被描述为已经实证验证。

## 六、状态声明

- V0.1.1：已完成 R01～R06 定向修订，A 第二轮审核认为主要内容通过。
- V0.1.1.1：已完成 R07～R09 补充修订，提交 A 最终验收。
- B2 最终技术确认：待 A 最终验收后进行。
- V0.1 公共数据合同正式生效：尚未批准。
- B 窗口正式开发：继续冻结。

## 七、文件完整性

- 基线文件：`AI_Quant_Research_Lab_跨模块基础数据模型_V0.1.1_定向修订送审稿.md`
- 最终修订文件：`AI_Quant_Research_Lab_跨模块基础数据模型_V0.1.1.1_最终修订送审稿.md`
- 最终修订文件 SHA-256：`56081aed12c56180229c5081a4c05d810489487f24ded701460114aa62a7856f`

本报告仅记录 V0.1.1 → V0.1.1.1 的增量修订，不替代完整研究规范。

---

**提交方：B2（项目最高技术负责人）**  
**提交日期：2026-11-29**  
**文档状态：V0.1.1.1 修订差异报告，供 A 最终验收**
