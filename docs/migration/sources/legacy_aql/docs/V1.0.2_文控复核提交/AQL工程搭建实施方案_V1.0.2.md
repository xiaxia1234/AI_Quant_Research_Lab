# AQL 工程搭建实施方案 V1.0.2

任务编号 AQL-ENG-BOOTSTRAP-001。2026-11-30 按 R07、R08 定向修订，提交 B2 定向技术复核及 A 最终确认。**G0 尚未获得启动授权。**

依据：AQL-DM V0.1 现行正式基线文件 **`AI_Quant_Research_Lab_跨模块基础数据模型_V0.1.1.2_文控修订版.md`**，文件版本 V0.1.1.2，SHA-256：`6e6566d7cc69bec4954480d20f738163ef09c425121739bfeaac0788eda62d79`；TR-01 V1.2.1.1，SHA-256：`79e6e367fb62c368731299d8d3a088fa58b53a4fd209f04dfc375b13b86afcd4`。AQL-DM 原始历史审批基线文件 SHA-256：`86797801d8915cc394d993e73a5a5f6a61cfc8765e0ce0db95ec91c8a7ed0fae`，继续作为历史审批基线记录保留，不得覆盖或删除。AQL-DM 文件身份以 A 的[《AQL-DM V0.1 正式基线身份衔接决定》](AQL-DM正式基线身份衔接决定.md)（`AQL-GOV-BASELINE-SUPPLEMENT-20261130-001`）为准。以下外部规范原件随包附于方案同目录，按相对路径引用。现行规范见 [AQL-DM V0.1.1.2 文控修订版](AI_Quant_Research_Lab_跨模块基础数据模型_V0.1.1.2_文控修订版.md) 和 [TR-01 V1.2.1.1](TR-01_V1.2.1.1.md)。本次仅修订 R07、R08，不修改任何正式规范技术内容。

## 1. 对任务书的理解

当前只交付工程方案，建立合同代码化、模块边界、校验、输入追溯、测试和存储抽象路线。AQL-DM 与 TR-01 已由 A 批准生效；本方案不得改动其规则。当前未授权 G0、数据库物理设计、完整 TR-01～TR-04 算法、真实账户连接或实盘功能。本实施方案经 A 最终批准后，G0 仍须取得 A 单独书面启动授权。阶段依据为 B2 复核逐项转录的原任务书 G0～G5 定义和 TASK-02 要求，以及 A 的定向修改通知。工作区尚未取得任务书原件，八类异常的原称待与原件核对。

## 2. 最终建议工程目录

    aql/
    ├── .gitignore
    ├── .env.example
    ├── pyproject.toml
    ├── README.md
    ├── docs/
    │   ├── 工程方案、差异报告与正式字段映射
    │   └── 正式规范与项目治理记录
    ├── configs/                         # G0 仅建目录；配置功能属于 G1
    ├── schemas/aql_dm/0.1.1.2/          # G0 仅建目录；Schema 属于 G2
    ├── src/aql/
    │   ├── __init__.py                  # 空包初始化文件
    │   ├── common/
    │   │   └── __init__.py
    │   ├── core/
    │   │   └── __init__.py              # config/logging/exceptions/runtime 实现属于 G1
    │   ├── contracts/
    │   │   └── __init__.py              # 公共 DTO/合同实现属于 G2
    │   ├── validation/
    │   │   └── __init__.py              # 三层校验实现属于 G2
    │   ├── provenance/
    │   │   └── __init__.py              # Snapshot/Manifest 合同实现属于 G2
    │   ├── storage/
    │   │   └── __init__.py              # 存储端口/适配器实现属于 G4
    │   └── cli/
    │       └── __init__.py              # 后续获批阶段再实现命令功能
    └── tests/
        ├── unit/
        ├── contract/
        ├── integration/
        └── fixtures/

**G0 的边界：** 只建立上述目录、最小 Python 包骨架、基础项目元数据与基础运行环境，并执行安装和导入检查。G0 中的 `__init__.py` 仅为空文件（或仅含包说明文档字符串），不得包含业务逻辑、配置加载、日志初始化、异常体系、Run 管理、DTO、Schema、校验器、Snapshot/Manifest 处理、存储接口或适配器。G0 不创建或实现 `core/config.py`、`core/logging.py`、`core/exceptions.py`、`core/runtime.py`、DTO、Schema、验证和存储功能文件。

`.gitignore` 在 G0 提供基础忽略规则，至少覆盖 `.env`、`.env.*`（保留 `.env.example`）、虚拟环境、Python 缓存、测试/覆盖率缓存、构建产物及本地 IDE 文件。`.env.example` 仅提供非敏感环境变量名称和安全示例值（例如 `AQL_ENV=development`）；不得包含真实密钥、令牌、账户信息或可用凭证，也不实现环境加载功能。`pyproject.toml` 仅包含构建后端、项目元数据、Python 兼容声明和安装所需的最小包发现配置；G0 不安装或实现 G1/G2 的功能依赖。

G1 起逐阶段落地相应功能文件。目录预建不代表对应阶段功能已经实现或验收。行情接入与研究算法目录由以后获批的任务安排。

