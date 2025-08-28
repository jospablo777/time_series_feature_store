-- WEEKLY: dense grid + left join + coalesce
WITH bounds AS (
  -- Weeks from the first Monday on/after MIN(date) to the last Monday on/before MAX(date)
  SELECT
    DATE_TRUNC('week', MIN(date))::DATE AS start_w,
    DATE_TRUNC('week', MAX(date))::DATE AS end_w
  FROM iowa_liquor_sales
),
weeks AS (
  -- One row per week_start (Mondays)
  SELECT gs::TIMESTAMP AS week_start
  FROM bounds,
       GENERATE_SERIES(start_w, end_w, INTERVAL 1 WEEK) AS t(gs)
),
keys AS (
  -- All observed store_brand × liquor_type pairs (drop NULLs if any)
  SELECT DISTINCT store_brand, liquor_type
  FROM iowa_liquor_sales
  WHERE store_brand IS NOT NULL AND liquor_type IS NOT NULL
),
grid AS (
  -- Cartesian product: every (store_brand, liquor_type, week_start)
  SELECT k.store_brand, k.liquor_type, w.week_start
  FROM keys k
  CROSS JOIN weeks w
),
weekly_agg AS (
  -- Actual weekly aggregate
  SELECT
    store_brand,
    liquor_type,
    DATE_TRUNC('week', date)::TIMESTAMP AS week_start,
    SUM(sale_bottles)            AS sale_bottles_w,
    SUM(sale_dollars)            AS sale_dollars_w,
    SUM(sale_liters)             AS sale_liters_w,
    AVG(state_bottle_retail)     AS retail_price_w_mean,
    AVG(gov_profit_margin)       AS gov_profit_margin_w_mean
  FROM iowa_liquor_sales
  GROUP BY 1,2,3
)
SELECT
  g.store_brand,
  g.liquor_type,
  g.week_start,
  STRFTIME(g.week_start, '%G-W%V')       AS week_key,
  EXTRACT(YEAR FROM g.week_start)::INT   AS year,
  COALESCE(a.sale_bottles_w, 0)          AS sale_bottles_w,
  COALESCE(a.sale_dollars_w, 0)          AS sale_dollars_w,
  COALESCE(a.sale_liters_w, 0)           AS sale_liters_w,
  COALESCE(a.retail_price_w_mean, 0)     AS retail_price_w_mean,
  COALESCE(a.gov_profit_margin_w_mean, 0)AS gov_profit_margin_w_mean
FROM grid g
LEFT JOIN weekly_agg a
  USING (store_brand, liquor_type, week_start)
ORDER BY 1,2,3;