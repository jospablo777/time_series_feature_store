from __future__ import annotations
from mage_ai.io.file import FileIO
from pathlib import Path
from uuid import uuid4
from typing import Iterable
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.fs as pafs

def save_partitioned_by_year(
    df: pd.DataFrame,
    base_dir: str,
    grain: str,
    filename: str = "data.parquet",
    drop_year_in_file: bool = True,
    verbose: bool = True,
) -> list[str]:
    """
    Save df into <base_dir>/<grain>/year=YYYY/<filename> using Mage's FileIO.

    Parameters
    ----------
    df : DataFrame (must contain a 'year' column)
    base_dir : base folder (e.g., '../data/features')
    grain : subfolder (e.g., 'tsfresh_monthly')
    filename : file name inside each partition (default 'data.parquet')
    drop_year_in_file : drop the 'year' column inside the file (Hive-style)
    verbose : pass-through to FileIO(verbose=...)

    Returns
    -------
    list[str] : absolute file paths written
    """
    if "year" not in df.columns:
        raise ValueError("Expected a 'year' column in the features DataFrame.")

    df = df.copy()
    df["year"] = df["year"].astype("int32")  # avoid 'year=2018.0' folders

    root = Path(base_dir).expanduser().resolve() / grain
    root.mkdir(parents=True, exist_ok=True)

    written: list[str] = []

    # (Global) index doesn’t matter anymore
    for y, part in df.groupby("year", sort=True):
        dest_dir = root / f"year={int(y)}"
        dest_dir.mkdir(parents=True, exist_ok=True)

        out_df = part.drop(columns=["year"]) if drop_year_in_file else part
        out_df = out_df.reset_index(drop=True)  # <- crucial

        dest_path = dest_dir / filename

        # Prefer writing WITHOUT index
        try:
            # If FileIO supports it in your version:
            FileIO(verbose=verbose).export(out_df, str(dest_path),
                                           format="parquet", index=False)
        except TypeError:
            # Fallback: use pandas directly
            out_df.to_parquet(dest_path, engine="pyarrow", index=False)

        written.append(str(dest_path))

    return written

# TODO: Check possible bug. When re-running the pipeline, the changes are not reflected in the data
def save_partitioned_pyarrow(
    df: pd.DataFrame,
    base_dir: str | Path,
    grain: str,
    partition_col: str | Iterable[str] = "year",
    existing: str = "overwrite",   # 'delete_matching' | 'overwrite_or_ignore' | 'error' | 'overwrite' (custom)
) -> str:
    """
    Write <base>/<grain>/<col>=<val>/... in Hive layout using PyArrow, without index.
    """
    base = Path(base_dir).expanduser().resolve() / grain
    base.mkdir(parents=True, exist_ok=True)

    # Normalize & validate partition columns
    part_cols = [partition_col] if isinstance(partition_col, (str, bytes)) else list(partition_col)
    if not part_cols:
        raise ValueError("partition_col must be a column name or non-empty list.")
    missing = [c for c in part_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing partition column(s): {missing}")
    for c in part_cols:
        if df[c].isna().any():
            raise ValueError(f"Partition column '{c}' contains NaNs.")

    # Stabilize partition dtypes for clean Hive paths
    df2 = df.drop(columns="__index_level_0__", errors="ignore").copy()
    if "year" in part_cols:
        df2["year"] = pd.to_numeric(df2["year"], errors="raise").astype("int32")
    for c in part_cols:
        if pd.api.types.is_categorical_dtype(df2[c]):
            df2[c] = df2[c].astype("string")
        elif df2[c].dtype == "object":
            df2[c] = df2[c].astype("string")

    # Arrow table (no pandas index)
    table = pa.Table.from_pandas(df2, preserve_index=False)

    # Partitioning schema from actual dtypes (supports multi-column)
    fields = [pa.field(c, table.schema.field(c).type) for c in part_cols]
    part_schema = pa.schema(fields)

    # Custom full overwrite: wipe directory, then write
    write_mode = existing
    if existing == "overwrite":
        fs, base_path = pafs.FileSystem.from_uri(str(base))
        try:
            fs.delete_dir_contents(base_path)
        except FileNotFoundError:
            pass
        write_mode = "overwrite_or_ignore"

    ds.write_dataset(
        table,
        str(base),
        format="parquet",
        partitioning=ds.partitioning(part_schema, flavor="hive"),
        existing_data_behavior=write_mode,   # one of: 'delete_matching' | 'overwrite_or_ignore' | 'error'
        use_threads=True,
    )
    return str(base)
