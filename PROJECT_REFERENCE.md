# 新建项目指南

> **一句话**：从框架模板创建新 PySide6 桌面应用的 step-by-step 指南。
> **技术栈**：Python PySide6 + pyqtgraph
> **打包**：PyInstaller onedir

---

## 准备工作

确认环境已安装依赖：

```bash
pip install PySide6 pyqtgraph pytest
```

## 第一步：复制框架

```bash
cp -r skeleton/ my-new-app/
cd my-new-app
```

框架目录结构：

```
my-new-app/
├── skeleton/          # 通用框架代码（不动）
├── domain/            # 领域包（整体替换）
├── app/               # UI 层（通过 adapter 与领域交互）
├── adapter.py         # 框架和领域之间的唯一 seam
├── config.py          # 通用配置
├── main.py            # 入口
├── tests/             # 测试
└── 收益计算器.spec    # 打包配置（需修改）
```

## 第二步：配置

编辑 `config.py`，修改以下内容：

```python
# 应用名称（影响数据目录名、窗口标题、单实例锁名）
APP_NAME = "我的新应用"
SERVER_NAME = "my_new_app_singleton_lock"

# 其他常量按需调整
RETENTION_LIMIT = 30       # 数据保留上限
VIEW_DAYS: tuple[int, int] = (7, 30)  # 视图切换选项
```

## 第三步：领域模型

编辑 `domain/model.py`，定义数据模型和业务逻辑。

### 数据模型

使用 `frozen dataclass` 定义不可变数据模型：

```python
@dataclass(frozen=True)
class BaseRecord:
    """基础记录。"""
    date: str

@dataclass(frozen=True)
class MyRecord(BaseRecord):
    """自定义记录。"""
    field1: float
    field2: str
```

### 业务逻辑

实现核心业务类，提供 CRUD、计算和校验方法：

```python
class MyBusinessLogic:
    def __init__(self, data: dict) -> None:
        """绑定数据。"""
        self.data = data

    def save_record(self, date_str: str, **fields) -> MyRecord:
        """保存记录。"""
        ...

    def recent_records(self, limit: int) -> list[MyRecord]:
        """获取最近 N 条记录。"""
        ...

    def delete_record(self, date_str: str) -> bool:
        """删除指定日期的记录。"""
        ...

    def serialize(self) -> dict:
        """序列化为字典，供持久化层使用。"""
        ...
```

## 第四步：展示文本

编辑 `domain/display.py`，定义领域值到展示文本的纯函数。

每个函数返回 `(文本, 语义信号)` 二元组，UI 层将信号映射为颜色：

```python
def format_my_value(value: float | None) -> tuple[str, RateSignal]:
    """格式化数值，返回 (文本, 信号)。"""
    if value is None:
        return "—", RateSignal.NONE
    if value > 0:
        return f"+{value}", RateSignal.POSITIVE
    if value < 0:
        return f"{value}", RateSignal.NEGATIVE
    return "0", RateSignal.NEUTRAL
```

## 第五步：信号枚举

编辑 `domain/signals.py`，定义业务语义信号枚举。

信号只表达语义，不含任何颜色值——颜色映射永远留在 UI 层：

```python
class MySignal(Enum):
    """自定义信号枚举。"""
    STATE_A = "state_a"
    STATE_B = "state_b"
    NONE = "none"
```

## 第六步：实现适配器

编辑 `adapter.py`，实现 `DomainAdapter` 类，包装领域逻辑。

适配器是框架和领域之间的唯一 seam，提供标准化的配置、CRUD、校验和展示接口：

