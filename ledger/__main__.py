"""让 `python -m ledger` 可以运行。"""

import sys

from ledger.cli import main

sys.exit(main())