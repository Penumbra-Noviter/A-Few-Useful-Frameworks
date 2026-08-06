# 框架开发约定

> **适用对象**：基于 PySide6 骨架的桌面应用项目
> **框架定位**：从"收益计算器"提炼的通用骨架，`skeleton/` 为框架代码，`domain/` 为领域代码

---

## 一、编码规范

### 1.1 文件头

所有 Python 文件必须以 `from __future__ import annotations` 开头，确保类型注解为惰性求值：

```python
from __future__ import annotations
```

### 1.2 模块公开表面

每个公共模块必须定义 `__all__`，明确列出公开导出名。`__all__` 是模块的**协议表面**，消费者只应依赖 `__all__` 中的名字。

```python
__all__ = ["DayRecord", "ProfitCalculatorLogic"]
```

### 1.3 公开函数要求

所有公开函数必须有：
- **完整的 type hints**（参数类型 + 返回值类型）
- **docstring**（描述功能、参数、返回值）

```python
def calculate_rate(prev_warehouse: float | None, current_warehouse: float) -> float | None:
    """计算收益率。

    参数：
        prev_warehouse: 前日仓库价值，None 表示无前日数据
        current_warehouse: 当日仓库价值

    返回：
        收益率百分比（如 2.4），无前日数据返回 None
    """
```

### 1.4 命名约定

| 层次 | 命名语言 | 示例 |
|------|----------|------|
| 业务逻辑 / 数据模型 | 英文 | `DayRecord`, `ProfitCalculatorLogic` |
| UI 层枚举 / 标签 | 中文 | `"盈"`, `"亏"`, `"当前现金"` |
| 私有函数 | `_` 前缀 | `_parse_record`, `_normalize_numeric_string` |

### 1.5 深模块原则

**协议表面小（短 `__all__`），实现丰富。** 每个导出名应带来足够的行为量（Leverage）。如果模块的 `__all__` 长度接近模块总行数，说明模块太浅，应考虑合并或内联。

---

## 二、架构约定

### 2.1 分层职责

```
skeleton/         框架代码（新项目不动）
domain/           领域包（新项目替换）
app/              UI 层（通过 DomainAdapter 与领域解耦）
adapter.py        框架和领域之间的唯一 seam
config.py         通用配置（APP_NAME、路径、常量）
```

### 2.2 核心原则

1. **`skeleton/` 不依赖任何业务代码** — 它提供格式化、数据持久化、原子 IO 等通用工具，不知道也不关心领域模型。
2. **`domain/` 自包含，可整体替换** — 领域包包含数据模型、业务逻辑、展示文本和信号枚举。新项目只需替换整个 `domain/` 目录。
3. **`app/` 通过 `DomainAdapter` 与领域交互** — UI 层不直接 import `domain` 下的任何模块，所有交互经过 `adapter.py` 定义的接口。
4. **`adapter.py` 是框架和领域之间的唯一 seam** — 替换领域时，只需修改 `adapter.py` 的实现，`app/` 下的 UI 组件无需改动。

### 2.3 依赖方向

```
signals → formatting → domain/model → domain/display → adapter → app
                                                          → main
```

- **signals**（信号枚举）：零依赖，可被任何层安全导入。
- **formatting**（格式化工具）：依赖 `signals`，提供金额格式化、输入清洗。
- **domain/model**（领域模型）：依赖 `formatting` 和 `config`，定义数据模型和业务逻辑。
- **domain/display**（展示文本）：依赖 `signals`、`formatting`、`config`，将领域值转为展示文本 + 语义信号。
- **adapter**（适配器）：依赖 `domain/` 的所有模块，包装后供 `app/` 调用。
- **app**（UI 层）：只依赖 `adapter` 和 `skeleton`，不直接 import `domain`。

### 2.4 测试覆盖

- 测试框架：pytest
- 覆盖率目标：**≥ 90%**
- 领域逻辑必须全覆盖（`domain/model.py` 和 `domain/display.py` 中的每行业务逻辑都需要测试）
- UI 组件可按需进行冒烟测试

