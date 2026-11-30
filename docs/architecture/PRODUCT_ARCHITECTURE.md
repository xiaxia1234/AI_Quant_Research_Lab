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
