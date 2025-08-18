from __future__ import annotations
from mage_ai.io.file import FileIO
from pathlib import Path
from uuid import uuid4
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

    root = Path(base_dir).expanduser().resolve() / grain
    root.mkdir(parents=True, exist_ok=True)

    fileio = FileIO(verbose=verbose)
    written: list[str] = []

    df = df.reset_index(drop=True, inplace=True)

    for y, part in df.groupby("year"):
        dest_dir = root / f"year={int(y)}"
        dest_dir.mkdir(parents=True, exist_ok=True)

        out_df = part.drop(columns=["year"]) if drop_year_in_file else part
        dest_path = dest_dir / filename

        fileio.export(out_df, str(dest_path), format="parquet")
        written.append(str(dest_path))

    return written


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
