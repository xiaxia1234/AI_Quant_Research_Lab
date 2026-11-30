# 附录 B　正式字段映射表及核对结果

本附录是《AQL 工程搭建实施方案 V1.0.1》的强制设计表 1。正式合同以 [AQL-DM V0.1 文件基线 V0.1.1.2](AQL-DM_V0.1.1.2.md) 和 [TR-01 V1.2.1.1](TR-01_V1.2.1.1.md) 为依据。DM 指前者。校验层级栏的数字指 Validation Layer 1/2/3。每节标题下的文件名是建议的 JSON Schema 文件名，属性列给出该文件内的属性路径。§13.1 的 UUID、时间戳等是正式基线给出的逻辑类型建议。在物理类型、联合类型选择、JSON 表示、枚举全集、必填和空值任一项缺乏明确规定时，保留待 A 审核。表中「最低清单列项」表示规范列入最小合同，字段在何状态强制出现、能否为空和能否缺省仍按本列具体说明处理。必填和允许 null 分开判定。

候选属性和 TR-01 接口属性保留原名及来源，不自动进入公共 Schema。公共输出追溯适用条件来自 DM §10.7、§12.1、§13.1。Pivot 和 TradingRange 保留对象字典里的 `input_data_snapshot_id`，映射至追溯语义中的同一 Snapshot ID，禁止通过保留两个可独立填写的属性解决命名差异。Swing 和算法 Event Fact 保留 `input_snapshot_id`。其他对象若只有通用四项追溯规则，按算法输出适用条件审核其字段落位。

## Market

Python：`Market`。JSON Schema：`market.schema.json`。

市场语境独立于 Venue 和 Instrument。版本化时保留历史语境。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Market | `market_id` | `market_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.market_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.2、DM §3.1 | 1、2、3 |
| Market | `market_code` | `market_code` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.market_code` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.2 | 1、2 |
| Market | `market_name` | `market_name` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.market_name` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.2 | 1、2 |
| Market | `asset_class` | `asset_class` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.asset_class` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.2 | 1、2 |
| Market | `market_type` | `market_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.market_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.2 | 1、2 |
| Market | `quote_currency_policy` | `quote_currency_policy` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.quote_currency_policy` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.2 | 1、2 |
| Market | `status` | `status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.2 | 1、2 |
| Market | `market_version_id` | `market_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 版本化时必填 / 未明，待 A 审核 | `properties.market_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.2、DM §3.1 | 1、2、3 |
| Market | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §3.2、DM §4.1、§5.1 | 1、2、3 |
| Market | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## Instrument

Python：`Instrument / InstrumentVersion`。JSON Schema：`instrument.schema.json`、`instrument_version.schema.json`。

稳定记录的 venue_id 是权威归属。InstrumentVersion 的 venue_id 是只读历史快照。拆分 DTO 的字段分布须在 G2 审核。合约乘数在 §3.3 有语义描述，字段名与契约待 A 审核。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Instrument | `instrument_id` | `instrument_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.instrument_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.3、DM §3.1 | 1、2、3 |
| Instrument | `market_id` | `market_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.market_id` | 引用 Market 稳定身份。 | DM §3.3 | 1、2、3 |
| Instrument | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.venue_id` | 引用 Venue 稳定身份。 Instrument 权威归属，InstrumentVersion 只读快照，禁止迁移旧身份。参见 §3.3–§3.4、§7.2.1。 | DM §3.3 | 1、2、3 |
| Instrument | `symbol` | `symbol` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.symbol` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.3 | 1、2 |
| Instrument | `base_asset` | `base_asset` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.base_asset` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.3 | 1、2 |
| Instrument | `quote_asset` | `quote_asset` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.quote_asset` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.3 | 1、2 |
| Instrument | `instrument_type` | `instrument_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.instrument_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.3 | 1、2 |
| Instrument | `contract_type` | `contract_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.contract_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.3 | 1、2 |
| Instrument | `price_tick_size` | `price_tick_size` | 数值，§13.2 精度与单位 → Decimal 或整数 tick（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.price_tick_size` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.3 | 1、2 |
| Instrument | `quantity_step_size` | `quantity_step_size` | 数值，§13.2 精度与单位 → Decimal 或整数步进单位（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.quantity_step_size` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.3 | 1、2 |
| Instrument | `listing_status` | `listing_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.listing_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.3 | 1、2 |
| Instrument | `effective_from` | `effective_from` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.effective_from` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.3 | 1、2、3 |
| Instrument | `effective_to` | `effective_to` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.effective_to` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.3 | 1、2、3 |
| Instrument | `instrument_version_id` | `instrument_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 版本记录必填，稳定记录拆分待审 / 未明，待 A 审核 | `properties.instrument_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.3、DM §3.1 | 1、2、3 |
| Instrument | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| Instrument | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## Venue

Python：`Venue / VenueVersion`。JSON Schema：`venue.schema.json`、`venue_version.schema.json`。

交易场所或数据发布场所。时区用于来源对齐和展示。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Venue | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.venue_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.4、DM §3.1 | 1、2、3 |
| Venue | `venue_code` | `venue_code` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.venue_code` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.4 | 1、2 |
| Venue | `venue_name` | `venue_name` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.venue_name` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.4 | 1、2 |
| Venue | `venue_type` | `venue_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.venue_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.4 | 1、2 |
| Venue | `timezone` | `timezone` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.timezone` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.4 | 1、2 |
| Venue | `status` | `status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.4 | 1、2 |
| Venue | `venue_version_id` | `venue_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 版本记录必填 / 未明，待 A 审核 | `properties.venue_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.1 | 1、2、3 |
| Venue | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| Venue | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## Timeframe

Python：`Timeframe / TimeframeVersion`。JSON Schema：`timeframe.schema.json`、`timeframe_version.schema.json`。

周期和对齐策略共同确定身份。不得仅凭 timeframe_code 推断对齐。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Timeframe | `timeframe_id` | `timeframe_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.5、DM §3.1 | 1、2、3 |
| Timeframe | `timeframe_code` | `timeframe_code` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_code` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.5 | 1、2 |
| Timeframe | `duration_value` | `duration_value` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.duration_value` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.5 | 1、2 |
| Timeframe | `duration_unit` | `duration_unit` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.duration_unit` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.5 | 1、2 |
| Timeframe | `alignment_policy` | `alignment_policy` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.alignment_policy` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.5 | 1、2 |
| Timeframe | `calendar_policy` | `calendar_policy` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.calendar_policy` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.5 | 1、2 |
| Timeframe | `timezone_policy` | `timezone_policy` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.timezone_policy` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.5 | 1、2 |
| Timeframe | `timeframe_version_id` | `timeframe_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 版本化时 / 未明，待 A 审核 | `properties.timeframe_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.1 | 1、2、3 |
| Timeframe | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| Timeframe | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## DataSource

Python：`DataSourceVersion`。JSON Schema：`data_source.schema.json`。

保留来源时间语义、修订和延迟政策。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| DataSource | `data_source_id` | `data_source_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.data_source_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.6、DM §3.1 | 1、2、3 |
| DataSource | `source_name` | `source_name` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.source_name` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.6 | 1、2 |
| DataSource | `source_type` | `source_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.source_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.6 | 1、2 |
| DataSource | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID 或 None | 最低清单列项，是否允许省略待审 / 是 | `properties.venue_id` | 有值时引用 Venue 稳定身份。 | DM §3.6、§13.1 | 1、2、3 |
| DataSource | `timestamp_semantics` | `timestamp_semantics` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.timestamp_semantics` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.6 | 1、2 |
| DataSource | `revision_policy` | `revision_policy` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.revision_policy` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.6 | 1、2 |
| DataSource | `latency_class` | `latency_class` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.latency_class` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.6 | 1、2 |
| DataSource | `schema_version` | `schema_version` | string → str | 最低清单列项 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §3.6、DM §13.1 | 1、2 |
| DataSource | `data_source_version_id` | `data_source_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 版本记录必填 / 未明，待 A 审核 | `properties.data_source_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.1 | 1、2、3 |
| DataSource | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |

## MarketData

Python：`MarketDataVersion`。JSON Schema：`market_data.schema.json`。

当前最低合同为 OHLCV Bar。按 §3.7、§7.2.1 解析精确 InstrumentVersion 和三层 Venue。保留供应方修订与旧版。source_partition 是候选自然键成分。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| MarketData | `market_data_id` | `market_data_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.market_data_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.7、DM §3.1 | 1、2、3 |
| MarketData | `market_data_version_id` | `market_data_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.market_data_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.7、DM §3.1 | 1、2、3 |
| MarketData | `instrument_id` | `instrument_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.instrument_id` | 引用 Instrument 稳定身份。 必须等于精确引用的 InstrumentVersion 所属 instrument_id。 | DM §3.7 | 1、2、3 |
| MarketData | `instrument_version_id` | `instrument_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.instrument_version_id` | 引用 InstrumentVersion 精确版本。 必填且单一。版本须存在，不允许按稳定 ID 查最新。 | DM §3.7 | 1、2、3 |
| MarketData | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.venue_id` | 引用 Venue 稳定身份，与 Instrument 权威归属及 InstrumentVersion 快照一致，否则隔离。 | DM §3.7、§7.2.1 | 1、2、3 |
| MarketData | `data_source_id` | `data_source_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.data_source_id` | 引用 DataSource 稳定身份。 | DM §3.7 | 1、2、3 |
| MarketData | `timeframe_id` | `timeframe_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_id` | 引用 Timeframe 稳定身份。 | DM §3.7 | 1、2、3 |
| MarketData | `bar_open_time` | `bar_open_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.bar_open_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.7 | 1、2、3 |
| MarketData | `bar_close_time` | `bar_close_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.bar_close_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.7 | 1、2、3 |
| MarketData | `open` | `open` | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.open` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.7 | 1、2 |
| MarketData | `high` | `high` | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.high` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.7 | 1、2 |
| MarketData | `low` | `low` | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.low` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.7 | 1、2 |
| MarketData | `close` | `close` | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.close` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.7 | 1、2 |
| MarketData | `volume` | `volume` | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.volume` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.7 | 1、2 |
| MarketData | `volume_unit` | `volume_unit` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.volume_unit` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.7 | 1、2 |
| MarketData | `trade_count` | `trade_count` | 交易笔数，物理范围未定 → int（待 A 审核） | 最低清单列项 / 是 | `properties.trade_count` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.7 | 1、2 |
| MarketData | `source_event_time` | `source_event_time` | 源时间戳 → 原始载体待审 | 最低清单列项 / 是 | `properties.source_event_time` | 保留来源声明的原值与精度，不能自动视为标准事件时间。 | DM §3.7、§5.1、§5.4 | 1、2、3 |
| MarketData | `data_available_time` | `data_available_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.data_available_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.7 | 1、2、3 |
| MarketData | `ingested_at` | `ingested_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.ingested_at` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.7 | 1、2、3 |
| MarketData | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §3.7、DM §4.1、§5.1 | 1、2、3 |
| MarketData | `revision_number` | `revision_number` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.revision_number` | 在同逻辑 bar 内区分来源修订顺序。具体类型及起始值待审。 | DM §3.7 | 1、2 |
| MarketData | `quality_status` | `quality_status` | enum → str 枚举 | 最低清单列项 / 未明，待 A 审核 | `properties.quality_status` | 使用 §9.2 的 Q0_UNKNOWN 至 Q5_WITHDRAWN 各正式枚举值。 | DM §3.7 | 1、2、3 |
| MarketData | `source_partition` | `source_partition` | 未规定可执行类型／全集 → 未定（待 A 审核） | 候选键，待审 / 未明，待 A 审核 | `properties.source_partition` | §3.7 候选自然键一部分，编码法及必填性待审。 | DM §3.7 | 1、2 |
| MarketData | `source_timestamp_raw` | `source_timestamp_raw` | 原始高精度源值 → 原始载体待审 | 来源纳秒时可用此字段或等效高精度字段 / 未明，待 A 审核 | `properties.source_timestamp_raw`（候选） | 字段级范围、表示或字典未规定处待 A 审核。 | DM §5.4 | 1、2 |
| MarketData | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## DataQuality

