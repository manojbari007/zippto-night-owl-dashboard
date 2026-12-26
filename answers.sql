-- Q1. Delivered orders (all 16 weeks)
SELECT COUNT(*) AS delivered_orders FROM orders;
-- Q2. Net GMV by city since launch
SELECT city, ROUND(SUM(net_gmv),2) AS net_gmv,
       DENSE_RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS rank
FROM orders WHERE since_launch=1 GROUP BY city ORDER BY rank;
-- Q3. Night order share since launch
SELECT COUNT(*) AS total_orders,
       SUM(CASE WHEN period='Night' THEN 1 ELSE 0 END) AS night_orders,
       ROUND(100.0*SUM(CASE WHEN period='Night' THEN 1 ELSE 0 END)/COUNT(*),4) AS night_share_pct
FROM orders WHERE since_launch=1;
-- Q4. Average order value
SELECT period, COUNT(*) AS orders, ROUND(AVG(gmv),2) AS aov
FROM orders WHERE since_launch=1 GROUP BY period;
-- Q5. On-time percentage
SELECT period, ROUND(100.0*AVG(on_time),4) AS on_time_pct
FROM orders WHERE since_launch=1 GROUP BY period;
-- Q6. Contribution margin per order (including every store-night)
WITH period_totals AS (
    SELECT period, COUNT(*) AS orders, SUM(net_revenue) AS revenue,
           SUM(rider_cost_per_order) AS rider, SUM(packaging_cost) AS packaging
    FROM orders WHERE since_launch=1 GROUP BY period)
SELECT period,orders,ROUND(revenue,2) AS net_revenue,ROUND(rider,2) AS rider_cost,
       ROUND(packaging,2) AS packaging_cost,
       CASE WHEN period='Night' THEN (SELECT SUM(fixed_cost) FROM store_nights) ELSE 0 END AS fixed_cost,
       ROUND((revenue-rider-packaging-CASE WHEN period='Night' THEN
       (SELECT SUM(fixed_cost) FROM store_nights) ELSE 0 END)/orders,2) AS margin_per_order
FROM period_totals;
-- Q7. City with most negative night margin per order
WITH city_orders AS (
    SELECT city, COUNT(*) AS orders, SUM(variable_margin) AS variable_margin
    FROM orders WHERE since_launch=1 AND period='Night' GROUP BY city),
city_cost AS (SELECT city,SUM(fixed_cost) AS fixed_cost FROM store_nights GROUP BY city)
SELECT o.city, o.orders, c.fixed_cost,
       ROUND((o.variable_margin-c.fixed_cost)/o.orders,2) AS margin_per_night_order
FROM city_orders o JOIN city_cost c ON o.city=c.city
ORDER BY (o.variable_margin-c.fixed_cost)/o.orders;
-- Q8. Night repeat rate
WITH customer_orders AS (
    SELECT customer_id,COUNT(*) AS n
    FROM orders WHERE since_launch=1 AND period='Night' GROUP BY customer_id)
SELECT COUNT(*) AS night_customers,SUM(n>=2) AS repeat_customers,
       ROUND(100.0*SUM(n>=2)/COUNT(*),4) AS repeat_rate_pct FROM customer_orders;
-- Q9. Refund rate
SELECT period,ROUND(SUM(refund_amount),2) AS refunded_gmv, ROUND(SUM(gmv),2) AS gmv,
       ROUND(100.0*SUM(refund_amount)/SUM(gmv),4) AS refund_rate_pct
FROM orders WHERE since_launch=1 GROUP BY period;
-- Q10. Duplicate rows removed
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicates_removed
FROM raw_orders;
-- Q11. Raw UTC rows
SELECT COUNT(*) AS raw_utc FROM raw_orders
WHERE source_system='legacy_pos' AND created_at LIKE '%Z';
-- Q12. Night orders per assigned user and lift
WITH user_orders AS (
    SELECT a.customer_id, a.experiment_group,COUNT(o.order_id) AS n
    FROM assignments a LEFT JOIN orders o ON a.customer_id=o.customer_id
    AND o.since_launch=1 AND o.period='Night' GROUP BY a.customer_id,a.experiment_group),
summary AS (SELECT experiment_group,COUNT(*) AS assigned_users,SUM(n) AS night_orders,
    AVG(1.0*n) AS orders_per_user FROM user_orders GROUP BY experiment_group)
SELECT experiment_group, assigned_users, night_orders, ROUND(orders_per_user,6) AS orders_per_user,
       CASE WHEN experiment_group='free_delivery' THEN ROUND(100*(orders_per_user/
         (SELECT orders_per_user FROM summary WHERE experiment_group='control')-1),4) END AS lift_pct
FROM summary ORDER BY experiment_group;
