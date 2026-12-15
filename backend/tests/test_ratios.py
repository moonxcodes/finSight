"""Unit tests for app/ratios.py, using real figures from Infosys's FY25 annual report."""
import pytest

from app.ratios import (debt_to_equity, difference, growth_pct, net_margin_pct, parse_amount,
                        return_on_equity_pct)


# --- parse_amount: report formats -> numbers ---

def test_parse_lakh_commas():
    assert parse_amount("1,48,903") == 148903          # total assets, page 274


def test_parse_brackets_mean_negative():
    assert parse_amount("(1,272)") == -1272            # deferred tax credit, page 276


def test_parse_rupee_symbol_and_spaces():
    assert parse_amount(" ₹26,750 ") == 26750


def test_parse_decimal():
    assert parse_amount("64.50") == 64.5               # basic EPS, page 277


def test_parse_empty_raises():
    with pytest.raises(ValueError):
        parse_amount("  ")


# --- ratios: checked against the answers in eval/questions.json ---

def test_profit_growth_fy24_to_fy25():
    assert growth_pct(26750, 26248) == 1.91             # eval Q13


def test_revenue_growth_fy24_to_fy25():
    assert growth_pct(162990, 153670) == 6.06           # eval Q16


def test_net_margin_fy25():
    assert net_margin_pct(26750, 162990) == 16.41       # eval Q15


def test_lease_liabilities_difference():
    assert difference(8227, 8359) == -132                # eval Q14, consolidated


def test_growth_from_a_loss():
    assert growth_pct(50, -100) == 150.0                # a turnaround from loss to profit


def test_debt_to_equity():
    assert debt_to_equity(50, 200) == 0.25


def test_return_on_equity():
    assert return_on_equity_pct(26750, 96203) == 27.81


def test_zero_denominator_raises_clear_error():
    with pytest.raises(ValueError, match="denominator is zero"):
        net_margin_pct(100, 0)