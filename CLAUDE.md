# PySide6 桌面骨架框架 — Agent 开发指南

> 本文件是 AI Agent 进入新项目时**最先读取**的入口文档。它定义了框架身份、修改边界、关键契约和开发流程。

---

## 一、框架身份

本框架是一个 **PySide6 桌面应用骨架**，从"收益计算器"项目提炼而来。核心架构：

```
skeleton/  (通用框架代码，新项目不动)
domain/    (领域逻辑，新项目替换整个包)
app/       (UI 层，通过 adapter 配置)
adapter.py (DomainAdapter — 框架与领域之间的唯一 seam)
config.py  (基础配置，至少改 APP_NAME + SERVER_NAME)
```

---

## 二、Agent 优先阅读顺序

| 优先级 | 文件 | 目的 |
|--------|------|------|
| 1 | `CODE_WIKI.md` | 完整模块参考：依赖、API、扩展点一览 |
| 2 | `CONSENSUS.md` | 架构约定、编码规范、关键决策 |
| 3 | `adapter.py` | DomainAdapter 协议/类——框架与领域之间的 seam |
| 4 | `config.py` | 基础配置（APP_NAME、路径、常量） |

阅读完上述文件后，你应能回答：这个框架有哪些模块？它们如何协作？新项目需要改什么、不能改什么？

---

## 三、修改边界（关键！Agent 必须遵守）

| 目录/文件 | 操作 | 原因 |
|-----------|------|------|
| `skeleton/` | **不动** | 通用框架代码，新项目不修改 |
| `domain/` | **整体替换** | 领域层——替换为新项目的业务逻辑 |
| `app/` | **通过 adapter 配置** | UI 层通过 DomainAdapter 读取配置，按需编辑 theme/registry |
| `adapter.py` | **必须重写** | 实现 DomainAdapter 方法，包装新领域逻辑 |
| `config.py` | **必须更新** | 至少修改 `APP_NAME` 和 `SERVER_NAME` |
| `main.py` | **按需调整** | 修改 QApplication 名称、单实例锁名、依赖注入 |

---

## 四、框架对 domain/ 的关键契约

框架期望 `domain/` 包暴露以下内容：

### domain/model.py

```python
@dataclass(frozen=True)
class BaseRecord:
    """基础记录基类。所有记录类型必须继承此类。"""
    date: str

class Logic:
    """业务逻辑类。至少实现：save, delete, query, validate。"""
    def __init__(self, data: dict) -> None: ...
    def get_record(self, date_str: str) -> BaseRecord | None: ...
    def save_record(self, date_str: str, **fields) -> BaseRecord: ...
    def delete_record(self, date_str: str) -> bool: ...
    def recent_records(self, days: int) -> list: ...
    def serialize(self) -> dict: ...
```

### domain/display.py

```python
# 纯函数：值 -> (展示文本, 信号枚举)
# 所有函数不得有副作用，不得触碰 UI
def format_rate(rate: float | None) -> tuple[str, RateSignal]: ...
def format_signed_money(value: float | None) -> tuple[str, RateSignal]: ...
```

### domain/signals.py

```python
# 零依赖叶子模块。信号只表达语义，不含颜色值。
class RateSignal(Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    NONE = "none"

class PnLSignal(Enum):
    PROFIT = "profit"
    LOSS = "loss"
    NEUTRAL = "neutral"
    NONE = "none"
```

---

## 五、框架模式

### 5.1 DomainAdapter 是唯一 seam

`app/` **绝不直接 import `domain/`**。所有领域交互经过 `adapter.py` 的 `DomainAdapter`：

```python
# ✅ 正确：UI 层通过 adapter 访问领域
adapter.save_record(date_str, cash, warehouse)
adapter.recent_records(7)

# ❌ 错误：UI 层直接 import domain
# from domain.model import DayRecord  # 禁止
```

### 5.2 信号语义化

- 业务层返回 **语义信号枚举**（`RateSignal` / `PnLSignal`）
- UI 层在 `app/theme.py` 中映射为颜色
- 永不将颜色值写入业务层

### 5.3 WidgetRegistry 插件式注册

```python
from app.registry import WidgetRegistry, AppWidget

registry = WidgetRegistry()
registry.register(AppWidget(
    widget=MyWidget(),
    setup=lambda layout, win: layout.addWidget(MyWidget()),
    connect=lambda win: win.some_signal.connect(win.some_slot),
))
window = MainWindow(adapter=adapter, registry=registry)
```

### 5.4 模块约定

- 所有公共模块 `__init__.py` 必须定义 `__all__`
- 所有公开函数必须有 type hints + docstring
- 文件头统一：`from __future__ import annotations`
- 业务逻辑用英文命名，UI 层枚举/标签可用中文

### 5.5 数据流

```
用户输入 -> InputPanel (校验) -> MainWindow.save_today() (解析 -> 验证 -> 保存)
  -> DomainAdapter.save_record() -> Logic.save_record() -> DataStore.save() (原子写入 JSON)
  -> refresh_display() -> TableWidget.draw() + ChartWidget.draw()
```

---

## 六、依赖

| 依赖 | 用途 |
|------|------|
| PySide6 | Qt 绑定，UI 框架 |
| pyqtgraph | 高性能 Qt 图表，双 Y 轴曲线图 |
| pytest | 测试框架，覆盖率目标 >= 90% |
| cryptography (可选) | 数据加密（Fernet） |

### 内置工具

| 模块 | 用途 |
|------|------|
| `skeleton/atomic_io.py` | 原子 JSON 读写（write + rename），支持可选加密 |
| `skeleton/data_store.py` | 泛型数据存储 `DataStore[T]`，滚动备份，损坏恢复 |
| `skeleton/formatting.py` | 金额格式化、输入解析、K/M/B 单位 |
| `skeleton/settings_store.py` | 设置文件容错读写 |
| `sqlite_store.py` (独立) | 可选 SQLite 后端，接口与 DataStore 兼容 |

---

## 七、新项目快速启动

```bash
# 1. 复制作为新项目
cp -r "Profit Calculator  衍生的框架" my-new-app

# 2. 修改 config.py
#    APP_NAME = "我的新应用"
#    SERVER_NAME = "my_new_app_singleton_lock"

# 3. 替换 domain/ 整个包
#    - domain/model.py:  新 BaseRecord 子类 + Logic 类
#    - domain/display.py: 新展示纯函数
#    - domain/signals.py: 新信号枚举（或复用现有枚举）

# 4. 重写 adapter.py
#    - 实现 DomainAdapter 各方法，映射到新领域逻辑

# 5. 按需调整 app/ UI
#    - input_panel.py: 增减输入字段
#    - table_widget.py: 修改列定义
#    - chart_widget.py: 修改序列配置
#    - main_window.py: 调整 _default_registry()

# 6. 运行
python main.py
```

### 完整替换步骤（详见 CODE_WIKI.md 第九章）

1. 修改 `config.py`（APP_NAME + SERVER_NAME）
2. 替换 `domain/` 包（model + display + signals）
3. 更新 `adapter.py`（DomainAdapter 各方法）
4. 调整 `app/` UI 组件（字段/列/序列）
5. 更新 `main.py` 入口（QApplication 名 + 单实例锁名）

### 无需修改的模块

`skeleton/atomic_io.py`、`skeleton/formatting.py`、`skeleton/data_store.py`、`skeleton/settings_store.py`、`sqlite_store.py`、`app/theme.py`、`app/registry.py` 在新项目中无需修改。

---

*开始工作前，请阅读 `CODE_WIKI.md` 获取完整模块参考。*