"""Exact financial ratio maths. The agent calls these instead of doing arithmetic itself."""


def parse_amount(text: str) -> float:
    """Turn a figure as printed in a report into a number.

    '1,48,903' -> 148903.0   (Indian lakh-style commas)
    '(1,272)'  -> -1272.0    (brackets mean negative)
    '₹26,750'  -> 26750.0
    """
    cleaned = text.strip().replace("₹", "").replace(",", "").replace(" ", "")
    negative = cleaned.startswith("(") and cleaned.endswith(")")
    cleaned = cleaned.strip("()")
    if not cleaned:
        raise ValueError(f"No number in {text!r}")
    value = float(cleaned)
    return -value if negative else value


def _divide(numerator: float, denominator: float, name: str) -> float:
    if denominator == 0:
        raise ValueError(f"Cannot calculate {name}: the denominator is zero")
    return numerator / denominator

def difference(current: float, previous: float) -> float:
    """Absolute change from previous to current. 8,359 -> 8,227 is -132."""
    return round(current - previous, 2)

def growth_pct(current: float, previous: float) -> float:
    """Percentage change from previous to current. 26,248 -> 26,750 is 1.91%."""
    return round(_divide(current - previous, abs(previous), "growth") * 100, 2)


def net_margin_pct(profit: float, revenue: float) -> float:
    """How much of each rupee of revenue is kept as profit, in %."""
    return round(_divide(profit, revenue, "net margin") * 100, 2)


def debt_to_equity(total_debt: float, equity: float) -> float:
    """How much the company borrows for each rupee of shareholders' money."""
    return round(_divide(total_debt, equity, "debt-to-equity"), 2)


def return_on_equity_pct(profit: float, equity: float) -> float:
    """How well the company turns shareholders' money into profit, in %."""
    return round(_divide(profit, equity, "return on equity") * 100, 2)