Python：`DataQualityRecord`。JSON Schema：`data_quality.schema.json`。

质量规则版本与被检对象版本均可追溯。质量等级独立于生命周期。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| DataQuality | `data_quality_id` | `data_quality_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.data_quality_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.8、DM §3.1 | 1、2、3 |
| DataQuality | `data_quality_version_id` | `data_quality_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.data_quality_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.8、DM §3.1 | 1、2、3 |
| DataQuality | `subject_object_type` | `subject_object_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.subject_object_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.8 | 1、2 |
| DataQuality | `subject_version_id` | `subject_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.subject_version_id` | 引用 subject_object_type 对应的对象版本。 | DM §3.8 | 1、2、3 |
| DataQuality | `quality_rule_id` | `quality_rule_id` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.quality_rule_id` | 引用 质量规则标识。 | DM §3.8 | 1、2、3 |
| DataQuality | `quality_rule_version` | `quality_rule_version` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.quality_rule_version` | 引用 该质量规则版本。 | DM §3.8 | 1、2、3 |
| DataQuality | `quality_status` | `quality_status` | enum → str 枚举 | 最低清单列项 / 未明，待 A 审核 | `properties.quality_status` | 使用 §9.2 的 Q0_UNKNOWN 至 Q5_WITHDRAWN 各正式枚举值。 | DM §3.8 | 1、2、3 |
| DataQuality | `severity` | `severity` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.severity` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.8 | 1、2 |
| DataQuality | `issue_codes` | `issue_codes` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.issue_codes` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.8 | 1、2 |
| DataQuality | `checked_at` | `checked_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.checked_at` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.8 | 1、2、3 |
| DataQuality | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.8 | 1、2、3 |
| DataQuality | `details_ref` | `details_ref` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.details_ref` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.8 | 1、2 |
| DataQuality | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| DataQuality | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## DataRevision

Python：`DataRevision`。JSON Schema：`data_revision.schema.json`。

