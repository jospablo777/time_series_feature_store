import polars as pl
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def compute_season(data, *args, **kwargs):
    """
    Compares each month with the average month of its liquor.

    Iowa buys around 19 bottles of whisky for each one of gin, so we can't compare their bottles.
    Their seasons are easy to compare: 1.7 means "70% more than an average month" for both.

    Args:
        data (pd.DataFrame): the output from the upstream parent block.

    Returns:
        pl.DataFrame: the same rows, with the column season.
    """
    # A SQL block hands its result over as a pandas table. We continue with Polars
    months = pl.from_pandas(data)
    average_month = pl.col("bottles_per_day").mean().over("liquor_type")
    return months.with_columns(season=(pl.col("bottles_per_day") / average_month).round(2))


@test
def test_twelve_months(output, *args) -> None:
    """
    With a missing month, the average of the liquor would come from the other eleven.
    """
    months = output.group_by("liquor_type").agg(pl.col("month").n_unique())
    incomplete = months.filter(pl.col("month") != 12)["liquor_type"].to_list()
    assert not incomplete, f"These liquors don't have their twelve months: {incomplete}"


@test
def test_an_average_month_is_one(output, *args) -> None:
    """
    We divide by the average, so the seasons of a liquor have an average of 1.
    """
    averages = output.group_by("liquor_type").agg(pl.col("season").mean())
    wrong = averages.filter((pl.col("season") - 1).abs() > 0.01)
    assert wrong.is_empty(), f"The seasons of {wrong['liquor_type'].to_list()} don't have an average of 1"
