# 框架模块参考文档

> 版本：基于 PySide6 桌面应用骨架，从"收益计算器"项目提炼而来
> 核心架构：skeleton/（通用框架，新项目不动）+ domain/（领域包，新项目替换）+ app/（UI 层）+ adapter.py（DomainAdapter seam）

---

## Agent 速查表（30 秒读完）

Agent 读完此表即知模块职责，无需逐页翻阅。详细参考见下方各章节。

| 你要做什么 | 改哪里 | 看什么 |
|-----------|--------|--------|
| 新数据模型 | domain/model.py | 继承 BaseRecord 或定义新 frozen dataclass |
| 新业务逻辑 | domain/model.py | 实现 Logic 类，含 save/delete/query/validate |
| 增删输入字段 | adapter.py → input_fields 属性 | FieldDef(key, label, placeholder) |
| 增删表格列 | adapter.py → table_columns 属性 | ColumnDef(header, min_width, key) |
| 增删图表序列 | adapter.py → chart_series 属性 | SeriesDef(key, label, color_token, ...) |
| 修改校验规则 | adapter.py → validate_record() | 返回错误信息列表，空=无错误 |
| 新增/修改展示文本 | domain/display.py | 纯函数返回 (文本, 信号) 二元组 |
| 新增信号类型 | domain/signals.py | 新建 Enum 成员 |
| 自定义 Widget 布局 | app/registry.py → register() | AppWidget(widget, setup, connect) |
| 新增颜色 Token | app/theme.py → THEMES 字典 | 亮暗两个主题都加同名字段 |
| 修改主题色值 | app/theme.py → THEMES 字典 | 改对应颜色键的 hex 值 |
| 更换存储后端 | skeleton/data_store.py 或 sqlite_store.py | 实现 load()/save() 接口 |
| 修改打包配置 | *.spec 文件 | 改入口名、应用名、Qt 模块白名单 |

---

## 一、架构总览

### 1.1 分层架构

```
+----------------------------------------------------------------+
|                     app/ 包（UI 层）                            |
|  +---------------+ +---------------+ +------------------------+ |
|  | MainWindow    | | InputPanel    | | TableWidget            | |
|  | (QMainWindow) | | (QWidget)     | | (QWidget, 双栏)        | |
|  +-------+-------+ +-------+-------+ +--------+---------------+ |
|          |                 |                   |                |
|  +-------+-----------------+-------------------+--------------+ |
|  |                    ChartWidget (pyqtgraph)                  | |
|  |               双 Y 轴曲线图 + PNG 导出                       | |
|  +------------------------------------------------------------+ |
|  +------------------------------------------------------------+ |
|  | registry.py - WidgetRegistry / AppWidget 插件式注册         | |
|  +------------------------------------------------------------+ |
|  +------------------------------------------------------------+ |
|  | theme.py - 亮暗双色板（50+ token）+ QSS 生成                | |
|  +------------------------------------------------------------+ |
+----------------------------------------------------------------+
|                     adapter.py（DomainAdapter seam）            |
|  协议表面：FieldDef / ColumnDef / SeriesDef / SummaryItem      |
|  包装领域逻辑，供 UI 框架调用                                  |
+----------------------------------------------------------------+
|                     domain/ 包（示例领域层）                    |
|  +---------------+ +---------------+ +------------------------+ |
|  | model.py      | | display.py    | | signals.py             | |
|  | BaseRecord +  | | 展示文本      | | RateSignal +           | |
|  | DayRecord +   | | 纯函数        | | PnLSignal 枚举         | |
|  | Logic         | |               | |                        | |
|  +---------------+ +---------------+ +------------------------+ |
+----------------------------------------------------------------+
|                     skeleton/ 包（通用框架层）                   |
|  +---------------+ +---------------+ +------------------------+ |
|  | atomic_io.py  | | data_store.py | | formatting.py          | |
|  | 原子JSON读写  | | 泛型数据存储  | | 金额格式化/输入解析    | |
|  +-------+-------+ +-------+-------+ +------------------------+ |
|  +-------+-------+ +-------+-------+                           |
|  |settings_store | | sqlite_store  |                           |
|  | 设置持久化    | | SQLite 后端   |                           |
|  +-------+-------+ +-------+-------+                           |
+----------------------------------------------------------------+
|                     config.py（基础配置）                        |
|  路径、日期格式、保留上限、视图窗口选项                         |
+----------------------------------------------------------------+
```

### 1.2 数据流

