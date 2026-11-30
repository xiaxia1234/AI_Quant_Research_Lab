# G1 行情修订研究验收要求 V0.1

日期：2026-11-30；B2 / CRO；状态：研究验收建议，待B实现及A技术验收。本文不修改历史规范，不声称历史数据真实可知性已被证明。依据归档DM的DataRevision、不可变版本、时间因果、source policy与TR-01历史知识状态保留要求。

遵循 AQL-DEV-SYNC-20261130-001：GitHub上传失败由A登记待同步，不阻断本地研究。本文只定义离线研究合同，不涉及账户/API或订单。

## 1. 最小修订合同

每个逻辑bar由 venue + instrument/symbol + timeframe + event/open time + source（或明确且版本化的来源政策/partition）隔离。源A对源B的数值差异不是源A的revision。首版及其所有修订属于同一logical key，须有不可变version ID、明确revision序、parent/旧版引用（首版为空）、修订原因、载荷hash、schema、自己的available_at、ingested_at（未知保留None）、时间来源及provenance。record_created/accepted时间与源发布时间分开。

每个版本保存完整bar快照或可确定重放的delta。若最小实现只支持完整快照，必须明确拒绝delta，不猜测缺失字段。修订不改变logical key；改变场所/品种/来源/周期/开时刻应作为不同bar或带明确身份映射的更正任务，而不能原位移动旧版本。

- 原件与旧版永不覆盖、删除或重新赋予更早available_at。
- 同key、同revision/ID、同payload及相同关键时间元数据重复导入应幂等；相同身份不同payload/关键时间为冲突，拒绝且不部分改写。
- source revision序与本机arrival序分开。不得简单按ingestion时间或version ID字典序选最新版；晚到旧revision不是新修订。
- 没有真实revision编号时不能伪造供应商编号，可建立明确命名的本地修订序和依据，披露其范围与未知源序。
- parent必须同logical key、严格较早revision、不可循环；不得跨源/跨bar引用。首版parent为空，后续parent政策必须明确。

## 2. 时序与查询政策

查询必须显式指定 observed 或 source，及as_of、事件数据cutoff。默认政策如有，须文档固定；关键研究调用不依赖不透明默认。每个候选版本先检查其自身bar已closed、close<=cutoff、该版本自身available_at<=as_of，再按政策过滤，最后在eligible集合内按明确的source revision顺序选版。不得先取全库最新再过滤，否则新修订未可用时会错误返回空而不是旧版。

### observed

至少要求此版本ingested_at已知且<=as_of，available_at<=as_of。若available_at表示规范化后实际可读，则不得早于其必要接入/处理时点；若当前V2字段代表来源可用时间假设，则明确保留与历史DM同名字段语义差别，实际有效时间至少受已知接入限制。

ingestion/available时间均来自输入声明时，只能称“按已声明观测时间过滤的回放”，不能称经审计证实的历史系统知情。需要真实系统/持久化回放时，须有可信接入、验证可读、存储提交或知识状态日志。record_created晚于as_of并不总是违规（可能先内存可读再落盘），但必须明确该查询复现的系统边界。

### source

源时间回放允许unknown ingestion，仅当调用显式选择该模式且结果标记source_replay_assumption与未知时间/provenance。必须说明是否忽略已知本机ingestion：推荐纯source模式只依据来源可用时间；若保守混合门控仍使用已知ingestion，则使用明确名称/文档，不声称纯来源时间回放。所有调用路径采用同一政策，CLI与API不能各有一套。

来源available时间无法核实、原始历史版本不存在或供应商当前快照被误当初始版时，即使算法过滤正确也不能证明历史无修订泄漏。元数据unknown必须保留；用户给定的时间不自动转为已核验。

## 3. 父链、乱序和迟到

最小工程可采用严格父链：修订parent须已保存并有相同key；缺失parent时明确拒绝或隔离待补，不能悄悄当首版或改挂父节点。若采用pending，须区分raw ingestion与accepted/validated时刻，直到所有前置依赖满足才进入可查询集合。observed查询不应在父链后来补齐后回填为此前已可接受的知识状态。

迟到的旧版本在新的子版本之后接收时，可保存为历史补录但不得使当前版本倒退。若现有完整新版本可以在缺parent时独立使用，应另行定义full-snapshot政策、审计链缺口及选择规则，不能同时声称父链已验证完整。