撤回、补录、纠错按新旧版本及生效知识时点记录。检查新旧版本与目标逻辑行情身份相符。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| DataRevision | `data_revision_id` | `data_revision_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.data_revision_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.9、DM §3.1 | 1、2、3 |
| DataRevision | `data_revision_version_id` | `data_revision_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.data_revision_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.9、DM §3.1 | 1、2、3 |
| DataRevision | `target_market_data_id` | `target_market_data_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.target_market_data_id` | 引用 MarketData.market_data_id。 | DM §3.9 | 1、2、3 |
| DataRevision | `old_market_data_version_id` | `old_market_data_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.old_market_data_version_id` | 引用 被修订的 MarketData.market_data_version_id。 旧版本指向相同逻辑行情。补录等场景能否缺省或为 null 待审。 | DM §3.9 | 1、2、3 |
| DataRevision | `new_market_data_version_id` | `new_market_data_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.new_market_data_version_id` | 引用 新 MarketData.market_data_version_id。 新版本指向相同逻辑行情。撤回等场景能否缺省或为 null 待审。 | DM §3.9 | 1、2、3 |
| DataRevision | `revision_reason` | `revision_reason` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.revision_reason` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.9 | 1、2 |
| DataRevision | `source_notice_time` | `source_notice_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.source_notice_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.9 | 1、2、3 |
| DataRevision | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.9 | 1、2、3 |
| DataRevision | `impact_status` | `impact_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.impact_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.9 | 1、2 |
| DataRevision | `affected_run_ids` | `affected_run_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.affected_run_ids` | 引用 受影响 AlgorithmRun 清单。 | DM §3.9 | 1、2、3 |
| DataRevision | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| DataRevision | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## Pivot

Python：`PivotVersion`。JSON Schema：`pivot.schema.json`。

三层身份独立。发生区间保留事件精度，锚点候选/确认语义见 TR-01。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Pivot | `pivot_id` | `pivot_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.pivot_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.10 | 1、2、3 |
| Pivot | `pivot_version_id` | `pivot_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.pivot_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.10 | 1、2、3 |
| Pivot | `pivot_version` | `pivot_version` | 序号，§13.1 建议 integer / string → int 或 str（待审） | 必填 / 不可空 | `properties.pivot_version` | 仅排序和展示。 | DM §3.10 | 1、2、3 |
| Pivot | `instrument_id` | `instrument_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.instrument_id` | 引用 Instrument 稳定身份。 | DM §3.10 | 1、2、3 |
| Pivot | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.venue_id` | 引用 Venue 稳定身份。 | DM §3.10 | 1、2、3 |
| Pivot | `timeframe_id` | `timeframe_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_id` | 引用 Timeframe 稳定身份。 | DM §3.10 | 1、2、3 |
| Pivot | `pivot_direction` | `pivot_direction` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.pivot_direction` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.10 | 1、2 |
| Pivot | `pivot_price` | `pivot_price` | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.pivot_price` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.10 | 1、2 |
| Pivot | `occurrence_time_start` | `occurrence_time_start` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.occurrence_time_start` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.10 | 1、2、3 |
| Pivot | `occurrence_time_end` | `occurrence_time_end` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.occurrence_time_end` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.10 | 1、2、3 |
| Pivot | `time_precision` | `time_precision` | 受控枚举，§5.4 最低取值 → str 枚举（扩展待审） | 最低清单列项 / 未明，待 A 审核 | `properties.time_precision` | §5.4 至少支持 TICK、MILLISECOND、MICROSECOND、NANOSECOND、BAR_CLOSE、BAR_INTERVAL、DATE_ONLY、UNKNOWN。 | DM §3.10 | 1、2 |
| Pivot | `recognition_time` | `recognition_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.recognition_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.10 | 1、2、3 |
| Pivot | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.10、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Pivot | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.10、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Pivot | `lifecycle_status` | `lifecycle_status` | 受控分类／所列值见约束 → str 枚举（待审范围以约束为准） | 最低清单列项 / 未明，待 A 审核 | `properties.lifecycle_status` | 按对象状态域及 §8.1–§8.5，枚举全集待审。 | DM §3.10 | 1、2、3 |
| Pivot | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §3.10、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Pivot | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §3.10、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Pivot | `input_data_snapshot_id` | `input_data_snapshot_id` | 未单列，公共快照逻辑见 §13.1 → UUID 或 str（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.input_data_snapshot_id` | 引用 InputSnapshot。 | DM §3.10、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Pivot | `supersedes_pivot_version_id` | `supersedes_pivot_version_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 发生替代时 / 未明，待 A 审核 | `properties.supersedes_pivot_version_id` | 精确指向 pivot_version_id。 | DM §4.4 | 1、2、3 |
| Pivot | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Pivot | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Pivot | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 必填 / 不可空（首次持久化） | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| Pivot | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## Swing

Python：`SwingVersion`。JSON Schema：`swing.schema.json`。

三层身份独立。锚点引用保留角色和版本。TR-01 §16.1 的 21 项分列于本节两表。§16.2 的独立 Anchor 字段见附表。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Swing | `swing_id` | `swing_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.swing_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.11、TR-01 §16.1 | 1、2、3 |
| Swing | `swing_version_id` | `swing_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.swing_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.11 | 1、2、3 |
| Swing | `swing_version` | `swing_version` | 序号，§13.1 建议 integer / string → int 或 str（待审） | 必填 / 不可空 | `properties.swing_version` | TR-01 §16.1 的版本序号。不得用作精确引用。 仅排序和展示。 | DM §3.11、TR-01 §16.1 | 1、2、3 |
| Swing | `instrument_id` | `instrument_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.instrument_id` | 引用 Instrument 稳定身份。 | DM §3.11、TR-01 §16.1 | 1、2、3 |
| Swing | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.venue_id` | 引用 Venue 稳定身份。 | DM §3.11 | 1、2、3 |
| Swing | `timeframe_id` | `timeframe_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_id` | 引用 Timeframe 稳定身份。 | DM §3.11 | 1、2、3 |
| Swing | `algorithm_id` | `algorithm_id` | 稳定算法标识，编码未单独规定 → UUID 或 str（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_id` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.11、TR-01 §16.1 | 1、2 |
| Swing | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §3.11、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Swing | `algorithm_fingerprint_id` | `algorithm_fingerprint_id` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_fingerprint_id` | 引用 算法指纹，非 Run ID。 | DM §3.11、TR-01 §16.1 | 1、2、3 |
| Swing | `direction` | `direction` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.direction` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.11、TR-01 §16.1 | 1、2 |
| Swing | `lifecycle_status` | `lifecycle_status` | 受控分类／所列值见约束 → str 枚举（待审范围以约束为准） | 最低清单列项 / 未明，待 A 审核 | `properties.lifecycle_status` | 按对象状态域及 §8.1–§8.5，枚举全集待审。 | DM §3.11、TR-01 §16.1 | 1、2、3 |
| Swing | `occurrence_time` | `occurrence_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 区间表示时按对象规则待审 | `properties.occurrence_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.11 | 1、2、3 |
| Swing | `recognition_time` | `recognition_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.recognition_time` | 首次具备识别所需信息。仅在语义审查确认时关联 knowledge_time。 | DM §3.11、TR-01 §11.1–§11.3、§16.1、DM §5.6 | 1、2、3 |
| Swing | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.11、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Swing | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.11、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Swing | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.11、DM §10.7、§12.1、§13.1、TR-01 §16.1 | 1、2、3 |
| Swing | `data_available_time` | `data_available_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.data_available_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.11、TR-01 §16.1 | 1、2、3 |
| Swing | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 必填 / 不可空（首次持久化） | `properties.record_created_at` | 首次持久化时间。 | DM §3.11、DM §4.1、§5.1 | 1、2、3 |
| Swing | `start_pivot_version_id` | `start_pivot_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 示例，锚点精确关联方式待审 / 未明，待 A 审核 | `properties.start_pivot_version_id`（候选） | 引用 起点 Pivot 精确版本，§13.6 示例名。 | DM §13.6 | 1、2、3 |
| Swing | `candidate_end_pivot_version_id` | `candidate_end_pivot_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 示例，锚点精确关联方式待审 / 未明，待 A 审核 | `properties.candidate_end_pivot_version_id`（候选） | 引用 候选终点 Pivot 精确版本，§13.6 示例名。 | DM §13.6 | 1、2、3 |
| Swing | `supersedes_swing_version_id` | `supersedes_swing_version_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 发生替代时 / 未明，待 A 审核 | `properties.supersedes_swing_version_id` | 精确指向 swing_version_id。 | DM §4.4 | 1、2、3 |
| Swing | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Swing | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Swing | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Swing | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

以下为该对象独有或异名的 TR-01 属性。原名已与 DM 一致的字段在上表保留，并同时标注 TR-01 来源。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Swing | `venue` | `venue`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.venue`，公共注册按批准映射 | 用批准的字典或历史记录解析至 venue_id，不凭名称替代；保留 TR-01 合同字段。 | TR-01 §16.1 | 1、2 |
| Swing | `data_source` | `data_source`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.data_source`，公共注册按批准映射 | 保留 TR-01 来源语义；公共接口解析 data_source_id，版本由 Manifest 固定。 | TR-01 §16.1 | 1、2 |
| Swing | `timeframe` | `timeframe`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.timeframe`，公共注册按批准映射 | 解析至含对齐政策的 timeframe_id，不凭周期字符串猜测。 | TR-01 §16.1 | 1、2 |
| Swing | `algorithm_version` | `algorithm_version`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.algorithm_version`，公共注册按批准映射 | 保留人读标识，实际版本从不可变 algorithm_version_id 精确解析。 | TR-01 §16.1 | 1、2 |
| Swing | `start_anchor_id` | `start_anchor_id`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.start_anchor_id`，公共注册按批准映射 | 引用 TR-01 起点 Anchor，不能仅按字符串推断 Pivot 版本。 保留 TR-01 原名及语义。 | TR-01 §16.1 | 1、2、3 |
| Swing | `candidate_end_anchor_id` | `candidate_end_anchor_id`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.candidate_end_anchor_id`，公共注册按批准映射 | 引用 TR-01 候选终点 Anchor。 保留 TR-01 原名及语义。 | TR-01 §16.1 | 1、2、3 |
| Swing | `confirmed_end_anchor_id` | `confirmed_end_anchor_id`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.confirmed_end_anchor_id`，公共注册按批准映射 | 引用 TR-01 确认终点 Anchor。 保留 TR-01 原名及语义。 | TR-01 §16.1 | 1、2、3 |
| Swing | `candidate_time` | `candidate_time`（TR-01 DTO） | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.candidate_time`，公共注册按批准映射 | 候选首次生成。按 DM §5.6 审查后映射候选创建或候选决策语义，不机械合并。 | TR-01 §11.1–§11.3、§16.1、DM §5.6 | 1、2、3 |
| Swing | `confirmation_time` | `confirmation_time`（TR-01 DTO） | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.confirmation_time`，公共注册按批准映射 | 确认阶段时间。保留原值和精度；有依据时区分 event_time、knowledge_time 和确认 decision_time。确认未发生时的表示待审。 | TR-01 §11.1–§11.3、§16.1、DM §5.6 | 1、2、3 |
| Swing | `invalidation_time` | `invalidation_time`（TR-01 DTO） | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.invalidation_time`，公共注册按批准映射 | 失效阶段时间。保留原值，若属于实际失效判定，仅映射该次版本的决策时间。未失效时的表示待审。 | TR-01 §11.1–§11.3、§16.1、DM §5.6 | 1、2、3 |
| Swing | `created_at` | `created_at`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 读入 `properties.created_at`，公共写入采用批准的映射 | 旧输入只读别名。经语义核对迁移到 record_created_at，公共写入不接受此别名。 | TR-01 §16.1 | 1、2 |

## TradingRange

Python：`TradingRangeVersion`。JSON Schema：`trading_range.schema.json`。

范围身份独立于 MarketStructure。保留每版形成时间和输入。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| TradingRange | `trading_range_id` | `trading_range_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.trading_range_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.12 | 1、2、3 |
| TradingRange | `trading_range_version_id` | `trading_range_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.trading_range_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.12 | 1、2、3 |
| TradingRange | `trading_range_version` | `trading_range_version` | 序号，§13.1 建议 integer / string → int 或 str（待审） | 必填 / 不可空 | `properties.trading_range_version` | 仅排序和展示。 | DM §3.12 | 1、2、3 |
| TradingRange | `instrument_id` | `instrument_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.instrument_id` | 引用 Instrument 稳定身份。 | DM §3.12 | 1、2、3 |
| TradingRange | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.venue_id` | 引用 Venue 稳定身份。 | DM §3.12 | 1、2、3 |
| TradingRange | `timeframe_id` | `timeframe_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_id` | 引用 Timeframe 稳定身份。 | DM §3.12 | 1、2、3 |
| TradingRange | `start_time` | `start_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.start_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.12 | 1、2、3 |
| TradingRange | `recognition_time` | `recognition_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.recognition_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.12 | 1、2、3 |
| TradingRange | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.12、DM §10.7、§12.1、§13.1 | 1、2、3 |
| TradingRange | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.12、DM §10.7、§12.1、§13.1 | 1、2、3 |
| TradingRange | `range_status` | `range_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.range_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.12 | 1、2 |
| TradingRange | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §3.12、DM §10.7、§12.1、§13.1 | 1、2、3 |
| TradingRange | `input_data_snapshot_id` | `input_data_snapshot_id` | 未单列，公共快照逻辑见 §13.1 → UUID 或 str（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.input_data_snapshot_id` | 引用 InputSnapshot。 | DM §3.12、DM §10.7、§12.1、§13.1 | 1、2、3 |
| TradingRange | `supersedes_trading_range_version_id` | `supersedes_trading_range_version_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 发生替代时 / 未明，待 A 审核 | `properties.supersedes_trading_range_version_id` | 精确指向 trading_range_version_id。 | DM §4.4 | 1、2、3 |
| TradingRange | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| TradingRange | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| TradingRange | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| TradingRange | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 必填 / 不可空（首次持久化） | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| TradingRange | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## RangeBoundary

Python：`RangeBoundaryVersion`。JSON Schema：`range_boundary.schema.json`。

边界值和几何结构按适用表示，组合规则待审。版本变更保留区间身份，边界关联引用 AQL-DM §12.4 所需的精确区间版本。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| RangeBoundary | `range_boundary_id` | `range_boundary_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.range_boundary_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `range_boundary_version_id` | `range_boundary_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.range_boundary_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `range_boundary_version` | `range_boundary_version` | 序号，§13.1 建议 integer / string → int 或 str（待审） | 必填 / 不可空 | `properties.range_boundary_version` | 仅排序和展示。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `trading_range_id` | `trading_range_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.trading_range_id` | 引用 TradingRange 稳定身份。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `boundary_type` | `boundary_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.boundary_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.13 | 1、2 |
| RangeBoundary | `boundary_value` | `boundary_value` | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 适用形式必填之一 / 未明，待 A 审核 | `properties.boundary_value` | 与 boundary_geometry 按适用形式表达，互斥与可空细节待审。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `boundary_geometry` | `boundary_geometry` | 未规定可执行类型／全集 → 未定（待 A 审核） | 适用形式必填之一 / 未明，待 A 审核 | `properties.boundary_geometry` | 与 boundary_value 按适用形式表达，几何子结构待审。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `valid_from` | `valid_from` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.valid_from` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `valid_to` | `valid_to` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 是，开放终点 | `properties.valid_to` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.13、DM §10.7、§12.1、§13.1 | 1、2、3 |
| RangeBoundary | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.13、DM §10.7、§12.1、§13.1 | 1、2、3 |
| RangeBoundary | `evidence_ids` | `evidence_ids` | UUID array / ref → UUID 序列或引用载体（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.evidence_ids` | 引用 Evidence 精确版本，引用载体待 A 审核。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `lifecycle_status` | `lifecycle_status` | 受控分类／所列值见约束 → str 枚举（待审范围以约束为准） | 最低清单列项 / 未明，待 A 审核 | `properties.lifecycle_status` | 按对象状态域及 §8.1–§8.5，枚举全集待审。 | DM §3.13 | 1、2、3 |
| RangeBoundary | `trading_range_version_id` | `trading_range_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | TR-03A 接口必备，归属字段待审 / 未明，待 A 审核 | `properties.trading_range_version_id` | 引用 TradingRange 精确版本。 | DM §12.4 | 1、2、3 |
| RangeBoundary | `supersedes_range_boundary_version_id` | `supersedes_range_boundary_version_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 发生替代时 / 未明，待 A 审核 | `properties.supersedes_range_boundary_version_id` | 精确指向 range_boundary_version_id。 | DM §4.4 | 1、2、3 |
| RangeBoundary | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| RangeBoundary | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| RangeBoundary | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| RangeBoundary | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| RangeBoundary | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| RangeBoundary | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 必填 / 不可空（首次持久化） | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| RangeBoundary | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## WyckoffEventFact