```
用户输入 -> MoneyLineEdit (实时校验/去抖/焦点格式化)
    -> InputPanel (合法性校验 -> 启用保存按钮)
    -> MainWindow.save_today() (解析 -> 验证 -> 保存)
    -> DomainAdapter.save_record() (写入内存 dict)
    -> DataStore.save() (原子写入 JSON / SQLite)
    -> refresh_display() -> TableWidget.draw() + ChartWidget.draw()
```

### 1.3 项目结构

```
project_root/
+-- main.py              <- [主入口] QApplication + 单实例保证
+-- config.py            <- [基础配置] 路径、日期格式、常量
+-- adapter.py           <- [领域适配器] DomainAdapter seam
+-- skeleton/            <- [通用框架] 新项目不动
|   +-- __init__.py
|   +-- atomic_io.py     <- 原子 JSON 读写 seam
|   +-- data_store.py    <- 泛型数据存储 + 迁移工具
|   +-- formatting.py    <- 金额格式化工具
|   +-- settings_store.py <- 设置持久化
+-- domain/              <- [示例领域] 新项目替换
|   +-- __init__.py
|   +-- model.py         <- BaseRecord + DayRecord + Logic
|   +-- display.py       <- 展示文本纯函数
|   +-- signals.py       <- RateSignal / PnLSignal 枚举
+-- app/                 <- [UI 层] 新项目可复用/扩展
|   +-- __init__.py
|   +-- main_window.py   <- MainWindow + WidgetRegistry
|   +-- input_panel.py   <- MoneyLineEdit + InputPanel
|   +-- table_widget.py  <- 双栏数据表格 + 视图切换
|   +-- chart_widget.py  <- 双 Y 轴曲线图 + PNG 导出
|   +-- theme.py         <- 亮暗双色板 + QSS 生成
|   +-- registry.py      <- WidgetRegistry / AppWidget
+-- sqlite_store.py      <- [可选] SQLite 后端
+-- tests/               <- 测试目录
```

---

## 二、skeleton/ 包 - 通用框架层

**新项目不需要修改此包的内容。** 所有通用基础设施收敛于此，随项目积累迭代。

### 2.1 atomic_io.py - 原子 JSON 读写 seam

#### 用途

提供底层 JSON 文件原子读写能力，保证任一时刻磁盘上要么旧文件要么新文件（不会出现半写状态）。支持可选加密。

#### 公开函数

| 函数 | 签名 | 说明 |
|------|------|------|
| atomic_write_json | (path, data) -> None | 原子写入 JSON：先写 .tmp 再 os.replace 覆盖目标。失败时清理临时文件并重新抛出 OSError |
| try_load_json | (path, on_error=None) -> Any | 容错读取 JSON：文件缺失返回 None，解析/IO 失败时若提供 on_error 回调则以异常为参数调用它 |
| set_encryption_key | (key: bytes) -> None | 设置全局 Fernet 加密密钥。启用后读写自动加解密。key=None 关闭加密 |

#### 依赖

- 标准库 json、pathlib、os
- 可选：cryptography.fernet（仅当启用加密时）

#### 扩展方式

- 加密：调用 set_encryption_key(Fernet.generate_key()) 即可启用全局加密
- 错误处理：try_load_json 的 on_error 回调由调用方注入，可自定义告警/降级逻辑

### 2.2 data_store.py - 泛型数据存储

#### 用途

基于本地 JSON 文件的数据持久化层，提供原子写入、滚动备份、损坏恢复。以 DataStore[T] 泛型类封装，与 SQLiteDataStore 接口兼容。

#### 关键类

| 类 | 说明 |
|------|------|
| DataStore[T] | 泛型数据存储（T = dict）。构造时接受 data_file、backup_file、max_backups 参数 |
| SQLiteDataStore | 可选 SQLite 后端，实现与 DataStore 相同的 load()/save() 接口 |

#### 公开方法

| 方法 | 说明 |
|------|------|
| load() -> T | 加载数据。主文件损坏时自动从最近的可用备份恢复（滚动备份 -> 兼容备份 -> 空 dict） |
| save(data: T) -> None | 保存数据并维护滚动备份（最多 max_backups 份） |

#### 迁移工具

| 函数 | 说明 |
|------|------|
| migrate_legacy_data(legacy_dir, target_dir) | 一次性迁移旧版数据目录到统一数据目录 |
| log_legacy_cleanup_hint(legacy_dir, target_dir) | 迁移完成后提示用户可手动清理旧数据源 |

#### 依赖

- skeleton.atomic_io（原子写入）
- config.py（数据文件路径）
- sqlite_store.py（SQLite 后端）

#### 扩展方式

