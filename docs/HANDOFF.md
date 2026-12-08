# 交接记录

- 更新时间：2026-12-08 23:05
- 更新者（工具 + 模型）：Claude Code + 主模型 A
- 分支和所基于的提交：`main`，`44a5c45`（`m1` 合并提交）

## 1. 现在做到哪

- M1（1.1 金额与数据库、1.2 `add`、1.3 `list`）全部完成，已合并到 `main`，标签 `m1`。
- 全部测试通过，共 45 个。
- M2 还没开始：`ledger/stats.py` 不存在，`ledger/cli.py` 里没有任何 stats 相关的代码。

## 2. 下一步（按顺序，写到能直接照做）

1. 新开分支：`git switch -c feat/stats`。
2. 做 `docs/plan.md` 的 2.1：新建 `ledger/stats.py`，实现 `in_month(records, month)` 和 `sum_by_month(records, month)`，纯函数，不碰数据库；在 `tests/test_stats.py` 里写测试，至少覆盖正常月份、跨年同月、空月份三种。
3. 做 2.2：在同一个文件里加 `sum_by_category(records, month)`，空月份返回 `{}`，排序规则见 `docs/spec.md` 第 4 节。
4. 做 2.3：在 `ledger/cli.py` 里加 `cmd_stats()` 和 `stats` 子命令，输出照 `docs/spec.md` 第 4 节，写法参照同文件里的 `cmd_list()`。
5. 每个小任务完成后把 `docs/plan.md` 对应的 `[ ]` 改成 `[x]`，再提交。

## 3. 怎么验证

- `./.venv/Scripts/python -m pytest -q`：现在 45 个通过。
- 手工跑：`./.venv/Scripts/python -m ledger stats -m 2026-12`，造数据用 `python -m ledger add 12.5 午饭 -c 餐饮 -d 2026-12-01`。

## 4. 已定的决定（不要推翻，有异议先问）

- 金额以"分"为单位存成整数（`ledger/money.py`），不用浮点数。
- 用户输入有误时一律抛 `LedgerError`，由 `cli.main()` 统一打印"错误：…"并返回退出码 2。不要在别处 `sys.exit()`。
- 数据库读写只在 `ledger/store.py`，`cli.py` 不写 SQL；统计计算只在 `ledger/stats.py`，不访问数据库，取数据用 `store.list_all()`。
- 表格里中文对不齐，是因为一个汉字在终端占两列，宽度要用 `_display_width()` 算，不要直接用 `len()`。

## 5. 试过但不行的路

- `cli._parse_limit()` 最初用 `str.isdigit()` 判断条数是不是正整数：`list -n ²` 时 `isdigit()` 返回真，随后 `int("²")` 抛 `ValueError`，程序直接崩。已改成先 `int()` 再捕获 `ValueError`。以后校验数字输入都用这个写法。

## 6. 已知问题

- `list` 没有分页，记录很多时只能靠 `-n` 控制条数。不在本期范围内。
- `list` 的分类列固定 8 列宽，超过 4 个汉字的分类名会顶乱后面的金额列。暂不处理。

## 7. 待确认的事

- 统计结果要不要显示各分类的占比？`docs/spec.md` 写的是本期不显示，想加需要先改需求。