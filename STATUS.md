# STATUS: KDP Royalty Forecast CLI

## What was built

A local-first Python CLI that forecasts Amazon KDP royalty income from
ebook sales, Kindle Unlimited page reads, and print sales, then prints a
printable projection sheet.

Files:
- `kdp_royalty.py` — royalty math (`ebook_royalty_rate`, `ebook_royalty`,
  `ku_royalty`, `print_cost`, `print_royalty`, `forecast`) plus an
  argparse CLI and a `projection_sheet` renderer.
- `tests/test_kdp_royalty.py` — offline pytest suite for rate math and
  full forecasts (9 tests).
- `README.md` — usage with copy-paste commands, royalty math reference,
  testing instructions, Asdale Dynamics, LLC credit.
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC.
- `.gitignore` — excludes `__pycache__`, bytecode, egg-info.
- `idea.md` — product decision record (VERDICT: BUILD).
- `STATUS.md` — this file.

No API keys, no network, no secrets. No `.github/workflows`.

## How to run it

```bash
python3 kdp_royalty.py "The Massive AI Manual" \
  --price 9.99 \
  --ebook-units 100 \
  --pages-read 12000 \
  --page-count 250 \
  --print-copies 20
```

Requires Python 3.8+. No installation needed. Print or copy the output
sheet into a spreadsheet for planning.

## Verification results

- `python3 -m pytest -q`: **9 passed** (ebook tier boundaries at
  $2.98/$2.99/$9.99/$10.00, ebook royalty math, rate override, KU
  per-page math, print cost/royalty math, full forecast total of
  $826.98).
- `python3 kdp_royalty.py ...` runs end-to-end and prints a projection
  sheet (verified: total $826.98 for the example above).

## Known gaps

- KU per-page rate is an estimate ($0.0045 default); KDP's actual rate
  changes monthly — use `--ku-rate` to match your dashboard.
- Ebook delivery fees (70% tier) are not modeled.
- Print cost model is US black-and-white standard interior
  ($0.85 + $0.012/page); other trim/color/marketplace costs differ.
- Distributed as a single runnable file, not packaged for pip.
- Figures are estimates in USD; verify against your KDP dashboard before
  financial decisions.
