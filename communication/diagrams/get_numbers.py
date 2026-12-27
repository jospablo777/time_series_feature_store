"""
Takes from our pipelines the numbers that the charts of the tutorial show.

    cd data_movement_and_transformation
    uv run python ../communication/diagrams/get_numbers.py

The numbers go to small CSV files, and draw.py reads them. That way you can draw the charts again
without the 35 million rows. Run the four pipelines before this script.
"""
from datetime import timedelta
from pathlib import Path
from statistics import median

import holidays
import polars as pl
from mage_ai.data_preparation.variable_manager import get_variable

OUTPUT = Path(__file__).parent / "chart_data"
DATA = Path(__file__).parents[2] / "data"
SALES = DATA / "iowa_liquor_sales"
CUSTOMER = {"store_brand": "Fareway", "liquor_type": "Cream"}


def save(name, table):
    table.write_csv(OUTPUT / f"{name}.csv", float_precision=4)
    print(f"{name}.csv: {len(table)} rows")


def season():
    """
    How each type of liquor moves along the year. 1 is the average week of its year. We take five
    complete years, and we smooth each week with its two neighbors.
    """
    weeks = pl.read_parquet(DATA / "weekly_sales.parquet").with_columns(
        year=pl.col("week").dt.iso_year(), number=pl.col("week").dt.week()
    )
    return (
        weeks
        .filter(pl.col("year").is_between(2021, 2025) & (pl.col("number") <= 52))
        .group_by("liquor_type", "year", "number")
        .agg(pl.col("bottles").sum())
        .with_columns(level=pl.col("bottles") / pl.col("bottles").mean().over("liquor_type", "year"))
        .group_by("liquor_type", "number")
        .agg(pl.col("level").mean())
        .sort("liquor_type", "number")
        .with_columns(
            level=pl.col("level")
            .rolling_mean(3, center=True, min_samples=2)
            .over("liquor_type")
        )
    )


def holidays_effect():
    """
    The bottles ordered on each holiday of Iowa that fell on a working day, compared with a normal
    day. A normal day is the median of the same day of the week, in the four weeks before and the
    four after.
    """
    days = (
        pl.scan_parquet(SALES / "*/*/*.parquet", hive_partitioning=False)
        .group_by(day=pl.col("ordered_on").cast(pl.Date))
        .agg(pl.col("sales_bottles").sum())
        .collect()
    )
    bottles = dict(days.iter_rows())
    rows = []
    for day, name in holidays.US(subdiv="IA", observed=False, years=range(2012, max(bottles).year + 1)).items():
        neighbors = [day + timedelta(weeks=week) for week in (-4, -3, -2, -1, 1, 2, 3, 4)]
        neighbors = [bottles.get(other, 0) for other in neighbors if min(bottles) <= other <= max(bottles)]
        if day.weekday() > 4 or not min(bottles) <= day <= max(bottles):
            continue
        # Until 2016 there were almost no orders on Fridays, so a holiday on a Friday changed nothing
        # and we have nothing to compare it with
        normal = median(neighbors)
        if normal > 10_000:
            rows.append((name, day, bottles.get(day, 0) / normal))
    return pl.DataFrame(rows, schema=["holiday", "day", "level"], orient="row").sort("holiday", "day")


def exam():
    return pl.from_pandas(get_variable("train_weekly_sales", "evaluate_model", "output_0"))


def errors(answers):
    """
    How many bottles we miss for each 100, by the number of weeks ahead.
    """
    methods = pl.col("last_week", "first_guess", "model")
    return (
        answers
        .group_by("horizon")
        .agg((methods - pl.col("bottles")).abs().sum() / pl.col("bottles").sum() * 100)
        .sort("horizon")
    )


def year_of_exam(answers):
    """
    All the customers together, week by week: what they bought and what we said. We asked every four
    weeks, so with the first four weeks of each forecast we cover the whole year once.
    """
    return (
        answers
        .filter(pl.col("horizon") <= 4)
        .group_by("week")
        .agg(pl.col("bottles", "model", "first_guess").sum())
        .sort("week")
    )


def sizes(answers):
    """
    How many questions come from small customers, and how many bottles they buy.
    """
    group = (
        pl.when(pl.col("first_guess") < 50).then(pl.lit("fewer than 50"))
        .when(pl.col("first_guess") < 1000).then(pl.lit("50 to 1,000"))
        .otherwise(pl.lit("more than 1,000"))
    )
    return (
        answers
        .group_by(size=group)
        .agg(questions=pl.len(), bottles=pl.col("bottles").sum())
        .with_columns(pl.col("questions", "bottles") / pl.col("questions", "bottles").sum())
        .sort("bottles")
    )


def example():
    """
    Our example: the cream liqueurs of Fareway in the last two years, and the forecast.
    """
    this_one = [pl.col(name) == value for name, value in CUSTOMER.items()]
    sales = pl.read_parquet(DATA / "weekly_sales.parquet").filter(this_one)
    last_file = max((DATA / "forecasts").glob("*.parquet"))
    forecast = pl.read_parquet(last_file).filter(this_one).with_columns(pl.col("week").str.to_date())
    return (
        sales
        .select("week", "bottles")
        .join(forecast.select("week", "first_guess", "forecast"), on="week", how="full", coalesce=True)
        .sort("week")
        .tail(112)
    )


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)
    answers = exam()
    save("season", season())
    save("holidays", holidays_effect())
    save("errors", errors(answers))
    save("exam", year_of_exam(answers))
    save("sizes", sizes(answers))
    save("example", example())