- 替换存储后端：实现 load()/save() 接口，遵从 DataStore 的协议即可
- 调整备份策略：子类重写 _rotate_backups() 方法

### 2.3 formatting.py - 金额格式化工具

#### 用途

提供金额格式化、输入解析、校验的纯函数集合。图表 Y 轴刻度、表格展示、输入框前后处理共用此模块。

#### 公开函数

| 函数 | 签名 | 说明 |
|------|------|------|
| format_money | (value: float) -> str | 金额格式化。None 返回 "--" |
| parse_money_input | (text: str) -> float | 用户输入清洗为浮点数。支持千分位逗号、货币符号、K/M/B 后缀、空值 |
| format_compact | (value: float, prefix: str) -> str | 紧凑 K/M/B 财务单位（图表 Y 轴刻度/端点标注用） |
| format_short_date | (date_str: str) -> str | 完整日期 "YYYY-MM-DD" 截取为 "MM-DD" |
| is_valid_money_input | (text: str) -> bool | 判断文本是否能解析为金额 |
| format_input_value | (value: float) -> str | 输入框失焦时显示的金额格式（带货币符号） |
| unformat_input_value | (text: str) -> str | 输入框聚焦时还原为可编辑的纯数字字符串 |

#### 依赖

- 标准库 unicodedata、re

#### 扩展方式

- 新增货币单位（K/M/B）：修改模块顶部的 _UNITS 元组
- 新增格式化风格：基于现有函数组合，或新增纯函数

### 2.4 settings_store.py - 设置持久化

#### 用途

应用设置文件的容错读写，基于 atomic_io.py 的原子写 seam。

#### 关键类

| 类 | 说明 |
|------|------|
| SettingsStore | 设置文件读写。构造时接受 settings_file 路径参数 |

#### 公开方法

| 方法 | 说明 |
|------|------|
| load() -> dict | 容错读取设置。文件缺失返回 {}；解析/IO 失败返回 {} 并记 warning |
| save(settings: dict) -> None | 原子写入设置。失败仅记 warning，不抛出 |

#### 依赖

- skeleton.atomic_io
- config.py（默认设置文件路径）

#### 扩展方式

- 子类化 SettingsStore，重写 load()/save() 实现自定义序列化格式
- 构造时传入自定义路径

---

## 三、domain/ 包 - 示例领域层

**新项目需修改的部分。** 此包包含领域模型、业务逻辑、展示文本和信号枚举。新项目应替换整个 domain/ 目录，实现自己的领域逻辑。

### 3.1 model.py - 领域模型与业务逻辑

#### 用途

定义数据记录模型与核心业务逻辑。包含 BaseRecord 基类、DayRecord 不可变数据类、ProfitCalculatorLogic 业务逻辑类。

#### 关键类

| 类 | 说明 |
|------|------|
| BaseRecord | frozen dataclass，基础记录基类，包含 date: str 字段 |
| DayRecord | BaseRecord 子类，包含 cash: float、warehouse: float |
| ProfitCalculatorLogic | 业务逻辑类，处理数据查询、历史对比、差值计算、CSV 导入导出、HTML 报告生成 |

#### 依赖

- skeleton.formatting（展示格式化）
- config.py（日期格式、保留上限）

#### 扩展方式

- 新领域模型：继承 BaseRecord 或定义新的 frozen dataclass
- 新业务逻辑：创建新的 Logic 类，或重写 ProfitCalculatorLogic 的方法
- 数据校验：在 Logic 类中实现 validate_record() 等静态方法

### 3.2 display.py - 展示文本纯函数

#### 用途

领域值到展示文本的映射函数集合。与 model.py 解耦，存放纯展示层函数。

#### 公开函数

| 函数 | 说明 |
|------|------|
| format_rate(rate) | 收益率 -> (格式化字符串, RateSignal 信号) |
| format_signed_money(value) | 带符号金额 -> (格式化字符串, RateSignal 信号) |
| format_window_text(count, total, label, days) | 汇总标签文本 + 信号 |
| format_saved_indicator(save_date, warehouse, today, deleted) | 保存成功状态栏文本 |
| get_pnl_label(prev, current) | 盈亏标签 + PnLSignal 信号 |

#### 依赖

- skeleton.formatting（format_money、format_short_date）
- domain.signals（RateSignal、PnLSignal）
- config.py（保留上限、视图天数）

#### 扩展方式

- 新增展示函数：遵循"值 -> (文本, 信号)"模式
- 修改展示文案：直接修改对应函数的返回字符串

### 3.3 signals.py - 信号枚举

