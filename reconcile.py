from pathlib import Path
import json, sqlite3
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=ROOT/'outputs'
PRICE_TOLERANCE=0.02

def run():
    OUT.mkdir(exist_ok=True)
    inv=pd.read_csv(DATA/'invoices.csv').fillna({'po_id':''})
    po=pd.read_csv(DATA/'purchase_orders.csv')
    if inv.invoice_id.isna().any() or inv.invoice_id.duplicated().any(): raise ValueError('Invoice IDs must be present and unique in source file')
    m=inv.merge(po,on='po_id',how='left',suffixes=('_invoice','_po'),indicator=True)
    statuses=[]; reasons=[]; variances=[]
    seen=set()
    for _,x in m.iterrows():
        reason=[]; status='MATCHED'; variance=0.0
        if x['po_id']=='': status='MISSING_PO'; reason.append('No purchase order reference')
        elif x['_merge']=='left_only': status='INVALID_PO'; reason.append('Purchase order not found')
        else:
            if x.vendor_invoice!=x.vendor_po: status='VENDOR_MISMATCH'; reason.append('Vendor differs from purchase order')
            qvar=int(x.invoice_quantity)-int(x.po_quantity)
            pvar=round(float(x.invoice_unit_price)-float(x.po_unit_price),2)
            if qvar!=0: reason.append(f'Quantity variance: {qvar:+d}')
            if abs(pvar)>PRICE_TOLERANCE: reason.append(f'Unit price variance: {pvar:+.2f}')
            variance=round(float(x.invoice_amount)-float(x.po_amount),2)
            if qvar!=0: status='QUANTITY_VARIANCE'
            elif abs(pvar)>PRICE_TOLERANCE: status='PRICE_VARIANCE'
            elif variance!=0: status='AMOUNT_VARIANCE'
        key=(str(x.vendor_invoice).strip().lower(),round(float(x.invoice_amount),2))
        if key in seen: status='POTENTIAL_DUPLICATE'; reason.append('Same vendor and invoice amount appeared earlier')
        seen.add(key)
        statuses.append(status); reasons.append('; '.join(reason) if reason else 'Within configured tolerances'); variances.append(variance)
    m['reconciliation_status']=statuses; m['exception_reason']=reasons; m['amount_variance']=variances
    cols=['invoice_id','po_id','vendor_invoice','invoice_date','invoice_quantity','po_quantity','invoice_unit_price','po_unit_price','invoice_amount','po_amount','amount_variance','reconciliation_status','exception_reason']
    result=m[cols].rename(columns={'vendor_invoice':'vendor'})
    result.to_csv(OUT/'reconciliation_results.csv',index=False)
    summary=result.groupby('reconciliation_status',dropna=False).agg(invoice_count=('invoice_id','count'),invoice_value=('invoice_amount','sum'),net_variance=('amount_variance','sum')).reset_index()
    summary.to_csv(OUT/'exception_summary.csv',index=False)
    metrics={'invoice_count':int(len(result)),'matched_count':int((result.reconciliation_status=='MATCHED').sum()),'exception_count':int((result.reconciliation_status!='MATCHED').sum()),'invoice_value':round(float(result.invoice_amount.sum()),2),'absolute_amount_variance':round(float(result.amount_variance.abs().sum()),2),'potential_duplicates':int((result.reconciliation_status=='POTENTIAL_DUPLICATE').sum())}
    (OUT/'run_metrics.json').write_text(json.dumps(metrics,indent=2))
    with sqlite3.connect(OUT/'reconciliation.db') as con:
        po.to_sql('purchase_orders',con,if_exists='replace',index=False); inv.to_sql('invoices',con,if_exists='replace',index=False); result.to_sql('reconciliation_results',con,if_exists='replace',index=False)
    with pd.ExcelWriter(OUT/'reconciliation_workbook.xlsx',engine='openpyxl') as w:
        result.to_excel(w,sheet_name='All Invoices',index=False); result[result.reconciliation_status!='MATCHED'].to_excel(w,sheet_name='Exceptions',index=False); summary.to_excel(w,sheet_name='Summary',index=False); inv.to_excel(w,sheet_name='Source Invoices',index=False); po.to_excel(w,sheet_name='Purchase Orders',index=False)
        for ws in w.book.worksheets:
            ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
            for col in ws.columns:
                letter=col[0].column_letter; width=min(max(max(len(str(c.value or '')) for c in col)+2,12),48); ws.column_dimensions[letter].width=width
    print(json.dumps(metrics,indent=2)); return result,metrics
if __name__=='__main__': run()
