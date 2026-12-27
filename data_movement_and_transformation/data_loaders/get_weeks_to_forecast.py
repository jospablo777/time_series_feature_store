import polars as pl
from pathlib import Path
from utils.progress import report
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_loader
def load_weeks(*args, **kwargs):
    """
    Lists what we have to forecast: each customer, each type of liquor, and the weeks that come
    after our last complete week.

    Eight weeks sounds like a lot, but Iowa publishes the sales of a month when the month is over.
    The day before the next update our data is five weeks old, and with eight weeks we can still
    see three.

    New variables:
        horizon (Int64): 1 for the first week after our data, 2 for the next one...

    Returns:
        pl.DataFrame: one row per customer, liquor type and week.
    """
    history = pl.scan_parquet(Path(kwargs["OFFLINE_STORE"]) / "sales_history.parquet")

    # The customers without sales in a whole year have no row on the last date, so they stay out
    customers = (
        history
        .filter(pl.col("event_timestamp") == pl.col("event_timestamp").max())
        .select("store_brand", "liquor_type", "event_timestamp")
        .collect()
    )
    weeks = (
        customers
        .join(pl.DataFrame({"horizon": range(1, kwargs["HORIZON"] + 1)}), how="cross")
        .with_columns(
            week=(pl.col("event_timestamp") + pl.duration(weeks=pl.col("horizon") - 1))
            .dt.to_string("%Y-%m-%d")
        )
        .select("store_brand", "liquor_type", "week", "horizon", "event_timestamp")
    )
    report(
        f"{len(customers)} series, from the week of {weeks['week'].min()} to the week of "
        f"{weeks['week'].max()}.",
        **kwargs,
    )
    return weeks


@test
def test_all_have_the_same_weeks(output, *args) -> None:
    """
    Every customer has the same number of weeks to forecast.
    """
    per_series = output.group_by("store_brand", "liquor_type").len()["len"].unique()
    assert len(per_series) == 1, f"Some customers have more weeks than others: {per_series.to_list()}"
