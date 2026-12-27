-- What each customer has been buying, week after week.
--
-- Each row says what we knew on a Monday, so it only uses the weeks that had already ended. That
-- date is the event_timestamp. Feast uses it to give each training row what we knew that day, and
-- nothing from the future.

SELECT
    store_brand,
    liquor_type,
    (week + 7)::TIMESTAMP AS event_timestamp,

    -- How much they buy
    bottles AS bottles_last_week,
    avg(bottles) OVER last_4 AS bottles_avg_4w,
    avg(bottles) OVER last_13 AS bottles_avg_13w,
    avg(bottles) OVER last_52 AS bottles_avg_52w,

    -- How regular they are. The first week of a series has no deviation yet
    coalesce(stddev_samp(bottles) OVER last_13, 0) AS bottles_std_13w,
    avg((bottles > 0)::INTEGER) OVER last_13 AS weeks_with_orders_13w,

    -- What they pay for a bottle. It is null when they bought nothing in the 13 weeks
    sum(dollars) OVER last_13 / nullif(sum(bottles) OVER last_13, 0) AS bottle_price_13w
FROM {{ df_1 }}
WINDOW
    last_4 AS (PARTITION BY store_brand, liquor_type ORDER BY week ROWS 3 PRECEDING),
    last_13 AS (PARTITION BY store_brand, liquor_type ORDER BY week ROWS 12 PRECEDING),
    last_52 AS (PARTITION BY store_brand, liquor_type ORDER BY week ROWS 51 PRECEDING)

-- A customer that bought nothing in a year is gone. We don't forecast it
QUALIFY bottles_avg_52w > 0
