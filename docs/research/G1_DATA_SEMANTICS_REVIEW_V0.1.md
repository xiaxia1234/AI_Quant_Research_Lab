# G1 数据语义研究复核 V0.1

日期：2026-11-30；角色：B2 / CRO；状态：基础增量有条件接受，供 A 验收、B 技术复核。只读审查当时的 src/aql/contracts.py、data.py、platform.py 和 tests/g1/test_foundation.py；本文未运行测试，测试执行证据由 B/A 提供。后续代码修改需要重新核对相关结论。

## 1. 接受结论

当前可接受为离线 closed Bar/CSV 质量初筛/单版本非覆盖 SQLite 查询的 G1 基础增量。不能称完整历史 DM 实现，也不能声称已完全证明真实系统历史知情状态或解决全部未来数据泄漏。当前没有识别算法/策略，不评价理论准确率或统计优势。

已由代码表达的防线：UTC aware 时间；闭合bar强制；available_at不早于event_time+timeframe；有限Decimal及OHLC边界；CSV重复/乱序拒绝、缺口报告而不填造；SQLite逻辑键冲突拒绝；as_of同时检查available_at、bar close/cutoff以及已知ingested_at；配置只允许paper。上述是静态代码证据，不能代替测试结果。

## 2. 关键语义限制与反例

| 事项 | 代码现状/反例 | 影响与接受边界 |
|---|---|---|
| 可用时间来源 | CSV直接提供available_at；没有来源证明或推导政策字段 | 研究回放依赖输入声称的availability，不能验证该时间真实有效 |
| ingestion未知 | ingested_at=None时as_of放行。今天首次导入昨天10:00的一分钟bar，CSV写available=昨天10:01，ingested为空，则as_of昨天10:05返回该bar | 可用于明确假设的来源时间回放；不能当作本系统昨天已拥有数据的证据。实际系统回放应拒绝/隔离未知ingestion或采用单独明确模式，保留availability_basis/source-assumption |
| ingestion与available关系 | 两时间都为UTC即接受，不验证管道语义；若ingested晚于available，as_of会等到ingested才返回 | 当前查询有部分保守保护，但与DM“规范化后实际可读时间”的available定义未完全对齐。需区分源发布时间、源可见时间、接收时间、本系统可读时间，不把其中一项自动当另一项 |
| 修订 | 同键不同payload拒绝；没有DataRevision、不可变market_data_version_id或版本选择 | 这是冲突保护，不是修订回放。例如12点发布对10点bar的纠错无法作为新版本入库；不支持as_of11点旧值、13点新值。revision能力完成前，研究数据集必须固定并披露快照与修订范围 |
| 缺口上下文 | read_csv报告gap但仍返回其后有效bar，Bar/as_of结果不携带连续性证明 | 查询结果可能被后续算法当作连续序列。窗口pivot/ATR/聚合必须重新验证时间栅格/日历，不可把缺失bar压缩后继续计窗口 |
| 来源身份 | Bar.key只含venue/symbol/timeframe/event，不含source或source policy | 多源同bar会互相冲突，当前安全拒绝；无法并存多源证据。当前应限定一个来源政策/数据集，不能称多源优先级或切换已实现 |
| 时间边界 | event_time实际定义为区间起点，close通过固定秒数推导 | 适合明确的固定周期。不能直接代表交易日历日/周/月、DST/股票session；未来calendar-aware adapter另建合同 |
| 量单位 | 明确支持base/quote/contracts/trade_count，但只有一个volume字段 | 避免无单位相加；不能声称同时保存base与quote量。trade_count按语义应非负整数；contracts精度应遵守产品规格，后续补充元数据约束 |
| 只读历史持久性 | record_created_at可为空且as_of不使用它筛选 | 不能证明数据当时已持久化/运行可读。该字段是否进入系统历史回放政策需单独规定；不能简单统一所有时间 |

cutoff允许晚于instant本身不造成当前closed-bar泄漏，因为Bar已强制available_at>=close，且查询available_at<=instant。但为减少调用歧义，建议记录两个边界的独立语义和策略，不据此声称实时运行已验证。

## 3. 下一批应提供的确定性证据

1. unknown ingestion与已知晚到分别测试；证明研究来源时间回放与系统知情回放区别，输出模式与假设标签。
2. 原始数据和后期修订的独立版本：修订前as_of旧值、修订后新值，保留原版和影响范围；实现前明确拒绝并记录为未支持。
3. as_of边界前/等于/后、bar close与cutoff边界、UTC+非UTC/naive拒绝、未闭合拒绝。
4. 同CSV缺口/跨批次缺口、多源冲突、不同周期、记录乱序/延迟的可预期结果；CSV缺口报告不能代替下游连续性验证。
5. 一次历史快照固定后逐条回放与批量输入的as_of结果等价；追加可用时刻晚于决策点的新数据不改变旧as_of结果。该性质以时间元数据可信和修订政策明确为前提。
6. 数据集文件哈希、来源政策、导入记录、版本、未知时间/单位/质量报告随运行证据保存，合成数据不能证明真实市场时间戳准确。