Python：`EventFactVersion`。JSON Schema：`event_fact.schema.json`。

事实只保留可观测量价信息及直接行情版本证据。人工来源遵循 §3.14 的独立追溯要求。保留算法抽取版本四项追溯。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| WyckoffEventFact | `event_fact_id` | `event_fact_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.event_fact_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.14、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `fact_version_id` | `fact_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.fact_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.14、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `fact_version` | `fact_version` | 序号，§13.1 建议 integer / string → int 或 str（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.fact_version` | 仅排序和展示。 | DM §3.14、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `instrument_id` | `instrument_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.instrument_id` | 引用 Instrument 稳定身份。 | DM §3.14、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.venue_id` | 引用 Venue 稳定身份。 | DM §3.14 | 1、2、3 |
| WyckoffEventFact | `timeframe_id` | `timeframe_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_id` | 引用 Timeframe 稳定身份。 | DM §3.14 | 1、2、3 |
| WyckoffEventFact | `fact_type` | `fact_type` | 受控分类／所列值见约束 → str 枚举（待审范围以约束为准） | 最低清单列项 / 未明，待 A 审核 | `properties.fact_type` | 仅可观察事实类型。不得写入 Spring、SOS 或吸筹标签，全集待审。 | DM §3.14、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `occurrence_time` | `occurrence_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 点或区间条件必填 / 区间表示时按对象规则待审 | `properties.occurrence_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.14、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `time_precision` | `time_precision` | 受控枚举，§5.4 最低取值 → str 枚举（扩展待审） | 最低清单列项 / 未明，待 A 审核 | `properties.time_precision` | §5.4 至少支持 TICK、MILLISECOND、MICROSECOND、NANOSECOND、BAR_CLOSE、BAR_INTERVAL、DATE_ONLY、UNKNOWN。 | DM §3.14、TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `source_market_data_version_ids` | `source_market_data_version_ids` | UUID array / ref → UUID 序列或引用载体（待审） | 算法抽取时必填 / 未明，待 A 审核 | `properties.source_market_data_version_ids` | 引用 MarketData.market_data_version_id 集合。 直接支持事实的精确行情版本。集合不能替代 InputSnapshot。 | DM §3.14 | 1、2、3 |
| WyckoffEventFact | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法抽取时必填 / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §3.14、DM §10.7、§12.1、§13.1 | 1、2、3 |
| WyckoffEventFact | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法抽取时必填 / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §3.14、DM §10.7、§12.1、§13.1 | 1、2、3 |
| WyckoffEventFact | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法抽取时必填 / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §3.14、DM §10.7、§12.1、§13.1 | 1、2、3 |
| WyckoffEventFact | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 算法抽取时必填 / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §3.14、DM §10.7、§12.1、§13.1 | 1、2、3 |
| WyckoffEventFact | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.14、DM §10.7、§12.1、§13.1、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `data_available_time` | `data_available_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.data_available_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.14、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.14、DM §10.7、§12.1、§13.1、TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `fact_quality_status` | `fact_quality_status` | 受控分类／所列值见约束 → str 枚举（待审范围以约束为准） | 最低清单列项 / 未明，待 A 审核 | `properties.fact_quality_status` | 事实质量域，§13.5 示例 Q1_VALID，适用全集待审。 | DM §3.14、TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `supersedes_fact_version_id` | `supersedes_fact_version_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 最低清单列项 / 未明，待 A 审核 | `properties.supersedes_fact_version_id` | 精确指向 fact_version_id。 | DM §3.14 | 1、2、3 |
| WyckoffEventFact | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 必填 / 不可空（首次持久化） | `properties.record_created_at` | 首次持久化时间。 | DM §3.14、DM §4.1、§5.1 | 1、2、3 |
| WyckoffEventFact | `source_market_data_ids` | `source_market_data_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 可选 / 未明，待 A 审核 | `properties.source_market_data_ids` | 引用 MarketData.market_data_id 集合。 | DM §3.14 | 1、2、3 |
| WyckoffEventFact | `occurrence_time_start` | `occurrence_time_start` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 区间形式示例，表示待审 / 未明，待 A 审核 | `properties.occurrence_time_start`（候选） | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §13.5 | 1、2、3 |
| WyckoffEventFact | `occurrence_time_end` | `occurrence_time_end` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 区间形式示例，表示待审 / 未明，待 A 审核 | `properties.occurrence_time_end`（候选） | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §13.5 | 1、2、3 |
| WyckoffEventFact | `event_time_start` | `event_time_start` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | OHLC 仅可定位区间时，字段落位待审 / 未明，待 A 审核 | `properties.event_time_start`（候选） | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §5.4 | 1、2、3 |
| WyckoffEventFact | `event_time_end` | `event_time_end` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | OHLC 仅可定位区间时，字段落位待审 / 未明，待 A 审核 | `properties.event_time_end`（候选） | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §5.4 | 1、2、3 |
| WyckoffEventFact | `event_time` | `event_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 按事件精度 / 精度不足时可空 | `properties.event_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §12.5、§5.1 | 1、2、3 |
| WyckoffEventFact | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| WyckoffEventFact | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

以下为该对象独有或异名的 TR-01 属性。原名已与 DM 一致的字段在上表保留，并同时标注 TR-01 来源。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| WyckoffEventFact | `venue` | `venue`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.venue`，公共注册按批准映射 | 用批准的字典或历史记录解析至 venue_id，不凭名称替代；保留 TR-01 合同字段。 | TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `timeframe` | `timeframe`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.timeframe`，公共注册按批准映射 | 解析至含对齐政策的 timeframe_id，不凭周期字符串猜测。 | TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `price_start` | `price_start`（TR-01 DTO） | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 适用时 / 未明，待 A 审核 | TR-01 `properties.price_start`，公共注册按批准映射 | 保留 TR-01 原名及语义。 | TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `price_end` | `price_end`（TR-01 DTO） | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | 适用时 / 未明，待 A 审核 | TR-01 `properties.price_end`，公共注册按批准映射 | 保留 TR-01 原名及语义。 | TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `price_extreme` | `price_extreme`（TR-01 DTO） | 明确精度和单位的数值，§13.2 → Decimal 或整数 tick（待审） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.price_extreme`，公共注册按批准映射 | 保留 TR-01 原名及语义。 | TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `volume_measurements` | `volume_measurements`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.volume_measurements`，公共注册按批准映射 | 保留 TR-01 原名及语义。 | TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `source_data_ids` | `source_data_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.source_data_ids`，公共注册按批准映射 | 引用 TR-01 来源标识，公共接口须解析精确行情版本。 保留 TR-01 原名及语义。 | TR-01 §26.2 | 1、2、3 |
| WyckoffEventFact | `supersedes_fact_version` | `supersedes_fact_version`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 读入 `properties.supersedes_fact_version`，公共写入采用批准的映射 | 旧输入只读别名，须解析为 supersedes_fact_version_id，序号不能直接作为版本 ID。 | TR-01 §26.2 | 1、2 |
| WyckoffEventFact | `record_created_time` | `record_created_time`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 读入 `properties.record_created_time`，公共写入采用批准的映射 | 旧输入只读别名，迁移到 record_created_at。 | TR-01 §26.2 | 1、2 |

## EventInterpretation

Python：`EventInterpretation`。JSON Schema：`event_interpretation.schema.json`。

每条解释记录有独立 ID，竞争解释允许并存。详情见 TR-01 §26.3。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| EventInterpretation | `event_interpretation_id` | `event_interpretation_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.event_interpretation_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.15、TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `event_interpretation_lineage_id` | `event_interpretation_lineage_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 谱系可选 / 是 | `properties.event_interpretation_lineage_id` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.15、TR-01 §26.3 | 1、2 |
| EventInterpretation | `interpretation_version` | `interpretation_version` | 序号，§13.1 建议 integer / string → int 或 str（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.interpretation_version` | 仅排序和展示。 | DM §3.15、TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `event_type` | `event_type` | 受控分类／所列值见约束 → str 枚举（待审范围以约束为准） | 最低清单列项 / 未明，待 A 审核 | `properties.event_type` | 独立理论解释类型，见 TR-01 §26.3，全集待审。 | DM §3.15、TR-01 §26.3 | 1、2 |
| EventInterpretation | `event_fact_version_ids` | `event_fact_version_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.event_fact_version_ids` | 引用 WyckoffEventFact.fact_version_id 集合。 解释一项或多项事实，以精确 fact_version_id 追溯。 | DM §3.15 | 1、2、3 |
| EventInterpretation | `interpretation_status` | `interpretation_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.interpretation_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.15、TR-01 §26.3 | 1、2 |
| EventInterpretation | `interpretation_certainty` | `interpretation_certainty` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.interpretation_certainty` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.15、TR-01 §26.3 | 1、2 |
| EventInterpretation | `rule_version_id` | `rule_version_id` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.rule_version_id` | 引用 精确规则版本，规则对象载体待审。 | DM §3.15 | 1、2、3 |
| EventInterpretation | `source_reference_ids` | `source_reference_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.source_reference_ids` | 引用 上游来源引用，允许类型与载体待审。 | DM §3.15、TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `valid_from` | `valid_from` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.valid_from` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.15、TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `valid_to` | `valid_to` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 是，开放终点 | `properties.valid_to` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.15、TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.15、DM §10.7、§12.1、§13.1、TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.15、DM §10.7、§12.1、§13.1、TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `supersedes_interpretation_id` | `supersedes_interpretation_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 最低清单列项 / 未明，待 A 审核 | `properties.supersedes_interpretation_id` | 精确指向 event_interpretation_id。 | DM §3.15、TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §3.15、DM §4.1、§5.1 | 1、2、3 |
| EventInterpretation | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| EventInterpretation | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| EventInterpretation | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| EventInterpretation | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| EventInterpretation | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| EventInterpretation | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

以下为该对象独有或异名的 TR-01 属性。原名已与 DM 一致的字段在上表保留，并同时标注 TR-01 来源。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| EventInterpretation | `event_fact_ids` | `event_fact_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.event_fact_ids`，公共注册按批准映射 | 引用 TR-01 事实稳定 ID，公共追溯须解析 fact_version_id。 保留 TR-01 原名及语义。 | TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `context_structure_interpretation_ids` | `context_structure_interpretation_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.context_structure_interpretation_ids`，公共注册按批准映射 | 引用 StructureInterpretation 精确记录。 保留 TR-01 原名及语义。 | TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `supporting_evidence_ids` | `supporting_evidence_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.supporting_evidence_ids`，公共注册按批准映射 | 引用 支持证据，TR-01 载体，公共精确版本表示待审。 保留 TR-01 原名及语义。 | TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `contradictory_evidence_ids` | `contradictory_evidence_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.contradictory_evidence_ids`，公共注册按批准映射 | 引用 反对证据，TR-01 载体，公共精确版本表示待审。 保留 TR-01 原名及语义。 | TR-01 §26.3 | 1、2、3 |
| EventInterpretation | `alternative_interpretations` | `alternative_interpretations`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.alternative_interpretations`，公共注册按批准映射 | 保留 TR-01 原名及语义。 | TR-01 §26.3 | 1、2 |
| EventInterpretation | `rule_ids` | `rule_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.rule_ids`，公共注册按批准映射 | 保留 TR-01 原名及语义。 | TR-01 §26.3 | 1、2 |
| EventInterpretation | `created_at` | `created_at`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 读入 `properties.created_at`，公共写入采用批准的映射 | 旧输入只读别名。经语义核对迁移到 record_created_at，公共写入不接受此别名。 | TR-01 §26.3 | 1、2 |

