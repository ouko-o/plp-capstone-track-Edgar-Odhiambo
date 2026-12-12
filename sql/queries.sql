-- 1. Monthly gross sales and order counts; ordinary sales only.
SELECT
    invoice_month,
    ROUND(SUM(line_revenue), 2) AS gross_sales_gbp,
    COUNT(DISTINCT InvoiceNo) AS order_count
FROM line_items
WHERE is_cancelled = 0 AND is_return = 0 AND Quantity > 0
GROUP BY invoice_month
ORDER BY invoice_month;

-- 2. Join transaction lines to a product dimension to rank products.
SELECT
    p.StockCode,
    p.Description,
    ROUND(SUM(l.line_revenue), 2) AS gross_sales_gbp,
    SUM(l.Quantity) AS units_sold
FROM line_items AS l
JOIN products AS p ON p.StockCode = l.StockCode
WHERE l.is_cancelled = 0 AND l.is_return = 0 AND l.Quantity > 0
GROUP BY p.StockCode, p.Description
ORDER BY gross_sales_gbp DESC
LIMIT 20;

-- 3. Country-level contribution; HAVING filters to markets with a meaningful base.
SELECT
    Country,
    ROUND(SUM(line_revenue), 2) AS gross_sales_gbp,
    COUNT(DISTINCT InvoiceNo) AS order_count,
    ROUND(SUM(line_revenue) / COUNT(DISTINCT InvoiceNo), 2) AS average_order_value_gbp
FROM line_items
WHERE is_cancelled = 0 AND is_return = 0 AND Quantity > 0
GROUP BY Country
HAVING COUNT(DISTINCT InvoiceNo) >= 20
ORDER BY gross_sales_gbp DESC;

-- 4. Rank each month's countries by sales using a window function.
WITH country_month AS (
    SELECT
        invoice_month,
        Country,
        SUM(line_revenue) AS gross_sales_gbp
    FROM line_items
    WHERE is_cancelled = 0 AND is_return = 0 AND Quantity > 0
    GROUP BY invoice_month, Country
)
SELECT
    invoice_month,
    Country,
    ROUND(gross_sales_gbp, 2) AS gross_sales_gbp,
    RANK() OVER (PARTITION BY invoice_month ORDER BY gross_sales_gbp DESC) AS sales_rank
FROM country_month
ORDER BY invoice_month, sales_rank;

-- 5. Show cancellation and return-line counts by month.
SELECT
    invoice_month,
    SUM(CASE WHEN is_cancelled = 1 THEN 1 ELSE 0 END) AS cancellation_lines,
    SUM(CASE WHEN is_return = 1 THEN 1 ELSE 0 END) AS return_lines,
    SUM(CASE WHEN is_return = 1 THEN line_revenue ELSE 0 END) AS return_value_gbp
FROM line_items
GROUP BY invoice_month
ORDER BY invoice_month;

-- 6. Keep only country-month groups with at least 20 distinct invoices for public reporting.
SELECT
    invoice_month,
    Country,
    ROUND(SUM(line_revenue), 2) AS gross_sales_gbp,
    COUNT(DISTINCT InvoiceNo) AS order_count
FROM line_items
WHERE is_cancelled = 0 AND is_return = 0 AND Quantity > 0
GROUP BY invoice_month, Country
HAVING COUNT(DISTINCT InvoiceNo) >= 20
ORDER BY invoice_month, gross_sales_gbp DESC;
