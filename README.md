# campus-ledger（校园记账本）

一个命令行记账工具：记一笔开销、看最近的记录、按月按分类统计、导出 CSV。
只用 Python 标准库和 SQLite，没有第三方运行时依赖。

## 安装

需要 Python 3.10 或更高版本。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

macOS / Linux 把第二行换成 `source .venv/bin/activate`。

`requirements-dev.txt` 里只有 pytest，是跑测试用的。只想使用程序的话，装 Python 就够了。

## 使用

```powershell
python -m ledger add 12.5 午饭 -c 餐饮 -d 2026-12-01
python -m ledger add 45 教材 -c 学习
python -m ledger list
python -m ledger stats -m 2026-12
python -m ledger export 十二月.csv -m 2026-12
```

| 命令 | 作用 | 参数 |
| --- | --- | --- |
| `add <金额> <说明>` | 记一笔 | `-c 分类`（默认"其他"），`-d 日期`（`YYYY-MM-DD`，默认今天） |
| `list` | 看最近的记录，新的在前 | `-n 条数`（默认 10） |
| `stats` | 某个月的总额和各分类金额 | `-m 月份`（`YYYY-MM`，默认本月） |
| `export <文件路径>` | 导出 CSV | `-m 月份`（不填则导出全部） |

实际运行效果：

```text
PS> python -m ledger add 12.5 午饭 -c 餐饮 -d 2026-12-01
已记录 #1：2026-12-01 餐饮 12.50 元 午饭

PS> python -m ledger list
   #  日期        分类      金额(元)  说明
   4  2026-12-03  日常用品      6.00  洗衣液
   3  2026-12-03  学习         45.00  教材
   2  2026-12-02  餐饮         12.00  晚饭
   1  2026-12-01  餐饮         12.50  午饭
   5  2026-11-30  餐饮          8.00  奶茶

PS> python -m ledger stats -m 2026-12
2026-12 共 4 笔，合计 75.50 元
  学习         45.00 元
  餐饮         24.50 元
  日常用品      6.00 元

PS> python -m ledger export 十二月.csv -m 2026-12
已导出 4 条记录到 十二月.csv
```

说明：

- 金额必须大于 0，最多两位小数。
- 数据存在当前目录下的 `ledger.db` 里。想换位置，用 `python -m ledger --db 路径 <命令>`，或者设置环境变量 `LEDGER_DB`。
- 导出的 CSV 是带 BOM 的 UTF-8 编码，用 Excel 直接打开中文不会乱码。
- 输入有误时，程序输出一行以"错误："开头的说明，退出码为 2。

## 运行测试

```powershell
python -m pytest -q
```

## 目录

```text
ledger/
  cli.py        命令行参数解析、输入校验、打印
  store.py      数据库读写
  money.py      金额在"元"和"分"之间转换
  stats.py      统计计算（纯函数）
  exporter.py   导出 CSV
  errors.py     LedgerError
tests/          与模块同名的测试
docs/
  spec.md       需求规格
  plan.md       开发计划
  HANDOFF.md    交接记录
AGENTS.md       给 coding agent 看的项目规矩
CLAUDE.md       只有一行，把 Claude Code 指向 AGENTS.md
```