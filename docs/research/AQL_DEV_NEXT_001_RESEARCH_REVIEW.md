# AQL-DEV-NEXT-001 研究与模拟交易边界独立复核

日期：2026-11-30；B2 / CRO。状态：研究要求与P0验收反例；实施代码产出后另行独立复核。唯一写入本文件；未改代码、未连接账户或订单接口。

## 1. 证据范围与路线边界

本轮任务指派摘要明确研究范围为G0–G8、加密合约、双向固定杠杆、Paper-only与FuturesEngine；首次只读搜索时docs尚未找到完整AQL-DEV-NEXT-001/G0–G8路线正文，因此此处不冒称已逐条核验完整正式路线。A应将正式原文归档并指定路径后复核阶段名称、交付与授权，不据任务摘要补造。

研究必要依赖顺序：数据身份/时间/修订/质量 → 因果摆动和多周期 → 区间/事件/四结构假设 → 策略与独立风险 → 成本/合约记账回测 → 实时Paper与恢复 → 样本外/运行交付评价。具体映射G0–G8以正式路线为准。每阶段保留输入版本、运行与真实验证证据，不能把后续模块目录或接口名当功能已完成。

固定杠杆指研究/运行配置中的固定模型参数，不在本文决定杠杆数值，也不等于固定仓位或保证金风险恒定。双向能力至少要求分别支持做多和做空；同时持有多空腿的Hedge Mode、one-way净头寸及不同保证金模式须分别明确，不能从“可以做空”推导支持双腿持仓。Paper-only模块只能处理虚拟资金和模拟订单，禁止任何账户认证/订单/杠杆配置的真实端点。

## 2. P0：公共历史行情不能伪造当时可用时间

官方USDⓈ-M Kline文档列出开闭时间和行情数值；读取到的响应没有可用于证明每条历史版本最初发布时间的字段。该观测不能证明交易所从未提供其他渠道发布证据，但当前历史REST响应本身不足以证明历史知识状态。[官方市场数据API](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data)

规范要求：

1. source closeTime是来源时间边界，不能自动当作当年本系统可读时间。end-inclusive毫秒closeTime与本系统半开区间终点若相差1ms，单独保存原值并显式映射，不能把这1ms映射当真实数据发布延迟。
2. 本次HTTP接收/解析/持久化使用本次实际UTC时钟，分别记录ingested_at、normalized_available_at、record_created_at或明确已批准别名；不要将历史bar.close复制到ingested_at。请求开始时间不能当完整响应的接收时间。
3. 历史来源可用时间未知时保留unknown。为了研究回放，若以close+假设延迟构造source availability，应额外记录availability_basis、assumed_delay、assumption_version和source_replay_assumption；不得将假设字段命名/标记为observed/certified。
4. 若最小Bar合同必须有available_at，则公共下载保存的observed可用时间取当前实际规范化可读时间。历史source重放另建显式视图/策略；不能为兼容旧接口静默伪造早期available。
5. 保存请求参数、endpoint family、symbol/product、interval、start/end、每页响应hash、抓取/接收时刻、解析器/metadata版本、数据集hash及源时间精度。原始public载荷可归档，但不代表取得完整修订历史。
6. 未到闭合边界或无法确定closed的尾bar丢入partial/隔离报告，不作为闭合研究输入。分页重叠幂等、缺口/冲突/非法OHLC明确报告；不造连续K线。
7. 最新exchangeInfo不能伪装为某历史日期的产品规格。过滤器、上市/下市、合约规格与费用有as-of适用范围；缺历史版本时以假设披露，不宣称已消除幸存者偏差。

## 3. 公共数据验收反例

