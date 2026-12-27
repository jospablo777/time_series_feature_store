import polars as pl
from datetime import timedelta
from utils.progress import report
if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@transformer
def transform(holidays, *args, **kwargs):
    """
    One row per week, with what the calendar says about it.

    With the sales we can only look back. The calendar is different: we already know that in 2027
    Thanksgiving falls on November 25. So here we can look at the weeks that come, and we have to,
    because our customers buy before the party.

    New variables:
        week (String): the Monday of the week, as text. It is the key we ask for in Feast.
        event_timestamp (Datetime): the day we knew all this. We say one year before.
        week_of_year (Int32): from 1 to 53.
        holidays_this_week, holidays_next_week, holidays_last_week (Int32): working days without
            orders. The bottles of those days are ordered a few days before, or after.
        long_weekend (Int32): 1 if the week ends in a weekend of three days or more.
        drinking_holidays_next_4w (Int32): St. Patrick's Day and company, in this week and the next
            three.

    Args:
        holidays (pl.DataFrame): the output from the upstream parent block.

    Returns:
        pl.DataFrame: the features of each week.
    """
    # We start on the second week and stop before the last month, so every week has its neighbors
    first = holidays["date"].min() + timedelta(days=7)
    last = holidays["date"].max() - timedelta(days=28)
    weeks = pl.DataFrame({
        "monday": pl.date_range(first, last, "1w", eager=True).dt.truncate("1w"),
    })

    # Our customers order from Monday to Friday (98.5% of the bottles), so a holiday that falls on a
    # Sunday changes nothing
    no_orders = holidays.filter(~pl.col("drinking") & (pl.col("date").dt.weekday() <= 5))
    closed_days = no_orders["date"].implode()
    parties = holidays.filter("drinking")["date"].implode()

    def holidays_between(dates, start, end):
        """
        Counts the holidays from the day number start to the day number end, both included. The
        Monday of the week is the day 0.
        """
        days = [pl.col("monday") + pl.duration(days=day) for day in range(start, end + 1)]
        return pl.sum_horizontal(day.is_in(dates) for day in days).cast(pl.Int32)

    report(f"Calculating the calendar of {len(weeks)} weeks.", **kwargs)
    return weeks.select(
        week=pl.col("monday").dt.to_string("%Y-%m-%d"),
        event_timestamp=pl.col("monday").dt.offset_by("-1y").cast(pl.Datetime("us")),
        week_of_year=pl.col("monday").dt.week().cast(pl.Int32),
        holidays_this_week=holidays_between(closed_days, 0, 4),
        holidays_next_week=holidays_between(closed_days, 7, 11),
        holidays_last_week=holidays_between(closed_days, -7, -3),
        # A holiday on this Friday or on the next Monday
        long_weekend=pl.max_horizontal(
            holidays_between(closed_days, 4, 4), holidays_between(closed_days, 7, 7)
        ),
        drinking_holidays_next_4w=holidays_between(parties, 0, 27),
    )


@test
def test_one_row_per_week(output, *args) -> None:
    """
    The weeks go one after another, without gaps or repetitions.
    """
    steps = output["week"].str.to_date().diff().drop_nulls().unique().to_list()
    assert steps == [timedelta(days=7)], f"Between two weeks there are {steps}"


@test
def test_thanksgiving(output, *args) -> None:
    """
    An example we can check on a calendar: Thanksgiving of 2026 was on Thursday, November 26.
    """
    week = output.row(by_predicate=pl.col("week") == "2026-11-23", named=True)
    before = output.row(by_predicate=pl.col("week") == "2026-11-16", named=True)
    assert week["holidays_this_week"] == 1, "The week of Thanksgiving has no holiday"
    assert before["holidays_next_week"] == 1, "The week before doesn't count the holiday of the next one"


@test
def test_st_patricks_day(output, *args) -> None:
    """
    St. Patrick's Day of 2026 was on Tuesday, March 17. Three weeks before we already see it, and a
    week after it is gone.
    """
    seen = {
        week: output.row(by_predicate=pl.col("week") == week, named=True)["drinking_holidays_next_4w"]
        for week in ("2026-02-16", "2026-02-23", "2026-03-16", "2026-03-23")
    }
    assert list(seen.values()) == [0, 1, 1, 0], f"Drinking holidays ahead: {seen}"
