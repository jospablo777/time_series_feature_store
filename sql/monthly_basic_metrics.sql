SELECT 
  date_trunc('month', date) AS month,

  -- Basic counts and unique items
  COUNT(invoice_line_no) AS total_invoices,
  COUNT(DISTINCT itemno) AS unique_items_sold,

  -- sale_bottles
  SUM(sale_bottles) AS total_bottles,
  AVG(sale_bottles) AS avg_bottles,
  MIN(sale_bottles) AS min_bottles,
  MAX(sale_bottles) AS max_bottles,
  STDDEV_SAMP(sale_bottles) AS std_bottles,
  SKEWNESS(sale_bottles) AS skew_bottles,
  KURTOSIS(sale_bottles) AS kurt_bottles,

  -- sale_dollars
  SUM(sale_dollars) AS total_dollars,
  AVG(sale_dollars) AS avg_dollars,
  MIN(sale_dollars) AS min_dollars,
  MAX(sale_dollars) AS max_dollars,
  STDDEV_SAMP(sale_dollars) AS std_dollars,
  SKEWNESS(sale_dollars) AS skew_dollars,
  KURTOSIS(sale_dollars) AS kurt_dollars,
  -- Z-Score approximation for total dollars in the month
  CASE 
    WHEN STDDEV_SAMP(sale_dollars) > 0 
    THEN (SUM(sale_dollars) - AVG(sale_dollars)) / STDDEV_SAMP(sale_dollars) 
    ELSE NULL 
  END AS z_score_total_dollars,

  -- sale_liters
  SUM(sale_liters) AS total_liters,
  AVG(sale_liters) AS avg_liters,
  MIN(sale_liters) AS min_liters,
  MAX(sale_liters) AS max_liters,
  STDDEV_SAMP(sale_liters) AS std_liters,
  SKEWNESS(sale_liters) AS skew_liters,
  KURTOSIS(sale_liters) AS kurt_liters,

FROM 
  iowa_liquor_sales
GROUP BY 
  month
ORDER BY 
  month;