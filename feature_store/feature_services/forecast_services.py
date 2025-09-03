from feast import FeatureService
from feature_views.calendar_views import calendar_monthly_fv, calendar_weekly_fv
from feature_views.tsfresh_views  import tsfresh_monthly_fv, tsfresh_weekly_fv
from feature_views.raw_sales_views  import (raw_sales_monthly_fv, 
                                            raw_sales_weekly_fv, 
                                            total_sales_by_store_monthly_fv, 
                                            total_sales_by_store_weekly_fv, 
                                            total_sales_by_liquor_monthly_fv, 
                                            total_sales_by_liquor_weekly_fv)
from feature_views.dummies_views import liquor_type_dummies_fv, store_brand_dummies_fv

monthly_forecast_full_fs = FeatureService(
    name="monthly_forecast_full_fs",
    features=[calendar_monthly_fv, 
              tsfresh_monthly_fv, 
              raw_sales_monthly_fv, 
              total_sales_by_store_monthly_fv, 
              total_sales_by_liquor_monthly_fv, 
              liquor_type_dummies_fv, 
              store_brand_dummies_fv],
)

weekly_forecast_full_fs = FeatureService(
    name="weekly_forecast_full_fs",
    features=[calendar_weekly_fv, 
              tsfresh_weekly_fv, 
              raw_sales_weekly_fv, 
              total_sales_by_store_weekly_fv, 
              total_sales_by_liquor_weekly_fv, 
              liquor_type_dummies_fv, 
              store_brand_dummies_fv],
)

CALENDAR_WEEKLY_FEATURES = [
    "n_holidays_per_week",
    "length_of_long_weekend_week",
    "week_sin",
    "week_cos",
    "month_sin",
    "month_cos",
    "is_january",
    "is_february",
    "is_march",
    "is_april",
    "is_may",
    "is_june",
    "is_july",
    "is_august",
    "is_september",
    "is_october",
    "is_november",
    "is_december",
]

weekly_forecast_future_known_fs = FeatureService(
    name="weekly_forecast_future_known_fs",
    features= [liquor_type_dummies_fv, 
               store_brand_dummies_fv,
               calendar_weekly_fv[CALENDAR_WEEKLY_FEATURES],
               raw_sales_weekly_fv[['sale_bottles_w', 'unique_id']] # "Label", serie we want to forecast
               ],
)

weekly_forecast_future_known_prediction_fs = FeatureService(
    name="weekly_forecast_future_known_prediction_fs",
    features= [liquor_type_dummies_fv, 
               store_brand_dummies_fv,
               calendar_weekly_fv[CALENDAR_WEEKLY_FEATURES],
               raw_sales_weekly_fv[['unique_id']] # We exclude the label, but keep the ID for easiness
               ]
)