"""统计计算。

全部是纯函数：输入一批记录，返回计算结果。不碰数据库，也不打印。
"""


def in_month(records, month):
    """筛出某个月的记录。month 的格式是 YYYY-MM。"""
    return [r for r in records if r.date.startswith(month + "-")]


def sum_by_month(records, month):
    """某个月的总开销，单位是分。该月没有记录时返回 0。"""
    return sum(r.amount_cents for r in in_month(records, month))