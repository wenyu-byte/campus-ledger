import csv
from contextlib import closing
from datetime import date

import pytest

from ledger import store
from ledger.cli import main


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "test.db")


def run(db, *args):
    """用指定的数据库文件运行一条命令，返回退出码。"""
    return main(["--db", db, *args])


def stored(db):
    """直接从数据库读出全部记录，用来确认命令到底写进了什么。"""
    with closing(store.connect(db)) as conn:
        return store.list_all(conn)


# ---------- add ----------


def test_add_prints_confirmation(db, capsys):
    assert run(db, "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01") == 0
    assert capsys.readouterr().out.strip() == "已记录 #1：2026-12-01 餐饮 12.50 元 午饭"


def test_add_stores_amount_in_cents(db):
    run(db, "add", "12.5", "午饭", "-d", "2026-12-01")
    assert stored(db)[0].amount_cents == 1250


def test_add_uses_defaults_for_category_and_date(db):
    run(db, "add", "3", "矿泉水")
    record = stored(db)[0]
    assert record.category == "其他"
    assert record.date == date.today().isoformat()


@pytest.mark.parametrize(
    "args",
    [
        ("add", "abc", "午饭"),
        ("add", "0", "午饭"),
        ("add", "-5", "午饭"),
        ("add", "1.234", "午饭"),
        ("add", "5", "   "),
        ("add", "5", "午饭", "-d", "2026-02-30"),
        ("add", "5", "午饭", "-d", "2026-1-5"),
        ("add", "5", "午饭", "-d", "20261205"),
    ],
)
def test_add_rejects_bad_input(db, capsys, args):
    assert run(db, *args) == 2
    assert capsys.readouterr().err.startswith("错误：")
    assert stored(db) == []


def test_db_path_can_come_from_environment(tmp_path, monkeypatch):
    path = tmp_path / "from-env.db"
    monkeypatch.setenv("LEDGER_DB", str(path))
    assert main(["add", "1", "测试"]) == 0
    assert path.exists()


# ---------- list ----------


def test_list_empty(db, capsys):
    assert run(db, "list") == 0
    assert capsys.readouterr().out.strip() == "还没有记录。"


def test_list_shows_newest_first(db, capsys):
    run(db, "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01")
    run(db, "add", "45", "教材", "-c", "学习", "-d", "2026-12-03")
    run(db, "add", "12", "晚饭", "-c", "餐饮", "-d", "2026-12-02")
    capsys.readouterr()

    assert run(db, "list") == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].split() == ["#", "日期", "分类", "金额(元)", "说明"]
    assert [line.split() for line in lines[1:]] == [
        ["2", "2026-12-03", "学习", "45.00", "教材"],
        ["3", "2026-12-02", "餐饮", "12.00", "晚饭"],
        ["1", "2026-12-01", "餐饮", "12.50", "午饭"],
    ]


def test_list_limit(db, capsys):
    for day in ("01", "02", "03"):
        run(db, "add", "1", f"第{day}天", "-d", f"2026-12-{day}")
    capsys.readouterr()

    assert run(db, "list", "-n", "2") == 0
    assert len(capsys.readouterr().out.splitlines()) == 3  # 表头 + 2 条


@pytest.mark.parametrize("limit", ["0", "-3", "abc", "1.5"])
def test_list_rejects_bad_limit(db, capsys, limit):
    assert run(db, "list", "-n", limit) == 2
    assert capsys.readouterr().err.startswith("错误：")


def test_list_columns_line_up_with_chinese_text(db, capsys):
    # 汉字在终端里占两列：分类无论是两个字还是四个字，金额一列都要对齐
    run(db, "add", "5", "a", "-c", "餐饮", "-d", "2026-12-01")
    run(db, "add", "5", "b", "-c", "日常用品", "-d", "2026-12-02")
    capsys.readouterr()

    run(db, "list")
    rows = capsys.readouterr().out.splitlines()[1:]

    def columns_before_amount(line):
        prefix = line[: line.index("5.00")]
        return sum(2 if "\u4e00" <= ch <= "\u9fff" else 1 for ch in prefix)

    assert columns_before_amount(rows[0]) == columns_before_amount(rows[1])


# ---------- stats ----------


def add_december_sample(db):
    run(db, "add", "12.5", "午饭", "-c", "餐饮", "-d", "2026-12-01")
    run(db, "add", "12", "晚饭", "-c", "餐饮", "-d", "2026-12-02")
    run(db, "add", "45", "教材", "-c", "学习", "-d", "2026-12-03")
    run(db, "add", "8", "奶茶", "-c", "餐饮", "-d", "2026-11-30")


def test_stats_prints_total_then_categories_by_amount(db, capsys):
    add_december_sample(db)
    capsys.readouterr()

    assert run(db, "stats", "-m", "2026-12") == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "2026-12 共 3 笔，合计 69.50 元"
    assert [line.split() for line in lines[1:]] == [
        ["学习", "45.00", "元"],
        ["餐饮", "24.50", "元"],
    ]


def test_stats_month_without_records(db, capsys):
    add_december_sample(db)
    capsys.readouterr()

    assert run(db, "stats", "-m", "2026-10") == 0
    assert capsys.readouterr().out.strip() == "2026-10 没有记录。"


def test_stats_defaults_to_current_month(db, capsys):
    run(db, "add", "3", "矿泉水")  # 日期默认是今天
    capsys.readouterr()

    assert run(db, "stats") == 0
    first_line = capsys.readouterr().out.splitlines()[0]
    assert first_line.startswith(date.today().strftime("%Y-%m") + " 共 1 笔")


@pytest.mark.parametrize("month", ["2026-13", "2026-00", "2026-1", "202612", "2026-12-01", "abc"])
def test_stats_rejects_bad_month(db, capsys, month):
    assert run(db, "stats", "-m", month) == 2
    assert capsys.readouterr().err.startswith("错误：")


# ---------- export ----------


def exported_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))


def test_export_all_records_oldest_first(db, tmp_path, capsys):
    add_december_sample(db)
    capsys.readouterr()
    out = tmp_path / "all.csv"

    assert run(db, "export", str(out)) == 0
    assert capsys.readouterr().out.strip() == f"已导出 4 条记录到 {out}"
    assert exported_rows(out) == [
        ["日期", "分类", "金额(元)", "说明"],
        ["2026-11-30", "餐饮", "8.00", "奶茶"],
        ["2026-12-01", "餐饮", "12.50", "午饭"],
        ["2026-12-02", "餐饮", "12.00", "晚饭"],
        ["2026-12-03", "学习", "45.00", "教材"],
    ]


def test_export_one_month(db, tmp_path, capsys):
    add_december_sample(db)
    out = tmp_path / "nov.csv"

    assert run(db, "export", str(out), "-m", "2026-11") == 0
    assert exported_rows(out)[1:] == [["2026-11-30", "餐饮", "8.00", "奶茶"]]


def test_export_rejects_bad_month_and_writes_no_file(db, tmp_path, capsys):
    out = tmp_path / "bad.csv"
    assert run(db, "export", str(out), "-m", "2026-13") == 2
    assert capsys.readouterr().err.startswith("错误：")
    assert not out.exists()


def test_export_to_unwritable_path_reports_error(db, tmp_path, capsys):
    out = tmp_path / "no-such-dir" / "out.csv"
    assert run(db, "export", str(out)) == 2
    assert capsys.readouterr().err.startswith("错误：")