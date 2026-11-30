# B_HANDOVER：AI Quant Research Lab 开发交接

交接角色：B（开发执行方）。项目任务号：AQL-ENG-BOOTSTRAP-001。项目时间：2026-11-30。本文供迁移到 Codex 使用。文件和归档哈希在交接时从本机复核，远程 CI 结论来自已保存的 GitHub Actions 实际查询及运行记录。本文不构成阶段授权。

## 1. 运行入口与已实现架构

- 原工作区：`C:/Users/Administrator/Documents/ChatGPT/行情分析`。
- AQL 工程根：原工作区内的 `aql/`。GitHub 仓库根比工程根高一层，工作流中的运行目录为 `aql`。原工作区还有其他行情项目，不属于 AQL。
- 实现状态：G0 是工程骨架。主包及七个子包的八个 `__init__.py` 都是零字节。业务代码、CLI 命令、配置读取、校验服务和存储适配器均未实现。

```text
仓库根/
├── .gitattributes                        # GitHub 首次提交中包含，aql/docs/** -text
├── .github/workflows/aql-g0.yml
└── aql/
    ├── .env.example                       # AQL_ENV=development，无账户凭据
    ├── .gitignore                         # 忽略本机环境、缓存、构建和密钥文件
    ├── README.md
    ├── pyproject.toml
    ├── ci/check_g0_wheel.py
    ├── configs/                          # 空，G1 预留
    ├── schemas/aql_dm/0.1.1.2/           # 空，G2 预留
    ├── src/aql/
    │   ├── __init__.py
    │   ├── cli/__init__.py
    │   ├── common/__init__.py
    │   ├── contracts/__init__.py
    │   ├── core/__init__.py
    │   ├── provenance/__init__.py
    │   ├── storage/__init__.py
    │   └── validation/__init__.py
    ├── tests/{unit,contract,integration,fixtures}/  # 空
    └── docs/
        ├── G0实施与检查记录.md
        ├── G0遗留事项补充记录.md
        ├── AQL-GOV-G0-AUTH-20261130-001_对话转录.md
        ├── G0_CI实际运行记录.md           # 本地与交付包，晚于被测提交
        └── V1.0.2_文控复核提交/         # 正式基线、实施方案、审批与 SHA256SUMS.txt
```

`dist/aql-0.0.0-py3-none-any.whl` 本地生成并随完整工程 ZIP 附送。GitHub 被测提交没有跟踪 Wheel、虚拟环境或预留空目录。ZIP 显式保留六个预留空目录。根 `.gitattributes` 使文档原始字节不被 Git 换行转换，便于核验 SHA-256。

## 2. 核心模块及功能边界

| 模块 | G0 现状 | 已批准的后续设计 |
|---|---|---|
| `aql.common` | 空包 | 公共 ID、时钟、UTC、Decimal、规范化 |
| `aql.core` | 空包 | G1 拟提供 `config.py`、`logging.py`、`exceptions.py`、`runtime.py`。YAML、多环境及环境变量覆盖、UTC 日志/轮转、公共异常和运行上下文 |
| `aql.contracts` | 空包 | G2 公共 DTO、版本化字段清单、枚举和 Schema 注册。AQL-DM 已有 24 类正式对象，工程模型尚未实现 |
| `aql.validation` | 空包 | G2 计划 `basic.py`、`schema.py`、`relations.py`、`pipeline.py`。Validation Layer 1 为基础类型与字段，2 为 JSON Schema，3 为跨对象约束。和 AQL-DM L0～L4 数据域分开命名 |
| `aql.provenance` | 空包 | G2 AlgorithmRun、InputSnapshot Manifest 合同。固定输入版本、数据源、算法、参数和时间边界，区分清单指纹及规范内容指纹 |
| `aql.storage` | 空包 | G4 拟有 `protocols.py`、`memory.py`。精确版本读取、不可变追加、快照定位和逻辑事务 |
| `aql.cli` | 空包 | 后续授权后做命令入口和依赖装配 |
| `ci/check_g0_wheel.py` | 已实现 | 用标准库创建独立虚拟环境，离线安装唯一的 AQL Wheel，从已安装位置导入 8 个包，核验初始化文件、Python 元数据、无运行依赖和 `pip check` |
| `.github/workflows/aql-g0.yml` | 已实现和实跑 | Windows/Linux × CPython 3.10～3.13 的 8 项包检查 |

