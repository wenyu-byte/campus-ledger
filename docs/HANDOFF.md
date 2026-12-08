# 交接记录

- 更新时间：2026-12-08 23:26
- 更新者（工具 + 模型）：Claude Code + 主模型 A
- 分支和所基于的提交：`feat/stats`，基于 `d9d3c38`

## 1. 现在做到哪

- M1（add、list）已完成，合并到 `main`，标签 `m1`。
- M2 的 2.1 `sum_by_month()` 已完成并提交（`d9d3c38`），全部测试 50 个通过。
- M2 的 2.2 只做了一半：`tests/test_stats.py` 里已经补上 `sum_by_category()` 的 4 个测试，但 `ledger/stats.py` 里这个函数**还没写**。
- 因为 `tests/test_stats.py` 第 1 行就 `from ledger.stats import sum_by_category`，导入失败，pytest 在收集阶段就中断：`1 error in 0.80s`，一条测试也没跑成。
- 2.3 `stats` 命令还没开始，`ledger/cli.py` 里没有任何 stats 相关的代码。

## 2. 下一步（按顺序，写到能直接照做）

1. 在 `ledger/stats.py` 里实现 `sum_by_category(records, month)`：
   - 用 `in_month(records, month)` 筛出当月的记录，累加每个分类的 `amount_cents`；
   - 返回**字典**，按金额从大到小排序，金额相同按分类名排序（`docs/spec.md` 第 4 节）；
   - 当月没有记录时返回空字典 `{}`，不要返回 `None`。
   - 不要改 `tests/test_stats.py` 里的测试。
2. 跑 `./.venv/Scripts/python -m pytest -q`，54 个全部通过后，把 `docs/plan.md` 的 2.2 勾掉，提交。
3. 做 2.3：在 `ledger/cli.py` 里加 `cmd_stats()` 和 `stats` 子命令，输出格式照 `docs/spec.md` 第 4 节。写法参照同文件里的 `cmd_list()`；取数据用 `store.list_all(conn)` 再交给 `stats.in_month()`，不要在 `cli.py` 里写 SQL。先在 `tests/test_cli.py` 里写测试。
4. `docs/plan.md` 的 2.3 勾掉，提交。

## 3. 怎么验证

- `./.venv/Scripts/python -m pytest -q`：现在是 `Interrupted: 1 error during collection`（`ImportError: cannot import name 'sum_by_category'`）。
- 2.3 做完后手工跑：`./.venv/Scripts/python -m ledger stats -m 2026-12`。造数据：`python -m ledger add 12.5 午饭 -c 餐饮 -d 2026-12-01`。
- 空月份要试一次：`python -m ledger stats -m 2020-01` 应输出 `2020-01 没有记录。`，退出码 0。

## 4. 已定的决定（不要推翻，有异议先问）

- 金额以"分"为单位存成整数（`ledger/money.py`），不用浮点数。
- 用户输入有误时一律抛 `LedgerError`，由 `cli.main()` 统一打印"错误：…"并返回退出码 2。不要在别处 `sys.exit()`。
- 数据库读写只在 `ledger/store.py`；`ledger/stats.py` 里只放纯函数，不访问数据库。
- 分类统计的排序规则：金额从大到小，金额相同按分类名。
- 表格列宽用 `_display_width()` 算（汉字占两列），不要用 `len()`。

## 5. 试过但不行的路

- `cli._parse_limit()` 最初用 `str.isdigit()` 判断条数是不是正整数：`list -n ²` 时 `isdigit()` 返回真，随后 `int("²")` 抛 `ValueError`，程序直接崩溃（退出码 1）。已改成先 `int()` 再捕获 `ValueError`，现在报"错误：条数必须是正整数：²"，退出码 2。以后校验数字输入都用这个写法。

## 6. 已知问题

- `list` 没有分页，记录很多时只能靠 `-n` 控制条数。不在本期范围内。
- `list` 的分类列固定 8 列宽，超过 4 个汉字的分类名会顶乱后面的金额列。暂不处理。
- 2.2 的 4 个测试目前一条都没跑过（收集阶段就中断了），它们写得对不对**未验证**。

## 7. 待确认的事

- 统计结果要不要显示各分类的占比？`docs/spec.md` 写的是本期不显示，想加需要先改需求。
- `stats` 的月份参数要不要像日期那样严格校验"真实存在的月份"（拒绝 `2026-13`）？`docs/spec.md` 第 4 节要求报错，实现时请注意。