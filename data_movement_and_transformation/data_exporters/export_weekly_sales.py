import polars as pl
from pathlib import Path
from utils.progress import report
if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_exporter
def write_weekly_sales(data, *args, **kwargs):
    """
    Stores what each customer bought, week after week.

    These are not features. They are what really happened, and we need them twice: to train (this is
    what the model has to guess), and to check our forecasts when the week is over.

    Args:
        data (pd.DataFrame): the output from the upstream parent block.

    Returns:
        pl.DataFrame: the same rows, as they are in the file.
    """
    # A SQL block hands its result over as a pandas table. We continue with Polars
    data = pl.from_pandas(data).sort("store_brand", "liquor_type", "week")

    # We write to a temporary file, and replace() puts it in its place in a single step. If another
    # pipeline is reading, it finds the old file or the new one, complete in both cases.
    path = Path(kwargs["WEEKLY_SALES"])
    unfinished = path.with_suffix(".tmp")
    data.write_parquet(unfinished)
    unfinished.replace(path)

    report(f"{len(data):,} weeks of sales in {path}.", **kwargs)
    return pl.read_parquet(path)


@test
def test_no_missing_weeks(output, *args) -> None:
    """
    Each customer has all its weeks. Our averages count rows, so a missing week would make the
    average of 13 weeks look at 14.
    """
    gaps = (
        output
        .sort("store_brand", "liquor_type", "week")
        .with_columns(step=pl.col("week").diff().over("store_brand", "liquor_type"))
        .filter(pl.col("step").dt.total_days() != 7)
    )
    assert gaps.is_empty(), f"{len(gaps)} weeks don't come right after the previous one"


@test
def test_one_row_per_week(output, *args) -> None:
    """
    A repeated week would count its bottles twice.
    """
    repeated = output.select("store_brand", "liquor_type", "week").is_duplicated().sum()
    assert repeated == 0, f"{repeated} rows share their customer, liquor type and week"
