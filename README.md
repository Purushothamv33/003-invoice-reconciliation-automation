
# Invoice Reconciliation Automation

A practical accounts-payable control workflow that compares supplier invoices with purchase orders, identifies exceptions, and produces an Excel review pack, SQLite database, and interactive dashboard.

## Business problem
Manual invoice checks are repetitive and can allow pricing, quantity, duplicate-submission, or missing-PO issues to reach payment processing. This demo automates first-pass matching and creates an auditable exception queue for finance review.

## Capabilities
- Invoice-to-PO matching with missing and invalid reference detection.
- Vendor, quantity, unit-price, and amount variance checks.
- Potential duplicate flagging using vendor plus invoice amount.
- Configurable unit-price tolerance in `src/reconcile.py`.
- Excel workbook with Summary, Exceptions, All Invoices, and source tabs.
- SQLite outputs for downstream reporting and audit queries.
- Streamlit dashboard with filters and downloadable exception queue.

## Run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m src.reconcile
streamlit run app.py
```
Run checks with `pytest -q`.

## Files produced
- `outputs/reconciliation_results.csv` — invoice-level match results.
- `outputs/exception_summary.csv` — status counts and values.
- `outputs/reconciliation_workbook.xlsx` — finance review workbook.
- `outputs/reconciliation.db` — SQLite source and result tables.
- `outputs/run_metrics.json` — run-level KPIs.

## Data
The two input CSVs contain 180 synthetic invoices and 180 synthetic purchase orders. No real supplier or customer information is included.

## Controls and limitations
This is a first-pass review aid, not an autonomous payment approval system. Duplicate flags are potential duplicates only. Production use should define tolerances with finance owners, account for tax/freight/credits and partial deliveries, preserve source documents, log reviewer decisions, and require human approval before payment.

## Portfolio description
Built an accounts-payable invoice reconciliation workflow using Python, pandas, SQL, Excel and Streamlit. It automates PO matching, highlights financial exceptions, exports an audit-friendly workbook and database, and provides a filtered review queue for finance teams.
