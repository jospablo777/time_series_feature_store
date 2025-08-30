from pathlib import Path
from feast import FileSource
from feast.data_format import ParquetFormat

# Resolve ../../../data/features from this file
_THIS = Path(__file__).resolve()
PROJECT_ROOT = _THIS.parents[1]           # feature_store/
DATA_FEATURES = (PROJECT_ROOT.parent / "data" / "features").resolve()

liquor_dummies_source = FileSource(
    name="liquor_dummies_source",
    path=str(DATA_FEATURES / "liquor_dummies"),  # points at the directory with year=YYYY/
    file_format=ParquetFormat(),
    timestamp_field="arbitrary_date",
    description="Dummy variables for the liquor types",
)

store_brand_dummies_source = FileSource(
    name="store_brand_dummies_source",
    path=str(DATA_FEATURES / "store_dummies"),  # points at the directory with year=YYYY/
    file_format=ParquetFormat(),
    timestamp_field="arbitrary_date",
    description="Dummy variables for the store brands",
)