| 反例 | 必须得到的行为 |
|---|---|
| 今天下载一年前bar | observed as_of昨天不得可见；本次ingested/可读时刻不能等于历史收盘 |
| 历史source回放 | 只有显式选择假设模式才可按假设source时间使用，报告不称历史当时已收到 |
| 59.999秒close与下一分钟边界 | 保存原始毫秒时间并验证映射，不错分桶、不声称1ms必是发布延迟 |
| 请求开始在收盘前、响应在收盘后 | 使用响应接收/规范化完成时刻；不能用请求开始伪装早已可见 |
| 响应末bar尚未完成 | 标partial/排除；不以返回数组中存在即认定closed |
| 两分页重复同bar | 内容相同幂等；内容不同保留冲突/修订证据，不悄悄last-wins |
| 历史bar当前纠错值 | 不假装是当年初版；没有旧版本则记录修订历史缺失 |
| HTTP429/418/451/403/timeout/无效JSON | 记录错误和该页缺失，不输出成功数据集、不绕过限制或切账户 |
| 响应有现货/反向合约混入 | product/source policy不匹配即拒绝，不能按相同symbol字符串融合 |
| quote/base量字段颠倒或缺失 | 单位校验/明确缺失；不可按close*base凭空补quote当官方值 |

## 4. FuturesEngine 的研究合同

以下为项目建议与数学推导，非已实现交易所行为。引擎首个支持产品必须显式限定为线性quote-margined或反向coin-margined；未支持产品应拒绝。对线性产品，可用带符号数量q与合约乘数m建模gross P&L=q*m*(exit-entry)，保证金近似abs(q*m*entry)/L；反向合约须另建单位/倒数价格结算模型，不能套用线性公式。精确费用、维持保证金、强平/资金费率和模式语义以版本化规格与已批准模拟规则为准，不能把简化公式称Binance精确复刻。

官方数据接口分别提供fundingTime及关联markPrice；产品过滤器中的tickSize/stepSize不能由pricePrecision/quantityPrecision替代。[官方市场数据API](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data) 官方交易文档具有独立持仓模式与下单能力；这里只读其规则用于设计，不调用其TRADE接口。[官方交易API](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/trade)

需要分离：研究观察 → 策略意图 → 风险允许/拒绝与数量 → Paper执行 → Fill/手续费/资金费率/现金/保证金账本 → 统计。FuturesEngine不能给研究模块订单权限，不能让“信号分数高”绕过仓位/日亏/回撤/kill switch。所有模式在配置与运行组合根均拒绝live。

### 必须明确的会计和执行假设

- equity、wallet cash、realized/unrealized P&L、reserved/used/free margin分别定义，避免浮盈计入钱包或释放保证金当利润；余额各项可逐笔对账。
- 杠杆仅影响保证金和风险敞口关系，不把同名义数量的P&L直接再乘L；缺费率或资金费率数据不能默认为真实零成本。
- 买卖/开平/position_side分开，拒绝超量平仓悄悄反向；部分成交、拒单、撤单和重复事件幂等。
- 信号必须在自身knowledge时刻以后执行。仅OHLC时同bar入场、止损、止盈都触及存在顺序歧义，使用保守/上下界/更细数据的明确政策，不总选择盈利路径。
- mark/index/last和成交价用途分开；没有历史mark与维持保证金档位不宣称真实强平模型。资金费率按持仓跨结算时点和模型约定计算，不能每根bar无条件扣或未来费率提前作为信号。
- 固定杠杆、仓位/风险预算、slippage/fee/latency及资金费率政策均进入run fingerprint，修改产生新实验，不用封存集反复调参。

## 5. 合约模拟验收反例

| 用例 | 必须验证 |
|---|---|
| 同价格路径，等名义多空反向 | gross P&L方向相反，费用按各自真实成交不互相抹除 |
| 同数量，不同固定L | gross P&L不因L额外缩放，保证金与风险约束按模型变化 |
| 固定保证金，不同L | 若数量因此变化，报告明确是敞口变化；不误归因于信号优势 |
| 手续费大于价差利润 | 净收益允许为负，不漏扣开平手续费 |
| 持仓跨funding结算时点 | 正负费率/多空方向与结算规则一致，只记一次；缺数据标unknown |
| 同bar止盈止损都触发 | 报顺序不明并按预注册政策，不选择最优盈利路径 |
| 价格跳空穿越止损 | 不保证按止损报价完美成交，slippage/失败情形可回放 |
| 重复Fill/恢复重放 | 不重复记账、下模拟单或扣费；cash/equity/position可对账 |
| kill switch/风险拒绝 | 不生成新开仓成交；平仓/撤单按明示安全政策处理 |
| 请求live/account凭证/未知合约类型 | 明确拒绝；不触发真实网络下单能力 |

