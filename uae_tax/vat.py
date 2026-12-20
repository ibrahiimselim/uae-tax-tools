"""uae-vat: small, dependency-free helpers for UAE VAT calculations.

Covers the 5% standard rate, zero-rated and exempt supplies, VAT-inclusive
and VAT-exclusive amounts, multi-line invoices, and a TRN format check.

This is a calculation helper, not tax advice. Always confirm the treatment
of a supply against current Federal Tax Authority (FTA) guidance.
"""

from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass, field
from typing import List, Union

__version__ = "0.1.0"
__all__ = [
    "STANDARD_RATE", "add_vat", "remove_vat", "vat_on",
    "InvoiceLine", "Invoice", "is_valid_trn_format",
]

STANDARD_RATE = Decimal("0.05")
FILS = Decimal("0.01")

# Supply categories and their VAT rates
RATES = {
    "standard": STANDARD_RATE,
    "zero": Decimal("0"),
    "exempt": Decimal("0"),
    "out_of_scope": Decimal("0"),
}

Number = Union[int, float, str, Decimal]


def _d(x: Number) -> Decimal:
    """Turn input into Decimal safely (floats go via str to avoid 0.1 errors)."""
    return x if isinstance(x, Decimal) else Decimal(str(x))


def _round(x: Decimal) -> Decimal:
    """Round to the nearest fils (2 decimals), halves rounded up."""
    return x.quantize(FILS, rounding=ROUND_HALF_UP)


def _rate(category: str) -> Decimal:
    try:
        return RATES[category]
    except KeyError:
        raise ValueError(
            f"Unknown category {category!r}; use one of {sorted(RATES)}"
        ) from None


def vat_on(net: Number, category: str = "standard") -> Decimal:
    """VAT due on a VAT-exclusive (net) amount."""
    return _round(_d(net) * _rate(category))


def add_vat(net: Number, category: str = "standard") -> dict:
    """From a net amount, return net, VAT and gross (total incl. VAT)."""
    net = _round(_d(net))
    vat = vat_on(net, category)
    return {"net": net, "vat": vat, "gross": net + vat}


def remove_vat(gross: Number, category: str = "standard") -> dict:
    """From a VAT-inclusive (gross) amount, split out net and VAT.

    For the standard rate the VAT element is gross x 5/105.
    """
    gross = _round(_d(gross))
    rate = _rate(category)
    vat = _round(gross * rate / (1 + rate))
    return {"net": gross - vat, "vat": vat, "gross": gross}


@dataclass
class InvoiceLine:
    description: str
    quantity: Number
    unit_price: Number          # excluding VAT
    category: str = "standard"
    discount: Number = 0        # amount off the line, excluding VAT

    @property
    def net(self) -> Decimal:
        return _round(_d(self.quantity) * _d(self.unit_price) - _d(self.discount))

    @property
    def vat(self) -> Decimal:
        return vat_on(self.net, self.category)

    @property
    def gross(self) -> Decimal:
        return self.net + self.vat


@dataclass
class Invoice:
    lines: List[InvoiceLine] = field(default_factory=list)

    def add(self, *args, **kwargs) -> "Invoice":
        self.lines.append(InvoiceLine(*args, **kwargs))
        return self

    def totals(self) -> dict:
        """Totals overall and per supply category (VAT is rounded per line)."""
        by_cat = {}
        for ln in self.lines:
            c = by_cat.setdefault(ln.category, {"net": Decimal("0.00"), "vat": Decimal("0.00")})
            c["net"] += ln.net
            c["vat"] += ln.vat
        net = sum((ln.net for ln in self.lines), Decimal("0.00"))
        vat = sum((ln.vat for ln in self.lines), Decimal("0.00"))
        return {"net": net, "vat": vat, "gross": net + vat, "by_category": by_cat}


def is_valid_trn_format(trn: str) -> bool:
    """Check that a Tax Registration Number LOOKS right: 15 digits.

    Spaces and dashes are ignored. This checks the format only; it does not
    confirm the TRN is registered. Use the FTA's TRN verification service for that.
    """
    digits = "".join(ch for ch in str(trn) if ch not in " -")
    return len(digits) == 15 and digits.isdigit()