## MarketStructure

Python：`MarketStructureVersion`。JSON Schema：`market_structure.schema.json`。

连续演化保持 structure_id。真实拆分/合并创建新身份并保留来源。结构解释变化本身不变更结构身份。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| MarketStructure | `structure_id` | `structure_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.structure_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.16 | 1、2、3 |
| MarketStructure | `structure_version_id` | `structure_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 结构本体或组成关系变化时必填 / 未明，待 A 审核 | `properties.structure_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 仅结构本体或组成关系变化需要新版本，解释变化不触发。 | DM §3.16 | 1、2、3 |
| MarketStructure | `structure_version` | `structure_version` | 序号，§13.1 建议 integer / string → int 或 str（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.structure_version` | 仅排序和展示。 | DM §3.16 | 1、2、3 |
| MarketStructure | `instrument_id` | `instrument_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.instrument_id` | 引用 Instrument 稳定身份。 | DM §3.16 | 1、2、3 |
| MarketStructure | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.venue_id` | 引用 Venue 稳定身份。 | DM §3.16 | 1、2、3 |
| MarketStructure | `timeframe_id` | `timeframe_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_id` | 引用 Timeframe 稳定身份。 | DM §3.16 | 1、2、3 |
| MarketStructure | `structure_start_time` | `structure_start_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.structure_start_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.16 | 1、2、3 |
| MarketStructure | `structure_status` | `structure_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.structure_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.16 | 1、2 |
| MarketStructure | `valid_from` | `valid_from` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.valid_from` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.16 | 1、2、3 |
| MarketStructure | `valid_to` | `valid_to` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 是，开放终点 | `properties.valid_to` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.16 | 1、2、3 |
| MarketStructure | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.16、DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketStructure | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketStructure | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketStructure | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketStructure | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketStructure | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketStructure | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketStructure | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| MarketStructure | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## StructureInterpretation

Python：`StructureInterpretation`。JSON Schema：`structure_interpretation.schema.json`。

保留结构与各精确输入版本。每条解释记录有独立 ID。详情见 TR-01 §26.4。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| StructureInterpretation | `structure_interpretation_id` | `structure_interpretation_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.structure_interpretation_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.17、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `structure_interpretation_lineage_id` | `structure_interpretation_lineage_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 谱系可选 / 未明，待 A 审核 | `properties.structure_interpretation_lineage_id` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.17、TR-01 §26.4 | 1、2 |
| StructureInterpretation | `structure_id` | `structure_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.structure_id` | 引用 MarketStructure 稳定身份。 指向既有结构身份，解释版本变化不创建新 structure_id。 | DM §3.17、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `interpretation_version` | `interpretation_version` | 序号，§13.1 建议 integer / string → int 或 str（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.interpretation_version` | 仅排序和展示。 | DM §3.17、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `structure_type` | `structure_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.structure_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.17、TR-01 §26.4 | 1、2 |
| StructureInterpretation | `phase_context` | `phase_context` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.phase_context` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.17、TR-01 §26.4 | 1、2 |
| StructureInterpretation | `event_interpretation_ids` | `event_interpretation_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.event_interpretation_ids` | 引用 EventInterpretation 不可变记录 ID 集合。 | DM §3.17、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `event_fact_version_ids` | `event_fact_version_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.event_fact_version_ids` | 引用 WyckoffEventFact.fact_version_id 集合。 | DM §3.17 | 1、2、3 |
| StructureInterpretation | `swing_version_ids` | `swing_version_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.swing_version_ids` | 引用 Swing.swing_version_id 集合。 | DM §3.17 | 1、2、3 |
| StructureInterpretation | `trading_range_version_ids` | `trading_range_version_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.trading_range_version_ids` | 引用 TradingRange.trading_range_version_id 集合。 | DM §3.17 | 1、2、3 |
| StructureInterpretation | `boundary_version_ids` | `boundary_version_ids` | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.boundary_version_ids` | 引用 RangeBoundary.range_boundary_version_id 集合。 | DM §3.17 | 1、2、3 |
| StructureInterpretation | `interpretation_certainty` | `interpretation_certainty` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.interpretation_certainty` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.17、TR-01 §26.4 | 1、2 |
| StructureInterpretation | `valid_from` | `valid_from` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.valid_from` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.17、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `valid_to` | `valid_to` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 是，开放终点 | `properties.valid_to` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.17、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.17、DM §10.7、§12.1、§13.1、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.17、DM §10.7、§12.1、§13.1、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `supersedes_structure_interpretation_id` | `supersedes_structure_interpretation_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 最低清单列项 / 未明，待 A 审核 | `properties.supersedes_structure_interpretation_id` | 精确指向 structure_interpretation_id。 | DM §3.17、TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §3.17、DM §4.1、§5.1 | 1、2、3 |
| StructureInterpretation | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| StructureInterpretation | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| StructureInterpretation | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| StructureInterpretation | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| StructureInterpretation | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| StructureInterpretation | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

以下为该对象独有或异名的 TR-01 属性。原名已与 DM 一致的字段在上表保留，并同时标注 TR-01 来源。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| StructureInterpretation | `event_fact_ids` | `event_fact_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.event_fact_ids`，公共注册按批准映射 | 引用 TR-01 事实稳定 ID，公共追溯须解析 fact_version_id。 保留 TR-01 原名及语义。 | TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `swing_ids` | `swing_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.swing_ids`，公共注册按批准映射 | 引用 TR-01 Swing 稳定 ID，公共追溯须解析 swing_version_id。 保留 TR-01 原名及语义。 | TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `range_ids` | `range_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.range_ids`，公共注册按批准映射 | 引用 TR-01 区间稳定 ID，公共追溯须解析 trading_range_version_id。 保留 TR-01 原名及语义。 | TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `boundary_ids` | `boundary_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.boundary_ids`，公共注册按批准映射 | 引用 TR-01 边界稳定 ID，公共追溯须解析 range_boundary_version_id。 保留 TR-01 原名及语义。 | TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `supporting_evidence_ids` | `supporting_evidence_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.supporting_evidence_ids`，公共注册按批准映射 | 引用 支持证据，TR-01 载体，公共精确版本表示待审。 保留 TR-01 原名及语义。 | TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `contradictory_evidence_ids` | `contradictory_evidence_ids`（TR-01 DTO） | 集合语义，元素类型／引用载体待审 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.contradictory_evidence_ids`，公共注册按批准映射 | 引用 反对证据，TR-01 载体，公共精确版本表示待审。 保留 TR-01 原名及语义。 | TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `lifecycle_status` | `lifecycle_status`（TR-01 DTO） | 受控分类／所列值见约束 → str 枚举（待审范围以约束为准） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 `properties.lifecycle_status`，公共注册按批准映射 | 按对象状态域及 §8.1–§8.5，枚举全集待审。 保留 TR-01 原名及语义。 | TR-01 §26.4 | 1、2、3 |
| StructureInterpretation | `created_at` | `created_at`（TR-01 DTO） | 未规定可执行类型／全集 → 未定（待 A 审核） | TR-01 最低清单，未明细处待审 / 未明，待 A 审核 | TR-01 读入 `properties.created_at`，公共写入采用批准的映射 | 旧输入只读别名。经语义核对迁移到 record_created_at，公共写入不接受此别名。 | TR-01 §26.4 | 1、2 |

