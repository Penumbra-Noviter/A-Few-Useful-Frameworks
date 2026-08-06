"""
领域适配器：通用 UI 框架与领域逻辑之间的 seam。

DomainAdapter 包装 ProfitCalculatorLogic，提供标准化的配置、CRUD、校验和展示接口。
新项目替换 domain/ 包后，只需更新此适配器，UI 框架无需改动。

设计原则（D-01 / D-07）：
- 领域层返回语义信号（枚举），UI 层映射为颜色
- 纯展示函数收敛于此，UI 层只做样式落地
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from domain.display import (
    format_rate as _format_rate,
    format_saved_indicator as _format_saved_indicator,
    format_signed_money as _format_signed_money,
    format_window_text as _format_window_text,
    get_pnl_label as _get_pnl_label,
)
from domain.model import DayRecord, ProfitCalculatorLogic
from domain.signals import PnLSignal, RateSignal

__all__ = [
    "DomainAdapter",
    "DomainAdapterProtocol",
    "FieldDef",
    "ColumnDef",
    "SeriesDef",
    "SummaryItem",
]


# ═══════════════════════════════════════════════════════════
# 配置类型
# ═══════════════════════════════════════════════════════════


@dataclass
class FieldDef:
    """输入字段定义。"""
    key: str
    label: str
    placeholder: str = ""


@dataclass
class ColumnDef:
    """表格列定义。"""
    header: str
    min_width: int = 80
    key: str = ""


@dataclass
class SeriesDef:
    """图表序列定义。"""
    key: str
    label: str
    color_token: str
    style: Any  # Qt.PenStyle
    symbol: str
    legend_name: str
    hover_name: str
    axis: str = "left"  # "left" | "right"


@dataclass
class SummaryItem:
    """汇总条项目。"""
    label: str
    signal: Any  # RateSignal | PnLSignal
    value_text: str


# ═══════════════════════════════════════════════════════════
# 领域适配器
# ═══════════════════════════════════════════════════════════


class DomainAdapterProtocol(Protocol):
    """领域适配器协议 — 框架期望的完整接口契约。

    任何领域适配器必须实现此协议，UI 框架仅依赖此协议定义的方法。
    """

    # ── 配置 ──────────────────────────────────────────────

    @property
    def input_fields(self) -> list[FieldDef]:
        """返回输入字段定义列表。"""
        ...

    @property
    def table_columns(self) -> list[ColumnDef]:
        """返回表格列定义列表。"""
        ...

    @property
    def chart_series(self) -> list[SeriesDef]:
        """返回图表序列定义列表。"""
        ...

    # ── CRUD ──────────────────────────────────────────────

    def get_record(self, date_str: str) -> DayRecord | None:
        """按日期获取单条记录，不存在时返回 None。"""
        ...

    def save_record(self, date_str: str, cash: float, warehouse: float) -> DayRecord:
        """保存或更新单条记录，返回保存后的 DayRecord。"""
        ...

    def delete_record(self, date_str: str) -> bool:
        """删除指定日期的记录，成功返回 True。"""
        ...

    def recent_records(self, days: int = 7) -> list[tuple[str, DayRecord]]:
        """返回最近 days 条实际录入记录（按日期升序）。"""
        ...

    def rotate_weekly(self, limit: int = 30) -> list[str]:
        """轮转清理旧记录，保留最近 limit 条，返回被删除的日期列表。"""
        ...

    def serialize(self) -> dict:
        """将全部数据序列化为 JSON 可用的字典。"""
        ...

    def reuse_candidate(self, today: str) -> tuple[str, DayRecord, bool] | None:
        """查找今日可复用的候选记录（日期, 记录, 是否今日已录入）。"""
        ...

    def export_csv(self) -> str:
        """导出全部数据为 CSV 字符串。"""
        ...

    # ── 校验 ──────────────────────────────────────────────

    def validate_record(self, **fields: Any) -> list[str]:
        """校验字段值，返回错误信息列表。空列表表示无错误。"""
        ...

    # ── 计算 ──────────────────────────────────────────────

    def summary(self, days: int = 7) -> tuple[int, float | None]:
        """计算最近 days 条实际录入记录的总盈亏（仓库值变化）。"""
        ...

    def cash_summary(self, days: int = 7) -> tuple[int, float | None]:
        """计算最近 days 条实际录入记录的现金总变化。"""
        ...

    # ── 展示格式化 ────────────────────────────────────────

    def format_rate(self, rate: float | None) -> tuple[str, RateSignal]:
        """格式化收益率，返回 (显示文本, 信号枚举)。"""
        ...

    def format_signed_money(self, value: float | None) -> tuple[str, RateSignal]:
        """格式化带符号金额，返回 (显示文本, 信号枚举)。"""
        ...

    def format_window_text(
        self, count: int, total: float | None, label: str, days: int = 7
    ) -> tuple[str, RateSignal]:
        """生成窗口标题文本，返回 (显示文本, 信号枚举)。"""
        ...

    def format_saved_indicator(
        self, save_date: str, warehouse: float, today: str, deleted: list[str]
    ) -> str:
        """生成保存成功状态栏提示文本。"""
        ...

    def get_pnl_label(
        self, prev_warehouse: float | None, current_warehouse: float
    ) -> tuple[str, PnLSignal]:
        """根据前后仓库值返回盈亏标签文本和信号。"""
        ...


class DomainAdapter(DomainAdapterProtocol):
    """领域适配器 — 包装 ProfitCalculatorLogic，供通用 UI 框架使用。

    新项目替换 domain/ 后，只需修改此类的实现（或继承重写），
    app/ 下的 UI 组件无需改动。
    """

    def __init__(self, data: dict) -> None:
        self.logic = ProfitCalculatorLogic(data)

    # ── 配置 ──────────────────────────────────────────────

    @property
    def input_fields(self) -> list[FieldDef]:
        """输入字段定义。"""
        return [
            FieldDef(key="cash", label="当前现金", placeholder="输入金额（支持 K/M/B 后缀）"),
            FieldDef(key="warehouse", label="仓库价值（含现金）", placeholder="输入金额（支持 K/M/B 后缀）"),
        ]

    @property
    def table_columns(self) -> list[ColumnDef]:
        """表格列定义。"""
        return [
            ColumnDef(header="日期", min_width=60, key="date"),
            ColumnDef(header="现金", min_width=80, key="cash"),
            ColumnDef(header="仓库（总收益）", min_width=90, key="warehouse"),
            ColumnDef(header="较前日", min_width=85, key="diff"),
            ColumnDef(header="收益率", min_width=70, key="rate"),
            ColumnDef(header="盈亏", min_width=100, key="pnl"),
            ColumnDef(header="操作", min_width=120, key="actions"),
        ]

    @property
    def chart_series(self) -> list[SeriesDef]:
        """图表序列定义。"""
        from PySide6.QtCore import Qt

        return [
            SeriesDef(
                key="warehouse",
                label="仓库价值 (¥)",
                color_token="CHART_WAREHOUSE",
                style=Qt.PenStyle.SolidLine,
                symbol="s",
                legend_name="仓库价值（总收益）",
                hover_name="仓库价值",
                axis="left",
            ),
            SeriesDef(
                key="cash",
                label="现金 (¥)",
                color_token="CHART_CASH",
                style=Qt.PenStyle.DashLine,
                symbol="o",
                legend_name="现金（子项）",
                hover_name="现金",
                axis="right",
            ),
        ]

    # ── CRUD ──────────────────────────────────────────────

    def get_record(self, date_str: str) -> DayRecord | None:
        return self.logic.get_record(date_str)

    def save_record(self, date_str: str, cash: float, warehouse: float) -> DayRecord:
        return self.logic.save_record(date_str, cash, warehouse)

    def delete_record(self, date_str: str) -> bool:
        return self.logic.delete_record(date_str)

    def recent_records(self, days: int) -> list:
        return self.logic.recent_records(days)

    def rotate_weekly(self, limit: int = 30) -> list[str]:
        return self.logic.rotate_weekly(limit)

    def serialize(self) -> dict:
        return self.logic.serialize()

    def reuse_candidate(self, today: str):
        return self.logic.reuse_candidate(today)

    def export_csv(self) -> str:
        return self.logic.export_csv()

    # ── 校验 ──────────────────────────────────────────────

    def validate_record(self, **fields) -> list[str]:
        """校验字段值，返回错误信息列表。空列表表示无错误。"""
        errors: list[str] = []
        cash = fields.get("cash")
        warehouse = fields.get("warehouse")
        if cash is not None and warehouse is not None:
            if not ProfitCalculatorLogic.is_cash_under_warehouse(cash, warehouse):
                errors.append(
                    "当前现金不能大于仓库价值。\n\n"
                    f"现金: {self._format_money(cash)}\n"
                    f"仓库: {self._format_money(warehouse)}\n\n"
                    "仓库价值已包含现金，请检查输入。"
                )
        return errors

    @staticmethod
    def is_cash_under_warehouse(cash: float, warehouse: float) -> bool:
        return ProfitCalculatorLogic.is_cash_under_warehouse(cash, warehouse)

    # ── 计算 ──────────────────────────────────────────────

    @staticmethod
    def calculate_rate(prev_warehouse: float | None, current_warehouse: float) -> float | None:
        return ProfitCalculatorLogic.calculate_rate(prev_warehouse, current_warehouse)

    def summary(self, days: int = 7):
        return self.logic.summary(days)

    def cash_summary(self, days: int = 7):
        return self.logic.cash_summary(days)

    # ── 展示格式化 ────────────────────────────────────────

    @staticmethod
    def format_rate(rate: float | None) -> tuple[str, RateSignal]:
        return _format_rate(rate)

    @staticmethod
    def format_signed_money(value: float | None) -> tuple[str, RateSignal]:
        return _format_signed_money(value)

    def format_window_text(self, count: int, total: float | None, label: str, days: int = 7):
        return _format_window_text(count, total, label, days)

    def format_saved_indicator(self, save_date: str, warehouse: float, today: str, deleted: list[str]):
        return _format_saved_indicator(save_date, warehouse, today, deleted)

    @staticmethod
    def get_pnl_label(prev_warehouse: float | None, current_warehouse: float):
        return _get_pnl_label(prev_warehouse, current_warehouse)

    @staticmethod
    def _format_money(value: float) -> str:
        from skeleton.formatting import format_money as _fm
        return _fm(value)


def create_adapter(data: dict | None = None) -> DomainAdapter:
    """创建默认领域适配器实例（工厂函数）。"""
    return DomainAdapter(data or {})