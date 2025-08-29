from datetime import timedelta
from feast import FeatureView, Field
from feast.types import Int32, String, Bool
from entities import store_brand, liquor_type
from data_sources.calendar_sources import calendar_monthly_source, calendar_weekly_source



calendar_monthly_fv = FeatureView(
    name="calendar_monthly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365*15),
    schema=[
        Field(name="n_holidays_per_month",           dtype=Int32),
        Field(name="n_weekends_per_month",           dtype=Int32),
        Field(name="length_of_long_weekend_month",   dtype=Int32),
        Field(name="n_long_weekend_month",           dtype=Int32),
        Field(name="month_sin",                      dtype=Int32),
        Field(name="month_cos",                      dtype=Int32),
        Field(name="month",                          dtype=String),
        Field(name="is_january",                     dtype=Bool),
        Field(name="is_february",                    dtype=Bool),
        Field(name="is_march",                       dtype=Bool),
        Field(name="is_april",                       dtype=Bool),
        Field(name="is_may",                         dtype=Bool),
        Field(name="is_june",                        dtype=Bool),
        Field(name="is_july",                        dtype=Bool),
        Field(name="is_august",                      dtype=Bool),
        Field(name="is_september",                   dtype=Bool),
        Field(name="is_october",                     dtype=Bool),
        Field(name="is_november",                    dtype=Bool), 
        Field(name="is_december",                    dtype=Bool),  
    ],
    online=True,
    source=calendar_monthly_source,
    tags={"grain": "monthly", "family": "calendar"},
)

calendar_weekly_fv = FeatureView(
    name="calendar_weekly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365*15),
    schema=[
        Field(name="n_holidays_per_week",         dtype=Int32),
        Field(name="length_of_long_weekend_week", dtype=Int32),
        Field(name="week_sin",                    dtype=Int32),
        Field(name="week_cos",                    dtype=Int32),
        Field(name="month_sin",                   dtype=Int32),
        Field(name="month_cos",                   dtype=Int32),
        Field(name="month",                       dtype=String),
        Field(name="is_january",                  dtype=Bool),
        Field(name="is_february",                 dtype=Bool),
        Field(name="is_march",                    dtype=Bool),
        Field(name="is_april",                    dtype=Bool),
        Field(name="is_may",                      dtype=Bool),
        Field(name="is_june",                     dtype=Bool),
        Field(name="is_july",                     dtype=Bool),
        Field(name="is_august",                   dtype=Bool),
        Field(name="is_september",                dtype=Bool),
        Field(name="is_october",                  dtype=Bool),
        Field(name="is_november",                 dtype=Bool), 
        Field(name="is_december",                 dtype=Bool),  
    ],
    online=True,
    source=calendar_weekly_source,
    tags={"grain": "weekly", "family": "calendar"},
)
