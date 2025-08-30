from pathlib import Path
import pandas as pd
from feast import FeatureView, Field
from feast.types import Int64, Float64, Bool, String
from datetime import timedelta

from entities import store_brand, liquor_type
from data_sources.tsfresh_sources import tsfresh_monthly_source, tsfresh_weekly_source

# Where the Parquet partitions live (same resolution as in sources.py)
DATA_FEATURES = Path(__file__).resolve().parents[1].parent / "data" / "features"

def _infer_fields(parquet_dir: Path, timestamp_col: str, exclude: set[str]) -> list[Field]:
    sample = next(parquet_dir.rglob("*.parquet"))
    df = pd.read_parquet(sample)
    fields: list[Field] = []
    for c in df.columns:
        if c in exclude or c == timestamp_col:
            continue
        dt = df[c].dtype
        if pd.api.types.is_bool_dtype(dt):
            fields.append(Field(name=c, dtype=Bool))
        elif pd.api.types.is_integer_dtype(dt):
            fields.append(Field(name=c, dtype=Int64))
        elif pd.api.types.is_float_dtype(dt):
            fields.append(Field(name=c, dtype=Float64))
        elif pd.api.types.is_string_dtype(dt):
            fields.append(Field(name=c, dtype=String))
    return fields

# MONTHLY tsfresh
_tsfresh_monthly_fields = _infer_fields(
    DATA_FEATURES / "tsfresh_monthly",
    timestamp_col="month_start",
    exclude={"store_brand", "liquor_type", "year"},   # keys/partitions
)
tsfresh_monthly_fv = FeatureView(
    name="tsfresh_monthly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365*15),
    schema=_tsfresh_monthly_fields,
    online=False,
    source=tsfresh_monthly_source,
    tags={"grain": "monthly", "family": "tsfresh"},
)

# WEEKLY tsfresh
_tsfresh_weekly_fields = _infer_fields(
    DATA_FEATURES / "tsfresh_weekly",
    timestamp_col="week_start",
    exclude={"store_brand", "liquor_type", "year"},
)
tsfresh_weekly_fv = FeatureView(
    name="tsfresh_weekly_fv",
    entities=[store_brand, liquor_type],
    ttl=timedelta(days=365*15),
    schema=_tsfresh_weekly_fields,
    online=False,
    source=tsfresh_weekly_source,
    tags={"grain": "weekly", "family": "tsfresh"},
)
