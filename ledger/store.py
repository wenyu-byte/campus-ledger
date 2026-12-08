"""所有数据库读写都在这里。其他模块不直接写 SQL。"""

import sqlite3
from dataclasses import dataclass

_SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    note         TEXT    NOT NULL,
    category     TEXT    NOT NULL,
    date         TEXT    NOT NULL
)
"""

_COLUMNS = "id, amount_cents, note, category, date"


@dataclass(frozen=True)
class Record:
    """一笔开销。amount_cents 的单位是分，date 的格式是 YYYY-MM-DD。"""

    id: int
    amount_cents: int
    note: str
    category: str
    date: str


def connect(path) -> sqlite3.Connection:
    """打开数据库文件，表不存在时自动建表。调用者负责关闭连接。"""
    conn = sqlite3.connect(path)
    conn.execute(_SCHEMA)
    conn.commit()
    return conn


def add_record(conn: sqlite3.Connection, amount_cents: int, note: str, category: str, date: str) -> Record:
    """插入一笔记录并返回它（带数据库分配的编号）。"""
    cursor = conn.execute(
        "INSERT INTO records (amount_cents, note, category, date) VALUES (?, ?, ?, ?)",
        (amount_cents, note, category, date),
    )
    conn.commit()
    return Record(cursor.lastrowid, amount_cents, note, category, date)


def list_recent(conn: sqlite3.Connection, limit: int = 10) -> list[Record]:
    """最近的若干笔：日期从新到旧，同一天里后记的在前。"""
    rows = conn.execute(
        f"SELECT {_COLUMNS} FROM records ORDER BY date DESC, id DESC LIMIT ?",
        (limit,),
    )
    return [Record(*row) for row in rows]


def list_all(conn: sqlite3.Connection) -> list[Record]:
    """全部记录：日期从旧到新，同一天里先记的在前。"""
    rows = conn.execute(f"SELECT {_COLUMNS} FROM records ORDER BY date, id")
    return [Record(*row) for row in rows]