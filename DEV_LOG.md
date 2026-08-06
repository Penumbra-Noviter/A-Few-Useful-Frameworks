# DEV_LOG — 框架开发日志

> **格式**：`YYYY-MM-DD` | `<操作>` | `<描述>`（倒序，最新在前）
>
> 本日志记录框架本身的开发历程，包括架构迁移、功能增强、R 系列工单实施。

---

## 滚动摘要（2026-08-04）

- **R 系列全部完成**：9 张工单（R-01~R-09）涵盖 Entity 抽象基类、DataStore 泛型化、插件式 Widget 注册、CSV 导入、多层级聚合、HTML 报告生成、数据加密、SQLite 后端、主题 token 标准化
- **文档重写**：README / CONTEXT / CONSENSUS / PROJECT_REFERENCE / CODE_WIKI 全部重写为框架模板文档
- **测试**：pytest **280/280** ✅

---

## 日志正文

### 2026-08-04 | 文档 | 框架文档重写

- 将 README.md、CONTEXT.md、CONSENSUS.md、PROJECT_REFERENCE.md、CODE_WIKI.md 全部重写为框架模板文档
- 删除所有收益计算器业务细节，改为框架说明、开发约定、新建项目指南、模块参考文档
- DEV_LOG.md 改为框架 CHANGELOG 格式

### 2026-08-04 | 实现 | R-09 主题 token 标准化（★）

- 主题色板从 ~30 个 token 扩展到 68 个
- 新增交互态（FOCUS_RING、SELECTION_BG/FG）、表面层级（SURFACE_0/1/2）、文字层级（TEXT_PRIMARY/SECONDARY/DISABLED/LINK）、语义扩展（INFO/SUCCESS/WARNING/ERROR 色对）、图表序列色（CHART_SERIES_0~3）、滚动条色（SCROLLBAR_BG/HANDLE）
- `generate_qss()` 中 7 处替换为新 token

### 2026-08-04 | 实现 | R-08 SQLite 后端可选（★★★）

- `sqlite_store.py` — `SQLiteDataStore` 实现 `load()/save()` 接口
- 数据库结构：`records(date TEXT PK, cash REAL, warehouse REAL)`
- `save()` 使用事务（DELETE ALL + INSERT ALL），匹配 JSON 全量写入语义
- `config.py` 新增 `SQLITE_FILE`，`data_store.py` 导出 `SQLiteDataStore`
- 7 项测试通过

### 2026-08-04 | 实现 | R-07 数据加密层（★★）

- `json_file.py` 新增 `set_encryption_key(key)`，全局 Fernet 对称加密
- 密钥设置后 `atomic_write_json` 自动加密、`try_load_json` 自动解密，对调用方完全透明
- 密钥未设置时行为不变（纯文本 JSON）
- 3 项测试（加密往返、错误密钥、默认不加密）

### 2026-08-04 | 实现 | R-06 HTML 报告生成（★★）

- `ProfitCalculatorLogic.generate_report(days)` — 生成自包含 HTML 报告
- 包含标题、汇总统计卡片、数据表格、内联 CSS
- `export_html(path, days)` — 写入文件
- 3 项测试

### 2026-08-04 | 实现 | R-05 多层级聚合（★★）

- `ProfitCalculatorLogic.summary_by_period(period)` — 按周/月/季/年分组汇总
- 每个周期返回起止日期、期初/期末仓库值、期初/期末现金、变化量、记录条数
- 3 项测试

### 2026-08-04 | 实现 | R-03 插件式 Widget 注册（★★★）

- `app/registry.py` — `AppWidget` dataclass + `WidgetRegistry` 类
- `MainWindow` 改为从 registry 读取 widget 列表，不再硬编码
- 向后兼容：不传 registry 时使用默认注册（InputPanel + TableWidget + ChartWidget + 汇总条 + 提示栏）

### 2026-08-04 | 实现 | R-02 DataStore 泛型化（★★）

- `DataStore[T]` 泛型，默认 `T = dict[str, Any]`
- `load() -> T` / `save(data: T)` 类型安全
- 向后兼容，无需改动调用方

### 2026-08-04 | 实现 | R-04 CSV 导入（★）

- `ProfitCalculatorLogic.import_csv(text)` — 解析 CSV 文本为 `{date: {cash, warehouse}}`
- 兼容 `export_csv` 输出的 ¥ 前缀和千分位逗号
- `export_csv → import_csv` 往返一致
- 3 项测试

### 2026-08-04 | 实现 | R-01 Entity 抽象基类（★）

- `BaseRecord` frozen dataclass（`date: str`）作为所有记录的基类
- `DayRecord(BaseRecord)` 继承，移除 `date` 字段
- 3 项测试

### 2026-08-04 | 架构 | 三包分离迁移（domain/skeleton/adapter）

- 将收益计算器项目重构为框架骨架：
  - `domain/` — 领域包（可替换）
  - `skeleton/` — 通用框架层（不动）
  - `adapter.py` — DomainAdapter seam
  - `app/` — UI 层通过 DomainAdapter 与领域解耦
- 所有 import 路径更新，258 项测试通过

### 2026-08-04 | 实现 | 框架增强候选确定

- 通过架构分析确定 9 项 R 系列增强工单（R-01~R-09）
- 按深度分级：★ 快速见效、★★ 核心增强、★★★ 大工程
- 全部录入 TO-TICKETS.md 活跃表