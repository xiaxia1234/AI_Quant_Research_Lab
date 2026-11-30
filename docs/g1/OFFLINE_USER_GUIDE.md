# G1 离线运行说明 V0.1

Python3.11+，本地新项目使用.venv。安装开源依赖：python -m pip install -e ".[dev]"。以下从新项目根目录执行；Windows可用.venv/Scripts/python.exe替换python。

```text
python -m aql validate --csv tests/g1/fixtures/synthetic_bars.csv --as-of 2026-01-01T00:03:00Z
python -m aql import --csv tests/g1/fixtures/synthetic_bars.csv --db <NEW_TEMP_DIRECTORY>/demo.sqlite --as-of 2026-01-01T00:03:00Z
python -m aql query --db <NEW_TEMP_DIRECTORY>/demo.sqlite --as-of 2026-01-01T00:03:00Z
```

NEW_TEMP_DIRECTORY必须替换为自己新建、可写且允许保存模拟数据的绝对目录；不能指向旧项目、业务库或账户数据。query以只读模式打开，不存在的数据库报错不创建。import只在验证全部通过后写自有数据库；现存非AQL数据库拒绝，冲突整批回滚，同数据重复导入inserted=0。任何质量问题（含gap）CLI拒绝导入，不静默修复。

默认knowledge=observed，需要输入显式ingested_at；as-of排除未知/未来ingestion及尚不可用/未收盘bar。--cutoff独立控制bar闭合界。仅研究来源时可明确加--knowledge source，输出source_replay_assumption=true，不据此证明系统实际历史知情。CSV available_at必须由源/样本提供，不能把close自动当发布时间。

示例CSV是合成工程数据，其source和时间均为fixture设定，非真实市场行情。实际演示输出见docs/evidence/g1/offline-demo.json；数据库在临时目录内生成并清理。没有交易所API、策略、模拟订单或收益验证。

```text
python -m pytest -q
ruff check src tests ci
python ci/verify_migration.py --sources
python ci/check_sensitive_files.py
python -m build
pip-audit --skip-editable
```

--sources只适用于源文件仍可访问的本机；CI使用不带--sources的迁移副本校验。不得从源路径不可访问推断副本损坏。wheel和sdist在被忽略的dist目录，不自动发布。完整运行/错误范围见G1_FOUNDATION_INCREMENT.md。

### 数据时间语义补充（B2本轮复核）

observed表示按CSV声明的ingested_at门控，不是经审计认证的实际系统知情。source模式表示来源availability假设，同时仍对已知本地ingestion施加保守门控，并非纯供应商回放。record_created_at是审计创建时间，不等同knowledge；缺管道可读性/来源证明时两模式均不能证明本系统或持久化库当时实际知情。当前不自动构造这些未知元数据。
