# B/CTO 技术复核报告 V1.0

2026-11-30；本轮b_m0_review实际只读发现由A整理，测试由A执行并标明，不冒称B已执行所有新检查。

M0起点：根目录/配置/CI/包元数据可读；原manifest41项源/副本hash匹配，但3份handover确实不在清单。Git默认对中文路径输出引号+八进制序列，原scanner以splitlines+is_file处理，造成中文文件跳过。测试仅包版本号不能证明业务。

A按B意见执行M0修复：NUL二进制文件名枚举，枚举/读取异常返回非零；manifest覆盖sources+handovers，补充已知Downloads资料。75项源/副本hash一致。新增3项安全回归、2项迁移破坏/覆盖测试，加原版本smoke共6项pytest通过；Ruff新检查通过；新独立.venv依赖audit无已知漏洞，editable本项目按声明跳过。

限制：以上是本地Windows Python3.13实测，不代替本轮待跑CI，也不证明用户目标Linux部署、全部秘密识别或业务功能完成。manifest hash证明字节完整性，不证明原始授权真实性或资料具有V2规范效力。归档8个空__init__是历史真实空壳，不算缺陷修成业务代码。

G1实现由B另交代码和测试；M0专业复核最终范围仅工程基础与归档。代码变更跨角色检查和CI结果应随Git提交记录，不把旧Run#5套到新代码。

## B对M0修复的后续只读复核

b_m0_review在G1 CLI交付后再次读取A修复：确认manifest75项包含3份handover；scanner使用-z/字节路径解码修正中文遗漏；安全/迁移回归位于其实际执行的全套23项/15子测试通过结果内。B未提交Git。A独立复跑同样23项/15子测通过，原始输出见docs/evidence/g1。故不再只是待B复核建议。
