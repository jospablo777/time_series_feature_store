-- MONTHLY aggregation (per store_brand × liquor_type × month)
SELECT
  store_brand,
  liquor_type,
  date_trunc('month', date)::timestamp         AS month_start,
  EXTRACT(YEAR FROM date)::int                 AS year,
  SUM(sale_bottles)                            AS sale_bottles_m,
  SUM(sale_dollars)                            AS sale_dollars_m,
  SUM(sale_liters)                             AS sale_liters_m,
  AVG(state_bottle_retail)                     AS retail_price_m_mean,
  AVG(gov_profit_margin)                       AS gov_profit_margin_m_mean
FROM iowa_liquor_sales
GROUP BY 1,2,3,4;