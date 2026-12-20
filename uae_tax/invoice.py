"""Tax invoice checks and e-invoicing deadlines for the UAE.

check_tax_invoice() tests an invoice (a dict) against the contents of a full
tax invoice under the UAE VAT Executive Regulation (Article 59). It is a
content check only. Under the e-invoicing system, invoices also need the
FTA's 51 mandatory e-invoice fields in PINT AE format, exchanged through an
Accredited Service Provider (ASP); this module does not validate that XML.

einvoicing_phase() returns the deadlines under Ministerial Decision No. 244
of 2025 as amended: businesses with annual revenue of AED 50m or more appoint an
ASP by 30 October 2026 (extended from 31 July 2026) and go live on 1 January 2027; other businesses appoint an ASP by 31 March 2027 and go live
on 1 July 2027; government entities go live on 1 October 2027. Check the
Ministry of Finance and FTA for the latest dates. B2C transactions are currently
out of scope.
"""

from datetime import date
from decimal import Decimal

__all__ = ["TAX_INVOICE_FIELDS", "check_tax_invoice", "einvoicing_phase"]

# key: (label, required_when)
#   required_when: "always", "registered_buyer", "different_supply_date",
#   "discount", "foreign_currency", "reverse_charge"
TAX_INVOICE_FIELDS = {
    "title_tax_invoice": ("The words 'Tax Invoice' clearly shown", "always"),
    "supplier_name": ("Supplier name", "always"),
    "supplier_address": ("Supplier address", "always"),
    "supplier_trn": ("Supplier TRN", "always"),
    "buyer_name": ("Recipient name", "registered_buyer"),
    "buyer_address": ("Recipient address", "registered_buyer"),
    "buyer_trn": ("Recipient TRN", "registered_buyer"),
    "invoice_number": ("Sequential invoice number", "always"),
    "issue_date": ("Date of issue", "always"),
    "supply_date": ("Date of supply", "different_supply_date"),
    "description": ("Description of goods or services", "always"),
    "line_unit_price": ("Unit price for each line", "always"),
    "line_quantity": ("Quantity for each line", "always"),
    "line_vat_rate": ("VAT rate for each line", "always"),
    "line_amount_aed": ("Amount payable for each line in AED", "always"),
    "discount": ("Amount of any discount", "discount"),
    "gross_total_aed": ("Gross amount payable in AED", "always"),
    "vat_total_aed": ("VAT amount payable in AED", "always"),
    "exchange_rate": ("Exchange rate used", "foreign_currency"),
    "reverse_charge_statement": ("Statement that the recipient must account for VAT (reverse charge)", "reverse_charge"),
}


def check_tax_invoice(invoice: dict, *, buyer_registered=True,
                      different_supply_date=False, has_discount=False,
                      foreign_currency=False, reverse_charge=False) -> dict:
    """Return {'ok', 'missing': [labels], 'present': [labels]}.

    A field counts as present when its key exists with a non-empty value.
    """
    active = {"always": True, "registered_buyer": buyer_registered,
              "different_supply_date": different_supply_date,
              "discount": has_discount, "foreign_currency": foreign_currency,
              "reverse_charge": reverse_charge}
    missing, present = [], []
    for key, (label, when) in TAX_INVOICE_FIELDS.items():
        if not active[when]:
            continue
        v = invoice.get(key)
        (present if v not in (None, "", [], False) else missing).append(label)
    return {"ok": not missing, "missing": missing, "present": present}


def einvoicing_phase(annual_revenue, government=False) -> dict:
    """Which mandatory e-invoicing phase applies, by annual revenue (AED)."""
    if government:
        return {"phase": "Government entities", "asp_deadline": date(2027, 3, 31),
                "go_live": date(2027, 10, 1)}
    if Decimal(str(annual_revenue)) >= Decimal("50000000"):
        return {"phase": "Revenue AED 50m or more", "asp_deadline": date(2026, 10, 30),
                "go_live": date(2027, 1, 1)}
    return {"phase": "Revenue under AED 50m", "asp_deadline": date(2027, 3, 31),
            "go_live": date(2027, 7, 1)}
