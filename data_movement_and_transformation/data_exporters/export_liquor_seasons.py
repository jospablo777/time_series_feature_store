import polars as pl
from utils.progress import report
if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_exporter
def export_liquor_seasons(data, *args, **kwargs):
    """
    Writes a table that a person can read: a row per liquor, and a column per month.

    Args:
        data (pl.DataFrame): the output from the upstream parent block.

    Returns:
        pl.DataFrame: the table, as it is in the file.
    """
    seasons = data.sort("month").pivot("month", index="liquor_type", values="season").sort("liquor_type")
    # write_csv replaces the file, so you can run this block as many times as you want
    seasons.write_csv(kwargs["SEASONS_FILE"])

    best = data.sort("season").tail(1).to_dicts()[0]
    report("The strongest season: {liquor_type} in month {month}, {season} times its average.".format(**best), **kwargs)
    return seasons


@test
def test_no_empty_cells(output, *args) -> None:
    """
    An empty cell means that a liquor has no sales in that month of any year.
    """
    empty = output.null_count().sum_horizontal().item()
    assert empty == 0, f"{empty} cells of the table are empty"
