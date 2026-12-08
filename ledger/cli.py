"""命令行入口：解析参数、校验输入、打印结果。

这里不直接写 SQL（见 store.py），也不做统计计算（见 stats.py）。
"""

import argparse
import os
import sys
from contextlib import closing
from datetime import date, datetime

from ledger import store
from ledger.errors import LedgerError
from ledger.money import format_amount, parse_amount

DEFAULT_CATEGORY = "其他"


def _parse_date(text):
    """校验 YYYY-MM-DD 格式的日期并原样返回；没填时返回今天。"""
    if text is None:
        return date.today().isoformat()
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        parsed = None
    # strptime 会接受 2026-1-5 这种不补零的写法，这里要求和标准写法完全一致
    if parsed is None or parsed.isoformat() != text:
        raise LedgerError(f"日期应写成 YYYY-MM-DD，并且是真实存在的一天：{text}")
    return text


def cmd_add(args, conn):
    amount_cents = parse_amount(args.amount)
    note = args.note.strip()
    if not note:
        raise LedgerError("说明不能为空")
    category = args.category.strip() or DEFAULT_CATEGORY
    record = store.add_record(conn, amount_cents, note, category, _parse_date(args.date))
    print(
        f"已记录 #{record.id}：{record.date} {record.category} "
        f"{format_amount(record.amount_cents)} 元 {record.note}"
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="ledger", description="校园记账本：记录和统计日常开销。")
    parser.add_argument(
        "--db",
        default=os.environ.get("LEDGER_DB", "ledger.db"),
        metavar="路径",
        help="数据库文件，默认是当前目录下的 ledger.db，也可以用环境变量 LEDGER_DB 指定",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="命令")

    add = commands.add_parser("add", help="记一笔")
    add.add_argument("amount", metavar="金额", help="单位是元，最多两位小数")
    add.add_argument("note", metavar="说明")
    add.add_argument("-c", "--category", default=DEFAULT_CATEGORY, metavar="分类", help="默认为“其他”")
    add.add_argument("-d", "--date", metavar="日期", help="格式 YYYY-MM-DD，默认为今天")
    add.set_defaults(func=cmd_add)

    return parser


def main(argv=None):
    """运行命令行，返回退出码：0 表示成功，2 表示用户输入有误。"""
    args = build_parser().parse_args(argv)
    try:
        with closing(store.connect(args.db)) as conn:
            return args.func(args, conn)
    except LedgerError as error:
        print(f"错误：{error}", file=sys.stderr)
        return 2