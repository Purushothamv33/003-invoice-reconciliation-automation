CREATE TABLE IF NOT EXISTS purchase_orders (po_id TEXT PRIMARY KEY, vendor TEXT NOT NULL, po_quantity INTEGER NOT NULL, po_unit_price REAL NOT NULL, po_amount REAL NOT NULL);
CREATE TABLE IF NOT EXISTS invoices (invoice_id TEXT PRIMARY KEY, po_id TEXT, vendor TEXT NOT NULL, invoice_date TEXT NOT NULL, invoice_quantity INTEGER NOT NULL, invoice_unit_price REAL NOT NULL, invoice_amount REAL NOT NULL);
CREATE INDEX IF NOT EXISTS idx_invoice_po ON invoices(po_id);
CREATE INDEX IF NOT EXISTS idx_invoice_vendor ON invoices(vendor);
