-- One row per store brand, liquor type and week, with what they bought.
--
-- Here we go from 35 million rows to 300 thousand. DuckDB reads our Parquet files directly, and it
-- only opens the columns we mention, so this takes less than a second.

WITH sales AS (
    SELECT
        store_brand,
        liquor_type,
        date_trunc('week', ordered_on)::DATE AS week,  -- the Monday of that week
        sum(sales_bottles) AS bottles,
        sum(sales_dollars) AS dollars,
        max(ordered_on) AS last_day
    FROM read_parquet('{{ variables("TABLE_DIR") }}/*/*/*.parquet')
    GROUP BY ALL
),

-- Iowa publishes complete months, and a month can end on a Tuesday. A week with two days of sales
-- would look like a terrible week, so we stop at the last one that has its seven days.
complete_weeks AS (
    SELECT (date_trunc('week', max(last_day) + 1) - INTERVAL 7 DAY)::DATE AS last_week
    FROM sales
),

series AS (
    SELECT store_brand, liquor_type, min(week) AS first_week
    FROM sales
    GROUP BY ALL
),

-- When nobody buys, the data has no row. For a forecast those weeks are zeros, and they matter. So
-- we create all the weeks of each series, since its first sale.
all_weeks AS (
    SELECT
        store_brand,
        liquor_type,
        unnest(generate_series(first_week, last_week, INTERVAL 7 DAY))::DATE AS week
    FROM series
    CROSS JOIN complete_weeks
)

SELECT
    store_brand,
    liquor_type,
    week,
    coalesce(bottles, 0)::DOUBLE AS bottles,
    coalesce(dollars, 0)::DOUBLE AS dollars
FROM all_weeks
LEFT JOIN sales USING (store_brand, liquor_type, week)
