-- Set desired date range here
WITH params AS (
  SELECT DATE '2025-01-01' AS start_date, DATE '2028-01-01' AS end_date
),

-- Monday-anchored weekly sequence (DuckDB's date_trunc('week', ...) is ISO: starts Monday)
weeks AS (
  SELECT CAST(gs.week_start AS DATE) AS week_start
  FROM params
  CROSS JOIN generate_series(
           date_trunc('week', start_date)::TIMESTAMP,
           date_trunc('week', end_date)::TIMESTAMP,
           INTERVAL 1 WEEK
       ) AS gs(week_start)
),

-- Distinct dimensions
brands AS (
  SELECT DISTINCT TRIM(store_brand) AS store_brand
  FROM iowa_liquor_sales
  WHERE store_brand IS NOT NULL AND store_brand != ''
),
pairs AS (
  SELECT DISTINCT store_brand,
                  liquor_type
  FROM iowa_liquor_sales
  WHERE store_brand IS NOT NULL AND store_brand != ''
    AND liquor_type IS NOT NULL AND liquor_type != ''
)

SELECT
  w.week_start,
  p.store_brand,
  p.liquor_type,
  concat(p.store_brand, '|', p.liquor_type) AS unique_id
FROM weeks w
CROSS JOIN pairs p
ORDER BY w.week_start, p.store_brand, p.liquor_type;