## 6. 研究验证和下一次代码复核

先核对确定性合同和会计正确性，再验证结构识别与交易优势；标注一致性不证明威科夫理论正确，盈利也不证明算法无泄漏。四结构仍应保留前序趋势和区间证据/反证、事件事实/解释/结构解释、未知状态；Spring/UTAD不得强制、AR语境区分、Elliott保持多计数辅助。

参数和样本门槛须在holdout解盲前预注册；记录全部实验及选取过程，时间/市场隔离并检查重叠标签泄漏、参数邻域与市场切片，报告净成本期望及不确定性、回撤、尾部、成交/容量与失效情形。本文不设置杠杆数值、交易阈值或盈利通过线。

待revision CLI、公共行情与工程核心产出后，B2逐项只读检查实际代码、fixtures及真实测试证据，首先阻断P0时间伪造，再复核revisions模式是否完整传递至CLI输出。当前没有对此轮未产出模块作通过声明。

## 7. 正式任务登记补核与修订CLI首次复核（2026-11-30）

A归档后已只读核对docs/governance/AQL-DEV-NEXT-001.md。该文件明确是实施登记，包含用户关键摘录和整理范围，不是原始签署全文；第1节“尚未找到正文”是首次检查状态，现以本节补核为准。

核实路线：G0工程；G1数据/修订API/离线管道；G2Wyckoff/Elliott/市场结构；G3双向策略；G4回测评估；G5风控；G6合约引擎；G7实时扫描；G8Paper与统计。普通方案/研究/实验预注册由团队自主选择推进；用户保留实盘、真实账户/资金/密钥、额外费用及重大方向授权，不需反复请示普通阈值实验。固定杠杆由用户配置且策略不得提高；允许不同品种独立配置。阶段排序不改变RiskGate必须先于任何Paper新增风险执行生效的依赖。

初个公共数据适配已由A限定USD-M线性合约；不推为COIN-M或通用P&L。未来合约元数据至少明确settlement asset、P&L currency、contract multiplier、linear/inverse和margin模式。Order/Position/Protection的生命周期须支持失败、部分成交、恢复与保护未确认；请求成功不等于成交/保护生效。加仓需新信号、原逻辑有效、预算与保证金、覆盖全部仓位的保护和重新RiskGate批准；这些属于后续实现验收，不算当前已有功能。

只读复核src/aql/pipeline.py、__main__.py、tests/g1/test_revision_cli.py：修订JSONL先全量解码预检，再打开目标写入；父链/同源版本冲突预检；无序输入可按revision排序为parent-first；未来版本明确保留，查询才作as-of选择。knowledge、as_of、cutoff均从CLI传给共享RevisionStore规则。history输出标记full_audit_not_asof，并对当时选择版标selected_as_of，不能被研究调用误当as-of行情视图。只读查询使用mode=ro。

当前研究判断：修订CLI时间模式传递和history/查询区别符合基础要求；接受为带已披露限制的离线管道增量。B2未运行本轮测试；实际通过由A/B执行记录证明。新增实现不认证输入时间和provenance，不解决原始历史修订缺失。

当前集成细节：__main__的--config帮助写TOML，但configuration.py实际加载严格JSON；CLI测试中live配置采用TOML只能证明拒绝坏格式，不能单独证明有效JSON配置成功或live策略拒绝分支。已向A报告，建议统一帮助/测试并在配置整合后重新核对。本项为工程一致性建议，不影响“无真实交易授权”的边界。

