WITH bounds AS (
  SELECT
    DATE_TRUNC('week', MIN(date)) AS min_w,
    DATE_TRUNC('week', MAX(date)) AS max_w
  FROM iowa_liquor_sales
),
calendar AS (
  SELECT gs::TIMESTAMP AS week_start
  FROM bounds,
       LATERAL generate_series(min_w::DATE, max_w::DATE, INTERVAL 1 WEEK) AS t(gs)
),
stores AS (
  SELECT DISTINCT store_brand
  FROM iowa_liquor_sales
),
agg AS (
  SELECT
    store_brand,
    DATE_TRUNC('week', date)::TIMESTAMP AS week_start,
    SUM(sale_bottles)                   AS sale_bottles_w,
    SUM(sale_dollars)                   AS sale_dollars_w,
    SUM(sale_liters)                    AS sale_liters_w,
    AVG(state_bottle_retail)            AS retail_price_w_mean,
    AVG(gov_profit_margin)              AS gov_profit_margin_w_mean
  FROM iowa_liquor_sales
  GROUP BY
    store_brand,
    week_start
)
SELECT
  s.store_brand,
  c.week_start                                         AS week_start,       -- Monday week start (DuckDB)
  STRFTIME(c.week_start, '%G-W%V')                     AS week_key,
  EXTRACT(YEAR FROM c.week_start)::INT                 AS year,
  COALESCE(a.sale_bottles_w, 0)                        AS total_sale_bottles_w,
  COALESCE(a.sale_dollars_w, 0)                        AS total_sale_dollars_w,
  COALESCE(a.sale_liters_w, 0)                         AS total_sale_liters_w,
  a.retail_price_w_mean                                AS total_retail_price_w_mean,       
  a.gov_profit_margin_w_mean                           AS total_gov_profit_margin_w_mean   
FROM stores AS s
CROSS JOIN calendar AS c
LEFT JOIN agg AS a
  ON a.store_brand = s.store_brand
 AND a.week_start  = c.week_start
ORDER BY
  s.store_brand,
  c.week_start;
