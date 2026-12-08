"""金额在"元"的文本和"分"的整数之间转换。

数据库里只存整数的"分"，避免浮点数相加出现 0.1 + 0.2 != 0.3 这类误差。
"""

from decimal import Decimal, InvalidOperation

from ledger.errors import LedgerError


def parse_amount(text: str) -> int:
    """把用户输入的金额（单位：元）转换成整数的"分"。

    只接受大于 0、最多两位小数的数字，否则抛出 LedgerError。
    """
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        raise LedgerError(f"金额不是数字：{text}") from None
    if not value.is_finite():
        raise LedgerError(f"金额不是数字：{text}")
    if value <= 0:
        raise LedgerError("金额必须大于 0")
    cents = value * 100
    if cents != cents.to_integral_value():
        raise LedgerError("金额最多保留两位小数")
    return int(cents)


def format_amount(cents: int) -> str:
    """把整数的"分"格式化成两位小数的"元"，例如 1250 -> "12.50"。"""
    return f"{cents // 100}.{cents % 100:02d}"