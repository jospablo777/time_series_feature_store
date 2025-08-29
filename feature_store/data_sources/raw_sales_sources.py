from pathlib import Path
from feast import FileSource
from feast.data_format import ParquetFormat

# Resolve ../../../data/features from this file
_THIS = Path(__file__).resolve()
PROJECT_ROOT = _THIS.parents[1]           # feature_store/
DATA_FEATURES = (PROJECT_ROOT.parent / "data" / "features").resolve()

raw_sales_monthly_source = FileSource(
    name="raw_sales_monthly_source",
    path=str(DATA_FEATURES / "raw_sales_monthly"),  # points at the directory with year=YYYY/
    file_format=ParquetFormat(),
    timestamp_field="month_start",
    description="Sales + monthly grain",
)

raw_sales_weekly_source = FileSource(
    name="raw_sales_weekly_source",
    path=str(DATA_FEATURES / "raw_sales_weekly"),  # points at the directory with year=YYYY/
    file_format=ParquetFormat(),
    timestamp_field="week_start",
    description="Sales + weekly grain",
)