source revision序可以有数字跳号，但parent是否必须恰为revision-1应明确：记录中缺少2、3不一定证明供应商没有它们。最小严格邻接规则若拒绝跳号，应记不支持/缺链，不能制造中间版本。不能按收到顺序自行重编号。

存在分叉（同parent多个不同后继）时，依据可信来源修订序或明确仲裁政策选择；没有来源顺序证据则返回冲突/UNKNOWN，不以arrival晚或字典序暗选。撤回/删除语义需要显式tombstone版本及生效可用时间；若未实现，明确拒绝此类输入，不用零价/零量模拟撤回。

## 4. 反例与确定性验收矩阵

| ID | 场景 | 预期 |
|---|---|---|
| R1 | V1 available=10:01，V2=12:00，查询11:00/13:00 | 分别V1/V2；不能11点因全库最新V2未可用而返回空 |
| R2 | V2来源可用12:00，本机ingested14:00，observed查询13:00 | V2不可用，仍V1；14点后才可能V2 |
| R3 | V2 ingestion未知 | observed不放行；source显式假设且披露unknown，不能称真实历史可知 |
| R4 | revision3先收到，revision2之后收到 | 明确缺父/待补或完整快照政策；晚到2不覆盖3 |
| R5 | parent尚未存在或引用其他source/key | 拒绝或隔离，不新增可用有效版，不影响已有版本 |
| R6 | 相同version重复导入 | 幂等，版本/记录数不增加，原时间与hash不改 |
| R7 | 相同version内容/关键时间不同 | 冲突，事务回滚，不覆盖原件 |
| R8 | source A与B同bar各有revision1 | 独立保存/查询；不能跨源认作冲突修订或合并量 |
| R9 | 更正旧bar的OHLC但声明新available早于close | 合同拒绝，不通过伪造时间绕过closed边界 |
| R10 | V2正好as_of可用 | 边界包含；前一瞬间仍V1，测试精度明确 |
| R11 | parent循环/self-parent/逆序 | 拒绝且保留原链 |
| R12 | 合法V2+冲突V3同批事务 | 若声明原子事务则整批回滚；不可返回成功并留下部分误导数据 |
| R13 | V2已入库，再导入比V1更早的快照 | 不倒退最新版；来源序未知时报告未知/冲突，不猜序 |
| R14 | 源数据撤回 | 若支持则可用时刻之前旧值、之后撤回状态；不支持则明确拒绝，不能静默忽略 |
| R15 | source模式有/无本机ingestion的同源同revision | 严格按已声明source政策；缺元数据不能意外获得更宽权限而无说明 |
| R16 | pending子版先入、父版后补后再次查询较早as_of | 不把晚完成的链验证悄悄回填成早已知；输出knowledge/accepted policy明确 |

补充跨版本质量：OHLC/单位/UTC/closed等要求每个版本均验证；source字段不能只在首版检查。修订对研究输入快照和依赖结果产生新版本/影响记录，保留原运行，不覆写既有pivot/swing解释。

## 5. 接受标准及保留范围

工程接受须有真实单元/集成结果，覆盖R1–R13中本轮明确支持场景，R14–R16若未支持必须在文档和错误行为明确。测试数据固定且使用临时存储；同时提供追加前后旧版本hash、as_of输出、冲突后事务状态、source隔离与重复导入证据。确认源时间查询与系统观测查询各自的限制，不得以少量合成用例证明真实市场发布时刻。

本模块可先接受为“离线版本化修订基础”，不等同完整DM、真实市场修订历史已归档、长期服务、多源自动仲裁或策略无未来泄漏。后续G2必须绑定确切输入版本和快照，并分别记录每条输出知识时点；未知出处数据只用于披露假设的研究，不作为真实历史优势最终证据。

## 6. 首次实现独立复核（2026-11-30）

只读核对 src/aql/revisions.py、tests/g1/test_revisions.py，以及Bar现行时间合同；本文没有运行测试，不将B报告的测试结果冒充B2独立执行。

已落实：来源进入logical identity；version UUID、同源同bar revision唯一；parent存在、同源同key、revision相邻且availability不倒退；每版使用自身availability与ingestion；先过滤可见性再选最大revision；旧版保留、重复精确幂等、冲突事务回滚；现有外库只读预检/拒绝，readonly查询。evidence_kind/source_ref是调用者标签而非认证证据，代码如实注明。source模式保守限制已知ingestion的混合语义已在docstring明确。

