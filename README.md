# uae-tax-tools

Free, open-source helpers for **UAE VAT, Corporate Tax, tax invoices / e-invoicing and AML customer risk**,
in Python with no dependencies, plus a browser version in [`docs/index.html`](docs/index.html).

Built and maintained by [iSAB](https://isab.ae), an accounting, tax and advisory firm in Dubai.

## What's inside

| Module | What it does |
|---|---|
| `uae_tax.vat` | Amounts exclusive and inclusive of VAT (5%, zero-rated, exempt, out of scope), multi-line invoices, TRN format check |
| `uae_tax.corporate_tax` | 0% up to AED 375,000 and 9% above, with Small Business Relief (revenue up to AED 3m, tax periods ending on or before 31 December 2029) |
| `uae_tax.invoice` | Checks an invoice against the contents of a full tax invoice, and gives your e-invoicing phase and deadlines |
| `uae_tax.aml_risk` | A transparent customer risk score (Low / Medium / High) with PEP, FATF and sanctions overrides |

## Install

```bash
pip install .
```

## Examples

```python
from datetime import date
from uae_tax import add_vat, remove_vat, corporate_tax, check_tax_invoice, einvoicing_phase, aml_risk

add_vat(1000)          # exclusive 1000.00, VAT 50.00, inclusive 1050.00
remove_vat(1050)       # from an amount inclusive of VAT

corporate_tax(1_000_000)                 # tax 56,250.00
corporate_tax(800_000, revenue=2_500_000,
              period_end=date(2027, 12, 31), elect_sbr=True)   # tax 0.00 with Small Business Relief

check_tax_invoice({"supplier_trn": "", ...})   # lists missing fields
einvoicing_phase(5_000_000)              # appoint ASP by 31 Mar 2027, go live 1 Jul 2027

aml_risk.assess({
    "customer_type": "company", "ownership_clear": "yes", "country": "uae_or_low",
    "sector": "higher_risk", "cash_use": "some", "face_to_face": "yes",
    "source_of_funds_clear": "yes", "unusual_activity": "no",
})                                       # Medium: standard due diligence
```

## Browser version

Open `docs/index.html`, or turn on GitHub Pages for the `docs` folder to host it free.

## Important

These are calculation and checklist helpers, not tax, legal or compliance advice.
You decide how a supply is treated and how a customer is classified. The AML model is
illustrative: adapt its factors and weights to your own risk assessment, and screen names
for sanctions and PEPs separately. Rules change: check the Federal Tax Authority and
Ministry of Finance for the latest position. Dates and thresholds are correct as of December 2026.

## Contributing

Issues and pull requests are welcome. Run the tests with:

```bash
pip install pytest
pytest
```

## Licence

MIT. See [LICENSE](LICENSE).
