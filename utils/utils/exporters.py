from pathlib import Path
from uuid import uuid4
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds

def save_partitioned_by_year(df: pd.DataFrame, base_dir: str, grain: str):
    """
    Save a features DataFrame into .../<base_dir>/<grain>/year=YYYY/*.parquet
    (Hive-style partitioning). Creates folders if needed.

    df must have a 'year' column (int).
    """
    base = Path(base_dir) / grain
    base.mkdir(parents=True, exist_ok=True)

    if "year" not in df.columns:
        raise ValueError("Expected a 'year' column in the features DataFrame.")

    # Write one or more parquet files per year partition.
    for y, part in df.groupby("year"):
        dest_dir = base / f"year={int(y)}"
        dest_dir.mkdir(parents=True, exist_ok=True)
        # keep 'year' inside files or drop it; your call. Keeping it is harmless.
        part.to_parquet(dest_dir / f"part-{uuid4().hex}.parquet",
                        engine="pyarrow", compression="snappy", index=False)


def save_partitioned_pyarrow(df: pd.DataFrame, base_dir: str, grain: str):
    base = Path(base_dir) / grain
    base.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(df, preserve_index=False)
    ds.write_dataset(
        table, base_dir=str(base), format="parquet",
        partitioning=ds.partitioning(flavor="hive"),
        partitioning_flavor="hive",  # ensures year=YYYY/
        existing_data_behavior="overwrite_or_ignore"
    )