本次补核时尚未见公共行情代码产物；第2–3节P0时间反例仍待该worker交付后独立复核，不作预先通过声明。

## 8. 人工恢复后 P0 现存实现补核（2026-11-30）

用户人工继续、原Agent响应恢复后，B2通过原工具只读读取configuration.py、errors.py、pipeline.py、__main__.py；调用成功，未出现quota。本节不将恢复消息当作新增交易权限。

已确认修复：--config帮助已从TOML改为JSON，实际strict JSON格式一致，第7节记录的一致性问题解除。configuration支持文件大小上限、重复键拒绝、未知配置键拒绝、非字符串值拒绝、默认<文件<明确环境覆盖、paper-only最终验证；配置不触发账户接入。errors用固定类别/消息映射，CLI使用public_error和稳定detail_code，不回显原始路径、输入载荷或异常文本。

JSONL现严格要求Revision和嵌入Bar的字段集合精确等于声明合同字段；缺字段/多字段拒绝，未知元数据需显式null而不能默认补造；duplicate object key在嵌套层也通过object_pairs_hook拒绝。先完整解析与parent/conflict预检后再打开目标写入。来源和version来自输入而非猜测。保留future修订是审计存储行为，查询时才按每版与observed祖先visibility过滤；不能把stored_count当当时可用数量。

full history明确view=full_audit_not_asof，并给当时选中版selected_as_of。调用者必须用revision-query研究as-of行情；不能把revision-history所有版本直接供策略/标注以避免未来信息。future_count只是对输入版本自身时间条件计数，不包含全部祖先阻断/旧版被替代等不可见原因，因此它不等于stored_count-visible_count；研究报告如需缺失原因，应单独登记，不把此统计当完整可见性审计。

研究结论：当前配置、稳定错误和修订JSONL/CLI静态语义可有条件接受为P0离线基础；“60项/59子测通过”是A/B执行报告，B2未独立运行且需A保存原证据。真实历史可用/接入时间和provenance仍依赖数据来源声明，不因字段齐全变成认证证据。最后一次读取src时公共行情模块尚未出现，其真实received_at/available映射、USD-M量单位、尾bar/缺口与公共GET隔离仍待独立代码复核，不预先宣布P0整体通过。

## 9. 公共 USD-M 模块首次独立复核（2026-11-30）

已只读读取src/aql/public_data.py及tests/g1/test_public_data.py；本节未执行HTTP或测试。worker所述8项/9子测与真实3条GET由A归档原始响应、hash、请求与实际接收时刻后方可作为远程实证，不冒称B2独立执行。

正面代码证据：固定fapi/v1/klines HTTPS端点和GET，参数白名单，无API-Key/签名；重定向处理器拒绝跳转，响应状态/最终URL复核，一次请求无自动重试；响应大小/条数有限。数值以Decimal解析并验证OHLC，明确BINANCE_USDM/base量，只针对该产品范围；间隔/原始closeTime映射、重复/乱序/缺口拒绝，empty及未闭合排除有显式issues；raw payload/hash和download_observed_no_historical_publication_proof标签保留。实际抓取时received_at在响应完整读取之后取得，没有用历史close伪造ingested。

首次研究验收仍有两项重要待修复：

1. 跨收盘请求可能误认closed：若请求00:00:59.9在来源取到00:00–00:01未完成快照，网络到00:01:00.1才完整接收，现仅以received_at>=close判断，会把旧快照标closed。接收晚不证明该响应是在收盘后形成。建议记录实际request_started_at，最小保守政策要求目标close<=request_started_at（时钟假设及必要安全边界明确），跨界尾bar排除；或采用有证据的源finality字段/边界。新增“请求跨收盘而响应延迟”模拟反例，不能只测received还在bar内的普通尾bar。
2. parse在内存构造Bar时将record_created_at赋为received_at，尚未持久化却声称已创建持久记录。建议保持None，持久化审计另记真实创建时刻；不能为CSV roundtrip伪造。available_at=received_at若定义为原始响应观测时间，可作为明确V2最小语义，但不能同时称规范化完成/研究可读时间；需要真实normalized_available时应在解析完成后另测时钟并保留received。

