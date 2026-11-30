# G1 上下文与日志 V0.1

新增aql.context和aql.logging；独立于旧platform.event_json低层递归脱敏函数。调用完整日志时使用JsonLogger闭集schema，不能据旧event_json承诺任意文本脱敏。

```python
from aql.context import scope, current_context, bind_context
from aql.logging import JsonLogger

with scope():
    # event_path是显式绝对路径，父目录须已存在，仅用于本系统日志。
    with JsonLogger(event_path, max_bytes=1000000, backup_count=3) as logger:
        logger.write("data_import", {"component": "data", "metrics": {"rows": 2}})
```

scope可显式传run_id/correlation_id（有效UUID），省略时生成。嵌套与异常退出重置token；asyncio任务在创建时继承，各自scope隔离；线程仅通过executor.submit(bind_context(sync_function))显式传递。不支持跨进程或进程重启持久化，不作为Agent协调器。

日志schema_version=1.0，含UTC timestamp、level、run_id、correlation_id、event、fields和redacted_fields。event允许runtime_state/data_import/validation/task_status/diagnostic；字段component/state/code闭集，metrics只允许rows/accepted/rejected/duration_ms/count且为有限非负数<=1e18；details最多一层闭集。拒绝任意message/异常文本/未知字段，敏感字段名和值被丢弃仅计数；不接受自由文本秘密。

JsonLogger默认level=INFO，max_bytes=1000000，backup_count=3；要求正整数阈值、至少1个备份。按大小轮转，单条记录可略超过阈值，不是硬磁盘配额。显式flush/close或contextmanager关闭；写错误传播固定OSError。仅支持单进程单实例管理一个文件，该实例内线程安全；多个实例/进程写同一文件未协调，不承诺安全。不能把用户正式文档/数据库路径当日志路径。

本轮测试覆盖异常/嵌套清理、async隔离、显式线程传递、UTC/版本/level、脱敏、固定写错误、备份轮转、关闭及单实例4线程40条完整性。完整本地套件31项、25子测通过；未测试多进程和真实长期运行。
