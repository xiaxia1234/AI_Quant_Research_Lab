# AQL V2-M0 实施报告

**报告日期：** 2026-11-30
**授权依据：** AQL-V2-AUTH-20261130-001
**实施范围：** V2-M0（新工作区、独立 Git/GitHub、历史资料迁移治理、基础 CI）
**阶段状态：** M0 实施项已完成并提交用户最终审查；G1 未授权、未启动。

## 1. 执行结论

已在正式指定的新路径建立独立 AQL V2 Python 脚手架和 Git 工作树，使用 HTTPS 成功连接新私有 GitHub 仓库并推送 `main`。历史资料以复制方式归档，41 个来源文件及副本均有 SHA-256 对照。CI 最终结果为 Python 3.11、3.12、3.13、3.14 四个 job 全部通过。

**尚未满足的治理项：** GitHub `main` 当前未启用服务器端分支保护。当前私有仓库套餐不支持 rulesets；保护 API 对 ruleset 返回 403“Upgrade to GitHub Pro or make this repository public”。保持仓库私有，不改为公开。该项需用户决定是否升级套餐；在此之前，PR 审查要求只能作为协作流程约定，不能被 GitHub 强制执行。此限制不影响已完成的本地/远程连接和 CI。

## 2. 工作区与目录

- 本地根目录：`C:\Users\Administrator\Documents\AI_Quant_Research_Lab`
- Git 根目录：与上述新项目目录完全一致。
- Python 项目：`pyproject.toml` + `src/aql/`。
- 测试：`tests/unit/`。
- CI：`.github/workflows/ci.yml`。
- 安全启发式扫描：`ci/check_sensitive_files.py`。
- 架构基线：`docs/architecture/PRODUCT_ARCHITECTURE.md`。
- 历史迁移记录：`docs/migration/`，含 handovers、legacy 源资料、Wheel、CSV 哈希清单和状态缺口说明。
- 当前受版本管理文件：57 个（含本报告）。迁移副本：41 个来源/目标配对，全部 SHA-256 一致。

G0 完整 ZIP 在旧项目检查路径中缺失，未重建。`B_HANDOVER.md` 按发现原件复制（15,932 字节），其相对早先所述大小的完整性未知。R03 原始授权、TASK-02 原始任务书及目标 Linux 运行验证仍是历史证据缺口。

## 3. Git 与 GitHub 验证

- 仓库：`https://github.com/xiaxia1234/AI_Quant_Research_Lab.git`（Private）。
- 默认分支：`main`。
- HTTPS + Git Credential Manager 推送成功；未将凭证写入 URL、配置或文件。
- `main` HEAD：`7e33a92f14f523155a4751f6efd587c8bd67e1c1`（安全依赖 CI 修复提交）。
- GitHub `main` 与本地 `HEAD` SHA 完全相同；已配置 upstream `origin/main`。
- 初始提交：`85d81494c48a2bab6f44c75fc93cb18411d06dc9`。未移植旧仓库历史。
- 已提交的后续修复：`6095290e8911585dec4e09b8a5717d64fb9e8581`、`8dd1b69a535a9eb9a07984b25e7c36545d4ae161`、`7e33a92f14f523155a4751f6efd587c8bd67e1c1`。
- 最终验证时工作区干净，`main` 跟踪 `origin/main`。
- 初始 commit 未签名；GitHub 将其关联到仓库所有者账号。签名提交尚未配置。

## 4. 历史迁移与旧项目保护

- 原件保留在原路径；本次只用复制方式迁移，没有对旧项目发出写入、删除、移动或 Git 操作。
- `docs/migration/MIGRATION_MANIFEST.csv` 记录来源路径、文件名、原件 SHA-256、副本 SHA-256、目标路径、字节数和核验状态。提交前还核对了暂存区 Git blob 与原件逐字节一致。
- 已归档旧 G0 文档、V1.0.2 文控包及其校验清单、历史 CI/实施/验收记录、G1 规划与恢复机制文档、旧脚手架源文件、旧 G0 Wheel、A/B/B2 handover。
- `.venv`、构建缓存、临时文件及不完整旧 Git 元数据未复制。
- 对迁移清单列出的 41 个源文件再次读取核验，源文件仍匹配记录哈希。旧 `aql` 路径本身不是 Git 工作树，因此不能用 Git status 证明整个旧目录的前后状态；但本次没有对该目录执行写命令。
- 历史 G0 结论只适用于旧工程；不自动构成 V2 架构验收。G1 方案和交接材料均作为历史资料保留，不是 V2 已批准规范。

## 5. CI 与本地验证

代码与依赖配置的最终 GitHub Actions： [run #4 — success](https://github.com/xiaxia1234/AI_Quant_Research_Lab/actions/runs/46384231906)

四个 Python job 均通过：依赖安装、Ruff（只检查 V2 活动脚手架，不改写历史快照）、pytest、Python wheel 构建、pip-audit、敏感文件启发式扫描。`pip-audit` 检查第三方环境包并跳过本地 editable 项目本身。测试仅验证 V2 包可导入和版本号；这不是任何量化业务功能的验证。

本地可用旧环境完成包导入 smoke check、安全启发式扫描和 Python 编译检查。该环境缺少 pytest/ruff/pip-audit，且其中 `build` 模块不可执行，因此不报告本地完整测试/构建通过；正式 CI 已完成相应检查。

首轮 CI 暴露并修复了三个问题：Ruff 扫描历史原文、扫描器格式、pytest/setuptools 已披露漏洞版本及 editable 项目审计方式。最终 run #4 对修复后的依赖和活动代码全部通过。

敏感信息检查是仓库自有启发式文件名/模式扫描，不等同 GitHub Advanced Security 或专用 secret-scanning 服务；不宣称覆盖所有凭证形式。

## 6. 工程实现边界

本次只建立 V2 项目骨架、包元数据、最小包版本测试、架构边界说明、迁移归档、CI 和安全初筛。`src/aql/` 不包含行情接入、威科夫/波浪算法、策略、回测、风控、模拟交易或实盘交易实现。所有这些仍属于未来授权阶段。

研究与执行边界已在架构文档中规定：研究只输出带证据和时间可用性的结构化观察；策略形成候选意图；独立风险门控批准后执行网关才可接收；Paper/Live 隔离，Live 默认关闭并需用户单独授权。

## 7. 保留事项及用户决定

1. 是否升级 GitHub 方案以支持私有仓库 `main` 分支规则，或接受暂时没有服务器端保护。
2. 是否要求配置签名提交（当前提交未签名）。
3. 旧项目遗留证据缺口仍保留：R03 原始授权、TASK-02 原件、完整 G0 ZIP、目标 Linux 验证。
4. 是否把本次 M0 实施结果作为 V2 的治理基线；须由用户最终审查。
5. **G1 仍须单独授权；本报告及首次 push 均不构成 G1 授权。**

## 8. 旧项目与交易安全声明

旧本地项目和旧 GitHub 仓库未被初始化、重写、迁移历史或推送。新仓库中未配置交易所 API。没有调用行情/交易所 API，没有生成订单，没有执行真实交易。