### G0 最小文件内容约定（仅工程骨架）

以下内容用于明确 G0 所创建文件的最小边界，不代表开始 G0 实施。实际创建仍须等待 A 书面授权。

**`.gitignore` 最低规则：**

```gitignore
# Secrets and local environment
.env
.env.*
!.env.example

# Python runtime/cache
__pycache__/
*.py[cod]
*.pyo
*.pyd
.Python

# Virtual environments
.venv/
venv/
env/
ENV/

# Test and coverage artifacts
.pytest_cache/
.coverage
.coverage.*
htmlcov/

# Build/package artifacts
build/
dist/
*.egg-info/

# Local editor and OS files
.vscode/
.idea/
.DS_Store
Thumbs.db
```

**`.env.example` 最低内容：**

```dotenv
# Non-secret local environment selector only; no credentials belong here.
AQL_ENV=development
```

**Python 子包 `__init__.py`：** `src/aql/__init__.py`、`common/__init__.py`、`core/__init__.py`、`contracts/__init__.py`、`validation/__init__.py`、`provenance/__init__.py`、`storage/__init__.py`、`cli/__init__.py` 均创建为空文件，或仅含一行包说明 docstring。不得在初始化文件中导入后续模块、触发 I/O、读取配置、初始化日志或执行注册。

**`pyproject.toml`：** G0 只写入项目名称/版本/描述、`requires-python`、构建后端及最小包发现配置；不添加 G1/G2 运行依赖，不配置功能入口点，不生成锁文件。具体 Python 兼容范围沿用本方案 §3 已审查的下限，部署环境待 G0 授权前确认。

**`README.md`：** 只说明项目用途、目录概览、Python 环境前提、基础安装/导入检查入口和当前阶段边界；不描述尚未实现的功能为已可用。

### 2.1 TASK-02 配置、日志、异常和运行管理（G1）

**配置。** 由 `core.config` 用安全 YAML 解析器读取 base.yaml 和明确选择的 development、test 或 production 配置，优先级依次递增为基础配置、环境文件、`AQL__` 环境变量。环境选择由启动参数或 `AQL_ENV` 明确提供，两者冲突则拒绝启动。按声明字段类型解析环境变量，拒绝重复 YAML 键、未知键和非法类型。密钥由运行环境注入，日志与已脱敏的配置摘要只保留非敏感内容。文件路径基于显式配置根目录解析，Windows 与 Linux 遵循同一规则。

**日志。** `core.logging` 使用标准库 logging 在组合根一次初始化。时间格式为 UTC RFC 3339。每条记录包含级别、模块、消息和 `algorithm_run_id`（Run 外为空）。异常日志包含错误代码和经脱敏的上下文，必要时记录堆栈。使用标准库按大小轮转，大小与保留数由配置控制。多进程部署时每进程独立文件或由单写入器汇集。配置/日志自身初始化错误以启动退出码和标准错误回报。

**公共异常。** `core.exceptions` 统一基类、稳定错误码、因果链和结构化上下文。下表是八类责任边界的实现提议。任务书原件缺失，类名和正式分类对应关系待 A 对照 TASK-02 确认。

| 建议类名 | 责任边界 |
|---|---|
| ConfigurationError | 配置文件、环境和参数配置不可用 |
| DataSourceError | 来源读取失败、缺少输入或内容无法解析 |
| FieldValidationError | Validation Layer 1 字段错误 |
| SchemaValidationError | Validation Layer 2 文档结构或 Schema 错误 |
| ContractConstraintError | Validation Layer 3 关系、时间、版本、Venue 或追溯约束错误 |
| DataQualityError | 数据质量不满足声明用途，须拒绝或隔离 |
| StorageError | 读写、事务、可用性或存储完整性错误 |
| RunExecutionError | 运行失败和非法状态转换 |

**运行上下文。** `core.runtime` 在 G1 提供运行作用域、UTC 时钟接口、Run ID、关联 ID、状态演进和上下文注入。用 `contextvars` 管理当前 Run，进入/退出时恢复前一上下文，任务和线程边界显式传递。Runtime 持有运行级状态，不直接导入公共模型。G2 将此上下文映射为 AlgorithmRun 合同。配置、日志、八类异常和上下文的专项验收见 §7。

## 3. 技术栈及依赖建议（强制设计表 4）