#### 用途

业务层返回的语义信号枚举，UI 层根据信号映射为颜色。共享词汇的底部叶子（零依赖，可被任何层安全导入）。

#### 关键枚举

| 枚举 | 值 | 说明 |
|------|------|------|
| RateSignal | POSITIVE / NEGATIVE / NEUTRAL / NONE | 收益率方向信号 |
| PnLSignal | PROFIT / LOSS / NEUTRAL / NONE | 盈亏信号 |

#### 依赖

无（零依赖模块）。

#### 设计原则

信号只表达语义（方向/有无数据），不含任何颜色值。颜色映射永远留在 UI 层（app.theme.signal_color）。

#### 扩展方式

- 新增信号值：在对应枚举中添加新成员
- 新增信号类型：新建 Enum 类，在 app.theme.py 的 _SIGNAL_TO_KEY 映射表中添加映射

---

## 四、app/ 包 - UI 层

**新项目可复用或扩展的部分。** 此包包含完整的 PySide6 UI 组件。通过 WidgetRegistry 插件式注册，MainWindow 的 widget 列表可配置。

### 4.1 registry.py - 插件式注册系统

#### 用途

让 MainWindow 的 widget 列表可配置。通过 WidgetRegistry 注册 AppWidget 实例。

#### 关键类

| 类 | 说明 |
|------|------|
| AppWidget | dataclass，包含 widget（QWidget）、setup（布局回调）、connect（信号连接回调） |
| WidgetRegistry | 管理 widget 列表，提供 register()、build_all()、connect_all() 方法 |

#### 扩展方式

- 新增 widget：创建 AppWidget 实例 -> registry.register() -> 在 MainWindow._default_registry() 中注册
- 移除 widget：从 _default_registry() 中删除对应注册项
- 自定义 widget 顺序：调整 register() 调用顺序

### 4.2 main_window.py - 主窗口

#### 用途

QMainWindow 子类，管理窗口初始化、组件协调、数据流、主题切换、置顶与几何持久化。

#### 关键类

| 类 | 说明 |
|------|------|
| MainWindow | 主窗口。构造时接受 DataStore、ProfitCalculatorLogic、SettingsStore、WidgetRegistry 依赖注入 |

#### 关键方法

| 方法 | 说明 |
|------|------|
| save_today() | 解析 -> 校验 -> 保存 -> 轮转 -> 刷新展示 |
| refresh_display() | 更新汇总、表格、图表 |
| _toggle_theme() | 亮暗主题切换 |
| _toggle_pin() | 窗口置顶切换 |

#### 依赖

- app.registry（WidgetRegistry）
- app.input_panel、app.table_widget、app.chart_widget
- app.theme（QSS 生成、颜色映射）
- skeleton.data_store、skeleton.settings_store
- domain.model、domain.display

#### 扩展方式

- 修改默认 widget 布局：重写 _default_registry() 方法
- 添加新菜单/按钮：在 _build_ui() 或 _default_registry() 中注册
- 修改保存流程：重写 save_today()

### 4.3 input_panel.py - 输入面板

#### 用途

提供两个金额输入框（现金 + 仓库），实时校验边框变色，焦点进出格式化，保存/编辑模式切换。

#### 关键类

| 类 | 说明 |
|------|------|
| MoneyLineEdit | QLineEdit 子类。聚焦时反格式化，失焦时格式化，实时校验（150ms 去抖） |
| InputPanel | QWidget，管理现金/仓库输入框、保存按钮、编辑/复用模式切换 |

#### 信号

| 信号 | 说明 |
|------|------|
| save_requested | 由按钮或 Enter 触发 |
| cancel_requested | 取消编辑 |
| reuse_requested | 复用最近一条记录 |
| reuse_cancel_requested | 取消复用 |

#### 依赖

- skeleton.formatting（金额解析/格式化）
- app.theme（颜色、按钮样式）
- domain.model（不变式校验）

#### 扩展方式

- 修改输入字段：在 InputPanel._build() 中修改表单布局
- 添加新字段类型：子类化 MoneyLineEdit 或创建新的 QLineEdit 子类
- 修改校验逻辑：重写 _update_save_btn_state() 或 _update_invariant_state()

### 4.4 table_widget.py - 双栏数据表格

#### 用途

可切换视图的双栏数据表格，7 列。视图窗口 7/30 按钮组切换，双栏按 mid=ceil(n/2) 均分。

#### 关键类

| 类 | 说明 |
|------|------|
| PnLBadge | QWidget，盈亏标签 Badge 渲染 |
| _DaySubTable | QTableWidget 子类，单栏表格，自适应列宽 |
| TableWidget | QWidget，双栏布局 + 视图切换按钮组 |

