from pathlib import Path
import json, pandas as pd, plotly.express as px, streamlit as st
R=Path(__file__).resolve().parent/'outputs'
st.set_page_config(page_title='Invoice Control Tower',layout='wide')
st.title('Accounts Payable | Invoice Control Tower')
st.caption('Three-way invoice-to-purchase-order reconciliation • exception management')
if not (R/'reconciliation_results.csv').exists(): st.warning('Run python -m src.reconcile first.'); st.stop()
df=pd.read_csv(R/'reconciliation_results.csv'); k=json.loads((R/'run_metrics.json').read_text())
a,b,c,d=st.columns(4); a.metric('Invoices processed',k['invoice_count']); b.metric('Matched',k['matched_count']); c.metric('Exceptions',k['exception_count']); d.metric('Absolute amount variance',f"${k['absolute_amount_variance']:,.2f}")
l,r=st.columns(2)
with l: st.subheader('Exception categories'); st.plotly_chart(px.bar(df[df.reconciliation_status!='MATCHED'].groupby('reconciliation_status').size().reset_index(name='Count'),x='reconciliation_status',y='Count'),use_container_width=True)
with r: st.subheader('Invoice value by vendor'); st.plotly_chart(px.bar(df.groupby('vendor',as_index=False).invoice_amount.sum(),x='vendor',y='invoice_amount'),use_container_width=True)
st.subheader('Exception work queue'); options=sorted(df.reconciliation_status.unique()); chosen=st.multiselect('Statuses',options,default=[x for x in options if x!='MATCHED']); view=df[df.reconciliation_status.isin(chosen)]; st.dataframe(view,use_container_width=True,hide_index=True); st.download_button('Download filtered exceptions',view.to_csv(index=False),'ap_exception_queue.csv','text/csv')
st.info('Synthetic demonstration data. Duplicate detection is a review flag, not a definitive fraud finding. Validate matching rules and tolerances with finance stakeholders before production use.')
