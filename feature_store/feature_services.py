"""
A feature service is the list of features that a model needs, with a name. Our model asks for
weekly_sales_v1 when it learns and when it predicts, so both times it gets the same.

Do you want to try other features? Create weekly_sales_v2 next to this one. The model in production
continues with its v1 until the new one is ready.
"""
from feast import FeatureService

from feature_views import first_guess, sales_history, weekly_calendar

weekly_sales_v1 = FeatureService(
    name="weekly_sales_v1",
    features=[
        first_guess,
        sales_history[["weeks_with_orders_13w", "bottle_price_13w"]],
        weekly_calendar[[
            "week_of_year",
            "holidays_this_week",
            "holidays_next_week",
            "holidays_last_week",
        ]],
    ],
    description="What our model needs to forecast the bottles of a customer, up to 8 weeks ahead",
    owner="Forecasting team",
)
