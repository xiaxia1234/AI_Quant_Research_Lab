# AI Quant Research Lab (AQL V2)

Research-first quantitative market analysis platform. This is the clean V2 workspace; legacy `automated_trading` remains a separate preserved evidence source.

## Status
- V2-M0: evidence review and open-item registration complete; final user acceptance pending.
- G1 and subsequent paper-system development authorized by AQL-V2-AUTO-20261130-001; offline data/core implementation is in progress.
- No validated Wyckoff/Elliott algorithms, strategy edge, backtest or real-time paper system is delivered yet. See docs/operations/checkpoint/CURRENT_STATUS.md for tested capabilities and limitations.
- No profitability is promised.

## Target architecture
1. Data: exchange-neutral adapters, normalized bars/trades, data quality and point-in-time storage.
2. Research: Wyckoff structures/events and volume-price context; Elliott counts as independent auxiliary analysis.
3. Strategy: consumes versioned research outputs and emits candidate signals/plans; cannot place orders.
4. Validation: point-in-time backtests, costs, walk-forward/out-of-sample, leakage and overfit controls.
5. Risk: independent gate for sizing, exposure, loss/drawdown limits and kill switch.
6. Execution: paper/live adapters behind a permissioned gateway; paper/live isolated; live disabled by default and separately authorized.
7. Platform: typed contracts, config, logging, provenance, audit, tests and recovery.

Dependencies point inward: adapters implement contracts; research consumes normalized market data; strategy consumes research results; validation evaluates strategies; risk authorizes candidate intents; execution accepts only risk-approved intents. Research has no secrets or order-placement capability.

## Development
Python 3.11+. Install `python -m pip install -e .[dev]`; run `pytest`, `ruff check .`, `python -m build`, `pip-audit`, and `python ci/check_sensitive_files.py`. CI runs non-trading checks.

## Security
Never commit API keys, tokens, account data, datasets, or `.env` files. Future live operation requires separate explicit user authorization; credentials are user-managed and withdrawal permission is prohibited.

Historical copies and SHA-256 provenance are recorded under `docs/migration`. Archived instructions do not supersede current authorization.
