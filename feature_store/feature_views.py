"""
Our features, in groups. Each feature view joins the who (the entities), the where (the source) and
the what (the features), with a description that everybody can read in the catalog.
"""
from datetime import timedelta

import pandas as pd
from feast import FeatureView, Field
from feast.on_demand_feature_view import on_demand_feature_view
from feast.types import Float64, Int32

from data_sources import last_year_sales_source, sales_history_source, weekly_calendar_source
from entities import liquor_type, store_brand, week

sales_history = FeatureView(
    name="sales_history",
    entities=[store_brand, liquor_type],
    source=sales_history_source,
    # The ttl (time to live) says how old a value can be. Iowa publishes once a month, so our data
    # can be five weeks old and be fine. After 60 days something is broken, and we prefer a null
    # over a number from another season.
    ttl=timedelta(days=60),
    schema=[
        Field(name="bottles_last_week", dtype=Float64, description="Bottles of the last complete week"),
        Field(name="bottles_avg_4w", dtype=Float64, description="Bottles per week, average of 4 weeks"),
        Field(name="bottles_avg_13w", dtype=Float64, description="Bottles per week, average of 13 weeks"),
        Field(name="bottles_avg_52w", dtype=Float64, description="Bottles per week, average of 52 weeks"),
        Field(name="bottles_std_13w", dtype=Float64, description="Standard deviation of 13 weeks"),
        Field(name="weeks_with_orders_13w", dtype=Float64, description="Share of the last 13 weeks with orders, from 0 to 1"),
        Field(name="bottle_price_13w", dtype=Float64, description="Dollars per bottle in the last 13 weeks. Null if they bought nothing"),
    ],
    description="What each customer has been buying. It only has the weeks that already ended",
    owner="Forecasting team",
)

last_year_sales = FeatureView(
    name="last_year_sales",
    entities=[store_brand, liquor_type, week],
    source=last_year_sales_source,
    ttl=timedelta(days=366),
    schema=[
        Field(name="last_year_bottles", dtype=Float64, description="Bottles of the same week, 52 weeks before"),
        Field(name="last_year_avg_3w", dtype=Float64, description="Average of the 3 weeks around it"),
        Field(name="last_year_avg_13w", dtype=Float64, description="Average of the 13 weeks around it"),
    ],
    description="What each customer bought in the same season of last year",
    owner="Forecasting team",
)

weekly_calendar = FeatureView(
    name="weekly_calendar",
    entities=[week],
    source=weekly_calendar_source,
    ttl=timedelta(days=2 * 366),
    schema=[
        Field(name="week_of_year", dtype=Int32, description="Number of the week, from 1 to 53"),
        Field(name="holidays_this_week", dtype=Int32, description="Working days without orders"),
        Field(name="holidays_next_week", dtype=Int32, description="The same, for the next week"),
        Field(name="holidays_last_week", dtype=Int32, description="The same, for the week before"),
        Field(name="long_weekend", dtype=Int32, description="1 if the week ends in a long weekend"),
        Field(name="drinking_holidays_next_4w", dtype=Int32, description="St. Patrick's Day, Cinco de Mayo and Halloween, in this week and the next three"),
    ],
    description="What the calendar says about each week. We know it years before",
    owner="Forecasting team",
    tags={"known_in_advance": "true"},
)


# This one has no file. Feast calculates it when somebody asks, with the values it just read, and it
# uses this same function to train and to predict. In 2025 we would have written it twice.
@on_demand_feature_view(
    sources=[sales_history, last_year_sales],
    schema=[
        Field(name="first_guess", dtype=Float64, description="Bottles we expect, before asking any model"),
        Field(name="season", dtype=Float64, description="1.2 means that last year this week sold 20% more than the ones around it"),
        Field(name="last_week_vs_guess", dtype=Float64, description="Last week, divided by our first guess"),
        Field(name="avg_4w_vs_guess", dtype=Float64, description="Average of 4 weeks, divided by our first guess"),
        Field(name="avg_52w_vs_guess", dtype=Float64, description="Average of 52 weeks, divided by our first guess"),
        Field(name="std_vs_guess", dtype=Float64, description="Standard deviation of 13 weeks, divided by our first guess"),
        Field(name="last_year_vs_guess", dtype=Float64, description="The same week of last year, divided by our first guess"),
    ],
    description="What a person with a spreadsheet would say: like the last 13 weeks, with the season of last year",
    owner="Forecasting team",
)
def first_guess(inputs: pd.DataFrame) -> pd.DataFrame:
    # The inputs come with the names of the customers and the dates, and here we only need numbers. A
    # few weeks are negative, because the stores also return bottles, and we take them as zeros.
    sales = inputs[[
        "bottles_last_week", "bottles_avg_4w", "bottles_avg_13w", "bottles_avg_52w",
        "bottles_std_13w", "last_year_bottles", "last_year_avg_3w", "last_year_avg_13w",
    ]].clip(lower=0)

    # A small customer that goes from 1 bottle to 3 would have a season of 3. With two more bottles
    # on each side it is 1.67, and with thousands of bottles almost nothing changes. A new customer
    # has no last year, so it has no season.
    season = (sales["last_year_avg_3w"] + 2) / (sales["last_year_avg_13w"] + 2)
    season = season.fillna(1.0)

    # At least one bottle, because we are about to divide by it
    guess = (sales["bottles_avg_13w"] * season).clip(lower=1)

    # Hy-Vee buys thousands of bottles, and a small shop buys ten. Divided by our guess they look
    # alike: 1.3 means "30% more than expected" for both, and the model can learn from both.
    return pd.DataFrame({
        "first_guess": guess,
        "season": season,
        "last_week_vs_guess": sales["bottles_last_week"] / guess,
        "avg_4w_vs_guess": sales["bottles_avg_4w"] / guess,
        "avg_52w_vs_guess": sales["bottles_avg_52w"] / guess,
        "std_vs_guess": sales["bottles_std_13w"] / guess,
        "last_year_vs_guess": sales["last_year_bottles"] / guess,
    })
