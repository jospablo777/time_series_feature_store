-- One row per liquor type and month, with the bottles that Iowa sells on a normal day.
--
-- This is the first block of our example. MageML gives the query to DuckDB, and DuckDB reads our
-- Parquet files directly. The year and the month come from the names of the folders.

SELECT
    liquor_type,
    month,
    -- March has more days than February, so we compare the bottles per day
    sum(sales_bottles) / count(DISTINCT ordered_on) AS bottles_per_day
FROM read_parquet('{{ variables("TABLE_DIR") }}/*/*/*.parquet', hive_partitioning = true)
WHERE year BETWEEN {{ variables("FIRST_YEAR") }} AND {{ variables("LAST_YEAR") }}
GROUP BY ALL
ORDER BY ALL