#### 信号

| 信号 | 说明 |
|------|------|
| edit_requested(date_str, DayRecord) | 编辑某条记录 |
| delete_requested(date_str) | 删除某条记录 |
| view_changed(int) | 当前视图条数（7/30） |

#### 依赖

- app.theme（颜色映射、信号颜色）
- domain.display（展示文本、信号）
- domain.model（DayRecord、Logic）
- skeleton.formatting（金额格式化）

#### 扩展方式

- 修改列定义：更新 COLUMNS、COL_MIN_WIDTHS 常量及对应列索引常量
- 修改视图选项：在 config.py 的 VIEW_DAYS 中添加新值
- 自定义操作按钮：修改 _create_action_buttons() 方法

### 4.5 chart_widget.py - 双 Y 轴曲线图

#### 用途

基于 pyqtgraph 的单坐标系双 Y 轴曲线图，支持 hover 数值标签、图例、右键菜单导出 PNG。

#### 关键类

| 类 | 说明 |
|------|------|
| KMBAxisItem | pg.AxisItem 子类，Y 轴数值显示为 K/M/B 财务单位 |
| ChartSeries | frozen dataclass，图表序列只读状态 |
| ChartState | frozen dataclass，图表渲染层只读快照 |
| ChartWidget | QWidget，双 Y 轴曲线图主组件 |
| adaptive_range(values) | 纯函数，计算自适应 Y 轴范围 |

#### 关键方法

| 方法 | 说明 |
|------|------|
| draw(records) | 渲染或更新图表。记录 >= 2 -> 双 Y 轴曲线，< 2 -> 提示文字 |
| apply_theme() | 主题切换后增量更新颜色，无需销毁重建 |
| export_png() | 导出当前图表为 PNG |
| state | 属性，返回 ChartState 只读快照 |

#### 依赖

- pyqtgraph（PlotWidget、ViewBox、PlotCurveItem 等）
- PySide6（QtCore、QtGui、QtWidgets）
- app.theme（颜色）
- skeleton.formatting（format_compact）

#### 架构决策

双 Y 轴方案：主 ViewBox 承载仓库序列（左轴），副 ViewBox（右轴）承载现金序列，经 setXLink + linkToView 共享 X 轴，各自 Y 轴按自身量纲自适应。

#### 扩展方式

- 新增序列：在 draw() 和 apply_theme() 中添加处理逻辑
- 修改序列配置：更改 _LEFT_SERIES / _RIGHT_SERIES 字典
- 自定义图表交互：在 _setup_context_menu() 中添加菜单项

### 4.6 theme.py - 主题系统

#### 用途

主题数据的单一真实来源。所有 UI 组件通过此模块获取颜色值。包含亮暗双色板（各 50+ token）、QSS 样式生成、信号到颜色映射。

#### 公开函数

| 函数 | 说明 |
|------|------|
| get_theme() -> dict | 返回当前主题的配色字典 |
| set_theme(name) | 切换当前主题（"light" / "dark"） |
| get_color(key) -> str | 获取当前主题下指定颜色值 |
| signal_color(signal) | 信号 -> 当前主题颜色 |
| summary_style(signal) | 汇总标签 QSS 样式 |
| button_style(role) | 按角色返回按钮 QSS 样式 |
| generate_qss(theme_name) | 根据主题名称生成完整 QSS 样式表 |

#### 公开常量

| 常量 | 说明 |
|------|------|
| THEMES | 主题色板字典，{"light": {...}, "dark": {...}} |

#### 色板结构

亮暗双色板各包含 50+ token，分类如下：

- 基础色：BG、FG_LABEL、FG_MUTED、FG_POS、FG_NEG、FG_TODAY
- 按钮：BTN_BG、BTN_BG_HOVER、BTN_FG
- 边框：BORDER_DEFAULT、BORDER_VALID、BORDER_INVALID、BORDER_WARNING
- 图表：CHART_CASH、CHART_WAREHOUSE、CHART_TOTAL、CHART_GRID、CHART_BG、CHART_AXIS、CHART_TEXT
- 表格：TABLE_TEXT、TABLE_TEXT_BOLD、TABLE_ROW_EVEN_BG、TABLE_ROW_ODD_BG、TABLE_ROW_TODAY_BG
- 卡片：CARD_BG、CARD_BORDER
- 输入框：INPUT_BG、INPUT_FG
- 交互态：FOCUS_RING、SELECTION_BG、SELECTION_FG
- 表面层级：SURFACE_0、SURFACE_1、SURFACE_2
- 文字层级：TEXT_PRIMARY、TEXT_SECONDARY、TEXT_DISABLED、TEXT_LINK
- 语义扩展：INFO_BG/FG、SUCCESS_BG/FG、WARNING_BG/FG、ERROR_BG/FG
- 图表序列色：CHART_SERIES_0~3
- 滚动条：SCROLLBAR_BG、SCROLLBAR_HANDLE
- 操作按钮语义色：DANGER_BG/FG/BORDER/HOVER_BG