## 4. 进入 G2 的研究门槛

先固定闭合区间和availability语义，解决或显式隔离unknown ingestion与修订数据，定义连续性/日历政策，再使用G2因果pivot/多周期聚合合同。每个输出保留输入快照、必要输入最大可用时刻、自己的knowledge/decision/available时间，候选发生时刻不得作为右窗口确认时刻。G1基础增量通过不自动证明G2输入在所有市场场景完整可用。

本文不要求本轮实现完整DM或所有产品市场，不冻结算法/交易阈值。建议A以本轮真实范围验收基础增量，将上述事项登记为后续数据合同任务及相关使用场景前置条件。

## 5. CLI observed/source 增补复核（2026-11-30）

增补依据：只读 src/aql/__main__.py、contracts.py、data.py、tests/g1/test_cli.py。CLI实际入口为__main__.py，未见cli.py。本增补未执行测试；B所述17项通过需由A核对独立执行证据。

已解决的重要边界：CLI默认knowledge=observed，validate/import发现ingested_at缺失会明确拒绝；source需要用户显式选择并输出source_replay_assumption=true；query用SQLite mode=ro，不创建缺失数据库。这些改进可以作为基础增量的验收证据，但仍不能证明CSV中历史时间本身真实。

### 5.1 source 模式与已知 ingestion 的混合语义

当前source模式只豁免缺失ingestion，并仍过滤已知ingested_at晚于as_of的bar；CLI导入和BarStore查询行为一致。例如source available=10:01、ingested=12:00，source as_of=10:05返回空；删去ingested时间，显式source模式反而返回该bar。

这属于保守过滤，并非未来数据泄漏，但与帮助文字“source assumes published availability”所暗示的纯来源时间回放不同。必须选定并记录政策：若保留当前行为，则命名/文档明确“未知ingestion采用来源时间假设，已知ingestion仍限制本系统到达”；若需要纯来源研究回放，则独立定义只受来源可用时间约束的模式，不能悄然改现有结果。以两条仅ingestion不同的输入建立确定性回归。

### 5.2 record_created_at 晚于 as_of 不自动等于泄漏

反例：close=10:01，available=10:01:02，ingested=10:01:01，record_created=12:00，observed as_of=10:05。目前会返回该bar。若系统10:01已可在内存读取、12:00才审计落盘，这是合法的观测回放；若该SQLite记录直到12:00才成为研究系统可读的首份数据，则10:05返回不符合存储知情回放。

历史DM明确record_created_at是首次持久化时间，不等于knowledge_time，因此不建议不分用途地强制所有查询加record_created_at<=as_of。应先明确模式对应的可读边界与管道：来源发布时间、接入时间、规范化后可读时间、持久化时间、研究判断时间分开。需要真实存储历史回放时单独要求可信持久化/版本证据；需要观测回放时保留可用时间和接入日志。CSV自报字段不能证明真实管道历史。

### 5.3 时间不一致与 API 默认

- ingested晚于available被两个过滤条件保守限制为不早于较晚者，但说明available不一定符合DM“本系统规范化后可读”的原义；当前fixture即available比ingested早一秒。应在V2合同明确available是来源可见假设还是系统可读，不机械宣称与DM完全同名同义。
- 时间字段互相早晚关系不能仅因UTC合法就认定语义有效。例如record_created明显早于声称接入本系统时间，需要来源/迁移记录解释，而不是自动当作已验证数据。
- BarStore.as_of默认require_ingested=False；绕过CLI的未来G2调用仍可能放行未知ingestion。G2必须显式选择回放政策，不能依赖CLI默认安全规则自动覆盖所有调用。
- observed query会静默过滤未知ingestion，而observed validate/import明确报unknown_ingestion。可接受查询过滤设计，但应报告模式、未知/时间过滤数量与原因，避免空结果被误读为该时刻市场没有bar。

研究验收建议：接受当前CLI作为安全性有所改进的离线基础增量；继续保留来源时间假设、未知/自报时间、修订未实现、连续性/日历未实现等限制。进入以历史真实性为依据的算法评价前，应先选定并测试上述语义，不能把“字段过滤正确”升级为“历史时间已证实可信”。
