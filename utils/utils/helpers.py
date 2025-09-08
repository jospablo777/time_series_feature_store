from pathlib import Path
import duckdb
import re
import os
import time
from typing import Tuple, List
import pandas as pd


def read_text_file_as_docstring(path: str) -> str:
    """
    Reads the contents of a text file and returns it as a plain string.
    We will use it to read SQL queries from files.

    Args:
        path (str): The file path to read.
    Returns:
        str: File contents as plain text.
    """
    file_path = Path(path).expanduser().resolve()

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    return file_path.read_text(encoding='utf-8')

def run_duckdb_query(query: str, 
                     db_path: str = "data/iowa_liquor.duckdb",
                     read_only: bool = True,
                     retries: int = 6,
                     backoff_seconds: float = 0.5):
    """
    Execute a SQL query on DuckDB and return a pandas.DataFrame.
    
    Args:
        query (str): SQL query string to execute.
        db_path (str): Path to the DuckDB database file.
    Returns:
        pandas.DataFrame: The result of the query.
    """
    # Normalize path
    db_path = os.path.abspath(db_path)

    last_err = None
    for attempt in range(retries):
        try:
            # READ-ONLY allows concurrent reads
            with duckdb.connect(database=db_path, read_only=read_only) as con:
                return con.sql(query).df()
        except duckdb.IOException as e:
            msg = str(e)
            # If another process holds a write-capable lock, wait & retry briefly
            if "Could not set lock on file" in msg and attempt < retries - 1:
                time.sleep(backoff_seconds * (2 ** attempt))
                last_err = e
                continue
            raise
    # Only reached if all retries failed
    raise last_err



def latest_year(root: Path | str = "../data/features/holidays") -> int | None:
    """
    Scan ../data/features/holidays/ for sub-folders like 'year=1990'
    and return the newest year found.  Returns None if nothing matches.
    """
    root = Path(root).expanduser().resolve()

    # folder missing or not a directory. Return None
    if not root.is_dir():
        return None

    year_pattern = re.compile(r"year=(\d{4})$")

    years = []
    for p in root.iterdir():
        if p.is_dir():
            m = year_pattern.search(p.name)
            if m:
                years.append(int(m.group(1)))

    return max(years) if years else None

# Function to format time column. We want time zone naive datetimes since MLForecast only accepts those
def make_ds_naive(df, col='ds'):
    df = df.copy()
    df[col] = pd.to_datetime(df[col])
    # If tz-aware, convert to UTC then drop timezone to make it naive
    if isinstance(df[col].dtype, pd.DatetimeTZDtype):
        df[col] = df[col].dt.tz_convert('UTC').dt.tz_localize(None)
    return df


# Look for time series in a long data frame that might have a constant value across the target variable
def drop_constant_target_series(
    full_training: pd.DataFrame,
    id_col: str = "unique_id",
    time_col: str = "event_timestamp",
    target_col: str = "sale_bottles_w",
    fillna_target_with_zero: bool = True,
) -> Tuple[pd.DataFrame, List[str]]:
    """
    Remove time series whose target is constant across time.

    Returns
    -------
    clean_df : pd.DataFrame
        `full_training` without the constant-target series.
    removed_ids : list[str]
        The list of `unique_id` removed.
    """
    df = full_training.copy()

    # basic hygiene
    if time_col in df:
        df[time_col] = pd.to_datetime(df[time_col], errors="coerce")
    if fillna_target_with_zero:
        df[target_col] = df[target_col].fillna(0)

    # identify ids with 0 variability in the target
    # (nunique <= 1 catches all-zero, all-constant, and single-observation series)
    nuniq = df.groupby(id_col)[target_col].nunique(dropna=False).sort_values()
    removed_ids = nuniq[nuniq <= 1].index.astype(str).tolist()

    # drop them
    if removed_ids:
        clean_df = df.loc[~df[id_col].isin(removed_ids)].reset_index(drop=True)
        print(
            f"The time series {removed_ids} was removed due to lack of variability. "
            "The store most likely doesn't handle that type of liquor."
        )
    else:
        clean_df = df.reset_index(drop=True)
        print("No constant-target time series detected.")

    return clean_df, removed_ids