#### 依赖

- domain.signals（信号枚举）

#### 信号到颜色映射

_SIGNAL_TO_KEY 表完成两种信号类型到颜色键的映射：
- RateSignal.POSITIVE / PnLSignal.PROFIT -> FG_POS
- RateSignal.NEGATIVE / PnLSignal.LOSS -> FG_NEG
- RateSignal.NEUTRAL / PnLSignal.NONE / PnLSignal.NEUTRAL -> FG_MUTED

#### 扩展方式

- 新增主题：在 THEMES 字典中添加新键，确保所有 token 完备
- 新增 color token：在 THEMES 的亮暗两个主题中添加键值对，并在 generate_qss() 中引用
- 新增信号类型：在 _SIGNAL_TO_KEY 中添加映射

---

## 五、adapter.py - 领域适配器

### 用途

通用 UI 框架与领域逻辑之间的 seam。DomainAdapter 包装 ProfitCalculatorLogic，提供标准化的配置、CRUD、校验和展示接口。

**新项目需修改的部分。** 替换 domain/ 后，修改 DomainAdapter 的实现（或继承重写），app/ 下的 UI 组件无需改动。

### 配置类型

| 类 | 字段 | 说明 |
|------|------|------|
| FieldDef | key, label, placeholder | 输入字段定义 |
| ColumnDef | header, min_width, key | 表格列定义 |
| SeriesDef | key, label, color_token, style, symbol, legend_name, hover_name, axis | 图表序列定义 |
| SummaryItem | label, signal, value_text | 汇总条项目 |

### 关键类

| 类 | 说明 |
|------|------|
| DomainAdapter | 领域适配器。包装 ProfitCalculatorLogic，向 UI 层暴露统一接口 |

### 公开方法

| 类别 | 方法 | 说明 |
|------|------|------|
| 配置 | input_fields、table_columns、chart_series | 属性，返回 UI 配置定义 |
| CRUD | get_record、save_record、delete_record、recent_records、rotate_weekly、serialize、reuse_candidate、export_csv | 领域数据操作 |
| 校验 | validate_record(**fields) | 返回错误信息列表。空列表表示无错误 |
| 展示 | format_rate、format_signed_money、format_window_text、format_saved_indicator、get_pnl_label | 展示文本格式化 |

### 依赖

- domain.model、domain.display、domain.signals
- skeleton.formatting

### 工厂函数

create_adapter(data: dict) -> DomainAdapter：创建默认领域适配器实例。

### 扩展方式

- 替换领域逻辑：创建新 DomainAdapter 子类，重写各方法
- 扩展配置类型：在现有 FieldDef/ColumnDef/SeriesDef 上添加字段，或创建新配置类
- 修改校验规则：重写 validate_record() 方法

---

## 六、config.py - 基础配置

### 用途

应用配置项的单一来源。所有路径、日期格式、数据保留天数、视图窗口选项定义于此。

### 配置项

| 常量 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| APP_NAME | str | "收益计算器" | 应用名称（用于数据目录、日志文件名） |
| SERVER_NAME | str | "profit_calculator_singleton_lock" | 单实例锁名称 |
| DATA_DIR | Path | ~/APP_NAME | 统一数据目录 |
| DATA_FILE | Path | DATA_DIR / "data.json" | JSON 数据文件路径 |
| SQLITE_FILE | Path | DATA_DIR / "data.db" | SQLite 数据库文件路径 |
| SETTINGS_FILE | Path | DATA_DIR / "settings.json" | 设置文件路径 |
| DATE_FORMAT | str | "%Y-%m-%d" | 日期格式字符串 |
| RETENTION_LIMIT | int | 30 | 数据保留上限（条数） |
| VIEW_DAYS | tuple[int, int] | (7, 30) | 视图窗口选项 |

**新项目需修改：** 至少修改 APP_NAME 和 SERVER_NAME 以匹配新项目的标识。

### 设计说明

