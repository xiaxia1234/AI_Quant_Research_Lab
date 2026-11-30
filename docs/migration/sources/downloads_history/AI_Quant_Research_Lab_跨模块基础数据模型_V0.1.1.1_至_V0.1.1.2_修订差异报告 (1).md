# AI Quant Research Lab

# V0.1.1.1 → V0.1.1.2 修订差异报告

| 项目 | 内容 |
|---|---|
| 文档编号 | AQL-DM-V0.1.1.1-DIFF-03 |
| 基线版本 | V0.1.1.1 最终修订送审稿 |
| 修订版本 | V0.1.1.2 最终澄清送审稿 |
| 修订依据 | A 对 V0.1.1.1 的最终审核意见及 Venue 归属字段语义澄清通知 |
| 修订执行方 | B2（项目最高技术负责人） |
| 修订范围 | 仅处理 Venue 归属权威字段与版本快照语义的一致性澄清，并同步必要合同位置 |
| 生效状态 | 尚未批准生效，提交 A 最终验收 |

## 一、修订结论

本轮确认并统一以下技术语义：

1. `Instrument.venue_id` 是稳定 Instrument 身份唯一、权威的 Venue 归属字段，是所有归属判断的唯一主数据来源。
2. `InstrumentVersion.venue_id` 如保留，只能是所属 Instrument 权威 `venue_id` 在该不可变版本创建时的只读快照，用于历史核验；它不是第二个独立归属来源，不得被独立编辑。
3. 每条 `InstrumentVersion.venue_id` 必须与所属 `Instrument.venue_id` 一致。不一致属于主数据完整性错误，必须拒绝发布或进入 DataQuality 隔离，不得进入正常算法输入。
4. `MarketDataVersion.venue_id` 必须同时等于其精确引用的 `InstrumentVersion.venue_id` 快照和该版本所属 `Instrument.venue_id` 权威字段。
5. 新增 `InstrumentVersion` 只能记录同一稳定 Instrument 身份下的版本化属性变化，不得改变 Venue 归属。不同 Venue 的同一经济标的必须使用不同 `instrument_id`。

该处理保留 A 已批准的 R04 决策，不删除 R08 所需的 InstrumentVersion 精确引用，也不引入第二套 Instrument—Venue 关系对象。

## 二、逐项修订记录

### 1. 第三章 3.3 / 3.4：明确权威归属与快照边界

- 将 Instrument 的归属规则明确为：每个稳定 `instrument_id` 只能对应一个确定 `venue_id`，权威字段为 `Instrument.venue_id`。
- 明确 InstrumentVersion 的 Venue 字段如保留，只是创建时对所属 Instrument 权威归属的只读快照。
- 明确 InstrumentVersion 不得独立修改 Venue，也不得通过新增版本迁移既有 Instrument 身份。
- 保留不同 Venue 使用不同 `instrument_id` 的既有规则。

### 2. 第三章 3.7：补齐 R08 三层一致性

将 MarketDataVersion 的 Venue 校验由原先的两方匹配，明确为三层一致性：

- `Instrument.venue_id`：权威归属；
- 被引用 `InstrumentVersion.venue_id`：只读版本快照；
- `MarketDataVersion.venue_id`：行情版本记录的归属字段。

三者必须一致。引用不存在、稳定身份不匹配、Instrument 与 InstrumentVersion 快照不一致，或 MarketDataVersion Venue 不一致，均进入异常/隔离流程，不得作为正常算法输入。

### 3. 第七章 7.1 / 7.2 / 7.2.1：关系模型和完整性约束同步

- 关系总表将 `INSTRUMENT_VENUE_OWNERSHIP` 的基数明确为每个稳定 Instrument 身份对应一个 Venue。
- 关系有效性不再描述为“随 InstrumentVersion 生效”；Instrument 身份确定 Venue 后不得因版本变化迁移。
- 明确 InstrumentVersion 只保存 Venue 只读快照。
- 7.2.1 增加 InstrumentVersion 快照与所属 Instrument 权威字段的校验，并要求 MarketDataVersion 同时匹配两者。
- 任一层不一致时，相关主数据版本或行情版本必须隔离；不得静默改写历史版本。

