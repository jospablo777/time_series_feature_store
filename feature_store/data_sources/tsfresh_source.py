from feast import FileSource

tsfresh_week_src  = FileSource(path=".../parquet/tsfresh_weekly.parquet",  timestamp_field="week_start")
tsfresh_month_src = FileSource(path=".../parquet/tsfresh_monthly.parquet", timestamp_field="month_start")