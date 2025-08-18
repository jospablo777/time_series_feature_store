# feature_store/feature_services/forecast_services.py
from feast import FeatureService
from feature_views.calendar_views import calendar_monthly_fv, calendar_weekly_fv
from feature_views.tsfresh_views  import tsfresh_monthly_fv, tsfresh_weekly_fv

monthly_forecast_fs = FeatureService(
    name="monthly_forecast_fs",
    features=[calendar_monthly_fv, tsfresh_monthly_fv],
)

weekly_forecast_fs = FeatureService(
    name="weekly_forecast_fs",
    features=[calendar_weekly_fv, tsfresh_weekly_fv],
)