**Python 兼容下限为 CPython 3.10。** 任务书的 3.10+ 要求继续适用。建议受支持的本地和服务器部署统一采用 CPython 3.13。它仍在上游安全维护期，可用同一解释器分支配合受维护的系统发行包或运行镜像。3.10 已在 2026-10-01 结束上游维护，保留作最低版本兼容性验收，不作为部署建议。如需取消 3.10 兼容，提交 A 批准任务书变更。支持状态来源：[Python Developer’s Guide](https://devguide.python.org/versions/)。

| 依赖 | 候选范围（待环境确认） | 用途及选择理由 | 替代方案 | 工程复杂度 |
|---|---|---|---|---|
| CPython | 兼容 `>=3.10`，已规划 CI 覆盖 3.10～3.13，部署推荐 3.13 | 保持任务书兼容下限，同一本地/服务器运行分支 | 改最低版本需 A 授权 | 低 |
| PyYAML | `>=6.0.2,<7` | G1 必需，支持安全 YAML 解析和自定义重复键检查 | ruamel.yaml，保留格式时再评估 | 低 |
| Pydantic | `>=2.10,<3` | G2 严格字段校验，支持类型化 Python DTO | dataclasses 配合独立字段检查 | 中 |
| jsonschema | `>=4.23,<5` | G2 独立执行 Draft 2020-12 结构验证 | 换用实现同一 draft 的验证器 | 低 |
| pytest | `>=8.3,<9` | G3 合同测试，支持数据驱动用例与 fixtures | unittest | 低 |
| Hypothesis | `>=6.120,<7`，可选 | G3 补充时态关系、排序与规范化性质测试 | pytest 参数化覆盖边界 | 中 |

候选版本参考项目发行说明：[PyYAML](https://pypi.org/project/PyYAML/)、[Pydantic](https://pypi.org/project/pydantic/)、[jsonschema](https://pypi.org/project/jsonschema/)、[pytest 8.4.2](https://pypi.org/project/pytest/8.4.2/)、[Hypothesis 6.135.9](https://pypi.org/project/hypothesis/6.135.9/)。版本区间仅供环境验证。若其中较新版本不兼容 3.10，解析器须选取对应解释器可用的版本，并以行为一致性通过验收。

| 环境 | 计划 | 兼容验证 |
|---|---|---|
| 本地 Windows x64 | CPython 3.13，项目独立 `.venv` | 路径、UTF-8、配置覆盖、UTC 日志、轮转及合同测试 |
| 服务器 Linux | 建议 CPython 3.13，目标发行版与 CPU 架构待确认，以隔离环境或镜像运行 | 用与目标环境一致的架构核对依赖轮子、安装及运行权限 |
| CI Windows / Linux | 两端均跑 3.10 和 3.13，Linux 另跑 3.11、3.12 | G0 运行安装与导入检查，G3 执行完整合同测试。新 Python 分支纳入前补兼容验证 |

公共实现使用 Python 3.10 可用的语言和标准库 API，使用 `timezone.utc` 和 `str, Enum`，不依赖 3.11+ 的 `datetime.UTC`、`StrEnum` 或 3.14 的 `uuid.uuid7`。ID 选择标准库 UUIDv4 作为符合规范的等价全局唯一 ID 候选。在确认本地、服务器和 CI 解释器、操作系统及架构前，不冻结直接依赖、传递依赖或锁文件。

## 4. 公共数据模型代码化方案

### 4.1 字段定义的唯一工程来源

AQL-DM 和 TR-01 继续作为规范权威。G2 将本方案的逐字段映射与 A 批准的补充决议落实为一份版本化字段定义清单。它是 Python 对象与 JSON Schema 的共同工程输入。每字段记录名称、Python 与 JSON 表示、是否必填、能否为空、默认规则、格式、取值、引用目标和来源章节。Pydantic 模型与 Draft 2020-12 Schema 从同一清单导出或逐项核对。算法条件和跨对象规则由 Validation Layer 3 实现并引用同一约束来源。未定字段保持待审，资料不足时不得冻结对应 Schema。

### 4.2 对象映射表（强制设计表 1）

[附录 B《正式字段映射核对表 V1.0.1》](AQL正式字段映射核对表_V1.0.1.md) 是本方案组成部分。按 AQL-DM §3.1 的 24 个对象列出正式字段原名、Python 属性及类型、必填和可空条件、Schema 属性路径、约束、引用、规范来源与校验层级。对象类型、记录版本、序号分别建模。任何未由正式规范规定的原子类型、可空性、枚举全集或引用载体均标待 A 审核。

Swing 映射覆盖 TR-01 §16.1 最低字段，并附 §16.2 的 Anchor 字段。保留候选、识别、确认和失效各自的时间语义及三种锚点角色。跨模块字段应使用已批准的精确版本引用。支持或反对证据、事实、解释及结构有关字段同时核对 TR-01 §26.2～§26.4，旧名只在已批准的迁移入口读取。

### 4.3 InputSnapshot 定位

InputSnapshot 沿用 AQL-DM §10.1、§10.7、§11.4 的快照语义。工程实现使用版本化 Manifest。Pivot 与 TradingRange 保留 `input_data_snapshot_id`，AlgorithmRun、Swing 和 Event Fact 保留 `input_snapshot_id`，相应字段均解析同一快照标识体系。内部适配器承担命名差异。字段全集、构建和复现约定见 §6。

## 5. Schema 与三层校验实现方案

| 校验层名称 | 职责 | 实现位置与顺序 | 失败处理 |
|---|---|---|---|
| Validation Layer 1 | 单字段基础类型、必填、域、允许空值和时间是否带时区 | `validation/basic.py` 与 Pydantic strict，先执行 | FieldValidationError，返回正式字段路径 |
| Validation Layer 2 | Draft 2020-12 文档结构、版本、属性、嵌套、条件必填和结构组合 | `validation/schema.py`，加载冻结 schema，显式启用适用格式检查 | SchemaValidationError，返回 JSON Pointer。无效 Schema 经元 Schema 校验拒绝发布 |
| Validation Layer 3 | 精确版本引用、Venue 三层一致、时间因果、有效区间和关系图、不可变性、跨 Run 隔离 | `validation/relations.py`，前两层成功后，经只读引用视图验证并在提交边界复核 | ContractConstraintError，整组拒绝或按规则隔离，不发布输入 |

固定顺序为 Validation Layer 1 → 2 → 3。AQL-DM 的 L0～L4 表示五个逻辑数据域。基础层解析时保留原有键、显式 null 和缺省状态，结构层校验原始传输语义或无损的等价表示，防止未知属性被丢弃和默认值掩盖缺项。禁止用类型宽松转换吞掉布尔值、错误整数和 naive 时间。独立验证每层，并覆盖整条管线错误路径。

### 5.1 时间与身份

公共时间为 aware UTC，接入端有明确源时区时转换并保留原偏移、时间载体及精度。来源无法确定偏移时拒绝猜测。业务有效区间统一 `[valid_from, valid_to)`，已知终点须晚于起点。空终点表示未关闭。PIT 查询同时限定业务有效时间和已知时间。所有必要输入实际可用时间不晚于 `knowledge_time`，`knowledge_time <= decision_time`，输入事件时间受 `data_cutoff_time` 限制。OHLC 无法确定 bar 内极值时用区间和精度标记。Run 完成时间不得补填输出的知识或决策时间。

稳定 ID 表示对象，版本 ID 精确定位不可变记录，版本序号用于排序和展示。修订追加新版本，`supersedes_*` 精确指向上一版本，旧版本仍可查询。全量历史重跑使用新 Run 和独立输出身份。显式比较关系保留跨 Run 对应，连续身份延续按获批规则办理。行情必须通过 `instrument_version_id` 指向历史规格，并验证稳定 Instrument 的权威 Venue、InstrumentVersion 快照、MarketDataVersion 的三层一致性。

### 5.2 运行状态与存档

G1 的运行上下文管理执行期间的临时状态。G2 设计 AlgorithmRun 输出合同，在 G4 按追加方式保存状态事件或投影及终态记录。冻结的输入版本、参数、算法绑定和完成后的记录在回放中保持一致。状态事件为内部技术记录，公共记录字段按 AQL-DM §10.1。此设计须解决排队状态尚无实际开始时间时的持久化表示，见 §10。

## 6. InputSnapshot 和 AlgorithmRun 追溯方案

### 6.1 Manifest 字段和冻结时点

下表是内部 Manifest 的命名建议。公共 AlgorithmRun 保留 AQL-DM §10.1 字段，快照至少满足 §11.4。G2 设计字段、身份和引用，G3 验证，G4 评估文件、存储适配及流式读取。

| 清单项／建议键 | 内容及约束 |
|---|---|
| input_snapshot_id | 不可变快照 ID，由算法输出及 Run 通过正式字段引用 |
| input_dataset_id、dataset_scope | 数据集身份、范围、分区逻辑、Instrument、Venue、Timeframe、来源范围、市场数据范围及过滤条件。输入是否包含预热区明确记录 |
| input_object_versions | 全部实际输入的规范类型、稳定 ID（仅对象存在此概念时）、精确版本 ID、角色。包括 MarketDataVersion、源数据、消费的派生对象和辅助字典版本 |
| data_source_versions | 数据源的精确版本及适用的来源策略。稳定 DataSource ID 由相应版本记录核验 |
| event_time_start、event_time_end | 起止事件时间、区间边界策略及精度。请求范围与实际覆盖范围可分别记录。完成 bar 按核准的时间语义核对截止 |
| algorithm_version_id、parameter_set_version_id | 经来源库解析的精确算法和参数版本，参与清单指纹。对应内容也进入内容指纹及算法指纹 |
| data_cutoff_time | Run 允许的输入事件时间上界。按对象语义对点或区间核验 |
| max_input_data_available_time | 清单中具有可用时间的实耗输入的最大可用时间，重算后须与 Run 匹配。无可用时间或无输入的边界表示待 A 确认 |
| record_created_at | 快照首次持久化的 UTC 时间，保留作审计 |
| manifest_schema_version、canonicalization_version | 清单 Schema 与规范化编码各自版本，校验器按所声明版本解析 |
| build_rule_version、input_selection_rule_version | 构建、输入选择和过滤规则的精确版本。保存来源优先级、质量阈值、开始及预热、缺失及对齐政策适用版本 |
| manifest_fingerprint、content_fingerprint | 分别校验引用和其对应的逻辑内容。它们与 Snapshot ID、算法指纹分别管理 |
| checksum、locator | 保存规范化 Manifest 文档字节的 SHA-256 与精确存储定位，如 URI、归档对象版本及可选分片字节摘要。checksum 用旁车记录，避免自包含 |
| version_locator_index | 精确版本到不可变记录或文件位置的索引。记录对象版本或文件摘要。迁移时保留同内容校验，定位信息可以从单独的经验证索引更新 |

**运行绑定。** 执行前固定可读版本集和选择规则，算法只能通过受控读取接口访问已冻结版本。记录实际交付给算法的版本和决策时所消费的子集。若允许动态选择，用内部运行前计划引用与实际读取流水分开表示。最终 Manifest 只记录实耗版本或已明确承担输入作用的证据和配置。Run 发布及其输出最终提交前核对快照 ID、算法、参数、截止、最大可用时间和实际集合。构建或执行失败时记录失败状态，禁止合成成功的输入证明。批量 Run 的最大时间是汇总值，逐件判断按消费子集检查 `data_available_time <= knowledge_time <= decision_time` 和相应 cutoff，避免较晚批次输入用于较早判断。

### 6.2 规范化与双指纹

采纳版本化的 UTF-8 JSON 规范化方案。对象键按 Unicode 码点排序，使用紧凑 JSON、标准 JSON 转义、无 BOM 或换行尾缀。键先转 NFC，若出现归一化后重复键则拒绝。原始来源字符串值保持原值。UUID 若采用 UUID 表达，使用小写标准文本。集合按既定排序去掉排序不确定性，重复引用在构建时检测并报错。有序集合保留算法消费顺序或显式序号。对象时间转为 UTC `Z`，规范时间精度在版本中固定并验证。建议公共微秒精度，原始纳秒保存在正式高精度载体，排序按需使用源序号。不得静默截断。禁止 NaN、Infinity 和以二进制浮点文本表示精确金额。

Decimal 用无指数十进制文本。字段定标和单位由获批字段清单固定，按声明的小数位数序列化，超过可表达精度报错。未声明固定 scale 的字段若获准，可使用等值文本规范化并单列需保留的来源精度。逻辑零采用正零表示，null 使用 JSON null，缺键保留缺键，只有合同明定等价时才合并。价格、成交量与单位共同校验。

- **Manifest Fingerprint** 使用域标识 `AQL-MANIFEST-v1`、单个零字节及规范化清单投影的 SHA-256。投影含版本引用、角色、数据集范围、范围策略、时间、算法、参数与构建规则，排除快照 ID、创建时钟、物理位置、checksum 和两个指纹。相同逻辑输入引用的存储迁移或同输入重跑不会仅因位置或快照 ID 改变得到不同清单指纹。
- **Content Fingerprint** 用 `AQL-CONTENT-v1` 和单个零字节作哈希域前缀。按固定键元组排序后流式加入每项的类型、版本 ID、规范化记录字节长度和该记录的 SHA-256，条目编码为规范化 JSON 数组，以无符号 64 位大端字节长度分帧。角色、重复使用或消费顺序按清单保存，内容层每个精确版本只入流一次。定标、时间、null、来源精度、单位等依 Schema 参与记录编码。任何条目无法重读须失败，空集合使用同域的空条目流，仅在合同允许该场景时使用。
- **保存原件校验** 另外对最终 Manifest 文档字节及需要保护的文件对象记录 SHA-256，绑定到可信的追加记录或受控不可变存储。摘要依赖正确的可信绑定，不能单凭文件内自报哈希判定有效。随清单提供固定样例及预期字节和摘要作为 G3 测试输入。

### 6.3 大规模行情与回放

Parquet 是 G4 评估候选。按既定逻辑版本键跨分片流式遍历，排序键使用规范类型及精确版本 ID，必要时使用外部排序或按已排序分片归并。只遍历清单精确选择的记录，校验缺失、重复及输入计数。字段类型按版本 Schema 解码并生成规范记录字节。文件名、分区布局、row group、压缩级别和 Parquet 元数据不参与逻辑内容指纹。同一组记录改写或重分区且保持逻辑内容时，逻辑摘要相同，文件字节摘要可能变化，新文件需获准登记，旧文件仍按保留协议可核验。任何实际记录值、空值语义或单位变更都须影响逻辑摘要。分区文件如果承诺为原件，字节内容变化需触发完整性失败，不能因逻辑摘要一致跳过原件核对。Parquet 当前不锁定产品或物理布局。

回放按 `input_snapshot_id` 定位不可变 Manifest，核验 checksum 与两个指纹。再按清单精确版本和位置索引重建原输入，查不到旧版本则明确失败。修订追加 DataRevision、新输入版本及后续新 Run。旧 Run 及旧快照继续指向旧版本，禁止回退到最新值。Event Fact 的 `source_market_data_version_ids` 只覆盖直接证据，完整输入由 Snapshot 保证。工程追溯按 AQL-DM §10.6 目标 R2。R3 和 R4 需后续运行环境及输出核验依据。

## 7. 测试框架与测试策略

### 7.1 分层执行和环境

pytest 作为 G3 合同测试框架。固定时钟、离线合成样本和只读解析视图测合同，G4 再将仓储端口通用验收套件接入内存适配器。每项约束编写正向、负向或边界用例。预期失败须核对领域错误、路径、质量隔离或事务可见结果，禁止以跳过、宽泛异常捕获或静默忽略代替。G1 自有配置和基础运行验收，G3 负责系统性的核心合同测试。

### 7.2 约束测试矩阵（强制设计表 3）

| 正式约束或工程验收项 | 校验层或组件 | 用例 | 预期 |
|---|---|---|---|
| 合法对象和关联，DM §3、§7、§10 | Validation Layer 1、2、3 | 24 类对象按相应载荷、时钟和引用提供合成正例 | 各适用层通过，联立引用可解析 |
| 必填字段 | Validation Layer 1、2 | 去掉 market_id 或算法输出 algorithm_run_id | 指向字段并失败 |
| 基础类型 | Validation Layer 1 | 错 UUID、bool 充当整数、非法 Decimal | 严格拒绝，不隐式猜测 |
| Schema 结构/版本 | Validation Layer 2 | 缺属性、错嵌套、未知属性或 schema_version | Draft 校验失败并给路径 |
| 对象关系/版本引用 | Validation Layer 3 | 不存在版本、版本属于不同 stable ID、用序号作引用 | 拒绝，不降级猜测 |
| Venue 三层一致 | Validation Layer 3 | 分别破坏 Instrument/Version/Data 三处相等性 | 拒绝/隔离，不进算法输入 |
| UTC 时间 | Validation Layer 1 | naive datetime、无 offset 字符串 | 失败；带 offset 合法时间标准化 UTC |
| 时间区间 | Validation Layer 1、3 | from>=to、同刻切版 | 反向/空区间失败；旧 end 不含、新 start 含 |
| 时间因果 | Validation Layer 3 | knowledge > decision | 因果校验失败 |
| 不使用未来输入 | Validation Layer 3 | available > decision 或 event > cutoff | 拒绝 Run/输出 |
| 版本不可变 | Validation Layer 3/存储 | 同一不可变版本 ID 提交不同内容 | 冲突拒绝，旧记录不变 |
| 跨 Run 身份隔离 | Validation Layer 3 | 两个 Run 同自然键试图复用派生 ID | 拒绝自动复用，比较通过显式对应关系 |
| AlgorithmRun 追溯 | Validation Layer 1、2、3 | 缺 algorithm/parameter/snapshot/manifest/cutoff | 运行合同失败 |
| InputSnapshot 完整性 | Validation Layer 3 | 改 manifest 引用保留旧 hash；改输入内容；删旧版本 | 指纹/解析失败，不回退 latest |
| 修订隔离 | Validation Layer 3 集成 | 修订行情后回放旧、新 Snapshot | 旧 Run 命中旧内容，新 Run 命中新内容 |
| Event Fact 与 Interpretation 分离 | Validation Layer 2、3 | Fact 直接写 Spring/SOS 标签；解释缺 fact version | 合同拒绝，事实解释不混用 |
| Run 与输出时间粒度 | Validation Layer 3 | 将 Run completed_at 填为所有 decision_time | 测试失败，输出各自独立时间 |
| 失败状态错误字段 | Validation Layer 1、2 | FAILED Run 无 error_code 或 error_details_ref | 条件必填失败 |
| UTC 因果上界，DM §5.3、§5.5 | Validation Layer 3 | 输入已在决策前可用但晚于 knowledge_time | 拒绝提前宣称已知 |
| 精确替代关系，DM §4.4 | Validation Layer 3 | supersedes_fact_version_id 指向序号、错类型或无效版本 | 拒绝替代，旧版完整 |
| Python 与 Schema 同源，§4.1 | G3 一致性测试 | 逐对象比对字段集合、名称、必填、null、默认、格式、枚举、额外属性和条件分支。故意篡改 Python 允许 null 或 Schema required | 与字段清单不符使 CI 失败。往返用例保留缺省与显式 null 的差别 |
| 非法 Schema 文档 | Validation Layer 2，元 Schema 校验 | 篡改 Schema type 或引入无效引用 | 拒绝注册及使用该合同 |
| 快照完整可复现，DM §11.4 | Validation Layer 3 和 G3 指纹测试 | 同一记录分区重排，变更 Decimal、null 或单位，篡改清单或 locator 校验，校对汇总最大可用时间 | 重排保持逻辑摘要，逻辑内容变化改变摘要。可信原件校验或时间汇总不符时失败 |
| TASK-02 YAML 和环境覆盖 | G1 配置验收 | 三种环境、环境变量优先、冲突环境、重复键、未知字段、非法类型 | 正向覆盖可预测，错误阻止启动并报告配置路径 |
| TASK-02 UTC 日志和轮转 | G1 日志验收 | 固定时钟、Run 内外、文件超过阈值、包含敏感字段的错误 | UTC 字符串、来源模块、Run ID、脱敏上下文正确，轮转保留数量符合配置 |
| TASK-02 公共异常及运行上下文 | G1 运行验收 | 八类错误映射、两个并发 Run、异常退出、上下文恢复、结束数据处理 | 各类稳定错误码及因果链，Run ID 不串，失败状态可审计 |
 
### 7.3 TR-01 Primary Parent 专项验收

测试关系图使用同 Instrument 和兼容周期体系的合成 Swing。按 union 后的关系端点划分有效时间切片，已确认 Primary Parent 才参与有向图。切换在一个逻辑事务中按拟提交的最终关系状态验证，历史旧文档以追加的关闭版本或状态事件表达。知识时间查询可以重建切换前所知关系。

| 编号及来源 | 用例 | 预期 |
|---|---|---|
| TRP-01，TR-01 §20.1，自身关联 | 同一稳定 Swing 以自己为 Primary、Candidate 或 Related；端点用不同的本对象版本再测 | 拒绝或标为 REJECTED_INVALID_SELF_REFERENCE，不参与层级查询 |
| TRP-02，TR-01 §20.2，循环 | A→B、B→C 生效时，尝试在部分重叠切片加入 C→A；再测三个关系从未同时生效 | 有向环被拒，候选与拒绝原因保留；无共同有效时间的正例通过 |
| TRP-03，TR-01 §20.3／DM §6.4，重叠 | 同一子 Swing 两条 Primary 区间重叠，含 null 开放终点。另测相接无重叠、多个 Candidate 重叠 | 拒绝同时生效的两个 Primary。相接和候选重叠通过 |
| TRP-04，TR-01 §20.4／DM §6.2–§6.5，原子切换 | T 时点关闭旧关系并开启新关系，检查 T 前后、T 点和提交前读取。注入新关系校验失败或第二步写入失败 | T 前归旧、T 点归新，无中间状态。共享事务及规定审计时间，保留依据、证据和规则版本。失败则旧关系保持有效，不见部分写入 |
| TRP-05，TR-01 §20.5，Candidate 转正 | 两条候选择一转正并重复执行失败分支 | 保留原候选记录并追加 CONFIRMED_AS_PRIMARY 状态事件，创建新 Primary 版本，记录未选候选的状态和原因、确认时间、责任方或规则版本、证据。失败保留原候选和旧 Primary |

TRP-01～TRP-05 归 Validation Layer 3 和 G3 核心测试。G4 使用同一套事务与历史查询用例验证适配器，任何存储优化须保持相同结果。

## 8. 存储抽象方案

G4 定义存储端口和内存适配器。MetadataRepository 按不可变版本 ID 读取和追加记录及关系，MarketDataStore 根据快照清单及精确版本定位行情，ManifestStore 管理快照、校验摘要和索引。事务提交前按一致读视图执行 Validation Layer 3，失败时不产生部分发布。应用层只接收存储接口，具体适配器在 CLI 入口注入。按已批准的 TD-09 评估关系型元数据和不可变行情文件层。技术评估记录吞吐、读取规模、回放完整性、并发提交和历史保留成本。产品选择和物理设计由独立审批决定。

## 9. 开发顺序、阶段划分及交付清单

当前位于方案审核环节。下表的阶段名称及顺序按 B2 对 A 原任务书的逐项转录恢复。各阶段实施按 A 授权。

| 阶段 | 原任务书正式任务 | 本方案的交付与验收 |
|---|---|---|
| G0 | 工程目录和 Python 包结构 | 工程目录、最小 Python 包、基础运行环境及安装和导入检查 |
| G1 | 配置、日志、异常、运行管理 | TASK-02 YAML、多环境和环境覆盖，UTC 日志和轮转，公共异常，运行上下文及基础验收 |
| G2 | 公共数据模型与 Schema | 字段清单、公共 DTO、版本化 Schema、三层校验入口、输入快照和 Run 的合同定义 |
| G3 | 核心数据合同测试 | 全对象正负用例、Python 和 Schema 一致性、InputSnapshot 复现和 TR-01 父关系专项测试 |
| G4 | 存储抽象与技术评估 | Repository、版本行情与 Manifest 端口，内存适配验收，事务和回放能力及不可变文件候选评估 |
| G5 | 完整交付与验收 | 使用说明、环境与依赖记录、验收证据、发布清单、已知限制和交付评审 |

行情采集及 TR-01～TR-04 业务算法属于后续另行授权的工作。本实施方案经 A 最终批准后，G0 仍须取得 A 单独书面启动授权。

## 9.1 本轮 R07、R08 定向修订边界

- **R07（正式基线身份）：** 本方案统一引用 A 已登记为现行正式基线的 AQL-DM V0.1.1.2 文控修订版文件名及 SHA-256。原始审批基线 SHA-256 仅作为历史记录列示，不再作为现行文件身份。
- **R08（G0 结构完整性及阶段隔离）：** G0 目录清单补入 `.gitignore`、`.env.example` 和 `src/aql` 各 Python 子包的 `__init__.py`；同时明确这些文件仅承担基础工程骨架职责。G0 不提前实现 G1 配置、日志、异常、运行管理功能，也不提前实现 G2 公共数据模型、Schema、三层校验及 Snapshot/Manifest 合同。
- 除上述 R07、R08 所需的文件身份和 G0 结构说明外，本轮不修改 TR-01、AQL-DM 正式技术内容，不改变 G0～G5 阶段名称、顺序、定义或职责。
- 本轮方案修订不构成 G0 开发授权。G0 必须等待 B2 定向技术复核及 A 另行书面确认生效。

## 10. 风险、限制与待确认问题

| 风险/问题 | 处理 |
|---|---|
| 正式模型封面残留旧状态 | 保留源文件，以独立审批记录和哈希关联；不编辑基线 |
| 部分字段的原子子结构、可空性和完整枚举未逐项定义 | A 审批补充字段字典后，在 G2 冻结相关 Schema |
| 时间/行情源修订造成历史漂移 | 版本追加、双指纹、旧 Run 固定旧 Snapshot |
| 通用关系类型弱约束 | 类型注册表、存在性和关系专用规则；关键关系单独校验 |
| Hash 有而输入对象已丢失 | Snapshot 必须保存定位 URI/对象版本及精确输入引用 |
| 浮点和并行造成输出偏差 | 价格 Decimal/tick；明确容差和等价规则 |
| 技术依赖或数据库过早锁定 | 最小依赖，存储 Protocol 隔离，实测后 ADR |

| 待核对事项 | 依据和完成点 |
|---|---|
| 任务书原件及 TASK-02 八类异常原称 | B2 复核确认阶段名称与 TASK-02 功能。八类异常名称以正式任务书为准，G1 落地前校对 |
| 环境与依赖 | G0 授权后的基础环境核对包括本地与目标服务器 OS、架构、运行时及 CI。依赖解析后再冻结锁文件 |
| 合同字段的类型、可空性、枚举和表示 | G2 前按附录 B 逐项确认，含 ValidationRecord 字段名、Run 启动未发生或零输入、数据修订新旧两端的存在条件、精确 Anchor 版本引用、时间精度、Decimal 及证据载体 |
| Primary Parent 枚举名称及内部状态事件 | 核对 DM §7.1 与 §13.7 的命名，固定 G2 工程表示，G3 验证历史可重建 |
| InputSnapshot 规范化细节 | 本方案 §6 供 A、B2 审核。G2 冻结编码合同，G3 验证样例，G4 评估文件和存储接口 |
| 正式规范封面元数据 | 遵循审批确认书，与 G0 工程目录和基础环境职责分开 |


### 附录 A　模块依赖表（强制设计表 2）

表中依赖按调用方向列出。公共合同模块无 I/O，接口向实现注入，CLI 负责装配。G0 的目标目录可先保留路径，功能按阶段落地。

| 目录／模块 | 职责边界 | 允许依赖 | 禁止关系及防循环 |
|---|---|---|---|
| configs | 多环境 YAML 与缺省配置 | 由 core.config 只读加载 | 不包含业务代码或凭证 |
| docs | 治理、研究规范、方案及验收记录 | 独立文档 | 运行时不从文档猜字段 |
| common | ID、时钟、Decimal、序列化 | 标准库 | 不导入业务、校验、仓储或 CLI |
| core.exceptions | 公共异常类型、错误语义 | 标准库、必要公共类型 | 不反向依赖调用者 |
| core.config | YAML 加载、环境覆盖及配置摘要脱敏 | PyYAML、common、core.exceptions | 不依赖 Run 合同或仓储 |
| core.runtime | 作用域、Run ID、UTC 时钟及上下文 | common、core.exceptions | 不导入 contracts、storage、core.logging |
| core.logging | UTC、轮转及 Run 上下文注入 | logging、core.runtime、core.config | runtime 不回调日志初始化 |
| contracts | 正式 DTO、枚举、字段清单和只读注册表 | common、Pydantic | 不访问仓储、轨迹或 CLI |
| schemas | 版本化 Schema 资源 | 由校验器只读加载 | 不反向导入 Python 模型 |
| validation.basic | Validation Layer 1 | contracts、common、core.exceptions | 不访问仓储与网络 |
| validation.schema | Validation Layer 2 | 版本化资源、jsonschema、core.exceptions | 不依赖业务模块或具体仓储 |
| validation.relations | Validation Layer 3 | contracts、provenance 的纯验证与只读端口 | 不依赖内存适配器或数据库驱动 |
| validation.pipeline | 统一校验入口及执行顺序 | 三层校验模块 | 被校验层不得反向导入入口 |
| provenance | Manifest、摘要、定位协议和核验算法 | contracts、common，经参数传入的只读视图 | 不反向导入 validation 或 storage.memory |
| storage.protocols | 精确版本读写、快照及逻辑事务端口 | contracts 和公共的轻量只读端口 | 不导入 validation.pipeline 或适配器 |
| storage.memory | G4 适配器，为存储合同验收 | storage.protocols、contracts、common | 业务层不依赖适配器，提交校验通过组合根传入 |
| cli | 命令参数及依赖装配 | 各层公开接口 | 底层模块不导入 CLI |
| tests | 单元、合同、集成、fixtures | 被测包和合成样例 | 生产代码不导入 tests，合同测试无联网 |

跨层调用只传公共 DTO、协议和上下文。读视图协议在 G2 可作为 Validation Layer 3 的局部接口，G4 存储端口实现同一签名。CI 校验禁止的导入边，具体适配器在入口组装。

### 附录 C　差异报告

R01～R06 及 A 补充意见的修改位置与核对结果见 [V1.0 → V1.0.1 定向修订差异报告](AQL工程搭建实施方案_V1.0至V1.0.1_定向修订差异报告.md)。
