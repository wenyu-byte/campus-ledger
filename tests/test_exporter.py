import csv

from ledger.exporter import write_csv
from ledger.store import Record

RECORDS = [
    Record(1, 1250, "午饭", "餐饮", "2026-12-01"),
    Record(2, 4500, "教材,二手", "学习", "2026-12-03"),
]


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))


def test_write_csv_returns_count_and_writes_rows(tmp_path):
    path = tmp_path / "out.csv"
    assert write_csv(RECORDS, path) == 2
    assert read_rows(path) == [
        ["日期", "分类", "金额(元)", "说明"],
        ["2026-12-01", "餐饮", "12.50", "午饭"],
        ["2026-12-03", "学习", "45.00", "教材,二手"],
    ]


def test_write_csv_starts_with_bom_for_excel(tmp_path):
    path = tmp_path / "out.csv"
    write_csv(RECORDS, path)
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")


def test_write_csv_with_no_records_writes_only_header(tmp_path):
    path = tmp_path / "out.csv"
    assert write_csv([], path) == 0
    assert read_rows(path) == [["日期", "分类", "金额(元)", "说明"]]


def test_write_csv_overwrites_existing_file(tmp_path):
    path = tmp_path / "out.csv"
    path.write_text("旧内容", encoding="utf-8")
    write_csv(RECORDS[:1], path)
    assert len(read_rows(path)) == 2