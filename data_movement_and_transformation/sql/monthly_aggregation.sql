-- MONTHLY aggregation (per store_brand × liquor_type × month)
SELECT
  store_brand,
  liquor_type,
  DATE_TRUNC('month', date)::timestamp         AS month_start,
  STRFTIME(DATE_TRUNC('month', date), '%Y-%m') AS month_key,
  EXTRACT(YEAR FROM date)::int                 AS year,
  SUM(sale_bottles)                            AS sale_bottles_m,
  SUM(sale_dollars)                            AS sale_dollars_m,
  SUM(sale_liters)                             AS sale_liters_m,
  AVG(state_bottle_retail)                     AS retail_price_m_mean,
  AVG(gov_profit_margin)                       AS gov_profit_margin_m_mean
FROM iowa_liquor_sales
GROUP BY 1,2,3,4,5
ORDER BY 1,2,3,4;