## MarketRegime

Python：`MarketRegimeVersion`。JSON Schema：`market_regime.schema.json`。

独立市场状态，不承载威科夫结构解释。只在有依据时关联。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| MarketRegime | `market_regime_id` | `market_regime_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.market_regime_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.18 | 1、2、3 |
| MarketRegime | `market_regime_version_id` | `market_regime_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.market_regime_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.18 | 1、2、3 |
| MarketRegime | `instrument_id` | `instrument_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.instrument_id` | 引用 Instrument 稳定身份。 | DM §3.18 | 1、2、3 |
| MarketRegime | `venue_id` | `venue_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.venue_id` | 引用 Venue 稳定身份。 | DM §3.18 | 1、2、3 |
| MarketRegime | `timeframe_id` | `timeframe_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.timeframe_id` | 引用 Timeframe 稳定身份。 | DM §3.18 | 1、2、3 |
| MarketRegime | `regime_type` | `regime_type` | 受控分类／所列值见约束 → str 枚举（待审范围以约束为准） | 最低清单列项 / 未明，待 A 审核 | `properties.regime_type` | §3.18 给出 UPTREND、DOWNTREND、RANGE、TRANSITION、UNKNOWN 示例，全集待审。 | DM §3.18 | 1、2 |
| MarketRegime | `confidence` | `confidence` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.confidence` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.18 | 1、2 |
| MarketRegime | `valid_from` | `valid_from` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.valid_from` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.18 | 1、2、3 |
| MarketRegime | `valid_to` | `valid_to` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 是，开放终点 | `properties.valid_to` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.18 | 1、2、3 |
| MarketRegime | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.18、DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketRegime | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.18、DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketRegime | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §3.18、DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketRegime | `evidence_ids` | `evidence_ids` | UUID array / ref → UUID 序列或引用载体（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.evidence_ids` | 引用 Evidence 精确版本，引用载体待 A 审核。 | DM §3.18 | 1、2、3 |
| MarketRegime | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketRegime | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketRegime | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketRegime | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 算法判断或计算时（按字段语义） / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| MarketRegime | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| MarketRegime | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## Evidence

Python：`EvidenceVersion`。JSON Schema：`evidence.schema.json`。

保留可追溯来源、测量、单位、规则和方向。精确来源通过对象类型与版本 ID 成对定位。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Evidence | `evidence_id` | `evidence_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.evidence_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.19 | 1、2、3 |
| Evidence | `evidence_version_id` | `evidence_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.evidence_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.19 | 1、2、3 |
| Evidence | `evidence_type` | `evidence_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.evidence_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.19 | 1、2 |
| Evidence | `source_object_type` | `source_object_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.source_object_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.19 | 1、2 |
| Evidence | `source_object_version_id` | `source_object_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.source_object_version_id` | 引用 source_object_type 对应的对象版本。 | DM §3.19 | 1、2、3 |
| Evidence | `observation_time` | `observation_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.observation_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.19 | 1、2、3 |
| Evidence | `data_available_time` | `data_available_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.data_available_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.19 | 1、2、3 |
| Evidence | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.19、DM §10.7、§12.1、§13.1 | 1、2、3 |
| Evidence | `measurement` | `measurement` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.measurement` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.19 | 1、2 |
| Evidence | `unit` | `unit` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.unit` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.19 | 1、2 |
| Evidence | `evidence_direction` | `evidence_direction` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.evidence_direction` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.19 | 1、2 |
| Evidence | `rule_id` | `rule_id` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.rule_id` | 引用 逻辑规则标识。 | DM §3.19 | 1、2、3 |
| Evidence | `rule_version_id` | `rule_version_id` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.rule_version_id` | 引用 精确规则版本，规则对象载体待审。 | DM §3.19 | 1、2、3 |
| Evidence | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §3.19、DM §4.1、§5.1 | 1、2、3 |
| Evidence | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Evidence | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Evidence | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Evidence | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Evidence | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Evidence | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| Evidence | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## Annotation

Python：`AnnotationVersion`。JSON Schema：`annotation.schema.json`。

人工记录不覆盖行情或算法输出。使用内部匿名或角色 ID，保留标注规范及争议处置。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Annotation | `annotation_id` | `annotation_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.annotation_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.20、DM §3.1 | 1、2、3 |
| Annotation | `annotation_version_id` | `annotation_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.annotation_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.20、DM §3.1 | 1、2、3 |
| Annotation | `annotator_id` | `annotator_id` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.annotator_id` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.20 | 1、2 |
| Annotation | `annotation_guideline_version` | `annotation_guideline_version` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.annotation_guideline_version` | 引用 标注规范版本。 | DM §3.20 | 1、2、3 |
| Annotation | `target_object_type` | `target_object_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.target_object_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.20 | 1、2 |
| Annotation | `target_object_version_id` | `target_object_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.target_object_version_id` | 引用 target_object_type 对应的对象版本。 | DM §3.20 | 1、2、3 |
| Annotation | `label` | `label` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.label` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.20 | 1、2 |
| Annotation | `rationale` | `rationale` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.rationale` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.20 | 1、2 |
| Annotation | `evaluation_time` | `evaluation_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.evaluation_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §3.20 | 1、2、3 |
| Annotation | `review_status` | `review_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.review_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §3.20 | 1、2 |
| Annotation | `adjudication_id` | `adjudication_id` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 是 | `properties.adjudication_id` | 引用 人工仲裁记录，接口待审。 | DM §3.20 | 1、2、3 |
| Annotation | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §3.20、DM §4.1、§5.1 | 1、2、3 |
| Annotation | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## AlgorithmRun

Python：`AlgorithmRun`。JSON Schema：`algorithm_run.schema.json`。

每次执行独立分配 ID。Run 层无通用 decision_time。完成时间不能回填输出。运行终态与不可变存档见方案 §5.2。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| AlgorithmRun | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.algorithm_run_id` | 本次 Run 的唯一 ID，每次运行新建。 | DM §10.1、DM §3.1 | 1、2、3 |
| AlgorithmRun | `algorithm_id` | `algorithm_id` | string / UUID（§10.1 对 Run） → str 或 UUID，表示待审 | 必填 / 不可空 | `properties.algorithm_id` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.1 | 1、2 |
| AlgorithmRun | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `algorithm_name` | `algorithm_name` | string → str | 必填 / 不可空 | `properties.algorithm_name` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.1 | 1、2 |
| AlgorithmRun | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 必填 / 不可空 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `input_dataset_id` | `input_dataset_id` | UUID / string → UUID 或 str，表示待审 | 必填 / 不可空 | `properties.input_dataset_id` | 引用 输入数据集。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 必填 / 不可空 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `input_data_version_manifest` | `input_data_version_manifest` | URI / hash / ref → str 或类型化引用（待审） | 必填 / 不可空 | `properties.input_data_version_manifest` | 引用 精确输入清单，按 §10.1 使用 URI、摘要或引用。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 必填 / 不可空 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `max_input_data_available_time` | `max_input_data_available_time` | timestamp → datetime（UTC） | 必填 / 不可空 | `properties.max_input_data_available_time` | 与 Manifest 汇总一致。空输入的状态和表示待审。 | DM §10.1 | 1、2 |
| AlgorithmRun | `processing_started_at` | `processing_started_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 必填 / 不可空 | `properties.processing_started_at` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `processing_completed_at` | `processing_completed_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 结束后必填 / 未明，待 A 审核 | `properties.processing_completed_at` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `run_status` | `run_status` | enum → str 枚举 | 必填 / 不可空 | `properties.run_status` | QUEUED、RUNNING、SUCCEEDED、PARTIAL、FAILED、CANCELLED。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `output_object_version_ids` | `output_object_version_ids` | array / ref → 精确版本引用集合或引用载体（待审） | 失败或无输出可为空 / 未明，待 A 审核 | `properties.output_object_version_ids` | 引用 此次 Run 产出的精确对象版本清单。 | DM §10.1 | 1、2、3 |
| AlgorithmRun | `code_revision` | `code_revision` | string → str | 正式开发后必填 / 未明，待 A 审核 | `properties.code_revision` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.1 | 1、2 |
| AlgorithmRun | `environment_fingerprint` | `environment_fingerprint` | string / hash → str（摘要格式待审） | 正式运行必填 / 未明，待 A 审核 | `properties.environment_fingerprint` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.1 | 1、2 |
| AlgorithmRun | `random_seed` | `random_seed` | integer / string → int 或 str（待审） | 含随机过程时必填 / 无随机过程可空 | `properties.random_seed` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.1 | 1、2 |
| AlgorithmRun | `error_code` | `error_code` | string / ref（§10.1 合列） → str 或引用（待审） | 失败时必填 / 未明，待 A 审核 | `properties.error_code` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.1 | 1、2 |
| AlgorithmRun | `error_details_ref` | `error_details_ref` | string / ref（§10.1 合列） → str 或引用（待审） | 失败时必填 / 未明，待 A 审核 | `properties.error_details_ref` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.1 | 1、2 |
| AlgorithmRun | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 必填 / 不可空（首次持久化） | `properties.record_created_at` | 运行首次持久化时间，不等于执行完成或逐条输出的决策时间。 首次持久化时间。 | DM §10.1、DM §4.1、§5.1 | 1、2、3 |
| AlgorithmRun | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## AlgorithmVersion

