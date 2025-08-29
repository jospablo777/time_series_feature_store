WITH bounds AS (
  SELECT
    DATE_TRUNC('month', MIN(date)) AS min_m,
    DATE_TRUNC('month', MAX(date)) AS max_m
  FROM iowa_liquor_sales
),
calendar AS (
  SELECT gs::TIMESTAMP AS month_start
  FROM bounds,
       LATERAL generate_series(min_m::DATE, max_m::DATE, INTERVAL 1 MONTH) AS t(gs)
),
types AS (
  SELECT DISTINCT liquor_type
  FROM iowa_liquor_sales
),
agg AS (
  SELECT
    liquor_type,
    DATE_TRUNC('month', date)::TIMESTAMP AS month_start,
    SUM(sale_bottles)                    AS sale_bottles_m,
    SUM(sale_dollars)                    AS sale_dollars_m,
    SUM(sale_liters)                     AS sale_liters_m,
    AVG(state_bottle_retail)             AS retail_price_m_mean,
    AVG(gov_profit_margin)               AS gov_profit_margin_m_mean
  FROM iowa_liquor_sales
  GROUP BY
    liquor_type,
    DATE_TRUNC('month', date)::TIMESTAMP
)
SELECT
  types.liquor_type,
  calendar.month_start                                 AS month_start,
  STRFTIME(calendar.month_start, '%Y-%m')              AS month_key,
  EXTRACT(YEAR FROM calendar.month_start)::INT         AS year,
  COALESCE(agg.sale_bottles_m, 0)                      AS sale_bottles_m,
  COALESCE(agg.sale_dollars_m, 0)                      AS sale_dollars_m,
  COALESCE(agg.sale_liters_m, 0)                       AS sale_liters_m,
  agg.retail_price_m_mean                              AS retail_price_m_mean,       -- COALESCE(..., 0) if you prefer
  agg.gov_profit_margin_m_mean                         AS gov_profit_margin_m_mean   -- COALESCE(..., 0) if you prefer
FROM types
CROSS JOIN calendar
LEFT JOIN agg
  ON agg.liquor_type = types.liquor_type
 AND agg.month_start = calendar.month_start
ORDER BY
  types.liquor_type,
  calendar.month_start;
