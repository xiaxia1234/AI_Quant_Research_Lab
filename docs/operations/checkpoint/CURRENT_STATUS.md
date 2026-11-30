# 当前真实状态

更新时间2026-11-30。授权AQL-V2-AUTO-20261130-001正式完整版；A CEO、B CTO、B2 CRO。

M0：证据核查及遗留登记完成，A内部有条件通过、用户终验待定。75项迁移源/副本匹配；三份handover漏清单与中文路径scanner漏检已修复。main保护未启用，GitHub套餐403；原始R03/TASK02/完整G0 ZIP和目标Linux证据缺口保留。

当前工作分支codex/m0-final-review，本地M0补证提交a1e75cd已生成，push初次+一次重试均Recv failure: Connection was reset。远程功能分支存在状态未知，新CI未知；远程main上次成功核验为6448e68，Run#5success。远程工作流暂停，不再自动重试或合并main。

G1：离线基础增量、CLI、进程内上下文和单进程轮转日志已实际实现。B测试和A独立全套31项+25子测通过；Ruff通过；sdist/wheel构建和全新临时环境离线wheel安装运行通过。真实证据docs/evidence/g1，非业务准确率/盈利/长期运行证明。G1整体尚未完成。

待办：版本修订及knowledge provenance、公共数据真实质量、配置/异常与pipeline集成、大数据性能、Linux目标验证；G2因果研究需求已形成，尚未实现。B2独立接受有限离线数据增量，限制见研究报告。

实盘/账户/API密钥操作/额外付费/旧项目破坏禁止。没有跨对话后台守护运行保证。恢复先检查branch/status/HEAD/任务成果，不能把文档快照当远程已更新证据。

本轮源码与测试交付已本地提交：`c3c22258b94e6c1f8ded6a49ba951636bb54d681`，分支codex/m0-final-review，工作区提交时干净。其父提交a1e75cd为M0补证/授权登记；两者均未成功确认推送，禁止称远程CI已覆盖。本文后续记录提交只补状态，不修改业务源码。
