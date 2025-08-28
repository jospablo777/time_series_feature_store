-- WEEKLY aggregation (per store_brand × liquor_type × week)
SELECT
  store_brand,
  liquor_type,
  date_trunc('week',  date)::timestamp         AS week_start, -- DuckDB uses Mondays as week start
  STRFTIME(DATE_TRUNC('week', date), '%G-W%V') AS week_key,
  EXTRACT(YEAR FROM date)::int                 AS year,
  SUM(sale_bottles)                            AS sale_bottles_w,
  SUM(sale_dollars)                            AS sale_dollars_w,
  SUM(sale_liters)                             AS sale_liters_w,
  AVG(state_bottle_retail)                     AS retail_price_w_mean,
  AVG(gov_profit_margin)                       AS gov_profit_margin_w_mean
FROM iowa_liquor_sales
GROUP BY 1,2,3,4,5
ORDER BY 1,2,3,4;