import polars as pl
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test
from utils.mage import json_safe_temporals, ensure_datetime


@transformer
def transform_time(data, *args, **kwargs):
    """
    Ingest data from the upstring parent block and creates new volume related variables. 

    New variables: 
        week_day (UInt32): week day (Monday = 1 and Sunday = 7).
        is_weekend (Boolean): true when the day of the week is Saturday or Sunday.
        quarter (UInt32): quarter of the year (Q1 = 1, Q2 = 2, ...).

    Args:
        data (pl.DataFrame): The output from the upstream parent block

    Returns:
        data (pl.DataFrame): a data frame with new variables added.
    """
    data = ensure_datetime(data)
    d  = pl.col("date")
    wd = d.dt.weekday()           # 0=Mon, ..., 6=Sun

    data = data.with_columns(
        week_day   = wd.cast(pl.UInt32),                  # keep the column
        is_weekend = (wd >= 5).fill_null(False),
        quarter    = d.dt.quarter().cast(pl.UInt32),
    )

    data = json_safe_temporals(data)

    print("Time-based features, computed.")
    return data


@test
def test_output(output, *args) -> None:
    """
    Test the output exists.
    """
    assert output is not None, 'The output is undefined'

@test
def test_week_day_output(output, *args) -> None:
    """
    Test the new week_day column.
    """
    assert output.get_column("week_day") is not None, 'The column week_day is undefined'
    assert output.get_column("week_day").dtype == pl.UInt32, "The new variable type doesn't match"

@test
def test_is_weekend_output(output, *args) -> None:
    """
    Test the new is_weekend column.
    """
    assert output.get_column("is_weekend") is not None, 'The column is_weekend is undefined'
    assert output.get_column("is_weekend").dtype == pl.Boolean, "The new variable type doesn't match"

@test
def test_quarter_output(output, *args) -> None:
    """
    Test the new quarter column.
    """
    assert output.get_column("quarter") is not None, 'The column quarter is undefined'
    assert output.get_column("quarter").dtype == pl.UInt32, "The new variable type doesn't match"