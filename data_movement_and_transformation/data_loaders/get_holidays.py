import holidays
import polars as pl
from datetime import date
from utils.progress import report
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# Iowa has eleven public holidays, but we only care about the ones that stop the orders. We found
# them in the data: since 2012, these six fell 78 times on a working day, and on 72 of those days
# almost nobody ordered a bottle. On the other five (Lincoln's Birthday, for example) our customers
# order as usual.
STOP_THE_ORDERS = [
    "New Year's Day",
    "Memorial Day",
    "Independence Day",
    "Labor Day",
    "Thanksgiving Day",
    "Christmas Day",
]


@data_loader
def load_holidays(*args, **kwargs):
    """
    Calculates the holidays of Iowa, from the first year of our sales to two years from now.

    Memorial Day is the last Monday of May, and that will be true in 2040. A calendar follows
    rules, so we don't need to ask an API for it: the holidays library knows the rules of each
    country and state. That's one source less that can move, change or be down when we need it.

    Returns:
        pl.DataFrame: one row per holiday, with its date and its name.
    """
    years = range(kwargs["FIRST_YEAR"], date.today().year + 3)
    iowa = holidays.US(subdiv="IA", years=years)

    data = (
        pl.DataFrame(
            {"date": list(iowa.keys()), "name": list(iowa.values())},
            schema={"date": pl.Date, "name": pl.String},
        )
        .filter(pl.col("name").is_in(STOP_THE_ORDERS))
        .sort("date")
    )
    report(f"{len(data)} holidays between {years[0]} and {years[-1]}.", **kwargs)
    return data


@test
def test_six_per_year(output, *args) -> None:
    """
    If a new version of the library renames a holiday, we would lose it without an error.
    """
    per_year = output.group_by(pl.col("date").dt.year().alias("year")).len()
    wrong = per_year.filter(pl.col("len") != len(STOP_THE_ORDERS))
    assert wrong.is_empty(), f"These years don't have six holidays: {sorted(wrong['year'])}"


@test
def test_known_dates(output, *args) -> None:
    """
    Two dates we can check on a calendar: Thanksgiving is a Thursday, Memorial Day a Monday.
    """
    for name, weekday in (("Thanksgiving Day", 4), ("Memorial Day", 1)):
        found = output.filter(pl.col("name") == name)["date"].dt.weekday().unique().to_list()
        assert found == [weekday], f"{name} falls on these days of the week: {found}"