补充范围限制：端点family与symbol字符串本身不应替代合约元数据认证；当前source/venue标签只表适配器预定产品，不证明所有输入品种都是已核验USD-M线性产品。未取exchangeInfo时应限制支持品种或明确产品假设；不得推广到inverse P&L。CSV序列化没有携带batch availability_basis，因此交付CSV必须同时保留manifest/来源与时间假设侧车，避免脱离batch后把download时间误读成历史publication证据。quote量与trade_count校验后仅raw保存，不能宣称在标准化Bar中已有双量字段。

结论：固定公共GET隔离、原始响应留存、historical availability不伪造和质量拒绝基础方向正确；closed跨界与持久化时间问题先修复后再认定本模块时间语义通过。尚不证明完整历史数据、修订历史、分页、长期稳定、真实成交或策略优势。上述已及时发给A，本轮B2不改代码。

## 10. 公共数据时间修复后最终 P0 研究意见（2026-11-30）

再次只读核对最新public_data.py与test_public_data.py。第9节两项时序发现保留作为历史记录，其修复当前状态以本节为准。

已确认：Bar.record_created_at保持None，内存解析不再伪造持久化时刻；实际fetch在发起HTTP之前取得request_started_at，在完整读取响应之后取得received_at；parse必需显式closed_before，拒绝closed_before>received以及已给request_started时closed_before>request_started或received<request_started。实际fetch用请求开始时刻作保守snapshot_cutoff，目标bar区间终点必须<=该cutoff才收录，因此第9节请求跨收盘、响应延迟的未完成尾bar已被排除。

批次新增snapshot_cutoff、request_started_at、closure_basis；实际请求标request_start_conservative_not_server_close_confirmation，纯解析外部cutoff标external_cutoff_assertion_unverified。两者不冒称交易所服务器闭合确认。代码的available_at/ingested_at仍为download observed时点，是本轮明确的V2最小观测语义，不当作真实历史publication或规范化完成审计时间。

新增测试代码已核对覆盖：59.9秒开始/60.1秒接收的跨界尾bar排除；接收早于开始拒绝；纯parse缺closed_before拒绝并保留未认证标签；record_created_at=None及CSV roundtrip。B2本次没有运行测试或真实HTTP；具体测试数量/通过和真实GET证据由A/B本轮执行记录核实。

最终研究判断：上述两个P0研究阻断已修复，接受当前公共适配为“固定无密钥GET、单批次、USD-M预定范围、下载观测时刻、保守请求开始闭合边界、原始响应hash保留”的有限工程增量。当前未发现仍需阻断该范围验收的代码时序缺陷。

保留限制不撤销：本机UTC钟和来源响应生成/缓存语义未得到服务器闭合证明，保守cutoff不是生产级finality保证；品种线性属性/历史exchangeInfo尚未认证，不能将端点标签推广为任意合约模型；无分页、完整历史覆盖或修订历史证明；标准化Bar仅base volume，quote量/trade count保存在raw，非全部合同字段；合成测试和单次GET不证明长期服务、策略效果或实盘可用。历史snapshot不能因本次下载生成回溯已观测时间。

A承诺交付raw+CSV+stdout侧车manifest，至少保留raw hash、请求、实际开始/接收、availability_basis、closure_basis、snapshot_cutoff、issues与CSV hash；归档前这仍是待核实交付项，不凭承诺写为已完成。该侧车必须与CSV一起引用，避免仅取CSV就丢失假设标签。后续独立复核原始响应与规范化值/时间及hash后，可补真实公共数据实证结论。

### 10.1 public-fetch CLI 桥只读补核