- DATA_DIR 统一使用 Path.home() / APP_NAME，保证 exe 任意位置都不丢数据
- VIEW_DAYS 第一项是启动默认窗口，与存储保留上限 RETENTION_LIMIT 解耦
- 私有常量（_APP_DIR、_WEEK_DAYS、_BACKUP_FILE、_LOG_FILE）供内部使用

### 扩展方式

- 新增配置项：直接添加模块级常量，更新 __all__
- 修改路径策略：更改 DATA_DIR 的计算方式

---

## 七、sqlite_store.py - SQLite 后端

### 用途

可选的 SQLite 数据持久化后端，实现与 DataStore 相同的 load()/save() 接口。可直接替换 DataStore 作为数据存储层。

### 关键类

| 类 | 说明 |
|------|------|
| SQLiteDataStore | 基于 SQLite 的数据存储，提供与 DataStore 相同的 load()/save() 接口 |

### 公开方法

| 方法 | 说明 |
|------|------|
| load() -> dict | 从 SQLite 读取所有记录，返回 {date: {cash, warehouse}} |
| save(data: dict) -> None | 使用事务全量替换（DELETE + INSERT） |

### 数据库结构

表 records：
| 列 | 类型 | 约束 | 说明 |
|------|------|------|------|
| date | TEXT | PRIMARY KEY | 日期字符串 |
| cash | REAL | NOT NULL | 现金金额 |
| warehouse | REAL | NOT NULL | 仓库价值 |

### 依赖

- 标准库 sqlite3
- config.py（数据库文件路径）

### 使用方式

```python
# 替换 DataStore 为 SQLiteDataStore
store = SQLiteDataStore()
# 接口与 DataStore 一致
data = store.load()
store.save(data)
```

### 扩展方式

- 修改表结构：在 _ensure_db() 中修改 CREATE TABLE SQL
- 自定义查询：在 SQLiteDataStore 中添加新方法
- 子类化：继承 SQLiteDataStore，重写 load()/save() 实现不同数据格式

---

## 八、测试体系

### 8.1 单元测试（pytest）

| 测试文件 | 用例数 | 覆盖范围 |
|----------|--------|----------|
| `tests/test_calculator.py` | <!--AUTO:tests:tests/test_calculator.py-->81<!--/AUTO--> | 领域模型与业务逻辑：字段/冻结、CRUD、日期回溯、记录滚动、收益率计算、格式化、盈亏标签、删除、汇总、CSV 导出、现金>仓库保存告警、加载跳过记录 warning |
| `tests/test_data_store.py` | <!--AUTO:tests:tests/test_data_store.py-->18<!--/AUTO--> | 保存/加载回环、备份创建与编号、滚动旋转、主文件损坏恢复、滚动备份恢复、全部损坏恢复、原子写入无残留、Unicode、备份失败日志、顶层 list 视为损坏 |
| `tests/test_formatting.py` | <!--AUTO:tests:tests/test_formatting.py-->58<!--/AUTO--> | 格式化（各量级/零/负/None）、输入解析（数字/逗号/¥/￥/$/后缀/空格/非法）、校验边界、焦点格式化/反格式化 |
| `tests/test_settings_store.py` | <!--AUTO:tests:tests/test_settings_store.py-->18<!--/AUTO--> | json_file seam（原子写/容错读/失败清理）+ SettingsStore（缺失静默/损坏告警/非 dict 兜底/原子落盘/失败不抛）+ on_error 回调/异常详情回归 |
| `tests/test_migration.py` | <!--AUTO:tests:tests/test_migration.py-->14<!--/AUTO--> | 旧数据一次性迁移（幂等跳过/复制非移动/失败 warning）+ `.migrated` 完成标记与清理提示 + main() mkdir 顺序回归 |
| `tests/test_doc_sync.py` | <!--AUTO:tests:tests/test_doc_sync.py-->1<!--/AUTO--> | F-01 冒烟：运行 `python scripts/doc_sync.py --check` 断言通过（CODE_WIKI 基线同步锁死） |
| `tests/test_chart_geometry.py` | <!--AUTO:tests:tests/test_chart_geometry.py-->5<!--/AUTO--> | 图表几何纯函数 adaptive_range：正常范围/单值/空列表/负值/全同值（rng==0 分支） |
| `tests/test_json_file.py` | <!--AUTO:tests:tests/test_json_file.py-->3<!--/AUTO--> | atomic_io 原子写/容错读/失败清理 seam |
| `tests/test_presentation.py` | <!--AUTO:tests:tests/test_presentation.py-->23<!--/AUTO--> | 展示纯函数：format_rate / format_signed_money / 汇总与保存指示器文本生成 |
| `tests/test_sqlite_store.py` | <!--AUTO:tests:tests/test_sqlite_store.py-->7<!--/AUTO--> | SQLite 后端：空库/保存加载回环/覆写/多记录/空保存/Unicode/类型保持 |

