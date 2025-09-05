import polars as pl
from typing import Union

def json_safe_temporals(df: Union[pl.DataFrame, pl.LazyFrame]) -> Union[pl.DataFrame, pl.LazyFrame]:
    # Convert only temporal dtypes to ISO strings; keep column names the same
    return df.with_columns(
        pl.col(pl.Date).dt.strftime("%Y-%m-%d"),
        pl.col(pl.Datetime).dt.strftime("%Y-%m-%dT%H:%M:%S%.f"),
        pl.col(pl.Time).dt.strftime("%H:%M:%S"),
    )

def ensure_datetime(df: Union[pl.DataFrame, pl.LazyFrame], col: str = "date") -> Union[pl.DataFrame, pl.LazyFrame]:
    dt = df.schema.get(col)
    if dt == pl.String:
        # parse Socrata format like "2025-08-29T00:00:00.000"
        return df.with_columns(
            pl.col(col).str.to_datetime(format="%Y-%m-%dT%H:%M:%S%.f", time_unit="us", strict=False)
        )
    elif dt == pl.Date:
        # if it's Date, you can either keep it, or cast to Datetime(us)
        return df.with_columns(pl.col(col).cast(pl.Datetime("us")))
    else:
        # already Datetime
        return df