from pathlib import Path
from feast import FileSource
from feast.data_format import ParquetFormat

# Resolve ../../../data/features from this file
_THIS = Path(__file__).resolve()
PROJECT_ROOT = _THIS.parents[1]           # feature_store/
DATA_FEATURES = (PROJECT_ROOT.parent / "data" / "features").resolve()

calendar_monthly_source = FileSource(
    name="calendar_monthly_source",
    path=str(DATA_FEATURES / "calendar_monthly"),  # points at the directory with year=YYYY/
    file_format=ParquetFormat(),
    timestamp_field="month_start",
    description="Calendar + monthly grain (n_holidays_per_month, n_weekends_per_month, long-weekend features, etc.)",
)

calendar_weekly_source = FileSource(
    name="calendar_weekly_source",
    path=str(DATA_FEATURES / "calendar_weekly"),
    file_format=ParquetFormat(),
    timestamp_field="week_start",
    description="Calendar + weekly grain (n_holidays_per_week, length_of_long_weekend_week).",
)