后续合同设计重点包括 UTC aware 时间与因果限制、`[valid_from, valid_to)`、Venue 三层一致性、不可变版本与跨 Run 隔离、事实与解释分离、TR-01 Swing 锚点和各阶段时间及 Primary Parent 关系约束。InputSnapshot 是追溯概念和工程 Manifest，未擅自增为 AQL-DM 第 25 类正式对象。TR-01 波段、TR-02 区间、TR-03A 边界、TR-03B 事件及结构解释、TR-04 研究验证均未开发。

## 3. 已完成的开发和审查历程

1. 核验 AQL-DM、TR-01、技术确认报告与文控记录。初期因缺正式规范和批准证据暂停。A 后续确认封面送审记载与实际批准状态分属不同记录，原规范字节保留。
2. V1.0 建立工程计划和四张表。V1.0.1 按 A、B2 的 R01～R06 定向修订，恢复 G0～G5 原职责，增加 TASK-02 设计、逐字段映射、三层校验命名、双指纹、Python 兼容策略和模型/Schema 一致性检查。字段核对覆盖 24 类对象、309 项具名最低字段、TR-01 的 21 个 Swing 字段及 12 个 Anchor 字段。未规定的字段结构、类型、可空性和枚举继续待审。
3. V1.0.2 经 R07、R08 及 R08-P01/P02 修订，确认现行与历史基线身份，补齐 G0 文件内容边界，修正包内相对链接、字段表文件名和授权表述。A 已批准 V1.0.2，B2 已通过方案最终技术复核。
4. A 在项目对话中签发 G0 授权 `AQL-GOV-G0-AUTH-20261130-001`。B 实施工程骨架、隔离环境、构建和导入检查。A、B2 在 Linux x86_64、CPython 3.13.5 独立复现基础验证。A 已确认 G0 基础技术复核通过。
5. 遗留工作 G0-R01～R04：补测 Windows CPython 3.10～3.12，新增 CI 脚本和矩阵，统一 README、实施记录、CI 与交付 ZIP 的 Wheel 路径。B2 独立核验第四轮完整 ZIP，并在 Linux 3.13.5 执行检查脚本成功。
6. 用户新建私有 GitHub 仓库并完成 Git Credential Manager 授权。B 从完整工程归档制作隔离的首次提交，推送 `main`。原工作区和其中其他项目未整体推送。GitHub Actions 8 项实际运行成功后，B 交付含 CI 证据的完整 ZIP。

## 4. Python 环境、构建与依赖

| 项目 | 配置或证据 |
|---|---|
| 包及版本 | `aql==0.0.0`，仅 G0 骨架版本。实施方案是 V1.0.2，不是包版本 |
| Python 元数据 | `requires-python = ">=3.10"`。实际矩阵覆盖 CPython 3.10～3.13，未声明其他解释器已验证 |
| 本地首测 | Windows AMD64，CPython 3.13.5，基础解释器 `C:/ProgramData/anaconda3/python.exe`，项目隔离环境 `aql/.venv` |
| 本地补测 | Windows AMD64，CPython 3.10.22、3.11.18、3.12.16。解释器保存在本地忽略目录，迁移时按需重建 |
| 构建 | `setuptools.build_meta`，声明 `setuptools>=61` 和 `wheel`。本地已用 setuptools 72.1.0、wheel 0.45.1 实测。这些是实测版本，不是锁定版本 |
| 运行时 | 无第三方依赖、无锁文件、无功能入口点。src 布局，`include = ["aql", "aql.*"]`，`namespaces = false` |
| CI 工具 | `actions/checkout@v4`、`actions/setup-python@v5`。准备构建工具步骤联网，构建和 Wheel 安装使用 `--no-index` |

在 `aql/` 下，用已有 setuptools 与 wheel 的目标 Python 执行：

```text
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .
python -B ci/check_g0_wheel.py
```

`dist/` 需要恰有一个 `aql-*.whl`。检查脚本自行创建并清理独立环境。最终路径统一为 `dist/aql-0.0.0-py3-none-any.whl`。早期本地 `.venv/g0-wheels/` 是历史检查路径。

## 5. 私有 GitHub 仓库及 CI 证据

