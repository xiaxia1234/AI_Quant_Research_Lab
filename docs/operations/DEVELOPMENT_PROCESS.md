# 自主研发流程 V1.0

A CEO安排与验收、B CTO实现与测试、B2 CRO研究与独立复核。当前授权见 docs/governance/AUTHORIZATION_REGISTER.md。

功能分支codex/*，普通提交和私有远程push；按完整变更diff、迁移hash、secret guard、Ruff、pytest、build、pip-audit检查后交付PR。用户终审，不自动merge、不force、不重写旧历史。服务器main保护未启用，流程约束不能替代服务器强制或独立账号审查。

checkpoint保存当前阶段、任务、Agent状态、错误、恢复指南；测试日志保留真实命令/时间/退出码，研究数据明确合成或真实。单次可恢复工具失败只有限安全重试，持续异常暂停受影响工作并保存断点。无额度绕过、账号切换、自动付费。

当前对话可调用子Agent并行协作；对话结束或中断后不能保证继续运行。检查点提供人工恢复路径，不声称后台守护/自动恢复/可靠实时全局停止已实现。共享文件由A划分写入范围避免竞态，恢复先检查部分修改再继续。

## 2026-11-30开发与同步解耦（最新优先）

按AQL-DEV-SYNC-20261130-001：GitHub失败只登记同步队列，不阻断本地研发/研究。每重要模块通过本地测试、commit后尝试一次兼容普通push，失败继续下一模块，其完成后再累计同步。远程不兼容只停止同步；不force、不自动merge/rebase，不改认证/代理。详见docs/governance/AQL-DEV-SYNC-20261130-001.md。
