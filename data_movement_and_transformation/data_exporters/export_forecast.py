import polars as pl
from pathlib import Path
from utils.progress import report
if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_exporter
def export_data(data, *args, **kwargs):
    """
    Writes the forecast in a file with the date of its data.

    With new sales we write a new file, so we keep all our old forecasts. If we run the pipeline
    twice with the same sales, the second run replaces the file of the first one.

    Args:
        data (pd.DataFrame): the output from the upstream parent block.

    Returns:
        str: the file.
    """
    forecast = (
        pl.from_pandas(data)
        .with_columns(pl.col("known_until").dt.date())
        .sort("store_brand", "liquor_type", "week")
    )
    folder = Path(kwargs["FORECASTS"]).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / f"{forecast['known_until'].max()}.parquet"

    # If somebody stops the pipeline while it writes, the file with the final name stays complete
    unfinished = file.with_suffix(".tmp")
    forecast.write_parquet(unfinished)
    unfinished.rename(file)

    report(f"{len(forecast):,} forecasts in {file.name}.", **kwargs)
    return str(file)


@test
def test_file_is_complete(file, *args) -> None:
    """
    We can read the file, and each customer has its weeks.
    """
    rows = pl.read_parquet(file)
    weeks = rows.group_by("store_brand", "liquor_type").len()["len"].unique().to_list()
    assert len(weeks) == 1, f"Some customers have more weeks than others: {weeks}"
