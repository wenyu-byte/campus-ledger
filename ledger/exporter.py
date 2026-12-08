"""把记录导出成 CSV 文件。"""

import csv

from ledger.money import format_amount

HEADER = ["日期", "分类", "金额(元)", "说明"]


def write_csv(records, path):
    """把记录写入 CSV 文件，返回写出的条数。目标文件已存在时直接覆盖。

    编码用带 BOM 的 UTF-8（utf-8-sig）：Excel 靠 BOM 识别编码，
    不带 BOM 的话直接双击打开，中文会显示成乱码。
    """
    count = 0
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(HEADER)
        for r in records:
            writer.writerow([r.date, r.category, format_amount(r.amount_cents), r.note])
            count += 1
    return count