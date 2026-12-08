"""命令行入口：解析参数、校验输入、打印结果。

这里不直接写 SQL（见 store.py），也不做统计计算（见 stats.py）。
"""

import argparse
import os
import sys
import unicodedata
from contextlib import closing
from datetime import date, datetime

from ledger import exporter, stats, store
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


def _parse_month(text):
    """校验 YYYY-MM 格式的月份并原样返回；没填时返回本月。"""
    if text is None:
        return date.today().strftime("%Y-%m")
    try:
        parsed = datetime.strptime(text, "%Y-%m")
    except ValueError:
        parsed = None
    # 正则只查格式，查不出 2026-13 这种"格式对、月份不存在"的输入，所以按解析结果回写比对
    if parsed is None or parsed.strftime("%Y-%m") != text:
        raise LedgerError(f"月份应写成 YYYY-MM，并且是真实存在的月份：{text}")
    return text


def _parse_limit(text):
    """校验 list 的条数：必须是正整数。"""
    try:
        limit = int(text)
    except ValueError:
        limit = 0
    if limit <= 0:
        raise LedgerError(f"条数必须是正整数：{text}")
    return limit


def _display_width(text):
    """文本在终端里占几列。一个汉字占两列，所以不能直接用 len()。"""
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


def _pad(text, width):
    """在右边补空格，让文本在终端里占满 width 列。"""
    return text + " " * max(0, width - _display_width(text))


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


def cmd_list(args, conn):
    records = store.list_recent(conn, _parse_limit(args.limit))
    if not records:
        print("还没有记录。")
        return 0
    print(f"{'#':>4}  {_pad('日期', 10)}  {_pad('分类', 8)}  金额(元)  说明")
    for r in records:
        print(f"{r.id:>4}  {r.date}  {_pad(r.category, 8)}  {format_amount(r.amount_cents):>8}  {r.note}")
    return 0


def cmd_stats(args, conn):
    month = _parse_month(args.month)
    records = stats.in_month(store.list_all(conn), month)
    if not records:
        print(f"{month} 没有记录。")
        return 0
    total = stats.sum_by_month(records, month)
    print(f"{month} 共 {len(records)} 笔，合计 {format_amount(total)} 元")
    for category, cents in stats.sum_by_category(records, month).items():
        print(f"  {_pad(category, 8)}  {format_amount(cents):>8} 元")
    return 0


def cmd_export(args, conn):
    records = store.list_all(conn)
    # 不给月份表示导出全部，所以只有给了月份才校验和筛选
    if args.month is not None:
        records = stats.in_month(records, _parse_month(args.month))
    try:
        count = exporter.write_csv(records, args.path)
    except OSError as error:
        raise LedgerError(f"无法写入文件 {args.path}：{error.strerror}") from None
    print(f"已导出 {count} 条记录到 {args.path}")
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

    list_ = commands.add_parser("list", help="看最近的记录")
    list_.add_argument("-n", "--limit", default="10", metavar="条数", help="显示几条，默认 10")
    list_.set_defaults(func=cmd_list)

    stats_ = commands.add_parser("stats", help="按月按分类统计")
    stats_.add_argument("-m", "--month", metavar="月份", help="格式 YYYY-MM，默认为本月")
    stats_.set_defaults(func=cmd_stats)

    export = commands.add_parser("export", help="导出 CSV，可以用 Excel 打开")
    export.add_argument("path", metavar="文件路径")
    export.add_argument("-m", "--month", metavar="月份", help="格式 YYYY-MM，不填则导出全部")
    export.set_defaults(func=cmd_export)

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