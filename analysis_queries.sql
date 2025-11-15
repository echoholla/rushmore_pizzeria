ALTER TABLE Stores
ALTER COLUMN phone_number TYPE VARCHAR(50);

-- -----------------------------------------
-- Analysis
-- ------------------------------------------

-- -------------------What is the total sales revenue per store?----------------------------------------

SELECT s.store_id, s.city, s.address,
    SUM(o.total_amount) AS total_revenue
FROM Stores s
JOIN Orders o
ON o.store_id =s.store_id
GROUP BY s.store_id
ORDER BY total_revenue DESC;

-- ------------------Who are the top 10 most valuable customers (by total spending)?-----------------------
SELECT c.customer_id, c.first_name || ' ' || c.last_name AS full_name,
    COUNT(DISTINCT o.order_id) AS num_orders,
    SUM(o.total_amount)        AS total_spent
FROM Customers c
JOIN Orders o
    ON o.customer_id = c.customer_id
GROUP BY c.customer_id, full_name
ORDER BY total_spent DESC
LIMIT 10;

-- -----What is the most popular menu item (by quantity sold) across all stores?-----------------------------

SELECT m.item_id, m.name, m.category,
    SUM(oi.quantity) AS total_quantity_sold
FROM Order_Items oi
JOIN Menu_Items m
    ON oi.item_id = m.item_id
GROUP BY m.item_id, m.name, m.category
ORDER BY total_quantity_sold DESC
LIMIT 1;

-- --------What is the average order value?--------------------

SELECT
    ROUND(AVG(total_amount), 2) AS avg_order_value
FROM Orders;


-- Average order value per store (optional)
SELECT s.store_id, s.city,
    AVG(o.total_amount) AS avg_order_value
FROM Stores s
JOIN Orders o
    ON o.store_id = s.store_id
GROUP BY s.store_id, s.city
ORDER BY avg_order_value DESC;

-- ------------What are the busiest hours of the day for orders (e.g., 5 PM, 6 PM)?---------------------- 

SELECT
    EXTRACT(HOUR FROM order_timestamp) AS hour_of_day,
    COUNT(*) AS num_orders
FROM Orders
GROUP BY hour_of_day
ORDER BY num_orders DESC;

-- ----------
SELECT 
    EXTRACT(HOUR FROM order_timestamp) AS hour_of_day,
    COUNT(order_id) AS total_orders
FROM Orders
GROUP BY hour_of_day
ORDER BY total_orders DESC;

