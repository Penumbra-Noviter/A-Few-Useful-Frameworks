"""skeleton 包 — 通用桌面应用框架组件。

新项目不需要修改此包的内容。
"""

from __future__ import annotations

from skeleton.atomic_io import atomic_write_json, try_load_json
from skeleton.data_store import DataStore, SQLiteDataStore
from skeleton.formatting import (
    format_compact,
    format_money,
    format_short_date,
    is_valid_money_input,
    parse_money_input,
    format_input_value,
    unformat_input_value,
)
from skeleton.settings_store import SettingsStore

__all__ = [
    "atomic_write_json",
    "try_load_json",
    "DataStore",
    "SQLiteDataStore",
    "format_compact",
    "format_money",
    "format_short_date",
    "is_valid_money_input",
    "parse_money_input",
    "format_input_value",
    "unformat_input_value",
    "SettingsStore",
]