# 交接记录

- 更新时间：2026-12-08 23:20
- 更新者（工具 + 模型）：Claude Code + 主模型 A
- 分支和所基于的提交：`main`，`c280cb7`（`m2` 合并提交）

## 1. 现在做到哪

- M1（add、list）完成，标签 `m1`。
- M2（stats）完成并合并，标签 `m2`。合并前进过一轮复查，查出 `stats -m 2026-13` 不报错的问题，已在 `59c2da3` 修掉。
- 全部测试通过，共 63 个。
- 四个用户能看到的命令里，`add`、`list`、`stats` 可用，`export` 还没做。

## 2. 下一步（按顺序，写到能直接照做）

下一个里程碑要换工具（Claude Code → 华为云码道 CLI），先把工具自己的配置搬过去：

1. `git switch -c feat/export`。
2. 建 `.codeartsdoer/skills` 目录，把 `.claude/skills/handoff` 整个复制进去（两家的 `SKILL.md` 格式相同）。
3. 提交：`git add .codeartsdoer`，提交信息 `chore: 添加码道 CLI 的技能配置`。提交前确认配置里没有密钥。
4. 做 3.1：新建 `ledger/exporter.py`，实现 `write_csv(records, path)`，用 `utf-8-sig` 编码（Excel 靠 BOM 认中文）；在 `ledger/cli.py` 里加 `cmd_export()` 和 `export` 子命令，月份校验复用 `_parse_month()`，不要另写一份。测试放 `tests/test_exporter.py` 和 `tests/test_cli.py`。
5. 做 3.2：写 `README.md`，含安装、四个命令的用法和示例、怎么跑测试。示例输出要从真实运行里复制。

## 3. 怎么验证

- `./.venv/Scripts/python -m pytest -q`：现在 63 个通过。
- 3.1 做完后：`./.venv/Scripts/python -m ledger export out.csv -m 2026-12`，用 Excel 打开 `out.csv` 看中文是否乱码。
- 3.2 做完后：换一个空目录 `git clone` 一份，只照 `README.md` 走一遍。

## 4. 已定的决定（不要推翻，有异议先问）

- 金额以"分"为单位存成整数（`ledger/money.py`），不用浮点数。
- 用户输入有误时一律抛 `LedgerError`，由 `cli.main()` 统一打印"错误：…"并返回退出码 2。不要在别处 `sys.exit()`。
- 数据库读写只在 `ledger/store.py`；`ledger/stats.py` 只放纯函数，不访问数据库。
- 月份、日期的校验都走"解析后回写比对"：正则只查格式，查不出 `2026-13`、`2026-02-30` 这类不存在的日期。
- 表格列宽用 `_display_width()` 算（汉字占两列），不要用 `len()`。

## 5. 试过但不行的路

- `cli._parse_limit()` 最初用 `str.isdigit()`：`list -n ²` 会通过校验，随后 `int()` 崩溃，已改成先 `int()` 再捕获 `ValueError`。
- `_parse_month()` 第一版只用正则 `\d{4}-\d{2}` 校验格式，放过了 `2026-13`，复查时按 `docs/spec.md` 第 4 节判定为缺陷，已改成 `strptime` + 回写比对。

## 6. 已知问题

- `list` 没有分页；分类列固定 8 列宽，超过 4 个汉字的分类名会顶乱金额列。都超出本期范围。
- `stats` 和 `list` 的表格在非等宽字体终端（比如某些 IDE 的输出面板）里仍会错位，`_display_width()` 只按"汉字两列"估算，未验证。

## 7. 待确认的事

- 统计结果要不要显示占比？`docs/spec.md` 写的是本期不显示。
- `export` 不填月份时导出全部记录，字段顺序是"日期、分类、金额、说明"，和 `list` 的列顺序不同，这是 `docs/spec.md` 第 5 节定的，做的时候不要"顺手统一"。