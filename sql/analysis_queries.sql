-- Read-only analysis examples for a disposable database populated by test runs.
-- A fresh empty database yields empty results where no business rows exist.

-- 1. Order total reconciliation; expect no mismatches.
SELECT o.id, o.total_cents AS stored_total, SUM(oi.quantity * oi.unit_price_cents) AS computed_total
FROM orders o JOIN order_items oi ON oi.order_id = o.id
GROUP BY o.id, o.total_cents
HAVING stored_total <> computed_total;

-- 2. Cart totals grouped by owner.
SELECT u.username, SUM(c.quantity) AS units, SUM(c.quantity * p.price_cents) AS total_cents
FROM cart c JOIN products p ON p.id = c.product_id JOIN users u ON u.id = c.user_id
GROUP BY u.id, u.username ORDER BY total_cents DESC;

-- 3. Task completion summary; LEFT JOIN retains accounts without tasks.
SELECT u.username, COUNT(t.id) AS task_count,
       SUM(CASE WHEN t.status = 'done' THEN 1 ELSE 0 END) AS completed_count
FROM users u LEFT JOIN tasks t ON t.user_id = u.id GROUP BY u.id, u.username;

-- 4. Product inventory and ordered units; report all products.
SELECT p.id, p.name, p.stock, COALESCE(SUM(oi.quantity), 0) AS ordered_units
FROM products p LEFT JOIN order_items oi ON oi.product_id = p.id
GROUP BY p.id, p.name, p.stock ORDER BY p.name;

-- 5. Duplicate cart lines (should return zero rows due to composite key).
SELECT user_id, product_id, COUNT(*) AS duplicates FROM cart
GROUP BY user_id, product_id HAVING COUNT(*) > 1;

-- 6. Relational integrity diagnostic (should return zero rows).
PRAGMA foreign_key_check;
