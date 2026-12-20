"""UAE Corporate Tax estimate for a resident business.

Rules covered:
- 0% on taxable income up to AED 375,000 and 9% on the part above it.
- Small Business Relief (SBR): a resident person with revenue of AED 3,000,000
  or less can elect to be treated as having no taxable income, for tax periods
  ending on or before 31 December 2029 (extended from 2026 by Ministerial
  Decision No. 131 of 2026). Once revenue has exceeded AED 3m in an earlier
  period, SBR is no longer available.

Not covered: Qualifying Free Zone Persons, members of large multinational groups
(who cannot use SBR), Domestic Minimum Top-up Tax, tax losses, reliefs and
adjustments from accounting profit to taxable income. This is an estimate, not
tax advice.
"""

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

__all__ = ["THRESHOLD", "RATE", "SBR_REVENUE_LIMIT", "SBR_LAST_PERIOD_END",
           "corporate_tax", "sbr_eligible"]

THRESHOLD = Decimal("375000")
RATE = Decimal("0.09")
SBR_REVENUE_LIMIT = Decimal("3000000")
SBR_LAST_PERIOD_END = date(2029, 12, 31)


def _d(x):
    return x if isinstance(x, Decimal) else Decimal(str(x))


def _r(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def sbr_eligible(revenue, period_end: date, *, resident=True,
                 exceeded_before=False, qualifying_free_zone=False,
                 mne_group=False) -> tuple:
    """Return (eligible, reasons) for Small Business Relief."""
    reasons = []
    if not resident:
        reasons.append("SBR is for resident persons only.")
    if _d(revenue) > SBR_REVENUE_LIMIT:
        reasons.append("Revenue is above AED 3,000,000.")
    if exceeded_before:
        reasons.append("Revenue exceeded AED 3,000,000 in an earlier tax period.")
    if period_end > SBR_LAST_PERIOD_END:
        reasons.append("SBR applies only to tax periods ending on or before 31 December 2029.")
    if qualifying_free_zone:
        reasons.append("Qualifying Free Zone Persons cannot elect SBR.")
    if mne_group:
        reasons.append("Members of multinational enterprise groups (consolidated revenue over AED 3.15bn) cannot elect SBR.")
    return (not reasons, reasons)


def corporate_tax(taxable_income, *, revenue=None, period_end: date = None,
                  elect_sbr=None, **sbr_conditions) -> dict:
    """Estimate Corporate Tax.

    taxable_income: profit after Corporate Tax adjustments (AED).
    revenue, period_end: if both are given, Small Business Relief is tested
    automatically (elect_sbr=None). Pass elect_sbr=False to ignore it, or True
    to require the test.
    """
    if elect_sbr is None:
        elect_sbr = revenue is not None and period_end is not None
    ti = _d(taxable_income)
    out = {"taxable_income": _r(ti), "sbr_applied": False, "notes": []}
    if elect_sbr:
        if revenue is None or period_end is None:
            raise ValueError("revenue and period_end are needed to test Small Business Relief")
        ok, reasons = sbr_eligible(revenue, period_end, **sbr_conditions)
        if ok:
            out.update(sbr_applied=True, taxable_at_9=Decimal("0.00"), tax=Decimal("0.00"))
            out["notes"].append("Small Business Relief elected: treated as having no taxable income. "
                                "Registration and filing are still required.")
            return out
        out["notes"] += ["SBR not available: " + r for r in reasons]
    above = max(Decimal("0"), ti - THRESHOLD)
    out["taxable_at_9"] = _r(above)
    out["tax"] = _r(above * RATE)
    return out