Python：`AlgorithmVersion`。JSON Schema：`algorithm_version.schema.json`。

规范版本与代码构建版本分开。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| AlgorithmVersion | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §10.2、DM §3.1 | 1、2、3 |
| AlgorithmVersion | `algorithm_id` | `algorithm_id` | 稳定算法标识，编码未单独规定 → UUID 或 str（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_id` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.2、DM §3.1 | 1、2 |
| AlgorithmVersion | `algorithm_version` | `algorithm_version` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_version` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.2、DM §3.1 | 1、2 |
| AlgorithmVersion | `algorithm_family` | `algorithm_family` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.algorithm_family` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.2 | 1、2 |
| AlgorithmVersion | `specification_version` | `specification_version` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.specification_version` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.2 | 1、2 |
| AlgorithmVersion | `implementation_revision` | `implementation_revision` | 未规定可执行类型／全集 → 未定（待 A 审核） | 开发后必填 / 未明，待 A 审核 | `properties.implementation_revision` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.2 | 1、2 |
| AlgorithmVersion | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §10.2、DM §4.1、§5.1 | 1、2、3 |
| AlgorithmVersion | `approval_status` | `approval_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.approval_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.2 | 1、2 |
| AlgorithmVersion | `change_summary` | `change_summary` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.change_summary` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.2 | 1、2 |
| AlgorithmVersion | `supersedes_algorithm_version_id` | `supersedes_algorithm_version_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 最低清单列项 / 未明，待 A 审核 | `properties.supersedes_algorithm_version_id` | 精确指向 algorithm_version_id。 | DM §10.2 | 1、2、3 |
| AlgorithmVersion | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## ParameterSet

Python：`ParameterSetVersion`。JSON Schema：`parameter_set.schema.json`。

保存参数值、单位、精度与适用周期，验证参数 Schema，算法与参数版本独立。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| ParameterSet | `parameter_set_id` | `parameter_set_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.parameter_set_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §10.3、DM §3.1 | 1、2、3 |
| ParameterSet | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.parameter_set_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §10.3、DM §3.1 | 1、2、3 |
| ParameterSet | `parameter_schema_version` | `parameter_schema_version` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.parameter_schema_version` | 引用 参数 Schema 版本。 | DM §10.3 | 1、2、3 |
| ParameterSet | `parameter_values` | `parameter_values` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.parameter_values` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.3 | 1、2 |
| ParameterSet | `unit_definitions` | `unit_definitions` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.unit_definitions` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.3 | 1、2 |
| ParameterSet | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §10.3、DM §4.1、§5.1 | 1、2、3 |
| ParameterSet | `supersedes_parameter_set_version_id` | `supersedes_parameter_set_version_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 最低清单列项 / 未明，待 A 审核 | `properties.supersedes_parameter_set_version_id` | 精确指向 parameter_set_version_id。 | DM §10.3 | 1、2、3 |
| ParameterSet | `approval_status` | `approval_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.approval_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §10.3 | 1、2 |
| ParameterSet | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

## ValidationRecord

Python：`ValidationRecord`。JSON Schema：`validation_record.schema.json`。

§3.23 和 §12.6 已规定内容及语义，具体字段名及结构见下方待审条目。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| ValidationRecord | `validation_record_id` | `validation_record_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 身份字段 / 未明，待 A 审核 | `properties.validation_record_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.1 | 1、2、3 |
| ValidationRecord | `validation_record_version_id` | `validation_record_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 版本化时 / 未明，待 A 审核 | `properties.validation_record_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §3.1 | 1、2、3 |
| ValidationRecord | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ValidationRecord | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ValidationRecord | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ValidationRecord | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ValidationRecord | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ValidationRecord | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1、DM §12.6 | 1、2、3 |
| ValidationRecord | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ValidationRecord | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §4.1、§5.1 | 1、2、3 |
| ValidationRecord | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

| 正式对象 | 已规定的要求 | 正式字段名／Python 属性／Schema 属性 | 正式类型与可空性 | 约束和引用 | 来源及校验层级 |
|---|---|---|---|---|---|
| ValidationRecord | 验证目标 | 未给出逐项字段名，待 A 审核 | 语义必备，类型与可空性待审 | 指向被验证的精确对象版本、算法或运行 | DM §3.23、§12.6，Validation Layer 2、3 |
| ValidationRecord | 数据样本版本与数据快照 | 未给出逐项字段名，待 A 审核 | 语义必备，类型与可空性待审 | 解析精确行情版本和样本，不得用时间范围代替身份 | DM §3.23、§12.6，Validation Layer 2、3 |
| ValidationRecord | 方法版本、统计方法及指标定义版本 | 未给出逐项字段名，待 A 审核 | 语义必备，类型与可空性待审 | 追溯验证方法和指标定义 | DM §3.23、§12.6，Validation Layer 2、3 |
| ValidationRecord | 切分规则与时间范围 | 未给出逐项字段名，待 A 审核 | 语义必备，类型与可空性待审 | 训练、开发、验证和封存样本隔离 | DM §3.23、§12.6，Validation Layer 2、3 |
| ValidationRecord | 标注规范版本 | 未给出逐项字段名，待 A 审核 | 语义必备，类型与可空性待审 | 追溯标注规范，不能把一致性当作理论有效性 | DM §3.23、§12.6，Validation Layer 2、3 |
| ValidationRecord | 结果 | 未给出逐项字段名，待 A 审核 | 语义必备，类型与可空性待审 | 样本不足、缺陷、争议或统计功效不足时为 INCONCLUSIVE | DM §3.23、§12.6，Validation Layer 2、3 |
| ValidationRecord | 限制 | 未给出逐项字段名，待 A 审核 | 语义必备，类型与可空性待审 | 记录验证的适用条件和证据限制 | DM §3.23、§12.6，Validation Layer 2、3 |
| ValidationRecord | 审批状态与复核记录 | 未给出逐项字段名，待 A 审核 | 语义必备，类型与可空性待审 | 保留审批和复核语义，重跑创建新记录 | DM §3.23、§12.6，Validation Layer 2、3 |

## ObjectRelationship

Python：`ObjectRelationshipVersion`。JSON Schema：`object_relationship.schema.json`。

关系自身版本化。两端按类型、身份、不可变版本配对。Primary Parent 另执行时态图约束。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| ObjectRelationship | `relationship_id` | `relationship_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.relationship_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §7.3、DM §3.1 | 1、2、3 |
| ObjectRelationship | `relationship_version_id` | `relationship_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.relationship_version_id` | 本对象身份，按类型域区分，版本记录不可覆盖。 | DM §7.3、DM §3.1 | 1、2、3 |
| ObjectRelationship | `relationship_type` | `relationship_type` | 受控枚举 → str 枚举（集合待审） | 最低清单列项 / 未明，待 A 审核 | `properties.relationship_type` | 按 §7.1、§7.3 选择关系类型。§7.1 的 SWING_PRIMARY_PARENT 与 §13.7 示例 PRIMARY_PARENT 的落线值待审。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `source_object_type` | `source_object_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.source_object_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §7.3 | 1、2 |
| ObjectRelationship | `source_object_id` | `source_object_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.source_object_id` | 引用 source_object_type 对应的稳定对象。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `source_object_version_id` | `source_object_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.source_object_version_id` | 引用 source_object_type 对应的对象版本。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `target_object_type` | `target_object_type` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.target_object_type` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §7.3 | 1、2 |
| ObjectRelationship | `target_object_id` | `target_object_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.target_object_id` | 引用 target_object_type 对应的稳定对象。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `target_object_version_id` | `target_object_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 最低清单列项 / 未明，待 A 审核 | `properties.target_object_version_id` | 引用 target_object_type 对应的对象版本。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `valid_from` | `valid_from` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.valid_from` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `valid_to` | `valid_to` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 是，开放终点 | `properties.valid_to` | 右开终点。无已知终止时为 null。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `knowledge_time` | `knowledge_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.knowledge_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §7.3、DM §10.7、§12.1、§13.1 | 1、2、3 |
| ObjectRelationship | `decision_time` | `decision_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 最低清单列项 / 未明，待 A 审核 | `properties.decision_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §7.3、DM §10.7、§12.1、§13.1 | 1、2、3 |
| ObjectRelationship | `record_created_at` | `record_created_at` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 不可变记录必填 / 不可空 | `properties.record_created_at` | 首次持久化时间。 | DM §7.3、DM §4.1、§5.1 | 1、2、3 |
| ObjectRelationship | `relationship_status` | `relationship_status` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.relationship_status` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §7.3 | 1、2 |
| ObjectRelationship | `reason_code` | `reason_code` | 未规定可执行类型／全集 → 未定（待 A 审核） | 最低清单列项 / 未明，待 A 审核 | `properties.reason_code` | 字段级范围、表示或字典未规定处待 A 审核。 | DM §7.3 | 1、2 |
| ObjectRelationship | `evidence_ids` | `evidence_ids` | UUID array / ref → UUID 序列或引用载体（待审） | 最低清单列项 / 未明，待 A 审核 | `properties.evidence_ids` | 引用 Evidence 精确版本，引用载体待 A 审核。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `supersedes_relationship_version_id` | `supersedes_relationship_version_id` | 精确版本 ID，§4.4、§13.1 → UUID（需要空值时表示待审） | 最低清单列项 / 未明，待 A 审核 | `properties.supersedes_relationship_version_id` | 精确指向 relationship_version_id。 | DM §7.3 | 1、2、3 |
| ObjectRelationship | `algorithm_run_id` | `algorithm_run_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.algorithm_run_id` | 引用 AlgorithmRun。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ObjectRelationship | `algorithm_version_id` | `algorithm_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.algorithm_version_id` | 引用 AlgorithmVersion 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ObjectRelationship | `parameter_set_version_id` | `parameter_set_version_id` | UUID（§13.1 通用逻辑类型建议） → UUID | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.parameter_set_version_id` | 引用 ParameterSet 精确版本。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ObjectRelationship | `input_snapshot_id` | `input_snapshot_id` | UUID / string → UUID 或 str，表示待审 | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.input_snapshot_id` | 引用 InputSnapshot。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ObjectRelationship | `data_cutoff_time` | `data_cutoff_time` | 时间戳（UTC 公共时间） → datetime（带 UTC 时区） | 仅在记录本身属于算法判断或计算输出时 / 未明，待 A 审核 | `properties.data_cutoff_time` | 遵循 DM §5 的时间语义，公共时间统一 UTC。 | DM §10.7、§12.1、§13.1 | 1、2、3 |
| ObjectRelationship | `schema_version` | `schema_version` | string → str | 须可追溯，放在记录还是封装待审 / 未明，待 A 审核 | `properties.schema_version` | 对应历史合同版本，载体待审。 | DM §13.1 | 1、2 |

