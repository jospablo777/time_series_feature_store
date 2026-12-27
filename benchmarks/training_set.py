"""
The job that both versions of the project have in common: asking Feast for the training set, and
leaving it in a file.

compare_2025.py runs it in the folder feature_store of each version, with its own environment:

    python training_set.py now result.parquet
    python training_set.py 2025 result.parquet
"""
import shutil
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.dataset as ds
from feast import FeatureStore


def now():
    """
    This version: one question per customer, week and Monday, and a single call to Feast.
    """
    # Our dates are in UTC. Without this line, a Monday at midnight is a Sunday in America, and the
    # query doesn't find any customer.
    duckdb.sql("SET TimeZone = 'UTC'")
    questions = duckdb.sql("""
        WITH sales AS (
            FROM '../data/weekly_sales.parquet'
        ),
        mondays AS (
            SELECT unnest(generate_series(
                max(week) - INTERVAL 312 WEEKS, max(week), INTERVAL 4 WEEKS
            ))::DATE AS monday
            FROM sales
        ),
        customers AS (
            SELECT store_brand, liquor_type, event_timestamp::DATE AS monday
            FROM '../data/feature_store/offline/sales_history.parquet'
        )
        SELECT
            store_brand,
            liquor_type,
            strftime(week, '%Y-%m-%d') AS week,
            (week - monday) // 7 + 1 AS horizon,
            monday::TIMESTAMPTZ AS event_timestamp,
            bottles
        FROM mondays
        JOIN customers USING (monday)
        JOIN sales USING (store_brand, liquor_type)
        WHERE week BETWEEN monday AND monday + 49
    """).df()
    store = FeatureStore(repo_path=".")
    service = store.get_feature_service("weekly_sales_v1")
    return store.get_historical_features(entity_df=questions, features=service).to_df()


def version_2025():
    """
    The cells of our notebook of October 2025, skforecast_forecast.ipynb. It asked for one year at a
    time and left each piece in the disk, because the complete join didn't fit in the RAM.
    """
    store = FeatureStore(repo_path=".")
    service = store.get_feature_service("weekly_forecast_future_known_fs")
    customers = duckdb.sql("""
        SELECT DISTINCT store_brand, liquor_type
        FROM read_parquet('../data/features/calendar_weekly/**/*.parquet')
    """).df()
    weeks = pd.date_range("2012-01-01", "2024-12-30", freq="W-MON", tz="UTC")

    pieces = Path("../data/training_pieces").resolve()
    shutil.rmtree(pieces, ignore_errors=True)
    pieces.mkdir()
    by_year = ds.partitioning(pa.schema([pa.field("year", pa.int32())]), flavor="hive")
    for start in range(0, len(weeks), 52):
        dates = pd.DataFrame({"event_timestamp": weeks[start : start + 52]})
        questions = customers.merge(dates, how="cross")
        piece = store.get_historical_features(entity_df=questions, features=service).to_arrow()
        year = pc.cast(pc.year(piece["event_timestamp"]), pa.int32())
        ds.write_dataset(
            piece.append_column("year", year),
            base_dir=pieces,
            format="parquet",
            partitioning=by_year,
            basename_template=f"part-{start}-{{i}}.parquet",
            existing_data_behavior="overwrite_or_ignore",
        )
    return duckdb.sql(f"FROM read_parquet('{pieces}/year=*/*.parquet')").df()


if __name__ == "__main__":
    data = version_2025() if sys.argv[1] == "2025" else now()
    assert len(data), "The training set is empty"
    data.to_parquet(sys.argv[2])
    print(f"{len(data):,} rows and {data.shape[1]} columns")