### 6.1 尚须定案的observed父链语义

反例：V1 available=00:01、ingested=03:00或None；V2 available=00:02、ingested=00:03，parent=V1；批次按V1/V2写入。当前append允许；latest(as_of=00:04, observed)返回V2，因为只检查V2自己的时间，没有检查祖先在该时刻的可观察性。

V2是完整快照，自己先于父版到达可能真实发生；因此这并不自动证明V2载荷用了未来信息。但当前父链是在后来完整库中验证的，不代表00:04时该链已通过验证。不能同时宣称“独立完整快照按自身时间可见”与“当时父链完整已验证”。A/B须明确选择：严格链回放应检查每个祖先及链验证/accepted时间；独立快照模式应显式记录当时父链未知或未验证，仅允许不依赖父载荷的用途。建议加父晚到、父未知、多级祖先晚到及source模式对应测试，不可用当前parent存在代替历史知情。

### 6.2 record_created与嵌入Bar时间

Revision顶层自己的available/ingested是本版本观测政策的依据，嵌入Bar的早期/原始时间不能机械替代。若Bar.record_created_at=12:00、Revision available/ingested=10:00而query=11:00，当前可能返回；这能否接受取决于语义：若10点内存已读、12点落盘，则合法观测；若12点才首次进入可读数据库，则不是存储历史回放。不能不分用途强加created过滤，也不能忽略这种差异宣称真实系统历史已验证。接口与文档须明确顶层版本时间、嵌入Bar历史元数据和存储审计时间，保留原值与来源。

最小实现尚缺单独的revision_reason、存储accepted/created审计和查询层provenance汇总；可作为已披露后续项，不能称完整DM。迟到/乱序目前父先子后和严格相邻revision的拒绝范围须文档明确，不能自动补造中间版本。

### 6.3 初步接受判断

基础版本化存储、来源隔离及自身时间选择规则可有条件接受；“严格已验证父链历史观测回放”暂缓认定，需完成6.1语义选择及相应回归。source/observed均依赖调用者提供时间，不是认证证据；未知出处不能升级真实历史优势证明。本模块尚未接入CLI，CLI能力不能直接算入修订模块端到端交付。

## 7. 祖先门禁修复后复核与最新结论（2026-11-30）

本节在B完成observed祖先可见性修复后追加，保留第6节首次发现记录；对6.1及6.3的当前状态，以本节结论为准。B2再次只读核对最新src/aql/revisions.py与tests/g1/test_revisions.py，未修改代码、未运行测试。B提供的43项/39子测及Ruff通过仍由A/B保存执行原证据，本节不冒称独立实测。

已确认代码修复：latest建立version_id索引；observed对本版先判断own_visibility，再逐代向上遍历parent，要求每代own available_at<=as_of、ingested_at已知且<=as_of、bar close<=cutoff；任何缺失parent、重复访问形成循环或不可见祖先都阻断该后代。只有完成上述过滤的版本才参与同source identity的最大revision选择。未来不可见修订不会遮蔽较早可见版。

已确认回归用例代码覆盖：父版晚到/unknown阻断observed；多代unknown祖先阻断；source显式完整快照返回；父版后来到达之后observed子版恢复可见；未来版不遮蔽旧可见版。source docstring明确按独立full snapshot假设处理、不证明历史lineage已观测；仍保守检查本版已知ingestion，未知只允许显式source。该政策是已披露的混合保守来源回放，不应改述为完全忽略ingestion的纯source模式。

最新研究判断：第6节提出的父版未知/晚到而子版observed提前可见问题，现已在代码中修复，相关研究阻断解除。接受当前模块为“离线、来源隔离、追加式修订存储，以及基于调用者声明时间的observed祖先门禁/source完整快照查询”的研究基础增量；认可相应反例已纳入测试代码，实际通过证据由A/B核对。

保留边界：这不是经认证的真实历史知情证明，仍不提供数据库accepted-time/可信来源时钟审计；record_created和顶层Revision时间需按内存观测/持久化边界解释，不能互代。缺失revision_reason、CLI尚未接入修订和父先子后/严格相邻revision限制仍须按实际能力披露；缺少的原始修订历史不能由新存储模块补造。G2应显式绑定knowledge政策、输入version与snapshot；不把未知provenance升级为真实历史策略优势证据。