**运行方式**：在项目根目录执行 `pytest`

### 8.2 UI 烟测（pytest offscreen）

| 测试文件 | 用例数 | 覆盖范围 |
|----------|--------|----------|
| `tests/test_ui_smoke.py` | <!--AUTO:tests:tests/test_ui_smoke.py-->28<!--/AUTO--> | UI 启动/渲染、保存、编辑、删除、主题切换、窗口置顶、设置持久化、几何恢复、输入校验联动、快捷键、CSV 导出、今日未录入提醒、图表稀疏提示、编辑态关窗确认、自动清理提示 |
| `tests/test_input_panel.py` | <!--AUTO:tests:tests/test_input_panel.py-->21<!--/AUTO--> | InputPanel getter 语义 / 校验真实事件链路与焦点链路 / refresh_validity 同步 seam 契约 / 编辑状态归属 / C9 静态守卫 / cash≤warehouse 不变式警告与保存拦截 |
| `tests/test_table_theme.py` | <!--AUTO:tests:tests/test_table_theme.py-->4<!--/AUTO--> | 表格主题色实时解析（非 import 期冻结）+ AST 防复发 + D-01 零差值 |

**运行方式**：在项目根目录执行 `pytest`（所有 Qt 用例均自动使用 offscreen 平台）

---

## 九、模块间依赖关系图

```
config.py
  +-- skeleton/atomic_io.py         (文件路径)
  +-- skeleton/data_store.py         (文件路径)
  +-- skeleton/settings_store.py     (文件路径)
  +-- sqlite_store.py                (文件路径)
  +-- app/theme.py                   (引用保留上限等常量)

skeleton/atomic_io.py
  +-- 无依赖（标准库）

skeleton/formatting.py
  +-- 无依赖（标准库）

skeleton/data_store.py
  +-- skeleton/atomic_io.py
  +-- config.py
  +-- sqlite_store.py (类型引用)

skeleton/settings_store.py
  +-- skeleton/atomic_io.py
  +-- config.py

domain/signals.py
  +-- 无依赖（零依赖叶子模块）

domain/model.py
  +-- skeleton/formatting.py
  +-- config.py

domain/display.py
  +-- skeleton/formatting.py
  +-- domain/signals.py
  +-- config.py

app/theme.py
  +-- domain/signals.py

app/registry.py
  +-- PySide6 (framework)

app/main_window.py
  +-- app/registry.py
  +-- app/input_panel.py
  +-- app/table_widget.py
  +-- app/chart_widget.py
  +-- app/theme.py
  +-- skeleton/data_store.py
  +-- skeleton/settings_store.py
  +-- domain/model.py
  +-- domain/display.py
  +-- config.py

adapter.py
  +-- domain/model.py
  +-- domain/display.py
  +-- domain/signals.py
  +-- skeleton/formatting.py
  +-- PySide6 (Qt 样式常量引用)
```

---

## 十、新项目迁移指南

### 替换步骤

1. **修改 config.py**
   - APP_NAME -> 新应用名
   - SERVER_NAME -> 新单实例锁名

2. **替换 domain/ 包**
   - model.py -> 新领域模型 + 业务逻辑（继承 BaseRecord 或定义新 dataclass）
   - display.py -> 新展示文本函数
   - signals.py -> 新信号枚举（或复用现有枚举）

3. **更新 adapter.py**
   - DomainAdapter 各方法 -> 映射到新领域逻辑
   - 配置属性 -> 返回新领域的字段/列/序列定义

4. **调整 app/ UI 组件**
   - input_panel.py -> 增减输入字段
   - table_widget.py -> 修改列定义（COLUMNS、COL_MIN_WIDTHS）
   - chart_widget.py -> 修改序列配置
   - main_window.py -> 调整 _default_registry() 中的 widget 注册

5. **更新 main.py 入口**
   - 修改 QApplication 名称
   - 更新单实例锁名称
   - 调整依赖注入逻辑

### 无需修改的模块

以下模块在新项目中无需修改（通用框架层）：
- skeleton/atomic_io.py
- skeleton/formatting.py
- skeleton/data_store.py（除非替换存储后端）
- skeleton/settings_store.py
- sqlite_store.py（除非修改表结构）
- app/theme.py（除非自定义颜色或新增主题）
- app/registry.py