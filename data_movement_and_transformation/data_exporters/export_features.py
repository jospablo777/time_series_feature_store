import polars as pl
from pathlib import Path
from utils.progress import report
if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_exporter
def write_offline_store(sales_history, last_year_sales, weekly_calendar, *args, **kwargs):
    """
    Writes our three groups of features in the offline store.

    The name sounds big, but the offline store is a folder with Parquet files. It keeps the whole
    history of each feature, because to train a model we need to know what we knew on each date.

    Args:
        sales_history (pd.DataFrame): what each customer has been buying.
        last_year_sales (pd.DataFrame): what they bought in the same season of last year.
        weekly_calendar (pl.DataFrame): what the calendar says about each week.

    Returns:
        pl.DataFrame: one row per file, with its number of rows and the last date it knows about.
    """
    offline_store = Path(kwargs["OFFLINE_STORE"])
    offline_store.mkdir(parents=True, exist_ok=True)
    tables = {
        "sales_history": pl.from_pandas(sales_history),
        "last_year_sales": pl.from_pandas(last_year_sales),
        "weekly_calendar": weekly_calendar,
    }

    files = []
    for name, table in tables.items():
        path = offline_store / f"{name}.parquet"
        unfinished = path.with_suffix(".tmp")
        # Feast compares these dates with the date of each training row, in UTC. If we don't write
        # the time zone, each library supposes the one it likes.
        table = table.with_columns(pl.col("event_timestamp").dt.replace_time_zone("UTC"))
        table.sort("event_timestamp").write_parquet(unfinished)
        unfinished.replace(path)
        files.append({
            "file": str(path),
            "rows": len(table),
            "last_date": table["event_timestamp"].max(),
        })
        report(f"{len(table):,} rows in {path}.", **kwargs)
    return pl.DataFrame(files)


@test
def test_no_nulls(files, *args) -> None:
    """
    Only the price of a bottle can be missing: if you bought nothing in 13 weeks, you paid nothing.
    """
    for file in files["file"]:
        nulls = pl.read_parquet(file).null_count().row(0, named=True)
        nulls = {column: n for column, n in nulls.items() if n and column != "bottle_price_13w"}
        assert not nulls, f"{file} has null values: {nulls}"


@test
def test_one_value_per_date(files, *args) -> None:
    """
    Two values for the same customer on the same date, and Feast would have to choose one.
    """
    for file in files["file"]:
        data = pl.read_parquet(file)
        keys = [c for c in ("store_brand", "liquor_type", "week") if c in data.columns]
        repeated = data.select(*keys, "event_timestamp").is_duplicated().sum()
        assert repeated == 0, f"{file} has {repeated} rows with the same keys and date"