已读取最新__main__.py的public-fetch分支：先检查paper配置，再调用无密钥公共GET；输出CSV以lexists预检和open(x)排他创建防覆盖；stdout保存raw_sha256、CSV hash、received/request_started/snapshot_cutoff、availability_basis、closure_basis、issues及规范化bars。此范围的模式与时态标签传递符合前述要求。

CLI本身不保存raw_payload。A归档raw时须来自生成该stdout/CSV的同一个PublicBatch，与stdout.raw_sha256匹配；不得另发一次GET把不同快照raw当同一证据。可直接用一次fetch得到batch后保存raw/CSV/manifest。此为证据一致性要求，不把尚未实现的raw-output CLI参数算已有功能。

## 11. 真实公共数据闭环证据核验及 P0 研究验收（2026-11-30）

B2只读读取docs/evidence/dev-next-001中的原始响应、CSV、manifest、observations JSONL与real-pipeline-demo，并独立重算文件hash/比对归档数据。没有重新发HTTP、没有重跑产品CLI/测试；下述执行结果属于A归档的运行证据，不冒称B2独立执行。

raw SHA-256：5c2633e1af56673c54b0b4ed79c2c7aa7b388d8866dc75f716e01bf6b5017d3d。
CSV SHA-256：a1b7f23198f8aad1bcd6c3f06ebb355902b22ed453ca8fa1de5e7478cd92768c。
两者与public-adapter.manifest.json精确匹配。raw/CSV均3条，逐条OHLCV及open time一致；CSV的available/ingested均等于本次2026-11-30T12:57:08.605815+00:00接收时刻，而不是2026-01-01历史收盘。record_created为空。manifest包含request_started<=received、snapshot_cutoff、availability/closure依据、unknown historical publication及same batch声明，与代码和文件数据一致。

既有real-pipeline-demo全部命令exit=0：validate接受3；CSV导入3；当前observed查询3、2026-01-01T00:05:00历史observed查询0；revision首导3、重导0；当前revision-query3、历史query0；历史audit返回3且明确full_audit_not_asof，selected_as_of为false。revision_number_semantics明确“本地初始观测，不是认证交易所revision编号”，未伪造原始修订链。public-cli抓取有不同接收时刻，CSVhash匹配其独立stdout记录，不冒充adapter同一请求；相同rawhash只说明相同历史行情载荷，不说明同一网络请求。

P0最终研究验收：接受已核代码与该3条真实公共样本组成的有限工程闭环，包含下载观测时间、显式知识政策、保守closed边界、修订存储/幂等和PIT/audit区分。第10节待归档证据现已核实。该结论不外推为完整历史覆盖、真实原始publication/修订历史、交易策略有效性、多周期/结构识别算法、长期运行或真实交易能力。后续代码变化仍需相应复核。

## 12. P1 研究接口与统一模型最小合同建议

本节定义可测试接口/DTO与语义约束，接口存在、构造测试或Protocol类型检查不等于威科夫/Elliott算法实现，更不等于识别准确率通过。普通研究实验由B2预注册、A/B组织执行，不向用户逐个请示阈值。

### 12.1 Snapshot及多周期

MarketSnapshot必须有不可变snapshot ID/数据版本引用、统一UTC as_of、事件cutoff、source/knowledge政策。输入bar为closed，own available<=as_of、bar close<=cutoff；observed ingestion未知或晚到拒绝/隔离。多周期不要求等长，但所有周期按同一as_of可用性构建，不能拿尚未收盘的高周期完整OHLC作为低周期同时已知输入。跨venue/symbol/product/source policy混合需显式映射，不能只按相同显示symbol相加。嵌套序列用不可变tuple/冻结对象或防御复制，冻结外壳但内部list可改不算稳定快照。

### 12.2 Evidence与输出时间

Evidence保留稳定逻辑/版本ID、SUPPORT/AGAINST/NEUTRAL/AMBIGUOUS方向、来源对象版本/数据snapshot、measurement/unit、规则版本、发生/观察区间和own available。相同结果允许支持与反证共存，不把反证过滤到只剩正面解释。输出knowledge不得早于全部必要证据可用时刻，decision不得早于knowledge，输出available不得早于输出形成；不得用证据发生时间代替后来可用时间。

