"""Offline check for ETF distributions the record should hold by now but does not.

The command line of `grimstrade.divcheck` (the logic moved there so the daily runner can import
it, eng-divwire-1); see that module's docstring and `--help` for what it checks and the exit
codes (0 ok, 1 missing, 2 read error, 3 needs a look).

  git fetch origin paper-trail
  uv run python -I scripts/check-distributions.py [--ref REF | --root DIR] [--grace N]
"""

import sys

from grimstrade.divcheck import main

if __name__ == "__main__":
    sys.exit(main())
