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
