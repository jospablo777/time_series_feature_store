from __future__ import annotations
from mage_ai.io.file import FileIO
from pathlib import Path
from uuid import uuid4
from typing import Iterable
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds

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
    existing: str = "overwrite_or_ignore",  # or "overwrite" / "delete_matching"
) -> str:
    """
    Save df to <base_dir>/<grain>/<col>=<val>/... (Hive partitions) with PyArrow.

    Parameters
    ----------
    df : pandas.DataFrame
        Your features frame. Assumed to already contain the partition columns.
    base_dir : str | Path
        Base folder for features, e.g. "../data/features".
    grain : str
        Subfolder/dataset name, e.g. "tsfresh_weekly".
    partition_col : str | Iterable[str]
        Column(s) to partition by (default "year"). Can be a list, e.g. ["year","store_brand"].
    existing : str
        Behavior when data exists: "overwrite_or_ignore" (default), "overwrite", "delete_matching".

    Returns
    -------
    str : The absolute path of the written dataset.
    """
    # Resolve & create base directory
    base = Path(base_dir).expanduser().resolve() / grain
    base.mkdir(parents=True, exist_ok=True)

    # Normalize partition columns to a list
    if isinstance(partition_col, (str, bytes)):
        part_cols = [partition_col]
    else:
        part_cols = list(partition_col)

    if not part_cols:
        raise ValueError("partition_col must be a column name or a non-empty list of names.")

    # Basic validation
    missing = [c for c in part_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Partition column(s) not found in DataFrame: {missing}")

    # Clean up df and convert to Arrow Table
    df2 = (
        df.drop(columns="__index_level_0__", errors="ignore")
          .reset_index(drop=True)
          .copy()
    )
    table = pa.Table.from_pandas(df2, preserve_index=False)

    # Build a partitioning schema that matches the table's column types
    # (robust across Arrow versions and dtypes)
    fields = []
    for c in part_cols:
        try:
            fields.append(pa.field(c, table.schema.field(c).type))
        except KeyError:
            raise KeyError(f"Partition column '{c}' is missing from the Arrow table schema.")
    part_schema = pa.schema(fields)

    # Specify schema
    part_schema = pa.schema([pa.field("year", pa.int32())])

    # Write as a Hive-partitioned dataset
    ds.write_dataset(
        table, (Path(base_dir)/grain),
        format="parquet",
        partitioning=ds.partitioning(part_schema, flavor="hive"),
        existing_data_behavior="overwrite_or_ignore",
    )
    return str(base)
