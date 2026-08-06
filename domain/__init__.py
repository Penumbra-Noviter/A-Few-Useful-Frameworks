"""domain 包 — 收益计算器领域逻辑。

新项目替换此包实现自己的领域模型、业务逻辑、展示文本和信号枚举。
"""

from __future__ import annotations

from domain.display import (
    format_rate,
    format_saved_indicator,
    format_signed_money,
    format_window_text,
    get_pnl_label,
)
from domain.model import BaseRecord, DayRecord, ProfitCalculatorLogic
from domain.signals import PnLSignal, RateSignal

__all__ = [
    "BaseRecord",
    "DayRecord",
    "ProfitCalculatorLogic",
    "RateSignal",
    "PnLSignal",
    "format_rate",
    "format_saved_indicator",
    "format_signed_money",
    "format_window_text",
    "get_pnl_label",
]