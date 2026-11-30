# G1 离线数据基础增量 V0.1

日期2026-11-30；B CTO实现，A独立执行回归，B2数据语义复核。当前不是完整G1验收。

## 实际输入输出

Bar是schema_version=1.0的V2最小合同；event_time明确为区间起点，close=event_time+timeframe_seconds。必须显式给symbol/venue/source/timeframe_seconds、UTC event_time/available_at、有限Decimal OHLCV、volume_unit（base/quote/contracts/trade_count）、closed=true。未知ingested_at/record_created_at保留None，不互代。不声称完全映射旧DM全部字段。

CSV.read_csv返回bars、total_rows、逐行issues(code/row/fixed message)，拒绝无效/重复/倒序，缺口报告不补齐。BarStore存储只追加同键不可变版本、精确重复幂等、冲突拒绝批次回滚，外来SQLite先只读检查application_id拒绝接管。当前无revision数据能力；同键修订会拒绝，不覆盖。

as_of按source available和bar close<=cutoff过滤；若ingestion已知亦须<=asof。unknown ingestion只能代表来源可用时间假设回放，不能证明系统实际历史知情。后续默认安全查询和显式来源假设策略须分别验收。供应商历史available真实性尚未核实。

## 平台最小实现

Settings.load优先级：默认值→显式mapping→显式传入的环境mapping(AQL_MODE/AQL_LOG_LEVEL)。支持mode=paper，level=DEBUG/INFO/WARNING/ERROR，未知配置键拒绝，任何live值拒绝。示例configs/example.json不包含凭证；当前未提供完整文件配置加载器。

Runtime同步状态机：created→ready/failed；ready→running/stopped/failed；running→paused/stopped/failed；paused→running/stopped/failed；stopped/failed为终态。每次转换必须说明原因；未实现contextvars、线程/async传播、持久化或全局Agent停止。

event_json仅递归按敏感字段名脱敏，非完整日志；不保证自由文本秘密识别，没有时钟/run-id、文件轮转或多进程安全。调用方禁止把凭证放普通字段/事件字符串。不得称日志系统全验收通过。

## 真实测试与范围

B首轮unittest/pytest tests/g1：10项+13边界子测通过；A全套16项+13子测通过，ruff check src tests ci通过。本地Python3.13；新增变更CI尚待新run，不使用旧Run#5声称覆盖。fixture均合成，仅工程正确性，不证明威科夫识别/泛化/盈利。

未实现：公共行情适配、完整版本修订、完整配置/异常分类/日志/上下文、市场日历、多周期结构、威科夫/Elliott、回测/策略、扫描、订单模拟、长期运行。这些按新授权继续，无实盘或真实账户接入。

### 数据时间语义补充（B2本轮复核）

observed表示按CSV声明的ingested_at门控，不是经审计认证的实际系统知情。source模式表示来源availability假设，同时仍对已知本地ingestion施加保守门控，并非纯供应商回放。record_created_at是审计创建时间，不等同knowledge；缺管道可读性/来源证明时两模式均不能证明本系统或持久化库当时实际知情。当前不自动构造这些未知元数据。

## 本轮后续集成状态

CLI已交付并有端到端证据，见OFFLINE_USER_GUIDE.md；aql.context/aql.logging已补进程内上下文与单进程轮转日志，见CONTEXT_AND_LOGGING.md。上文“未实现contextvars/轮转”描述早期platform模块，不代表新增模块现状；平台完整集成、跨进程/持久恢复仍未完成。最终本地31项/25子测及构建/离线安装通过，准确范围见G1_INCREMENT_TECHNICAL_ACCEPTANCE_V0.1.md。
