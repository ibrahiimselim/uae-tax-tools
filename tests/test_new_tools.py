from datetime import date
from decimal import Decimal as D
import pytest
from uae_tax import corporate_tax, sbr_eligible, check_tax_invoice, einvoicing_phase, aml_risk
from uae_tax.invoice import TAX_INVOICE_FIELDS


def test_ct_below_threshold():
    assert corporate_tax(300000)["tax"] == D("0.00")


def test_ct_above_threshold():
    r = corporate_tax(1000000)
    assert r["taxable_at_9"] == D("625000.00") and r["tax"] == D("56250.00")


def test_ct_sbr():
    r = corporate_tax(800000, revenue=2500000, period_end=date(2027, 12, 31), elect_sbr=True)
    assert r["sbr_applied"] and r["tax"] == D("0.00")


def test_ct_sbr_after_2029_not_available():
    r = corporate_tax(800000, revenue=2500000, period_end=date(2030, 12, 31), elect_sbr=True)
    assert not r["sbr_applied"] and r["tax"] == D("38250.00")


def test_sbr_revenue_too_high():
    ok, reasons = sbr_eligible(3000001, date(2027, 12, 31))
    assert not ok and reasons


def test_invoice_complete():
    inv = {k: "x" for k in TAX_INVOICE_FIELDS}
    assert check_tax_invoice(inv)["ok"]


def test_invoice_missing_trn():
    inv = {k: "x" for k in TAX_INVOICE_FIELDS}
    inv["supplier_trn"] = ""
    r = check_tax_invoice(inv)
    assert not r["ok"] and "Supplier TRN" in r["missing"]


def test_invoice_conditional_fields_skipped():
    inv = {k: "x" for k, (_, w) in TAX_INVOICE_FIELDS.items() if w == "always"}
    assert check_tax_invoice(inv, buyer_registered=False)["ok"]


def test_einvoicing_phases():
    assert einvoicing_phase(60_000_000)["go_live"] == date(2027, 1, 1)
    assert einvoicing_phase(5_000_000)["go_live"] == date(2027, 7, 1)
    assert einvoicing_phase(0, government=True)["go_live"] == date(2027, 10, 1)


LOW = dict(customer_type="individual", ownership_clear="yes", country="uae_or_low",
           sector="standard", cash_use="none", face_to_face="yes",
           source_of_funds_clear="yes", unusual_activity="no")


def test_aml_low():
    assert aml_risk.assess(LOW)["level"] == "Low"


def test_aml_pep_override():
    assert aml_risk.assess(LOW, pep=True)["level"] == "High"


def test_aml_high_score():
    a = dict(LOW, customer_type="complex_structure", ownership_clear="no", cash_use="mostly_cash", source_of_funds_clear="partly")
    assert aml_risk.assess(a)["level"] == "High"


def test_aml_sanctions():
    assert aml_risk.assess(LOW, sanctions_match=True)["level"] == "Prohibited"


def test_aml_bad_answer():
    with pytest.raises(ValueError):
        aml_risk.assess(dict(LOW, cash_use="lots"))