研究结果引用确切input snapshot/algorithm/parameter版本，保留理由和失效条件。unknown/缺证据应返回显式未决状态，不伪造置信概率。允许多结构/多事件竞争，不因生产接口要求单标签而强行唯一。

### 12.3 结构、事件、Swing与Elliott边界

四结构type分别为吸筹/派发/再吸筹/再派发，保留前序趋势和区间语境；未知或竞争可以是独立判定状态/候选集合，不能未经证据强贴其中一类。事件事实、事件解释、结构解释分开；Event生命周期CANDIDATE/PRELIMINARY/VALIDATED/INVALIDATED与解释certainty CLEAR/CONTESTED/UNRESOLVED正交，VALIDATED+CONTESTED应合法。Swing的CANDIDATE/CONFIRMED/INVALIDATED/SUPERSEDED是独立模型；版本替代不代表历史确认被撤销。不得令所有事件必经全部四态。

Elliott协议可返回多个候选WaveCount，各有浪级、pivot版本引用、规则检查、计数依据与失效条件；不能输出一个看似确定的唯一正确浪型。confidence=None或明确uncalibrated score合法；未有校准实证不得命名成“成功概率”。统一as_of规则同样约束枢轴和高周期计数，不能回填未来确认枢轴。

### 12.4 P1验收反例与标注评价

- 一条available晚于snapshot的证据、未闭合高周期bar或unknown observed ingestion必须阻断/隔离；更改as_of之后的数据不改变旧快照内容。
- 同时正反证据、VALIDATED+CONTESTED、两个相互竞争WaveCount应可表达；单一class字段不能吞掉争议。
- 原始list修改后不得改变已构造snapshot；跨source/symbol意外混合应拒绝；未知类别不自动映射吸筹。
- 只有1m数据不能伪装提供完整未结束1h bar；同一时刻各周期的可用版本与snapshot引用可追溯。
- 标注任务先固定guideline版本、事件时间容差、结构空间/时间匹配或IoU规则、one-to-one匹配和冲突仲裁。报告precision/recall、类别混淆、时间误差、区间匹配、标注一致性；不能仅用二维IoU衡量所有事件。
- 匹配容差、IoU门槛、置信校准及最终准确率目标先在训练/验证阶段研究并于holdout解盲前登记；本文不预设准确率。标注一致不等于理论正确，合成fixture不证明真实识别泛化。

这些用例验证合同/接口约束；真正识别算法仍须独立样本、可复现规则实现、标注集及统计评价后才能认定业务功能完成。

## 13. P1 研究合同与标注评价首次实现复核（2026-11-30）

只读核对research.py、evaluation.py、test_research_contracts.py。B2未运行本轮测试；A/B报告91项/87子测需另存执行证据。以下为代码语义审查，不冒称算法/准确率/统计优势已验证。

### 13.1 已落实研究边界

MarketSnapshot冻结且要求typed tuple，逐bar closed/own available/cutoff/observed known ingestion门控；多周期采用同一as_of和cutoff，venue/symbol/source隔离，bar版本引用数量/唯一性对应。product只是显式外部标签，当前Bar没有product字段，不能据此认证真实产品类型。source模式标明假设，caller提供ID/版本并不等于来源认证。

Evidence四方向支持正反共存，引用snapshot中的特定数据版本，available不得早于引用bar的available/已知ingestion且不得晚于snapshot as_of。ResearchResult保证snapshot as_of<=decision<=output available，防未来证据和过早输出。Event四生命周期与三certainty独立，VALIDATED+CONTESTED可表达；Swing保留独立SUPERSEDED/INVALIDATED。四结构允许竞争候选而非强迫单一分类。Elliott可返回多个degree/失效规则/规则检查/依赖swing的WaveCount，Confidence只接受unrated或uncalibrated，未当概率。Protocol只有接口，无虚拟自动识别实现。

