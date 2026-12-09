import pandas as pd
from src.reconcile import ROOT
def test_input_files_exist_and_have_expected_volume():
    inv=pd.read_csv(ROOT/'data/invoices.csv'); po=pd.read_csv(ROOT/'data/purchase_orders.csv')
    assert len(inv)==180 and len(po)==180
    assert inv.invoice_id.is_unique
def test_reconciliation_output_has_statuses():
    out=pd.read_csv(ROOT/'outputs/reconciliation_results.csv')
    assert len(out)==180
    assert out.reconciliation_status.notna().all()
    assert set(out.reconciliation_status).issubset({'MATCHED','MISSING_PO','INVALID_PO','VENDOR_MISMATCH','QUANTITY_VARIANCE','PRICE_VARIANCE','AMOUNT_VARIANCE','POTENTIAL_DUPLICATE'})
