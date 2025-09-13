from datetime import timedelta
from feast import FeatureView, Field
from feast.types import Int32, Float32, String, Bool
from entities import store_brand, liquor_type
from data_sources.calendar_sources import calendar_monthly_source, calendar_weekly_source



calendar_monthly_fv = FeatureView(
    name="calendar_monthly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365 * 15),
    # FeatureView-level metadata 
    description=(
        "Future-known monthly calendar signals (per entity), used for forecasting "
        "and seasonality modeling. Deterministic from date. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "grain": "monthly",
        "family": "calendar",
        "scope": "future_known",
        "sensitivity": "public",
        "domain": "demand_forecasting",
        "timezone": "America/Costa_Rica",
        "calendar_system": "gregorian",
    },

    # Feature-level schema with metadata
    schema=[
        Field(
            name="n_holidays_per_month", dtype=Int32,
            description="Number of holidays in the month for the configured calendar.",
            tags={"unit": "count", "null_policy": "0", "source": "calendar_holidays"}
        ),
        Field(
            name="n_weekends_per_month", dtype=Int32,
            description="Number of weekend days (Sat/Sun) in the month.",
            tags={"unit": "count", "null_policy": "0"}
        ),
        Field(
            name="length_of_long_weekend_month", dtype=Int32,
            description="Length (days) of the longest long-weekend in the month.",
            tags={"unit": "days", "null_policy": "0"}
        ),
        Field(
            name="n_long_weekend_month", dtype=Int32,
            description="How many long-weekends occur in the month.",
            tags={"unit": "count", "null_policy": "0"}
        ),

        # Cyclical encodings are usually floats in [-1, 1]
        Field(
            name="month_sin", dtype=Float32,
            description="Cyclical encoding of month: sin(2π * month_idx / 12).",
            tags={"encoding": "cyclical", "range": "[-1,1]", "formula": "sin", "known_in_advance": "true"}
        ),
        Field(
            name="month_cos", dtype=Float32,
            description="Cyclical encoding of month: cos(2π * month_idx / 12).",
            tags={"encoding": "cyclical", "range": "[-1,1]", "formula": "cos", "known_in_advance": "true"}
        ),

        Field(
            name="month", dtype=String,
            description="Month label for the timestamp (e.g., 'January', 'February').",
            tags={"allowed_values": "January..December", "role": "label"}
        ),

        # One-hot month flags
        Field(name="is_january",   dtype=Bool, description="1 if month == January, else 0.",   tags={"role": "one_hot"}),
        Field(name="is_february",  dtype=Bool, description="1 if month == February, else 0.",  tags={"role": "one_hot"}),
        Field(name="is_march",     dtype=Bool, description="1 if month == March, else 0.",     tags={"role": "one_hot"}),
        Field(name="is_april",     dtype=Bool, description="1 if month == April, else 0.",     tags={"role": "one_hot"}),
        Field(name="is_may",       dtype=Bool, description="1 if month == May, else 0.",       tags={"role": "one_hot"}),
        Field(name="is_june",      dtype=Bool, description="1 if month == June, else 0.",      tags={"role": "one_hot"}),
        Field(name="is_july",      dtype=Bool, description="1 if month == July, else 0.",      tags={"role": "one_hot"}),
        Field(name="is_august",    dtype=Bool, description="1 if month == August, else 0.",    tags={"role": "one_hot"}),
        Field(name="is_september", dtype=Bool, description="1 if month == September, else 0.", tags={"role": "one_hot"}),
        Field(name="is_october",   dtype=Bool, description="1 if month == October, else 0.",   tags={"role": "one_hot"}),
        Field(name="is_november",  dtype=Bool, description="1 if month == November, else 0.",  tags={"role": "one_hot"}),
        Field(name="is_december",  dtype=Bool, description="1 if month == December, else 0.",  tags={"role": "one_hot"}),
    ],
    online=True,
    source=calendar_monthly_source,
)

calendar_weekly_fv = FeatureView(
    name="calendar_weekly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365 * 15),

    # FeatureView-level metadata 
    description=(
        "Future-known weekly calendar signals (per entity), used for forecasting "
        "and seasonality modeling. Monday-anchored weeks. Deterministic from date. No personally identifiable information (PII)."
    ),
    owner="Forecasting team | jospablo777@gmail.com",
    tags={
        "grain": "weekly",
        "family": "calendar",
        "scope": "future_known",
        "sensitivity": "public",
        "domain": "demand_forecasting",
        "timezone": "America/Costa_Rica",
        "calendar_system": "gregorian",
        "anchor": "W-MON",
    },

    # Feature-level schema with metadata
    schema=[
        Field(
            name="n_holidays_per_week", dtype=Int32,
            description="Number of holidays in the week for the configured calendar.",
            tags={"unit": "count", "null_policy": "0", "source": "calendar_holidays"}
        ),
        Field(
            name="length_of_long_weekend_week", dtype=Int32,
            description="Length (days) of the longest long-weekend within the week window.",
            tags={"unit": "days", "null_policy": "0"}
        ),

        # Cyclical encodings are floats in [-1, 1]
        Field(
            name="week_sin", dtype=Float32,
            description="Cyclical encoding of week-of-year: sin(2π * week_idx / 52).",
            tags={"encoding": "cyclical", "range": "[-1,1]", "formula": "sin", "known_in_advance": "true"}
        ),
        Field(
            name="week_cos", dtype=Float32,
            description="Cyclical encoding of week-of-year: cos(2π * week_idx / 52).",
            tags={"encoding": "cyclical", "range": "[-1,1]", "formula": "cos", "known_in_advance": "true"}
        ),
        Field(
            name="month_sin", dtype=Float32,
            description="Monthly cycle for the week's anchor date: sin(2π * month_idx / 12).",
            tags={"encoding": "cyclical", "range": "[-1,1]", "formula": "sin", "known_in_advance": "true"}
        ),
        Field(
            name="month_cos", dtype=Float32,
            description="Monthly cycle for the week's anchor date: cos(2π * month_idx / 12).",
            tags={"encoding": "cyclical", "range": "[-1,1]", "formula": "cos", "known_in_advance": "true"}
        ),

        Field(
            name="month", dtype=String,
            description="Month label for the week's anchor date (e.g., 'January').",
            tags={"allowed_values": "January..December", "role": "label"}
        ),

        # One-hot month flags
        Field(name="is_january",   dtype=Bool, description="1 if month == January, else 0.",   tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_february",  dtype=Bool, description="1 if month == February, else 0.",  tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_march",     dtype=Bool, description="1 if month == March, else 0.",     tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_april",     dtype=Bool, description="1 if month == April, else 0.",     tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_may",       dtype=Bool, description="1 if month == May, else 0.",       tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_june",      dtype=Bool, description="1 if month == June, else 0.",      tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_july",      dtype=Bool, description="1 if month == July, else 0.",      tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_august",    dtype=Bool, description="1 if month == August, else 0.",    tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_september", dtype=Bool, description="1 if month == September, else 0.", tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_october",   dtype=Bool, description="1 if month == October, else 0.",   tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_november",  dtype=Bool, description="1 if month == November, else 0.",  tags={"role": "one_hot", "known_in_advance": "true"}),
        Field(name="is_december",  dtype=Bool, description="1 if month == December, else 0.",  tags={"role": "one_hot", "known_in_advance": "true"}),
    ],
    online=True,
    source=calendar_weekly_source,
)

