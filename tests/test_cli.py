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