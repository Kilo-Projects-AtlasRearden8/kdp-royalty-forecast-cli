# KDP Royalty Forecast CLI

A friendly, local-first Python CLI that helps indie authors forecast their
Amazon KDP royalty income — ebook sales, Kindle Unlimited page reads, and
paperback sales — and print out a simple projection sheet.

No API keys, no accounts, no network. Everything runs offline on your
computer. The math follows KDP's published royalty rules: the 35% / 70%
ebook tiers, the per-page Kindle Unlimited rate, and the print royalty
(list price minus printing cost, times 60%).

Built by Dylan Asdale of **Asdale Dynamics, LLC** (Indiana, formed Oct
2026) — a registered nurse turned AI author — for the author of
*The Massive AI Manual* and other indie authors who want to price their
books with real numbers instead of guesswork. Plain English, step by
step, no jargon.

## What it does

You tell the CLI your book's list price and your best guess at sales
(e.g. 100 ebook units, 12,000 Kindle Unlimited pages read, 20 paperback
copies), and it prints a projection sheet showing:

- Your ebook royalty rate (35% or 70%, based on your price)
- Your ebook royalty
- Your Kindle Unlimited royalty
- Your print cost per copy and print royalty
- Your total projected royalty

You can copy the sheet into a spreadsheet or print it for planning.

## Usage

Run it directly with Python 3.8+. Nothing to install.

```bash
python3 kdp_royalty.py "The Massive AI Manual" \
  --price 9.99 \
  --ebook-units 100 \
  --pages-read 12000 \
  --page-count 250 \
  --print-copies 20
```

Example output:

```
KDP Royalty Projection Sheet
============================
Book: The Massive AI Manual
List price: $9.99

Ebook (Kindle direct sales)
---------------------------
  Royalty rate: 70%
  Units sold: 100
  Royalty: $699.30

Kindle Unlimited (pages read)
-----------------------------
  Pages read: 12,000
  Rate per page: $0.0045
  Royalty: $54.00

Print (paperback)
-----------------
  Page count: 250
  Printing cost per copy: $3.85
  Copies sold: 20
  Royalty: $73.68

Total projected royalty
-----------------------
  $826.98

Estimates in USD. KDP terms and KENP per-page rates change over time;
verify against your KDP dashboard before making financial decisions.
```

### Command reference

| Flag | What it means | Default |
|------|---------------|---------|
| `"The Massive AI Manual"` | Your book's title (goes on the sheet) | required |
| `--price 9.99` | List price in USD | required |
| `--ebook-units 100` | Estimated ebook units sold | 0 |
| `--pages-read 12000` | Estimated Kindle Unlimited pages read | 0 |
| `--page-count 250` | Paperback page count (turns on print forecast) | 0 |
| `--print-copies 20` | Estimated paperback copies sold | 0 |
| `--ebook-rate 0.70` | Override ebook royalty rate: 0.35 or 0.70 | auto from price |
| `--ku-rate 0.0045` | Override Kindle Unlimited per-page rate in USD | 0.0045 |

Quick example: ebook-only forecast at the lower 35% royalty tier:

```bash
python3 kdp_royalty.py "The Massive AI Manual" --price 0.99 --ebook-units 200 --ebook-rate 0.35
```

## How the math works

- **Ebook**: list price × units sold × royalty rate. KDP pays 70% for list
  prices from $2.99 to $9.99 (inclusive), and 35% otherwise. Delivery fees
  are not modeled.
- **Kindle Unlimited**: pages read × per-page rate. The default rate is
  $0.0045 per page; KDP's actual per-page rate changes each month, so use
  `--ku-rate` to match your dashboard.
- **Print**: 60% × (list price − printing cost) × copies sold. Printing
  cost is modeled as $0.85 fixed plus $0.012 per page (black-and-white
  standard interior, US marketplace).

All figures are estimates in USD. Verify against your KDP dashboard
before making financial decisions.

## Testing

Run the offline test suite, which checks the royalty-rate math and the
full forecast:

```bash
python3 -m pytest -q
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

Credits: built by Dylan Asdale, Asdale Dynamics, LLC — beginner-friendly
AI education, books, guides, and practical author tools.