### ObjectRelationship 的原子切换审计字段

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| ObjectRelationship | `transaction_id` | `transaction_id`（候选落位） | 关系事务标识，编码待审 | 需要原子切换时必备 / 空值策略待审 | `properties.transaction_id`（待审） | 关旧、开新和候选状态变更归属同一事务。 | DM §6.3、§6.5 | 1、2、3 |
| ObjectRelationship | `decision_sequence` | `decision_sequence`（候选落位） | 单调序号 → int（工程建议） | 同一执行器同时间戳排序场景 / 待审 | `properties.decision_sequence`（待审） | 按执行器和决策顺序排列。 | DM §6.5 | 1、2、3 |
| ObjectRelationship | `causation_id` | `causation_id`（候选落位） | 因果追踪标识，编码待审 | 适用时 / 待审 | `properties.causation_id`（待审） | 引用导致此关系变更的动作或记录，载体待审。 | DM §6.5 | 1、2、3 |
| ObjectRelationship | `correlation_id` | `correlation_id`（候选落位） | 关联追踪标识，编码待审 | 适用时 / 待审 | `properties.correlation_id`（待审） | 关联同一动作链上下文，载体待审。 | DM §6.5 | 1、2、3 |

## TR-01 专用接口及待审映射

### Swing 锚点

TR-01 §16.1 的三个锚点字段与 §16.2 的 Anchor 记录配套。DM §7.1 要求起点和候选终点可追溯，DM §13.6 给出 `start_pivot_version_id` 和 `candidate_end_pivot_version_id` 示例。确认终点必须在确认状态下有可追溯的锚点语义。两份规范未给出确认终点精确 Pivot 版本字段的统一名字，具体落位交 A 审核。无法确认 Anchor 与 PivotVersion 的版本对应时拒绝推导。候选与确认锚点分别保存，既有 Anchor 版本只读。

| 正式对象 | 正式字段名 | Python 字段 | 正式逻辑类型 → Python 类型 | 必填 / 可空 | Schema 属性 | 约束及引用关系 | 规范来源 | 校验层级 |
|---|---|---|---|---|---|---|---|---|
| Pivot / Anchor（TR-01） | `anchor_id` | `anchor_id`（TR-01 DTO） | 未规定可执行类型，待 A 审核 | 最低字段列项 / 适用条件与空值待审 | `properties.anchor_id`（TR-01 DTO） | Anchor 身份，锚点角色引用目标。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `anchor_version` | `anchor_version`（TR-01 DTO） | 版本序号类型待 A 审核 | 最低字段列项 / 适用条件与空值待审 | `properties.anchor_version`（TR-01 DTO） | Anchor 版本标识，精确引用策略待审。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `swing_id` | `swing_id`（TR-01 DTO） | DM 通用 UUID → UUID | 最低字段列项 / 适用条件与空值待审 | `properties.swing_id`（TR-01 DTO） | Swing 稳定身份。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `anchor_role` | `anchor_role`（TR-01 DTO） | 未规定可执行类型，待 A 审核 | 最低字段列项 / 适用条件与空值待审 | `properties.anchor_role`（TR-01 DTO） | 起点、候选终点或确认终点的对应角色。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `price` | `price`（TR-01 DTO） | 精确数值与单位 → Decimal 候选，待审 | 最低字段列项 / 适用条件与空值待审 | `properties.price`（TR-01 DTO） | 保留 TR-01 字段语义及来源。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `occurrence_time` | `occurrence_time`（TR-01 DTO） | 时间语义，DM §5 → UTC datetime | 最低字段列项 / 适用条件与空值待审 | `properties.occurrence_time`（TR-01 DTO） | 保留 TR-01 字段语义及来源。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `occurrence_time_start` | `occurrence_time_start`（TR-01 DTO） | 时间语义，DM §5 → UTC datetime | 最低字段列项 / 适用条件与空值待审 | `properties.occurrence_time_start`（TR-01 DTO） | 保留 TR-01 字段语义及来源。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `occurrence_time_end` | `occurrence_time_end`（TR-01 DTO） | 时间语义，DM §5 → UTC datetime | 最低字段列项 / 适用条件与空值待审 | `properties.occurrence_time_end`（TR-01 DTO） | 保留 TR-01 字段语义及来源。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `time_precision` | `time_precision`（TR-01 DTO） | DM §5.4 枚举 → str 枚举 | 最低字段列项 / 适用条件与空值待审 | `properties.time_precision`（TR-01 DTO） | 未知 bar 内极值时点保留区间，不制造点时间。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `source_bar_id` | `source_bar_id`（TR-01 DTO） | 未规定可执行类型，待 A 审核 | 最低字段列项 / 适用条件与空值待审 | `properties.source_bar_id`（TR-01 DTO） | 精确回溯源 bar，公共映射须落实到 MarketDataVersion。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `data_available_time` | `data_available_time`（TR-01 DTO） | 时间语义，DM §5 → UTC datetime | 最低字段列项 / 适用条件与空值待审 | `properties.data_available_time`（TR-01 DTO） | 所用数据实际可用时刻。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |
| Pivot / Anchor（TR-01） | `candidate_status` | `candidate_status`（TR-01 DTO） | 未规定可执行类型，待 A 审核 | 最低字段列项 / 适用条件与空值待审 | `properties.candidate_status`（TR-01 DTO） | 保留 TR-01 字段语义及来源。 | TR-01 §16.2、DM §3.10、§5、§7.1 | 1、2、3 |

### 两份基线之间的接口区别

- Swing 的 `candidate_time`、`recognition_time`、`confirmation_time`、`invalidation_time` 各自保留。候选尚未确认或失效时，其状态与时间字段的缺省或空值编码需审批。禁止从 Run 完成时间、市场极值时间或记录创建时间回填。
- TR-01 的 `event_fact_ids`、`swing_ids`、`range_ids`、`boundary_ids` 与 DM 要求的精确版本集分开审核。缺失历史版本证据时拒绝迁移，任何选取均不得通过查询最新版本完成。
- TR-01 §16.3–§16.6 另定义 ATR Snapshot、Threshold Version、Parent Relationship、Evidence 专项记录。它们属于 TR-01 接口研究范围。本文的 §7.3 覆盖 Parent Relationship 合同验收，算法、阈值计算及专用 DTO 的开发范围由后续单独授权确定。
- AQL-DM §2.1 列举 SchemaVersion，但 §3.1 的 24 类正式对象无独立 SchemaVersion 项或对象字段字典。工程通过 `schema_version` 和只读 Schema 注册表追踪版本。若要引入独立正式对象，提交规范变更申请。
- 对 DataQuality 的问题详情、Evidence 的测量、参数子结构和 ValidationRecord 的语义条目分别确认表示。支持与反对证据保留 TR-01 §26.3、§26.4 原名，其公共载体与精确版本表示须经审核。任何新增字段名、精确单位、范围、枚举全集、缺省编码决定均记录审批来源。正文中的样例不能单独作为字段必填或合法性的证据。
- AQL-DM §5.4 的 `event_time_start`、`event_time_end` 和 Fact 示例的 `occurrence_time_start`、`occurrence_time_end` 应按对象与接口语义核对，不全局互设别名。

## 正式字段核对结果

核对覆盖 DM §3.1 的 24 类对象、§3.2–§3.23 的明确最低项、§4.1 和 §4.4 的继承规则、§5 的时间字段、§7.3 的关系最小字段、§10.1–§10.3 的 Run 与版本对象、§12 的公共追溯，以及 §13 的类型字典和关键示例。逐项保留 TR-01 §16.1 的 21 个 Swing 字段及 §16.2 的 12 个 Anchor 字段，并区分 TR-01 §26.2–§26.4 的正式接口属性与 DM 属性。AQL-DM 文档中只描述语义的项目均保留待审核状态。字段表是文本核对成果，Schema 编译及数据合同测试排入原任务书 G2、G3。
