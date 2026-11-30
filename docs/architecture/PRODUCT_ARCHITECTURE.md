# AQL V2 Product Architecture (M0 baseline)

| Layer | Responsibility | Boundary and evidence |
|---|---|---|
| Market data | Vendor adapters, normalization, quality, point-in-time storage | Versioned bars/trades with event/availability times, source and quality flags |
| Research | Four Wyckoff structures, event candidates, volume-price context, regime; Elliott auxiliary counts | Reproducible observations with evidence/contradictions, uncertainty, invalidation, as-of time and algorithm version |
| Strategy | Convert research observations to candidate signals and trade plans | Versioned intent, rationale, expiry, parameters and provenance; no order placement |
| Validation | Historical simulation and robustness | Dataset/version/cost assumptions, train/validation/holdout, walk-forward, leakage and multiple-testing controls |
| Risk | Sizing, exposure, trade/daily loss, drawdown and kill switch | Allow/reject decision with policy version and reason |
| Execution | Paper first; future exchange adapters behind gateway | Auditable order lifecycle; separate paper/live adapters and state; live off by default |
| Platform | Contracts, config, logs, provenance, tests, operations/recovery | Reproducible configuration and audit/checkpoint records |

Accumulation, distribution, re-accumulation and re-distribution are independent classifiers sharing neutral range/evidence primitives. Events (PS, SC, AR, ST, Spring, Test, SOS, LPS, BU, UTAD) remain candidates until confirmation. Record `event_time`, `available_at`, confirmation/invalidation conditions and contradictory evidence. Thresholds are hypotheses to calibrate on training data, then freeze before holdout; none are trading thresholds here.

Elliott analysis is an independent auxiliary module with multiple ranked counts, degree, pivots, rule checks and invalidation; it never authorizes a trade. Strategy consumes only a versioned contract.

Execution safety: research and strategy hold no secrets/order capability. Risk must approve before gateway acceptance. Paper and live are isolated. API keys stay user-managed, withdrawal permission prohibited, live off by default and separately authorized. Market/instrument/calendar/precision/fee/funding conventions live in adapters/contracts to support multiple venues and asset classes.

This is an architecture target, not implemented functionality or authorization to start G1.

## 2026-11-30 研究复核补充

四结构需区分反转/延续语境和证据，不从最终突破回填。事件事实、事件解释和结构解释分层；Swing生命周期CANDIDATE/CONFIRMED/INVALIDATED/SUPERSEDED；事件生命周期CANDIDATE/PRELIMINARY/VALIDATED/INVALIDATED与解释确定性CLEAR/CONTESTED/UNRESOLVED独立。Spring/UTAD不是必经节点。

本文件是架构目标，不代表算法实现。当前G1及后续模拟系统研发已获AQL-V2-AUTO-20261130-001正式完整版授权；用户仍保留最终验收及实盘/账户/费用等单独授权。
