import polars as pl
from datetime import timedelta
from pathlib import Path
from utils.progress import report
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_loader
def load_training_rows(*args, **kwargs):
    """
    Writes the questions our model will study, with their answers.

    Each row is a question like this one: on Monday, March 2, how many bottles of vodka will Hy-Vee
    buy in three weeks? The features come later. First we need to know what we ask, and when.

    We travel to one Monday of every four. The Mondays in between ask almost the same, and they would
    make the training four times longer.

    New variables:
        event_timestamp (Datetime): the day of the question. Feast will give us what we knew that day.
        horizon (Int64): how many weeks ahead we ask, from 1 to 8.
        bottles (Float64): the answer.

    Returns:
        pl.DataFrame: one row per customer, liquor type, Monday and week ahead.
    """
    keys = ["store_brand", "liquor_type"]
    sales = pl.read_parquet(kwargs["WEEKLY_SALES"]).select(*keys, "week", "bottles")
    history = pl.scan_parquet(Path(kwargs["OFFLINE_STORE"]) / "sales_history.parquet")

    # The last question is about our last week, so we count the Mondays from there, backwards
    last_monday = sales["week"].max()
    first_monday = last_monday - timedelta(weeks=52 * kwargs["YEARS_OF_HISTORY"])
    mondays = pl.date_range(first_monday, last_monday, interval="4w", eager=True)

    # We only ask about the customers that were buying that day
    customers = (
        history
        .select(*keys, "event_timestamp")
        .with_columns(monday=pl.col("event_timestamp").dt.date())
        .filter(pl.col("monday").is_in(mondays.implode()))
        .collect()
    )
    rows = (
        customers
        .join(pl.DataFrame({"horizon": range(1, kwargs["HORIZON"] + 1)}), how="cross")
        .with_columns(week=pl.col("monday") + pl.duration(weeks=pl.col("horizon") - 1))
        # This join also drops the questions about weeks that haven't ended
        .join(sales, on=[*keys, "week"])
        .select(
            *keys,
            pl.col("week").dt.to_string("%Y-%m-%d"),
            "horizon", "event_timestamp", "bottles",
        )
        .sort("event_timestamp", *keys, "horizon")
    )
    report(f"{len(rows):,} questions, asked on {rows['event_timestamp'].n_unique()} Mondays.", **kwargs)
    return rows


@test
def test_never_about_the_past(output, *args) -> None:
    """
    The week we ask about never ends before the day of the question.
    """
    late = output.filter(pl.col("week").str.to_date() < pl.col("event_timestamp").dt.date())
    assert late.is_empty(), f"{len(late)} questions are about weeks that were already over"


@test
def test_each_question_once(output, *args) -> None:
    """
    A repeated question would count twice in the training.
    """
    keys = ["store_brand", "liquor_type", "week", "event_timestamp"]
    repeated = output.select(keys).is_duplicated().sum()
    assert repeated == 0, f"{repeated} questions are repeated"
