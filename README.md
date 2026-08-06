# PySide6 桌面应用骨架

> 基于 PySide6 的可复用桌面应用框架，支持快速搭建 CRUD + 图表类工具。
>
> 从 [收益计算器](https://github.com/Penumbra-Noviter/profit-calculator) 项目提炼而来，剥离业务逻辑后保留通用骨架，让新项目只需替换 `domain/` 包即可聚焦领域开发。

---

## 技术栈

| 组件 | 技术 |
|------|------|
| 语言 | Python 3.10+ |
| UI 框架 | PySide6 (Qt for Python) |
| 图表库 | pyqtgraph |
| 测试框架 | pytest |
| 打包工具 | PyInstaller |

---

## 架构速览

```
├── skeleton/              # 通用框架代码（新项目不动）
│   ├── atomic_io.py       # 原子 JSON 写（write + rename）
│   ├── data_store.py      # 泛型数据存储（CRUD + 滚动备份）
│   ├── formatting.py      # 数字格式化工具
│   └── settings_store.py  # 设置持久化（窗口位置、主题等）
├── domain/                # 领域包（新项目替换此包）
│   ├── model.py           # 数据模型 + 业务逻辑
│   ├── display.py         # 展示文本
│   └── signals.py         # 信号枚举
├── app/                   # UI 层
│   ├── main_window.py     # 主窗口（组合根）
│   ├── input_panel.py     # 输入面板
│   ├── table_widget.py    # 数据表格
│   ├── chart_widget.py    # 图表
│   └── theme.py           # 主题系统
├── adapter.py             # 领域适配器 seam
├── config.py              # 通用配置
├── main.py                # 入口
├── sqlite_store.py        # 可选 SQLite 后端
└── tests/                 # 测试
```

### 三包分离

- **`skeleton/`** — 框架内核，新项目不修改。提供 JSON 原子持久化、泛型数据存储、格式化工具等通用能力。
- **`domain/`** — 领域边界，新项目替换的核心。定义数据模型、业务逻辑、展示文本和信号枚举。框架通过 `adapter.py` 中声明的 `DomainAdapter` Protocol 约束领域包必须暴露的接口。
- **`app/`** — UI 层，通过 `DomainAdapter` 与领域交互，不直接引用 `domain/` 的具体实现。

---

## 快速开始

### 第一步：复制骨架

```bash
# 将整个框架目录复制为新项目
cp -r pyside6-skeleton my-new-tool
cd my-new-tool
```

### 第二步：安装依赖

```bash
pip install -r requirements.txt
```

### 第三步：替换 domain/ 包

删除 `domain/` 目录下的示例文件，按以下契约实现你的领域逻辑：

| 文件 | 必须暴露 | 说明 |
|------|----------|------|
| `model.py` | `DayRecord` 类 | 核心数据模型（建议 `frozen=True` dataclass），含业务校验与计算逻辑 |
| `display.py` | `display_record()` 等函数 | 将模型转换为 UI 展示文本 |
| `signals.py` | 信号枚举 | 定义业务事件（如删除、编辑） |

> **`adapter.py`** 中定义的 `DomainAdapter` Protocol 声明了框架对领域包的完整接口预期。实现 domain 包时对照此 Protocol 逐一实现即可。

### 第四步：调整配置

编辑 `config.py`，修改应用名称、数据保留条数、日期格式等通用配置。

### 第五步：运行

```bash
python main.py
```

---

## 核心概念

### DomainAdapter

`adapter.py` 中声明的 `typing.Protocol`，是 `skeleton/` 与 `domain/` 之间的唯一 seam。框架层通过此 Protocol 调用领域逻辑，不依赖具体实现。新项目只需保证 `domain/` 包符合此 Protocol 即可。

```
skeleton/  ←→  adapter.py (DomainAdapter Protocol)  ←→  domain/
```

### 配置驱动

UI 行为（标题、日期格式、K/M/B 后缀解析、数据保留条数等）由 `config.py` 控制，不硬编码在 UI 组件中。

### 原子 JSON 持久化

`skeleton/atomic_io.py` 提供 `write + rename` 原子写入策略，配合 `skeleton/data_store.py` 的滚动备份机制，确保数据文件不因写入中断而损坏。

---

## 打包

```bash
python -m PyInstaller 应用名称.spec --noconfirm
```

参考 `收益计算器.spec` 的配置（onedir 模式 + Qt 模块白名单 + 翻译文件剔除），按新项目名称修改 spec 文件。

建议使用 **onedir** 模式（包体积约 80-100MB，启动约 1.5s），而非单文件模式（每次启动需解压 80MB，启动约 2-4s）。

---

## 许可证

> 新项目自行填写。

---

## 相关链接

- [收益计算器](https://github.com/Penumbra-Noviter/profit-calculator) — 本框架的源项目，含完整业务示例