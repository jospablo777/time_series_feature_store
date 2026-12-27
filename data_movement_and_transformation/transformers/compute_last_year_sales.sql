-- What each customer bought in the same season of last year.
--
-- Here the week is the one we want to forecast, and the numbers come from 52 weeks before. With 52
-- weeks a Monday falls on a Monday, and Thanksgiving week on Thanksgiving week (almost always).

SELECT
    store_brand,
    liquor_type,
    strftime(week + 364, '%Y-%m-%d') AS week,

    -- The widest window needs the six weeks that came after. We know the whole row when they end
    (week + 49)::TIMESTAMP AS event_timestamp,

    bottles AS last_year_bottles,
    avg(bottles) OVER three_weeks AS last_year_avg_3w,
    avg(bottles) OVER season AS last_year_avg_13w
FROM {{ df_1 }}
WINDOW
    three_weeks AS (
        PARTITION BY store_brand, liquor_type ORDER BY week
        ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING
    ),
    season AS (
        PARTITION BY store_brand, liquor_type ORDER BY week
        ROWS BETWEEN 6 PRECEDING AND 6 FOLLOWING
    )

-- The last six weeks of the data still have an incomplete window
QUALIFY week + 42 <= max(week) OVER ()
