# G1 修订版本与来源知情 V0.1

2026-11-30；B CTO实现，B2 CRO独立复核，A集成验收。新增aql.revisions，与原BarStore独立；既有单版本CSV CLI尚未接入该API，不声称CLI现在具备版本导入。

## 输入输出

Revision(bar, revision_number, version_id, available_at, ingested_at, evidence_kind, source_ref, parent_version_id=None, schema_version="1.0")。UUID必须标准字符串；正整数revision_number；原始版本1无parent，后续必须相同来源/Bar key且相邻父编号。每版本独立UTC时间，availability不能早于Bar可用或父可用；已知ingestion不能早于本版可用。不继承旧版时间伪造到达。

evidence_kind为synthetic/source_record/user_supplied/unverified之一，source_ref为可追溯非秘密引用；这只是调用者声明，不是数字认证。逻辑键含venue/symbol/timeframe/event/source，多源独立。历史原件和旧库不迁移/重建。

```python
from aql.revisions import Revision, RevisionStore
# bar是已验证Bar，version_id/parent_id为UUID，stamp为UTC。
revision = Revision(bar, 1, version_id, available_at, ingested_at, "synthetic", "fixture:one")
store = RevisionStore(new_database_path)
try:
    store.append([revision])
    visible = store.latest(as_of, knowledge="observed", cutoff=data_cutoff)
    history = store.history()
finally:
    store.close()
```

数据库使用独立application_id，外来文件先只读检查拒绝，append仅追加；完全相同版本幂等，UUID/修订键冲突与父缺失/跳号/源不符整批回滚，必须父先子后。无UPDATE/DELETE接口，但不防用户外部SQLite工具改库。

observed默认：本版及全部祖先必须各自available/ingestion<=as_of，barclose<=cutoff；unknown ingestion/缺父/循环链拒绝可见。先过滤，再按revision_number选最新，不被未来新版遮蔽早期可见版。source需显式选择，允许本版unknown ingestion，保守门控已知本地到达，视作独立完整快照假设，不证明当时已验证父链。

## 验证与限制

A全套pytest44项+39子测、Ruff通过，包含父晚到/unknown/多代、future新版不遮旧版、源隔离、冲突回滚、外库不变、只读拒写。B2首次指出父链可见缺口，修复后独立检查解除相关研究阻断；B2未运行测试。

仍缺真实来源认证、accepted_at/修订原因审计、CLI对接、大数据性能、真实市场历史样本/样本外验证。不得把这些数据工程测试当作结构识别准确率、交易优势或完整G1完成。原始输出在docs/evidence/g1-revisions。
