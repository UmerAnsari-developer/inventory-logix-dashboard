-- Replenishment indexes for Batch 3
-- Reorder candidates query
CREATE INDEX IF NOT EXISTS idx_products_reorder_candidate 
ON products (current_stock, reorder_point, on_order) 
WHERE deleted_at IS NULL AND reorder_point > 0;

-- Replenishment candidates by warehouse/category
CREATE INDEX IF NOT EXISTS idx_products_replenishment_wc 
ON products (warehouse, category) 
WHERE deleted_at IS NULL AND reorder_point > 0;

-- PO draft duplicate check
CREATE INDEX IF NOT EXISTS idx_po_draft_product 
ON purchase_orders (product_id) 
WHERE status = 'draft' AND deleted_at IS NULL;

-- Goods receipts for expected receipts aggregation
CREATE INDEX IF NOT EXISTS idx_gr_po_received 
ON goods_receipts (po_id, received_at) 
WHERE received_at IS NOT NULL;