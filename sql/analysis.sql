-- 00 | Verify the join against Day 2
SELECT COUNT(*) AS lines, COUNT(DISTINCT order_id) AS orders,
 SUM(amount) AS sales, SUM(profit) AS profit, SUM(quantity) AS units,
 ROUND(100.0*SUM(profit)/NULLIF(SUM(amount),0),2) AS margin_pct,
 ROUND(1.0*SUM(amount)/COUNT(DISTINCT order_id),2) AS avg_order_value
FROM orders JOIN details USING(order_id);

-- 01 | Compare each month to its predecessor
WITH monthly AS (
 SELECT substr(order_date,1,7) AS month, SUM(amount) AS sales, SUM(profit) AS profit
 FROM orders JOIN details USING(order_id) GROUP BY month
), changes AS (
 SELECT *, sales-LAG(sales) OVER (ORDER BY month) AS sales_change,
 profit-LAG(profit) OVER (ORDER BY month) AS profit_change FROM monthly
)
SELECT *, CASE WHEN sales_change IS NULL THEN 'First month'
 WHEN sales_change>0 AND profit_change<0 THEN 'Review' ELSE 'Other' END AS flag
FROM changes ORDER BY month;

-- 02 | Compare category sales and weighted margins
SELECT category, SUM(amount) AS sales, SUM(profit) AS profit,
 ROUND(100.0*SUM(profit)/NULLIF(SUM(amount),0),2) AS margin_pct
FROM details GROUP BY category ORDER BY sales DESC;

-- 03 | Show losses as positive magnitudes alongside total profit
SELECT sub_category, SUM(CASE WHEN profit<0 THEN -profit ELSE 0 END) AS losses,
 SUM(profit) AS total_profit
FROM details GROUP BY sub_category ORDER BY losses DESC;

-- 04 | Above mean state sales and below overall margin
WITH states AS (
 SELECT state, SUM(amount) AS sales, SUM(profit) AS profit
 FROM orders JOIN details USING(order_id) GROUP BY state
), benchmarks AS (
 SELECT AVG(sales) AS mean_sales, 100.0*SUM(profit)/SUM(sales) AS overall FROM states
)
SELECT state,sales,profit,ROUND(100.0*profit/sales,4) AS margin_pct,
 ROUND(mean_sales,2) AS mean_sales, ROUND(overall,4) AS overall_pct
FROM states CROSS JOIN benchmarks
WHERE sales>mean_sales AND 100.0*profit/sales<overall ORDER BY sales DESC;

-- 05a | Attribute each line to its recorded payment method
SELECT payment_mode,SUM(amount) AS sales,SUM(profit) AS profit,
 ROUND(100.0*SUM(profit)/NULLIF(SUM(amount),0),2) AS margin_pct
FROM details GROUP BY payment_mode ORDER BY sales DESC;

-- 05b | Assign each whole order to exactly one group
WITH baskets AS (
 SELECT order_id, CASE WHEN COUNT(DISTINCT payment_mode)>1 THEN 'Mixed'
 ELSE MIN(payment_mode) END AS method, SUM(amount) AS value
 FROM details GROUP BY order_id
)
SELECT method,COUNT(*) AS orders,SUM(value) AS sales,ROUND(AVG(value),2) AS avg_order_value
FROM baskets GROUP BY method ORDER BY orders DESC;

-- 06 | Sum all lines before identifying loss-making orders
WITH baskets AS (
 SELECT order_id,SUM(profit) AS order_profit FROM details GROUP BY order_id
)
SELECT COUNT(*) AS total_orders, SUM(CASE WHEN order_profit<0 THEN 1 ELSE 0 END) AS loss_orders,
 ROUND(100.0*AVG(CASE WHEN order_profit<0 THEN 1 ELSE 0 END),2) AS loss_pct
FROM baskets;
