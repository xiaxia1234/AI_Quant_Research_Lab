# G1 离线基础增量技术验收 V0.1

日期2026-11-30；B CTO编码/测试，B2 CRO数据语义独立复核，A CEO集成验收。

**结论：本地离线基础增量通过，完整G1仍未完成。** 原始结果在docs/evidence/g1；本轮CI因GitHub连接重置未运行，不以Run#5替代。

实际交付：V2最小不可变Bar合同、CSV质量报告、app标识保护的SQLite幂等/冲突回滚与时间过滤、validate/import/query CLI、paper-only设置、Runtime同步状态机、ContextVar作用域/async隔离/线程显式传递、闭集结构化单进程轮转日志。

A独立本地执行ruff check src tests ci通过，pytest31项+25子测通过（JUnit及文本已保存）；python -m build成功。ci/check_wheel.py在全新临时venv --no-index --no-deps安装wheel，脱离源码cwd执行合成CSV CLI，返回eligible=2。实际wheel SHA-256为432c850b3bdb2b828b63a56caaa341cd2d9e84257fd8f466f1dbcc6508841c96（本轮构建，后续重建可能不同，不承诺reproducible-build位元相同）。75项源/副本hash通过，敏感文件启发式扫描通过。第三方pip-audit本轮独立环境报告No known vulnerabilities found，editable项目按声明跳过；无类型检查/mypy或业务准确率声明。

B实际完成31项/25子测及Ruff，确认M075项manifest与-z安全修复正确。B2接受离线单版本闭合Bar增量，但CSV声明并非可信系统审计，source假设加已知ingestion保守门控、API默认require_ingested=False、缺修订/多源/日历语义已披露。详见docs/research/G1_DATA_SEMANTICS_REVIEW_V0.1.md。

未完成的G1要求：修订版本追加/每版knowledge语义及来源证明；公共数据/真实历史质量；完整配置文件/异常合同和pipeline集成；大数据查询性能、目标Linux/长期运行。未实现G2–G7业务功能，未形成交易优势证据。新模块代码通过本地测试不意味着完整系统或G1整体完成。

远程工作流暂停：功能分支push首次及一次有限重试均连接重置。待网络恢复核对main/ref再安全推送新提交，跑新CI；不得merge/force或覆盖旧项目。用户全自主授权持续有效，不需要普通阶段再次批准。