### 4. 第十二章：五模块输入合同同步

凡消费 MarketDataVersion，均要求同时保留并校验 `market_data_version_id`、`instrument_id`、`instrument_version_id`、`venue_id`，并验证 Instrument 权威归属、InstrumentVersion 只读快照及 MarketDataVersion Venue 三者一致。TR-01、TR-02、TR-03A、TR-03B、TR-04 的合同表述已同步。

### 5. 第十三章与 JSON 示例

- 统一字段字典新增 `venue_id` 的权威字段/快照字段语义。
- `instrument_version_id` 字段规则补充三层 Venue 一致性校验。
- MarketDataVersion JSON 示例说明同步，明确样例中的 `venue_id` 必须同时匹配 InstrumentVersion 快照和所属 Instrument 权威字段。
- JSON 示例的 `schema_version` 同步更新为 `AQL-DM-0.1.1.2`。

### 6. 附录 A：关系图注同步

保留已删除的独立 `VENUE—INSTRUMENT` 关系线；图注明确 Venue 权威归属由 `Instrument.venue_id` 表达，`InstrumentVersion.venue_id` 仅为只读快照，且 MarketDataVersion 必须匹配两者。

## 三、修订边界与未变更事项

- 不重新打开 R01～R06；A 已有审核结论保持不变。
- 不改变 TD-01～TD-12 的 A 已批准决策。
- 不修改 TR-01 V1.2.1.1。
- 不推翻 V0.1.1.1 的对象模型、版本模型、关系模型或模块边界。
- 不启动数据库物理设计，不指定数据库产品或物理表结构。
- 不启动 B 的正式 Python 业务开发；B 继续冻结。

## 四、一致性检查

本轮完成以下静态检查：

- 全文检索确认不再存在“Venue 归属仅由 `InstrumentVersion.venue_id` 表达”的旧表述。
- 关系总表不再将 Venue 归属描述为随 InstrumentVersion 变化。
- 3.3、3.4、3.7、7.1、7.2、7.2.1、五模块合同、字段字典、MarketDataVersion JSON 示例及附录 A 图注均使用统一语义。
- JSON 代码块共 4 个，逐个执行解析，全部通过。
- 保留 R07 已删除的独立 `VENUE—INSTRUMENT` Mermaid 关系线，不重新引入第二套关系。

上述检查属于文档与逻辑合同一致性检查，不代表数据库实现或真实行情数据管道已完成实证验证。

## 五、项目状态

- TR-01 V1.2.1.1：正式生效，保持不变。
- R01～R06：保持 A 既有审核结论。
- R07：A 已审核通过，本轮仅同步其图注语义。
- R08：主体修订已通过；本轮补齐 Venue 字段语义，等待 A 最终验收。
- R09：A 已审核通过，本轮未改动。
- V0.1.1.2：提交 A 最终验收，尚未正式生效。
- B2 最终技术确认：等待 A 最终验收后进行。
- V0.1 公共数据合同正式生效：尚未批准。
- B 窗口正式开发：继续冻结。

## 六、文件完整性

- 基线文件：`AI_Quant_Research_Lab_跨模块基础数据模型_V0.1.1.1_最终修订送审稿.md`
- 修订文件：`AI_Quant_Research_Lab_跨模块基础数据模型_V0.1.1.2_最终澄清送审稿.md`
- 修订文件 SHA-256：86797801d8915cc394d993e73a5a5f6a61cfc8765e0ce0db95ec91c8a7ed0fae

本报告仅记录 V0.1.1.1 → V0.1.1.2 的增量修订，不替代完整研究规范。

---

**提交方：B2（项目最高技术负责人）**  
**提交日期：2026-11-29**  
**文档状态：V0.1.1.2 修订差异报告，供 A 最终验收**
