"""
DateTime Toolkit —— 一个面向 AI Agent 的日期时间 MCP Server

提供 6 个工具：
  1. get_today          获取今天的日期
  2. get_current_time   获取当前的时间
  3. days_between       计算两个日期相差的天数
  4. add_days           在某个日期上加减若干天
  5. get_weekday        某个日期是星期几
  6. is_leap_year       判断某一年是否是闰年

传输协议：streamable_http，默认监听 http://127.0.0.1:8000/mcp
"""

import os
from datetime import date, datetime, timedelta
from typing import Optional

from mcp.server.fastmcp import FastMCP

# ---------------------------------------------------------------------------
# 初始化 MCP Server
# ---------------------------------------------------------------------------
mcp = FastMCP(
    "datetime-toolkit",
    host=os.getenv("HOST", "127.0.0.1"),
    port=int(os.getenv("PORT", "8000")),
)


# ---------------------------------------------------------------------------
# 工具 1：获取今天的日期
# ---------------------------------------------------------------------------
@mcp.tool()
def get_today(fmt: str = "%Y-%m-%d") -> str:
    """
    返回今天的日期。

    Args:
        fmt: 日期格式字符串，默认为 "%Y-%m-%d"。可选 "%Y/%m/%d"、"%Y年%m月%d日" 等。

    Returns:
        格式化后的今日日期字符串。
    """
    return date.today().strftime(fmt)


# ---------------------------------------------------------------------------
# 工具 2：获取当前的时间
# ---------------------------------------------------------------------------
@mcp.tool()
def get_current_time(include_date: bool = True) -> str:
    """
    返回当前的日期和时间。

    Args:
        include_date: 是否包含日期部分，默认 True。False 时仅返回 HH:MM:SS。

    Returns:
        当前日期时间字符串。
    """
    now = datetime.now()
    if include_date:
        return now.strftime("%Y-%m-%d %H:%M:%S")
    return now.strftime("%H:%M:%S")


# ---------------------------------------------------------------------------
# 工具 3：计算两个日期相差的天数
# ---------------------------------------------------------------------------
@mcp.tool()
def days_between(
    date1: str,
    date2: str,
    date_fmt: str = "%Y-%m-%d",
) -> int:
    """
    计算两个日期之间相差的天数（date2 - date1）。

    Args:
        date1: 起始日期，格式由 date_fmt 指定，默认 "2026-01-01"。
        date2: 结束日期，格式由 date_fmt 指定。
        date_fmt: 日期解析格式，默认 "%Y-%m-%d"。

    Returns:
        date2 减去 date1 的天数，正数表示 date2 在 date1 之后。
        如果 date2 在 date1 之前则返回负数。

    Raises:
        ValueError: 日期字符串无法按 date_fmt 解析时。
    """
    d1 = datetime.strptime(date1, date_fmt).date()
    d2 = datetime.strptime(date2, date_fmt).date()
    return (d2 - d1).days


# ---------------------------------------------------------------------------
# 工具 4：在某个日期上加减天数
# ---------------------------------------------------------------------------
@mcp.tool()
def add_days(
    base_date: str,
    days: int,
    date_fmt: str = "%Y-%m-%d",
    output_fmt: str = "%Y-%m-%d",
) -> str:
    """
    在 base_date 的基础上加减 days 天，返回新日期。

    Args:
        base_date: 基准日期，默认格式 "2026-01-01"。
        days: 要加减的天数。正数 = 往后推，负数 = 往前推。
        date_fmt: 基准日期的解析格式，默认 "%Y-%m-%d"。
        output_fmt: 返回日期的格式化方式，默认 "%Y-%m-%d"。

    Returns:
        加减后的新日期字符串。

    Example:
        add_days("2026-01-15", 30)     -> "2026-02-14"
        add_days("2026-06-01", -10)    -> "2026-05-22"
    """
    d = datetime.strptime(base_date, date_fmt).date()
    return (d + timedelta(days=days)).strftime(output_fmt)


# ---------------------------------------------------------------------------
# 工具 5：获取某个日期是星期几
# ---------------------------------------------------------------------------
WEEKDAY_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]


@mcp.tool()
def get_weekday(
    date_str: Optional[str] = None,
    date_fmt: str = "%Y-%m-%d",
    language: str = "zh",
) -> str:
    """
    查询某个日期是星期几。不传日期时默认查询今天。

    Args:
        date_str: 目标日期，默认查询今天。
        date_fmt: 日期格式，默认 "%Y-%m-%d"。
        language: 输出语言，"zh" 返回中文（默认），"en" 返回英文。

    Returns:
        星期几的字符串。
    """
    if date_str is None:
        d = date.today()
    else:
        d = datetime.strptime(date_str, date_fmt).date()

    if language == "en":
        return d.strftime("%A")
    return WEEKDAY_ZH[d.weekday()]


# ---------------------------------------------------------------------------
# 工具 6：判断某一年是否是闰年
# ---------------------------------------------------------------------------
@mcp.tool()
def is_leap_year(year: int) -> bool:
    """
    判断某一年是否是公历闰年。

    规则：能被 4 整除但不能被 100 整除，或能被 400 整除。

    Args:
        year: 年份，例如 2024、1900、2000。

    Returns:
        True 表示是闰年，False 表示不是。

    Example:
        is_leap_year(2024) -> True
        is_leap_year(1900) -> False
        is_leap_year(2000) -> True
    """
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------
def main() -> None:
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    print("=" * 56)
    print("  DateTime Toolkit MCP Server  (6 tools)")
    print(f"  streamable_http on http://{host}:{port}/mcp")
    print("=" * 56)
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
