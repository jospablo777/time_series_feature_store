import polars as pl
from datetime import date
from utils.progress import report
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# No calendar of public holidays has them, and we sell liquor. They fall on the same day every year
DRINKING_HOLIDAYS = {
    "St. Patrick's Day": (3, 17),
    "Cinco de Mayo": (5, 5),
    "Halloween": (10, 31),
}


@transformer
def transform(holidays, *args, **kwargs):
    """
    Adds St. Patrick's Day, Cinco de Mayo and Halloween to every year of our calendar.

    New variables:
        drinking (Boolean): true for these three. The others stop the orders, and these ones empty
                            the shelves, so we need to tell them apart.

    Args:
        holidays (pl.DataFrame): the output from the upstream parent block.

    Returns:
        pl.DataFrame: all the holidays, by date.
    """
    years = holidays["date"].dt.year().unique()
    party = pl.DataFrame(
        [
            {"date": date(year, month, day), "name": name}
            for year in years
            for name, (month, day) in DRINKING_HOLIDAYS.items()
        ],
        schema=holidays.schema,
    )

    report(f"Adding {', '.join(DRINKING_HOLIDAYS)}.", **kwargs)
    return pl.concat([
        holidays.with_columns(drinking=pl.lit(False)),
        party.with_columns(drinking=pl.lit(True)),
    ]).sort("date")


@test
def test_no_repeated_dates(output, *args) -> None:
    """
    Two holidays on the same day would count twice in the features of that week.
    """
    repeated = output.filter(pl.col("date").is_duplicated())
    assert repeated.is_empty(), f"{len(repeated)} holidays share their date with another one"


@test
def test_three_parties_per_year(output, *args) -> None:
    """
    Each year has its three drinking holidays.
    """
    per_year = output.group_by(pl.col("date").dt.year().alias("year")).agg(pl.col("drinking").sum())
    wrong = per_year.filter(pl.col("drinking") != len(DRINKING_HOLIDAYS))
    assert wrong.is_empty(), f"These years miss a drinking holiday: {sorted(wrong['year'])}"
