# KDP Royalty Forecast CLI

A local-first Python CLI that forecasts Amazon KDP royalty income from
ebook sales, Kindle Unlimited page reads, and print sales, then prints a
projection sheet you can copy into a spreadsheet or print for planning.

No API keys, no accounts, no network. Everything runs offline on your
machine. The math encodes KDP's published royalty rules: the 35% / 70%
ebook tiers, the per-page Kindle Unlimited rate, and the print royalty
(list price minus printing cost, times 60%).

Built by Dylan Asdale of **Asdale Dynamics, LLC** (Indiana, formed Oct
2026) for the author of *The Massive AI Manual* and other indie authors
who want to price their books with real numbers instead of guesswork.

## Usage

```bash
# Run the forecast directly (Python 3.8+ required, no install needed):
python3 kdp_royalty.py "The Massive AI Manual" \
  --price 9.99 \
  --ebook-units 100 \
  --pages-read 12000 \
  --page-count 250 \
  --print-copies 20
```

Output:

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
```

### Common flags

| Flag | Meaning | Default |
|------|---------|---------|
| `title` | Book title (positional, required) | — |
| `--price` | List price in USD, required | — |
| `--ebook-units` | Estimated ebook units sold | 0 |
| `--pages-read` | Estimated KENP pages read (Kindle Unlimited) | 0 |
| `--page-count` | Paperback page count (enables print forecast) | 0 |
| `--print-copies` | Estimated print copies sold | 0 |
| `--ebook-rate` | Override royalty rate: 0.35 or 0.70 | auto from price tier |
| `--ku-rate` | Override KU per-page rate in USD | 0.0045 |

Example: ebook-only forecast at the 35% tier with an overridden rate:

```bash
python3 kdp_royalty.py "The Massive AI Manual" --price 0.99 --ebook-units 200 --ebook-rate 0.35
```

## Royalty math

- **Ebook**: list price × units × rate. Rate is 70% for list prices
  from $2.99 to $9.99 inclusive, otherwise 35% (per KDP's published
  tiers). Delivery fees are not modeled.
- **Kindle Unlimited**: pages read × per-page rate (default $0.0045;
  KDP's actual per-page rate changes monthly).
- **Print**: 60% × (list price − printing cost) × copies. Printing cost
  is modeled as $0.85 fixed plus $0.012 per page (black-and-white
  standard interior, US marketplace).

All figures are estimates in USD. Verify against your KDP dashboard
before making financial decisions.

## Testing

Run the offline test suite (rate math and full forecast):

```bash
python3 -m pytest -q
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

Credits: built by Dylan Asdale, Asdale Dynamics, LLC — beginner-friendly
AI education, books, and practical author tools.
