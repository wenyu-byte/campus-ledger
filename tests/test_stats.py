from ledger.stats import in_month, sum_by_month
from ledger.store import Record

RECORDS = [
    Record(1, 1250, "午饭", "餐饮", "2026-12-01"),
    Record(2, 1200, "晚饭", "餐饮", "2026-12-02"),
    Record(3, 4500, "教材", "学习", "2026-12-03"),
    Record(4, 800, "奶茶", "餐饮", "2026-11-30"),
    Record(5, 300, "打印", "学习", "2027-12-01"),
]


def test_in_month_keeps_only_that_month():
    assert [r.id for r in in_month(RECORDS, "2026-12")] == [1, 2, 3]


def test_sum_by_month():
    assert sum_by_month(RECORDS, "2026-12") == 6950


def test_sum_by_month_does_not_mix_years():
    assert sum_by_month(RECORDS, "2027-12") == 300


def test_sum_by_month_empty_month():
    assert sum_by_month(RECORDS, "2026-10") == 0


def test_sum_by_month_no_records_at_all():
    assert sum_by_month([], "2026-12") == 0