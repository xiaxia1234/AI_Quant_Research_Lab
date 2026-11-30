# ADR-003 USD-M合约目标与G0–G8路线编排

日期2026-11-30；依据用户AQL-DEV-NEXT-001。A组织、B工程协作、B2独立研究复核。

本次新增Futures Trading Engine为已批准长期目标的明确细化：Order/Position/保护/Lifecycle四职责、固定杠杆、多空、Paper-only，保留研究→策略→独立Risk Gate→执行隔离。不是放开实盘或重写旧工程。

新路线G0工程/G1数据与修订管道/G2结构研究/G3双向策略/G4回测/G5风控/G6合约引擎/G7实时扫描/G8Paper统计；旧G0–G7资料原文保留为历史编排，当前状态按新任务登记。

P0先完成可运行数据闭环，P1再建研究接口/标注框架，P2仅预留风险/订单/持仓/Paper执行合同。不能把接口类/状态枚举当已实现交易引擎。Order请求不等于fill，止损请求不等于保护已生效；Risk Gate必须批准所有增险，Kill Switch阻开仓加仓。

首个公共源只适配USD-M线性合约OHLCV，source/venue明确；不泛化COIN-M逆向PnL、资金费率/强平/保证金。未来InstrumentContract须单列合约类型/结算币/乘数/tick/step/minNotional/margin mode/position mode/leverage及规则版本。配置固定杠杆不固定仓位，策略不可提高杠杆；仓位由止损/权益/成本/风险预算计算，具体数值是后续验证参数，不编造盈利门槛。

无账户凭证、签名请求或订单端点。公开GET不代表真实账户接入授权。接口未来支持One-way/Hedge；是否同时双向持仓由模式合同明确，不由“多空策略”推断。