---

## 三、WidgetRegistry 使用说明

`WidgetRegistry` 是插件式 Widget 注册系统，让 `MainWindow` 的 widget 列表可配置。

### 3.1 基本用法

```python
from app.registry import WidgetRegistry, AppWidget

registry = WidgetRegistry()

# 注册 widget
registry.register(AppWidget(
    widget=MyWidget(),
    setup=lambda layout, win: layout.addWidget(MyWidget()),
    connect=lambda win: win.some_signal.connect(win.some_slot),
))

# 传入 MainWindow
window = MainWindow(adapter=adapter, registry=registry)
```

### 3.2 AppWidget 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `widget` | `QWidget` | Widget 实例 |
| `setup` | `Callable[[QLayout, Any], None]` | 接收 (root_layout, main_window) 的回调，负责将 widget 加入布局 |
| `connect` | `Optional[Callable[[Any], None]]` | 可选，接收 main_window 的回调，负责连接信号 |

### 3.3 何时使用

- 默认的 `MainWindow` 已内置完整布局（InputPanel + TableWidget + ChartWidget）
- `WidgetRegistry` 适用于：需要**增减 widget**、**替换默认 widget**、**按条件组合 widget** 的场景

---

## 四、主题系统扩展方式

### 4.1 色板结构

主题色板定义在 `app/theme.py` 的 `THEMES` 字典中，每个主题是一个扁平的 `dict[str, str]`：

```python
THEMES = {
    "light": {
        "BG": "#eef0ec",
        "FG_LABEL": "#3c4a43",
        # ...
    },
    "dark": {
        "BG": "#08090f",
        "FG_LABEL": "#a8adbd",
        # ...
    },
}
```

### 4.2 新增主题

在 `THEMES` 字典中新增一个键值对：

```python
THEMES["high_contrast"] = {
    "BG": "#ffffff",
    "FG_LABEL": "#000000",
    # 所有颜色键必须与其他主题一致
}
```

### 4.3 新增颜色键

1. 在所有主题的字典中添加同名的颜色值。
2. 在 `generate_qss()` 中引用新键，生成对应的 QSS 规则。
3. 通过 `get_color("KEY")` 在 UI 组件中读取。

### 4.4 信号 → 颜色映射

业务层返回语义信号（`RateSignal` / `PnLSignal`），`theme.py` 的 `_SIGNAL_TO_KEY` 字典完成信号到主题色键的映射：

```python
_SIGNAL_TO_KEY = {
    RateSignal.POSITIVE: "FG_POS",
    PnLSignal.PROFIT: "FG_POS",
    RateSignal.NEGATIVE: "FG_NEG",
    # ...
}

def signal_color(signal: RateSignal | PnLSignal) -> str:
    key = _SIGNAL_TO_KEY.get(signal, "FG_MUTED")
    return get_color(key)
```

新增信号类型只需在 `_SIGNAL_TO_KEY` 中添加一项，无需修改 UI 组件。

---

## 五、关键决策记录

| # | 决策 | 选择 | 理由 |
|---|------|------|------|
| 1 | UI 框架 | **PySide6** | LGPL + Qt 官方绑定，Python 原生集成 |
| 2 | 图表库 | **pyqtgraph** | 原生 Qt 渲染，无 WebView 开销，交互流畅 |
| 3 | 架构分层 | **skeleton/domain/adapter/app** | 领域与 UI 严格解耦，替换领域不动 UI |
| 4 | 单实例保证 | **QLocalServer** | Qt 原生方案，崩溃后自动清理 |
| 5 | 数据持久化 | **JSON 原子写入** | 零依赖，轻量，适合简单数据结构 |
| 6 | 信号机制 | **语义枚举** | 业务层返回信号枚举，UI 层映射颜色，避免颜色值扩散到业务层 |

---

*本文档与 PROJECT_REFERENCE.md 配合使用。新建项目请先阅读 PROJECT_REFERENCE.md 的 step-by-step 指南。*