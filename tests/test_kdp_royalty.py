"""Tests for kdp_royalty royalty math (offline, no API keys)."""

from kdp_royalty import (
    DEFAULT_KU_RATE_PER_PAGE,
    ebook_royalty,
    ebook_royalty_rate,
    forecast,
    ku_royalty,
    print_cost,
    print_royalty,
)


def test_ebook_rate_below_tier_is_35_percent():
    assert ebook_royalty_rate(2.98) == 0.35
    assert ebook_royalty_rate(0.99) == 0.35


def test_ebook_rate_at_tier_boundaries_is_70_percent():
    assert ebook_royalty_rate(2.99) == 0.70
    assert ebook_royalty_rate(9.99) == 0.70
    assert ebook_royalty_rate(4.99) == 0.70


def test_ebook_rate_above_tier_is_35_percent():
    assert ebook_royalty_rate(10.00) == 0.35
    assert ebook_royalty_rate(14.99) == 0.35


def test_ebook_royalty_math():
    # $9.99 ebook at 70%, 100 units -> $699.30
    assert ebook_royalty(9.99, 100) == 699.30
    # $4.99 ebook at 70%, 50 units -> $174.65
    assert abs(ebook_royalty(4.99, 50) - 174.65) < 1e-9
    # $0.99 ebook at 35%, 200 units -> $69.30
    assert abs(ebook_royalty(0.99, 200) - 69.30) < 1e-9


def test_ebook_royalty_rate_override():
    assert ebook_royalty(9.99, 100, rate=0.35) == 349.65


def test_ku_royalty_math():
    # 12000 pages at $0.0045/page -> $54.00
    assert abs(ku_royalty(12000) - 54.00) < 1e-9
    # 5000 pages at $0.005/page -> $25.00
    assert abs(ku_royalty(5000, rate_per_page=0.005) - 25.00) < 1e-9


def test_print_cost_math():
    # 250 pages: 0.85 + 0.012 * 250 = 3.85
    assert print_cost(250) == 3.85
    # 300 pages: 0.85 + 0.012 * 300 = 4.45
    assert print_cost(300) == 4.45


def test_print_royalty_math():
    # $9.99 list, 250 pages -> cost 3.85; per copy: (9.99 - 3.85) * 0.60 = 3.684
    # 20 copies -> 73.68
    assert abs(print_royalty(9.99, 250, 20) - 73.68) < 1e-9


def test_forecast_total_adds_up():
    proj = forecast(
        list_price=9.99,
        ebook_units=100,
        pages_read=12000,
        page_count=250,
        print_copies=20,
    )
    assert proj.ebook_rate == 0.70
    assert abs(proj.ebook_royalty - 699.30) < 1e-9
    assert abs(proj.ku_royalty - 54.00) < 1e-9
    assert abs(proj.print_cost - 3.85) < 1e-9
    assert abs(proj.print_royalty - 73.68) < 1e-9
    assert abs(proj.total - 826.98) < 1e-9
