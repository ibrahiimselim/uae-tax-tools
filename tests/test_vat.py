from decimal import Decimal as D
import pytest
from uae_tax.vat import add_vat, remove_vat, vat_on, Invoice, is_valid_trn_format


def test_add_vat():
    r = add_vat(1000)
    assert r == {"net": D("1000.00"), "vat": D("50.00"), "gross": D("1050.00")}


def test_remove_vat():
    r = remove_vat(1050)
    assert r["net"] == D("1000.00") and r["vat"] == D("50.00")


def test_rounding_to_fils():
    assert vat_on("10.10") == D("0.51")   # 0.505 rounds up


def test_zero_and_exempt():
    assert vat_on(500, "zero") == D("0.00")
    assert add_vat(500, "exempt")["gross"] == D("500.00")


def test_unknown_category():
    with pytest.raises(ValueError):
        vat_on(100, "reduced")


def test_invoice():
    inv = Invoice()
    inv.add("Bookkeeping", 1, 2000)
    inv.add("VAT return filing", 1, 750, discount=50)
    inv.add("Export service", 1, 1000, category="zero")
    t = inv.totals()
    assert t["net"] == D("3700.00")
    assert t["vat"] == D("135.00")
    assert t["gross"] == D("3835.00")
    assert t["by_category"]["zero"]["vat"] == D("0.00")


def test_trn_format():
    assert is_valid_trn_format("100123456700003")
    assert is_valid_trn_format("100-1234-5670-0003")
    assert not is_valid_trn_format("12345")
    assert not is_valid_trn_format("10012345670000A")