### 13.2 首次发现：pivot 引用类型混淆待修

WaveCount.pivot_version_refs目前只检查其值属于MarketSnapshot.version_ids，而后者全是Bar版本；测试直接把bar:v1当pivot_version_refs。原始行情版本不能冒称已建立的pivot版本，这会使后续模块误以为pivot自身状态/available已验证。

最小整改可将字段改成pivot_input_data_versions等明确表示原始输入的名称，并披露真实Pivot实体/版本引用尚未实现；如果保留pivot_version_refs语义，则需独立不可变Pivot实体/registry，检查Pivot自身available、状态及其数据版本引用。B2已将反例发送A/B，未修改代码。此项修复前不认定“真实pivot版本依赖合同已实现”。

### 13.3 标注评价框架

evaluation.py强制event点标注使用显式非负时间容差、interval正时长使用显式IoU门槛；拒绝无门槛/错模式、重复ID与混合dataset_id；同symbol/timeframe/label匹配，最大cardinality一对一增广路径避免重复预测复用同真值或贪心漏配。没有预测/参考时precision/recall等使用None而非捏造通过率。

结果标reference_kind=annotation_agreement_not_market_truth，docstring明确不证明理论、交易优势或盈利，方向正确。当前IoU只比较时间区间，并非价格×时间二维区间；指标是给定标注和匹配政策的agreement，不是独立市场真值准确率。最大匹配对数是目标，不保证匹配后总时间误差最小；多解时pairs可能随输入顺序变化，不能据任意pairs评价最优定位误差。

标注schema目前只有dataset_id和schema_version，没有独立guideline版本、标注修订链、仲裁状态和数据版本manifest；不能称完整标注治理或封存样本外方案已落实。后续用真实标注做验收前，应将这些绑定到实验manifest并预注册容差/IoU、单/多标注者与holdout政策。当前可以接受为基础可复现的一对一匹配框架，不能以其测试通过认定识别算法有效。

### 13.4 本轮范围判断

P1作为研究DTO/Protocol与评价工具基础增量方向合格；pivot引用类型问题待修，既有可用性防线不等于所有来源知识时点已认证。结构/事件识别、Elliott计数算法、真实标注集及统计验证仍需后续实现和独立证据。

## 14. P1 引用命名修复后最终语义结论（2026-11-30）

B2再次只读核对research.py及对应test_research_contracts.py。WaveCount字段已改为pivot_input_data_versions，class docstring明确其为原始Bar输入引用，尚未实现Pivot registry或confirmed Pivot-version合同；错误消息和ResearchResult引用验证同步为原始输入语义。此前第13.2节“Bar ID冒称Pivot版本”的问题已修复，旧发现保留供溯源。

最终研究意见：接受当前P1为统一研究快照、证据/候选结果DTO、Wyckoff/Elliott Protocol及基础标注agreement评价框架的工程增量。snapshot与证据自身时间/版本引用、事件lifecycle/certainty正交、多结构/多计数竞争、输出可用时点和unrated/uncalibrated非概率语义符合本轮边界。evaluation仍明确一对一最大对数匹配、显式容差或时间IoU、annotation_agreement_not_market_truth，不能改述为真实市场准确率或盈利概率。

不认定已经实现：真实Pivot实体/确认算法、摆动/威科夫结构和事件识别、Elliott计数算法、价格×时间二维区间IoU、真实标注治理/holdout研究、策略或合约执行。P1只验证接口合同/匹配行为，不产生任何识别准确率承诺；相关能力必须靠后续代码和独立实证。B2未运行本轮测试，A/B记录的测试与CI结果仍需其原始执行证据。

P0仍仅以3条真实公共样本证明有限闭环，historical publication unknown及request-start conservative closure条件保留；P1接受不扩大该证据适用范围。普通分模块commit/CI由A管理，用户PR最终审查与实盘/费用边界不因研究合同完成而改变。
