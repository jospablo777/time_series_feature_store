from feast import FeatureView, Field
from feast.types import Int32, String
from entities import store_brand, liquor_type, month, week
from data_sources.calendar_sources import calendar_monthly_source, calendar_weekly_source

calendar_monthly_fv = FeatureView(
    name="calendar_monthly_fv",
    entities=[store_brand, liquor_type, month],
    ttl=None,
    schema=[
        Field(name="month_key",                      dtype=String),
        Field(name="n_holidays_per_month",           dtype=Int32),
        Field(name="n_weekends_per_month",           dtype=Int32),
        Field(name="length_of_long_weekend_month",   dtype=Int32),
        Field(name="n_long_weekend_month",           dtype=Int32),
        Field(name="month_sin",                      dtype=Int32),
        Field(name="month_cos",                      dtype=Int32),
    ],
    online=True,
    source=calendar_monthly_source,
    tags={"grain": "monthly", "family": "calendar"},
)

calendar_weekly_fv = FeatureView(
    name="calendar_weekly_fv",
    entities=[store_brand, liquor_type, week],
    ttl=None,
    schema=[
        Field(name="week_key",                    dtype=String),
        Field(name="n_holidays_per_week",         dtype=Int32),
        Field(name="length_of_long_weekend_week", dtype=Int32),
        Field(name="week_sin",                    dtype=Int32),
        Field(name="week_cos",                    dtype=Int32),
    ],
    online=True,
    source=calendar_weekly_source,
    tags={"grain": "weekly", "family": "calendar"},
)