```python
from domain.model import MyBusinessLogic, MyRecord
from domain.display import format_my_value
from domain.signals import MySignal

class DomainAdapter:
    def __init__(self, data: dict) -> None:
        self.logic = MyBusinessLogic(data)

    # ── 配置 ──────────────────────────────────────
    @property
    def input_fields(self) -> list[FieldDef]:
        """输入字段定义。"""
        return [
            FieldDef(key="field1", label="字段1", placeholder="输入..."),
            FieldDef(key="field2", label="字段2", placeholder="输入..."),
        ]

    @property
    def table_columns(self) -> list[ColumnDef]:
        """表格列定义。"""
        return [
            ColumnDef(header="日期", min_width=60, key="date"),
            ColumnDef(header="字段1", min_width=80, key="field1"),
            ColumnDef(header="字段2", min_width=80, key="field2"),
        ]

    @property
    def chart_series(self) -> list[SeriesDef]:
        """图表序列定义。"""
        return [
            SeriesDef(
                key="field1",
                label="字段1",
                color_token="CHART_SERIES_0",
                style=Qt.PenStyle.SolidLine,
                symbol="o",
                legend_name="字段1",
                hover_name="字段1",
            ),
        ]

    # ── CRUD ──────────────────────────────────────
    def get_record(self, date_str: str) -> MyRecord | None:
        return self.logic.get_record(date_str)

    def save_record(self, date_str: str, **fields) -> MyRecord:
        return self.logic.save_record(date_str, **fields)

    def recent_records(self, limit: int) -> list:
        return self.logic.recent_records(limit)

    # ── 校验 ──────────────────────────────────────
    def validate_record(self, **fields) -> list[str]:
        """校验字段值，返回错误信息列表。"""
        errors: list[str] = []
        # 自定义校验逻辑
        return errors

    # ── 展示格式化 ────────────────────────────────
    @staticmethod
    def format_my_value(value: float | None) -> tuple[str, MySignal]:
        return format_my_value(value)
```

### 配置类型说明

`adapter.py` 提供了以下配置 dataclass：

| 类型 | 用途 | 字段 |
|------|------|------|
| `FieldDef` | 输入字段定义 | `key`, `label`, `placeholder` |
| `ColumnDef` | 表格列定义 | `header`, `min_width`, `key` |
| `SeriesDef` | 图表序列定义 | `key`, `label`, `color_token`, `style`, `symbol`, `legend_name`, `hover_name`, `axis` |
| `SummaryItem` | 汇总条项目 | `label`, `signal`, `value_text` |

## 第七步：UI 配置

`app/` 下的 UI 组件（InputPanel、TableWidget、ChartWidget）通过 `DomainAdapter` 的配置属性自动渲染：

- **InputPanel**：根据 `adapter.input_fields` 渲染输入字段
- **TableWidget**：根据 `adapter.table_columns` 渲染表格列
- **ChartWidget**：根据 `adapter.chart_series` 渲染图表序列

如果需要自定义 UI 行为，可以：

1. **修改 `app/theme.py`**：添加或修改颜色键、生成 QSS 样式
2. **使用 `WidgetRegistry`**：注册自定义 widget 到 MainWindow（见 CONSENSUS.md）
3. **继承 UI 组件**：重写特定方法

### 主题扩展

在 `app/theme.py` 的 `THEMES` 字典中添加新主题或修改颜色键。新增颜色键后，需要在 `generate_qss()` 中引用它。

## 第八步：测试

在 `tests/` 目录下编写测试：

```python
# tests/test_model.py
from domain.model import MyBusinessLogic, MyRecord

def test_save_record():
    logic = MyBusinessLogic({})
    record = logic.save_record("2026-01-01", field1=100.0, field2="test")
    assert record.field1 == 100.0
    assert record.date == "2026-01-01"
```

运行测试：

```bash
pytest tests/
```

## 第九步：打包

修改 spec 文件（如 `收益计算器.spec`），更新应用名称和入口：

```python
# 修改 spec 中的以下内容
a = Analysis(
    ['main.py'],           # 入口文件
    ...
    name='my_new_app',     # 输出名称
)
```

使用 PyInstaller 打包：

```bash
pyinstaller 收益计算器.spec
```

打包输出在 `dist/` 目录下，包含 exe 和 `_internal/` 依赖目录。

---

## 文件清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `skeleton/` | 不动 | 通用框架代码 |
| `domain/` | 整体替换 | 领域包（数据模型、业务逻辑、展示文本、信号） |
| `app/` | 按需配置 | UI 层（主题、registry） |
| `adapter.py` | 必须修改 | 实现 DomainAdapter，包装领域逻辑 |
| `config.py` | 必须修改 | 应用名称、路径、常量 |
| `main.py` | 通常不动 | 入口（可修改数据源初始化逻辑） |
| `tests/` | 新增 | 领域逻辑测试 + UI 冒烟测试 |
| `*.spec` | 修改 | PyInstaller 打包配置 |
| `app_icon.ico` | 替换 | 应用图标 |

---

*建议按顺序执行，每完成一步运行 `pytest` 验证。如果遇到问题，请参考 `CONSENSUS.md` 中的架构约定和编码规范。*