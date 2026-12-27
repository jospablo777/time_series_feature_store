import polars as pl
from pathlib import Path
from utils.forecaster import wape
from utils.progress import report
if 'custom' not in globals():
    from mage_ai.data_preparation.decorators import custom
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@custom
def compare(file, *args, **kwargs):
    """
    Looks for our old forecasts and compares them with what happened.

    The exam says how good the model was with last year. This says how good it is with the weeks
    that nobody knew when we trained it, and it's how we notice that the model is getting old.

    The first time you run this pipeline there is nothing to compare. Come back when Iowa publishes
    the next month.

    Args:
        file (str): the forecast we have just written. We read the whole folder.

    Returns:
        pl.DataFrame: one row per forecast, with the weeks that have ended and the error.
    """
    keys = ["store_brand", "liquor_type", "week"]
    sales = pl.scan_parquet(kwargs["WEEKLY_SALES"]).select(
        *keys[:2], pl.col("week").dt.to_string("%Y-%m-%d"), "bottles"
    )
    compared = (
        pl.scan_parquet(Path(file).parent / "*.parquet")
        .join(sales, on=keys)
        .collect()
    )
    errors = pl.DataFrame(
        [
            {
                "known_until": known_until,
                "weeks": rows["week"].n_unique(),
                "first_guess": wape(rows["bottles"], rows["first_guess"]),
                "model": wape(rows["bottles"], rows["forecast"]),
            }
            for (known_until,), rows in compared.group_by("known_until", maintain_order=True)
        ],
        schema={
            "known_until": pl.Date, "weeks": pl.Int64,
            "first_guess": pl.Float64, "model": pl.Float64,
        },
    ).sort("known_until")

    if errors.is_empty():
        report("The weeks of our forecasts haven't ended yet, so there is nothing to compare.", **kwargs)
    for row in errors.iter_rows(named=True):
        report(
            f"With the sales until {row['known_until']} we missed {row['model']:.1f}% of the "
            f"bottles (weeks compared: {row['weeks']}).",
            **kwargs,
        )
    return errors


@test
def test_errors_are_numbers(errors, *args) -> None:
    """
    Each forecast that we can compare has an error. A week without sales in the whole state would
    divide by zero, and that is a problem of the data.
    """
    wrong = errors.filter(~pl.col("model").is_finite())["known_until"].to_list()
    assert not wrong, f"We couldn't calculate the error of these forecasts: {wrong}"
