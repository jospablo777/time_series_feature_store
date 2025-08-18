-- RAW_DF: one row per transaction (no aggregation)
-- Adds week_start (Mon 00:00), month_start (1st of month 00:00), and year.

SELECT
  CAST(date AS timestamp)                      AS date,
  store_brand,
  liquor_type,
  sale_bottles,
  sale_dollars,
  sale_liters,
  state_bottle_retail,
  gov_profit_margin,
  date_trunc('week',  date)::timestamp         AS week_start,     -- Monday anchor
  date_trunc('month', date)::timestamp         AS month_start,    -- First day of month
  EXTRACT(YEAR FROM date)::int                 AS year
FROM iowa_liquor_sales
WHERE date IS NOT NULL;