from pathlib import Path
from feast import FileSource
from feast.data_format import ParquetFormat

# Resolve ../../../data/features from this file
_THIS = Path(__file__).resolve()
PROJECT_ROOT = _THIS.parents[1]           # feature_store/
DATA_FEATURES = (PROJECT_ROOT.parent / "data" / "features").resolve()

tsfresh_monthly_source = FileSource(
    name="tsfresh_monthly_source",
    path=str(DATA_FEATURES / "tsfresh_monthly"),
    file_format=ParquetFormat(),
    timestamp_field="month_start",
    description="Rolling tsfresh features computed at monthly grain.",
)

tsfresh_weekly_source = FileSource(
    name="tsfresh_weekly_source",
    path=str(DATA_FEATURES / "tsfresh_weekly"),
    file_format=ParquetFormat(),
    timestamp_field="week_start",
    description="Rolling tsfresh features computed at weekly grain.",
)
