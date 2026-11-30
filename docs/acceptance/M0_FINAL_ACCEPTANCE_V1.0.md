# AQL V2-M0 最终验收报告 V1.0

日期：2026-11-30。编制 A（CEO）；技术复核 B（CTO）；研究复核 B2（CRO）。

**A 内部结论：有条件通过，提交用户最终验收。** 仅就独立工作区、复制迁移和基础工程核验通过；main 服务器端保护不满足，不能写成全部授权项无偏差通过。用户尚未签署 M0 最终验收；新授权允许证据登记后继续 G1，二者不混同。

## 核查范围与实际证据

核查起点本地及远程 main：6448e68c40014d70b81d5e7619bee3eefe4a092d；工作区干净。Git根为 C:/Users/Administrator/Documents/AI_Quant_Research_Lab；HTTPS origin 指向 xiaxia1234/AI_Quant_Research_Lab，独立根提交85d81494c48a2bab6f44c75fc93cb18411d06dc9，无旧仓库历史父链。

Run #5： https://github.com/xiaxia1234/AI_Quant_Research_Lab/actions/runs/46387211435 。本轮重新读取原始 jobs，3.11/3.12/3.13/3.14所有依赖安装、Ruff、pytest、构建、pip-audit和敏感文件扫描步骤均success。仅包导入测试，不证明业务实现；本轮安全修复本地回归通过，因GitHub网络故障仍需新CI验证，不借用Run #5覆盖新代码。

## 正式 M0 授权逐项核查

| 授权项 | 结论 | 证据/偏差 |
|---|---|---|
| M0-01 独立目录/结构/README/gitignore | 基础结构通过，配置示例已补 | pyproject/src/tests/ci/docs俱在；configs/example.json与G1离线运行手册本轮已补；不将旧归档.env示例算作V2配置 |
| M0-02 Git初始化/HTTPS/main/首推 | 通过 | 根目录及origin核验，Git/GCM实测首推成功，本地远程main一致；未重制旧历史 |
| M0-03 盘点/复制/哈希 | 本轮补证后有条件通过 | 41旧条目+3 handover+31 Downloads历史文件=75；源/副本哈希全匹配；完整G0 ZIP缺失如实保留，未宣称全机器资料全覆盖 |
| M0-04 CI/构建/测试/依赖审计 | 基础CI通过，安全漏检本轮修复待新CI | Run #5实际成功；UTF8路径扫描及manifest覆盖追加回归；测试尚不含业务 |
| main保护/用户最终PR审查 | 保护未满足；流程登记 | protected=false、rulesets403；保持私有不付费。功能分支交付PR由用户终审，不自我批准 |
| 旧项目保护 | 有限证据支持，非全盘前后证明 | 旧目录不执行写/Git操作；迁移源文件哈希核对；无事前全目录快照 |
| 真实账户与阶段边界 | 本轮M0无业务越权 | 新完整版授权登记后允许G1，旧报告的未授权状态仅为当时事实 |

## 修复与复核

本轮实际发现handover漏清单、Downloads资料未盘点、中文路径敏感扫描漏检；修复并增加可执行校验与回归。归档文档不清理空白、不改正文，Git设置-text/-eol保证原字节。B技术意见与B2研究意见单列，A不代替专业复核。

## 遗留与最终决定

详见 M0_OPEN_ITEMS_V1.0.md。H01/H02/H03/H04不阻断有当前用户授权的独立M0核验，但限制历史可重现性、异常旧名称映射和目标服务器声明。H05分支保护是明确治理偏差，需用户接受保留风险或另行授权付费升级；团队不得自行声称服务器保护已达标。

最终文件/源码/测试的新提交和CI证据记录在 docs/operations/checkpoint/CURRENT_STATUS.md 及对应Git远程记录；本报告保留核查起点，不把未来测试写为已完成。G1依据AQL-V2-AUTO-20261130-001推进，不构成M0已获用户终验。