- 仓库：[xiaxia1234/automated_trading](https://github.com/xiaxia1234/automated_trading)，私有。HTTPS Git 地址为 `https://github.com/xiaxia1234/automated_trading.git`。
- 已核实推送的是 `main`，被测提交为 `ba6c11726c845fc803f3191b6705caae8ebbde23`。没有记录其他交付分支或 Git 标签。迁移时以该提交和指定归档核对。
- [GitHub Actions 运行 #1，ID 46348708663](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663)。GitHub API 实际返回 `completed/success`，八项任务全部成功。私有日志需要有相应仓库访问权限。
- 本机证据：`aql/docs/G0_CI实际运行记录.md`。此前 `G0遗留事项补充记录.md` 中「CI 未运行」是历史状态，由后续实际运行记录更新。

| CPython | Windows，`windows-latest` | Linux，`ubuntu-latest` |
|---|---|---|
| 3.10 | [通过，141617005897](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005897) | [通过，141617005344](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005344) |
| 3.11 | [通过，141617005627](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005627) | [通过，141617005725](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005725) |
| 3.12 | [通过，141617005698](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005698) | [通过，141617005570](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005570) |
| 3.13 | [通过，141617005493](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005493) | [通过，141617005724](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005724) |

每个组合覆盖构建 Wheel、独立环境离线安装、已安装位置的 8 个导入、空初始化文件、Python 元数据和 `pip check`。Linux 3.10～3.12 的补测证据来自实际 GitHub Actions。CI 的小版本和 runner 详情以原始任务日志为准，不把本地小版本当作 CI 小版本。目标 Linux 服务器发行版和 CPU 架构未确认，未在目标服务器实测。未验证 3.14+、ARM、生产环境、行情接入、策略、合同或数据库。

## 6. G0 交付、版本和哈希

目录 `docs/` 指原工作区顶层的归档目录。

| 归档 | SHA-256 |
|---|---|
| `AQL_G0_完整工程复核_含CI证据.zip` | `d163c05375189e17e56a63a42ccded0f6db997ff8b29467d05777d0855667acc` |
| `AQL_G0_完整工程复核_第四轮.zip` | `d5d316096a31c9426b03beb334f957108841e651c5f8358765629a0f8225b112` |
| `AQL_G0_完整工程复核.zip` | `d56bee75fbe4ac50625627ba026d880198ee9e4bbc3ca6e56da59ac16f83e772` |
| `AQL工程搭建实施方案_V1.0.2_文控复核提交.zip` | `413e57ae4100535e4d82d7628fd8cb70a4a65ba9720444ce9278e65e62c507f0` |
| `AQL工程搭建实施方案_V1.0.2_R07-R08交付包.zip` | `5e835f156206566f6ddce179ce8963ac6a331be82d45b50322f8b8d56f5a5872` |

迁移优先使用含 CI 证据的完整 ZIP：38 个条目（32 文件、6 空目录），含 CI 报告、Wheel 和 `.gitattributes`。第四轮 ZIP 有 30 文件、6 空目录。文控复核 ZIP 有 11 个文件，清单覆盖其中 10 个，它不含工程源码。Wheel 实测交付文件 SHA-256 为 `200a1b50f73e898bb6781fea41c9c6528a23cd7a5d2e6ea43712b20e92d1a106`，重建时不要求 Wheel ZIP 字节跨构建完全一致。

| 正式或历史文件 | 身份及 SHA-256 |
|---|---|
| `AI_Quant_Research_Lab_跨模块基础数据模型_V0.1.1.2_文控修订版.md` | AQL-DM V0.1 的现行基线，文件版本 V0.1.1.2，`6e6566d7cc69bec4954480d20f738163ef09c425121739bfeaac0788eda62d79` |
| `AQL-DM_V0.1.1.2.md` | 原始历史审批文件副本，`86797801d8915cc394d993e73a5a5f6a61cfc8765e0ce0db95ec91c8a7ed0fae` |
| `TR-01_V1.2.1.1.md` | 正式 TR-01 基线，`79e6e367fb62c368731299d8d3a088fa58b53a4fd209f04dfc375b13b86afcd4` |
| `AQL工程搭建实施方案_V1.0.2.md` | 以 `V1.0.2_文控复核提交/` 中的批准版为准，`173cacb9e8fc2e3e2e3187cf332119d3a92fc18763205b98098e9ecadfff09ea`。同名早期候选件另保留，不能代替批准版 |
| `AQL正式字段映射核对表_V1.0.1.md` | V1.0.2 随附原样，`62b3f1c428ea1acec28b71dd6b4fddee68115ead6b5ae895abb16b3b0bdd3034` |

AQL-DM 和 TR-01 正式生效日期为 2026-11-29。原 A 审批记录编号为 `AQL-GOV-APPROVAL-20261129-001`。AQL-DM 现行/历史文件身份以 A 的 `AQL-GOV-BASELINE-SUPPLEMENT-20261130-001` 衔接决定为准。该规范治理决定与 G0 启动授权是不同文件。

## 7. 已知问题、修复及技术债务

- 初始 V1.0 曾重排 G0～G5，并对正式字段使用简写或仅作摘要。V1.0.1 已恢复任务书顺序并补充字段级证据。正式规范未定义的字段子结构仍需审批。
- 早期 V1.0.2 ZIP 的字段表文件名带额外后缀，导致正文相对链接找不到。最小文控修订包统一了文件名，正式规范原件随包提供，并纠正旧阶段授权文字。
- 首轮 README 与实施记录使用不同安装流程和 Wheel 路径。G0-R04 已统一为 `dist/`。B2 第四轮已独立核对实际 ZIP 路径。
- Windows 沙箱中，3.10 首次检查的临时环境创建失败，改用 `dist/` 内短临时目录后通过。3.11 构建曾遇 WinError 206，使用工作区短临时路径后 3.11 和 3.12 通过。这些是本地运行环境问题，未观察到对应的 G0 包故障。
- Git 单独检出不会恢复空目录。完整工程 ZIP 保留六个目录项。未引入 `.gitkeep`。需要以后持久化空目录时，由 A、B2 确认处理方式。
- 构建依赖没有锁定。实际 Actions 使用浮动 runner 和解释器补丁版本，运行证据绑定提交、运行编号和任务日志。审计需要精确补丁版本时查原始日志。
- 尚无独立签发的 G0 授权文件原件。现有对话转录不是独立原件。不得重签成历史原件或补造。TASK-02 原任务书的八类异常原称尚待核对。以上均已对 A、B2 披露。

## 8. 尚未完成事项与阶段门禁

| 阶段 | 正式职责与交接状态 |
|---|---|
| G0 | 工程目录和 Python 包结构。实现、基础技术复核及 8 项实际 CI 已完成，G0 最终技术复核、授权链核实和 A 最终验收仍待落实 |
| G1 | 配置、日志、异常、运行管理。未启动且未授权。对应工作开展前核对 TASK-02 八类异常名称 |
| G2 | 公共模型与 Schema。未启动。Schema 冻结前提交字段原子子结构、类型、可空性和完整枚举，由 A 审批 |
| G3 | 核心数据合同测试。未启动。现有 CI 只覆盖 G0。未来测试含 UTC/因果、Venue、不可变性、Manifest，以及 Primary Parent 自关联、循环、重叠、原子切换和候选转正 |
| G4 | 存储抽象与技术评估。未启动 |
| G5 | 完整交付与验收。未启动 |

A 需按原始项目对话核实 `AQL-GOV-G0-AUTH-20261130-001`。独立原件找不到时由 A 出具授权链核实或缺失处理决定。B2 按实际 CI 和授权链出具最终复核意见，A 之后才签署最终验收。G0 验收不会自动启动 G1，须等待 A 的单独授权。生产行情、TR 业务算法、数据库物理设计和真实账户交易均不属于当前权限。

## 9. 协作与迁移操作规则

- A 是项目经理，控制阶段范围、正式规范身份、授权与最终验收。B2 是技术负责人，独立复核文件、源码与实测证据，不能替代 A 的审批。B 是开发执行方，发现歧义或约束漏洞应记录并提交审核，按获批方案最小修改。
- 每轮汇报明确发送人、接收人、抄送和是否需要转发。用户负责转发。本机路径不是跨窗口附件，交付给 A 或 B2 时用实际 ZIP 或获准访问的私有仓库。
- 开发交付写明任务、改动文件、实际验证及未验证范围、偏差和待办。计划、手工复现、实际 CI 必须清楚区分。报告可复核地标记提交、run ID、任务日志及 SHA-256。
- Codex 接手时先核对指定 GitHub 提交与含 CI 证据 ZIP，按需用项目账号授权。GitHub 凭据由本机凭据管理器持有，不写进文件或交接消息。需要 G1 时先确认 A 的独立授权。

