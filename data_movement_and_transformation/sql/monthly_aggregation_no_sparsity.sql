-- MONTHLY: dense grid + left join + coalesce
WITH bounds AS (
  -- First/last month in data
  SELECT
    DATE_TRUNC('month', MIN(date))::DATE AS start_m,
    DATE_TRUNC('month', MAX(date))::DATE AS end_m
  FROM iowa_liquor_sales
),
months AS (
  -- One row per month_start (1st of month)
  SELECT gs::TIMESTAMP AS month_start
  FROM bounds,
       GENERATE_SERIES(start_m, end_m, INTERVAL 1 MONTH) AS t(gs)
),
keys AS (
  -- All observed (store_brand, liquor_type)
  SELECT DISTINCT store_brand, liquor_type
  FROM iowa_liquor_sales
  WHERE store_brand IS NOT NULL AND liquor_type IS NOT NULL
),
grid AS (
  -- Cartesian product: every (store_brand, liquor_type, month_start)
  SELECT k.store_brand, k.liquor_type, m.month_start
  FROM keys k
  CROSS JOIN months m
),
monthly_agg AS (
  -- Monthly aggregate
  SELECT
    store_brand,
    liquor_type,
    DATE_TRUNC('month', date)::TIMESTAMP AS month_start,
    SUM(sale_bottles)        AS sale_bottles_m,
    SUM(sale_dollars)        AS sale_dollars_m,
    SUM(sale_liters)         AS sale_liters_m,
    AVG(state_bottle_retail) AS retail_price_m_mean,
    AVG(gov_profit_margin)   AS gov_profit_margin_m_mean
  FROM iowa_liquor_sales
  GROUP BY 1,2,3
)
SELECT
  g.store_brand,
  g.liquor_type,
  g.month_start,
  STRFTIME(g.month_start, '%Y-%m')      AS month_key,
  EXTRACT(YEAR FROM g.month_start)::INT AS year,
  COALESCE(a.sale_bottles_m, 0)         AS sale_bottles_m,
  COALESCE(a.sale_dollars_m, 0)         AS sale_dollars_m,
  COALESCE(a.sale_liters_m, 0)          AS sale_liters_m,
  COALESCE(a.retail_price_m_mean, 0)    AS retail_price_m_mean,
  COALESCE(a.gov_profit_margin_m_mean, 0) AS gov_profit_margin_m_mean
FROM grid g
LEFT JOIN monthly_agg a
  USING (store_brand, liquor_type, month_start)
ORDER BY 1,2,3;