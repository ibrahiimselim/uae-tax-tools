"""uae-tax-tools: free, open-source helpers for UAE VAT, Corporate Tax,
tax invoices / e-invoicing and AML customer risk scoring. By iSAB, Dubai.

Calculation and checking helpers only, not tax or legal advice.
"""

__version__ = "0.2.0"

from .vat import add_vat, remove_vat, vat_on, Invoice, InvoiceLine, is_valid_trn_format
from .corporate_tax import corporate_tax, sbr_eligible
from .invoice import check_tax_invoice, einvoicing_phase
from . import aml_risk
