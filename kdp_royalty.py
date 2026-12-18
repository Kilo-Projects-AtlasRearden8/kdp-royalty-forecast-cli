"""KDP royalty forecast CLI.

Local-first, no API keys. Encodes Amazon KDP royalty math for ebooks
(35% / 70% tiers), Kindle Unlimited per-page reads, and print books
(60% of list price minus printing cost), then prints a projection sheet.

Assumptions are documented constants and can be overridden with flags.
All figures are estimates in USD; KDP's actual terms and per-page KU
rate change over time.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

# KDP ebook royalty tiers (USD list price).
EBOOK_LOW_TIER_PRICE = 2.99
EBOOK_HIGH_TIER_PRICE = 9.99
EBOOK_LOW_ROYALTY_RATE = 0.35
EBOOK_HIGH_ROYALTY_RATE = 0.70

# Kindle Unlimited: estimated USD paid per KENP page read.
DEFAULT_KU_RATE_PER_PAGE = 0.0045

# KDP print: author earns 60% of (list price - printing cost).
# Printing cost model: black-and-white interior, standard trim, US marketplace.
KDP_PRINT_SHARE = 0.60
PRINT_FIXED_COST = 0.85
PRINT_PER_PAGE_COST = 0.012


@dataclass(frozen=True)
class Projection:
    """Result of a royalty forecast."""

    ebook_rate: float
    ebook_royalty: float
    ku_royalty: float
    print_cost: float
    print_royalty: float
    total: float


def ebook_royalty_rate(list_price: float, *, force_rate: float | None = None) -> float:
    """Return the KDP ebook royalty rate for a list price.

    Prices between $2.99 and $9.99 (inclusive) qualify for the 70% tier;
    everything else falls to the 35% tier.
    """
    if force_rate is not None:
        return force_rate
    if EBOOK_LOW_TIER_PRICE <= list_price <= EBOOK_HIGH_TIER_PRICE:
        return EBOOK_HIGH_ROYALTY_RATE
    return EBOOK_LOW_ROYALTY_RATE


def ebook_royalty(
    list_price: float,
    units: int,
    *,
    rate: float | None = None,
) -> float:
    """Gross ebook royalty for units sold at list price."""
    rate = ebook_royalty_rate(list_price, force_rate=rate)
    return list_price * units * rate


def ku_royalty(pages_read: int, *, rate_per_page: float = DEFAULT_KU_RATE_PER_PAGE) -> float:
    """Kindle Unlimited payout for pages read at a per-page rate."""
    return pages_read * rate_per_page


def print_cost(page_count: int, *, fixed: float = PRINT_FIXED_COST, per_page: float = PRINT_PER_PAGE_COST) -> float:
    """Estimated KDP printing cost for a paperback of page_count pages."""
    return fixed + per_page * page_count


def print_royalty(
    list_price: float,
    page_count: int,
    copies: int,
    *,
    fixed: float = PRINT_FIXED_COST,
    per_page: float = PRINT_PER_PAGE_COST,
) -> float:
    """Gross print royalty: 60% of (list price - printing cost) per copy."""
    cost = print_cost(page_count, fixed=fixed, per_page=per_page)
    per_copy = max(list_price - cost, 0.0) * KDP_PRINT_SHARE
    return per_copy * copies


def forecast(
    list_price: float,
    ebook_units: int = 0,
    pages_read: int = 0,
    page_count: int = 0,
    print_copies: int = 0,
    *,
    ebook_rate: float | None = None,
    ku_rate_per_page: float = DEFAULT_KU_RATE_PER_PAGE,
) -> Projection:
    """Run a full KDP royalty forecast."""
    rate = ebook_royalty_rate(list_price, force_rate=ebook_rate)
    ebook_roy = ebook_royalty(list_price, ebook_units, rate=rate)
    ku_roy = ku_royalty(pages_read, rate_per_page=ku_rate_per_page)
    cost = print_cost(page_count)
    print_roy = print_royalty(list_price, page_count, print_copies)
    return Projection(
        ebook_rate=rate,
        ebook_royalty=ebook_roy,
        ku_royalty=ku_roy,
        print_cost=cost,
        print_royalty=print_roy,
        total=ebook_roy + ku_roy + print_roy,
    )


def format_money(value: float) -> str:
    return f"${value:,.2f}"


def projection_sheet(
    title: str,
    list_price: float,
    ebook_units: int,
    pages_read: int,
    page_count: int,
    print_copies: int,
    proj: Projection,
    ku_rate_per_page: float = DEFAULT_KU_RATE_PER_PAGE,
) -> str:
    """Render a printable text projection sheet."""
    lines: list[str] = []
    lines.append("KDP Royalty Projection Sheet")
    lines.append("============================")
    lines.append(f"Book: {title}")
    lines.append(f"List price: {format_money(list_price)}")
    lines.append("")
    lines.append("Ebook (Kindle direct sales)")
    lines.append("---------------------------")
    lines.append(f"  Royalty rate: {proj.ebook_rate * 100:.0f}%")
    lines.append(f"  Units sold: {ebook_units:,}")
    lines.append(f"  Royalty: {format_money(proj.ebook_royalty)}")
    lines.append("")
    lines.append("Kindle Unlimited (pages read)")
    lines.append("-----------------------------")
    lines.append(f"  Pages read: {pages_read:,}")
    lines.append(f"  Rate per page: ${ku_rate_per_page:.4f}")
    lines.append(f"  Royalty: {format_money(proj.ku_royalty)}")
    lines.append("")
    lines.append("Print (paperback)")
    lines.append("-----------------")
    lines.append(f"  Page count: {page_count:,}")
    lines.append(f"  Printing cost per copy: {format_money(proj.print_cost)}")
    lines.append(f"  Copies sold: {print_copies:,}")
    lines.append(f"  Royalty: {format_money(proj.print_royalty)}")
    lines.append("")
    lines.append("Total projected royalty")
    lines.append("-----------------------")
    lines.append(f"  {format_money(proj.total)}")
    lines.append("")
    lines.append("Estimates in USD. KDP terms and KENP per-page rates change over time;")
    lines.append("verify against your KDP dashboard before making financial decisions.")
    lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kdp-royalty",
        description="Forecast Amazon KDP royalties locally (no API keys).",
    )
    parser.add_argument("title", help="Book title (for the projection sheet header)")
    parser.add_argument("--price", type=float, required=True, help="List price in USD")
    parser.add_argument(
        "--ebook-units",
        type=int,
        default=0,
        help="Estimated ebook units sold (default 0)",
    )
    parser.add_argument(
        "--pages-read",
        type=int,
        default=0,
        help="Estimated Kindle Unlimited KENP pages read (default 0)",
    )
    parser.add_argument(
        "--page-count",
        type=int,
        default=0,
        help="Print page count (default 0, skips print forecast)",
    )
    parser.add_argument(
        "--print-copies",
        type=int,
        default=0,
        help="Estimated print copies sold (default 0)",
    )
    parser.add_argument(
        "--ebook-rate",
        type=float,
        choices=[0.35, 0.70],
        default=None,
        help="Override ebook royalty rate (default: auto from KDP tiers)",
    )
    parser.add_argument(
        "--ku-rate",
        type=float,
        default=DEFAULT_KU_RATE_PER_PAGE,
        help=f"Override KU per-page rate (default {DEFAULT_KU_RATE_PER_PAGE})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.price <= 0:
        parser.error("--price must be greater than 0")

    proj = forecast(
        list_price=args.price,
        ebook_units=args.ebook_units,
        pages_read=args.pages_read,
        page_count=args.page_count,
        print_copies=args.print_copies,
        ebook_rate=args.ebook_rate,
        ku_rate_per_page=args.ku_rate,
    )

    print(
        projection_sheet(
            title=args.title,
            list_price=args.price,
            ebook_units=args.ebook_units,
            pages_read=args.pages_read,
            page_count=args.page_count,
            print_copies=args.print_copies,
            proj=proj,
            ku_rate_per_page=args.ku_rate,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
